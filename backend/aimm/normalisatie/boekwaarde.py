"""Het eigen vermogen en de winst die aan de gewone aandeelhouders van een bank of verzekeraar toekomen.

Uit het laatste jaarverslag, met de winst per aandeel en het aantal aandelen uit `per_aandeel`. Van het gemelde eigen
vermogen van de aandeelhouders gaat alleen af wat er volgens de rekenrelaties in zit én wat volgens een standaardbegrip
een ander instrument is dan een gewoon aandeel. Een eigen begrip telt alleen mee als de publicatie hetzelfde bedrag ook zo
meldt; zijn naam bewijst niets. De boekwaarde staat vast als elk ander onderdeel een standaardbegrip is dat aan gewone
aandeelhouders toekomt en alles optelt tot het totaal. Anders heeft zij de grens `hoogstens`, met de reden.
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import NamedTuple

from . import koppeltabellen, per_aandeel
from .lezers.sec import indiening, regels
from .lezers.xbrl import US_GAAP, boekjaar, samengesteld
from .per_aandeel import _getal

_IFRS = {**koppeltabellen.ifrs("gedeeld")["boekwaarde"], **{k: koppeltabellen.ifrs("gedeeld")[k] for k in (
    "eigen_vermogen", "winst_aandeelhouders")}}
_US = {**koppeltabellen.us_gaap("gedeeld")["boekwaarde"], **{k: koppeltabellen.us_gaap("gedeeld")[k] for k in (
    "eigen_vermogen", "nettowinst")}}
HOOGSTENS = "hoogstens"
_NIET_BEWEZEN = "Niet bewezen dat het hele bedrag aan gewone aandeelhouders toekomt. "


class _Verslag(NamedTuple):
    """De feiten zonder uitsplitsing en de rekenstaten van één publicatie."""
    start: str
    eind: str
    valuta: str
    bedrag: object   # (begrip, over een jaar) -> bedrag of None
    marge: object    # begrip -> afrondingsmarge van de balansstand
    staten: list
    feit: object     # (begrip, bedrag, over een jaar) -> feit met vindplaats
    naam: object     # begrip -> naam voor de belegger


def esef_verzameling():
    """Wat de ESEF-lezer naast de groepsfeiten moet bewaren; `esef` verwerkt het."""
    return {"toelichtingen": {per_aandeel.TOELICHTING: {}}, "per_aandeel": {}, "uitsplitsingen": {_IFRS["as"]: {}}}


# ---------------------------------------------------------------- Wat aan gewone aandeelhouders toekomt


def _ontleed(verslag, wortel, tabel, een_soort, ander_instrument):
    """(aftrek, reden) volgens de rekenstaat met de meeste duidelijkheid. Zonder reden komt het restant vast aan gewone
    aandeelhouders toe. `ander_instrument(begrip, bedrag)` geeft het bewijs dat een onderdeel geen gewoon aandeel is."""
    gewoon = {*tabel["gewoon_kapitaal"], *tabel["reserves"]}
    pogingen = [_staat(verslag, wortel, staat, gewoon, set(tabel["algemeen_kapitaal"]), een_soort, ander_instrument)
                for staat in verslag.staten if staat.get(wortel)]
    return min(pogingen, key=lambda p: (bool(p[1]), -len(p[0])),
               default=([], _NIET_BEWEZEN + "Een uitsplitsing van dit totaal in rekenrelaties ontbreekt."))


def _staat(verslag, wortel, staat, gewoon, algemeen, een_soort, ander_instrument):
    aftrek, onbekend, kapitaal, open_ = [], [], [], []

    def loop(totaal, gewicht, pad):
        som, ruimte = Decimal(0), verslag.marge(totaal)
        for deel, factor in staat[totaal].items():
            bedrag = verslag.bedrag(deel)
            if bedrag is None or deel in pad:
                open_.append(deel)
                continue
            som, ruimte = som + factor * bedrag, ruimte + abs(factor) * verslag.marge(deel)
            if deel in gewoon or not bedrag:
                continue
            if deel in algemeen:
                kapitaal.append(deel)
            elif gewicht * factor == 1 and bedrag > 0 and (bewijs := ander_instrument(deel, bedrag)):
                aftrek.append({"bedrag": bedrag, **bewijs, "opname": {"deel": deel, "totaal": totaal}})
            elif staat.get(deel):
                loop(deel, gewicht * factor, (*pad, deel))
            else:
                onbekend.append(deel)
        if abs(verslag.bedrag(totaal) - som) > ruimte:
            open_.append(totaal)

    loop(wortel, Decimal(1), (wortel,))
    if open_:
        reden = f"De onderdelen sluiten niet aantoonbaar aan bij {_opsomming(verslag, open_)}."
    elif onbekend:
        reden = f"De XBRL-relaties zeggen niet welk soort vermogen dit is: {_opsomming(verslag, onbekend)}."
    elif kapitaal and not een_soort:
        reden = f"Dit onderdeel kan ook van andere dan gewone aandelen zijn: {_opsomming(verslag, kapitaal)}."
    else:
        return aftrek, None
    return aftrek, _NIET_BEWEZEN + reden


def _opsomming(verslag, begrippen):
    namen = list(dict.fromkeys(f"“{verslag.naam(b) or b}”" for b in begrippen))
    return " en ".join(filter(None, (", ".join(namen[:-1]), namen[-1])))


def _immaterieel(verslag, tabel):
    """Goodwill en andere immateriële activa samen, of de reden waarom dat bedrag ontbreekt."""
    for begrippen in ([tabel["immaterieel_totaal"]], tabel["immaterieel_delen"]):
        bedragen = [verslag.bedrag(b) for b in begrippen]
        if None not in bedragen:
            return {"waarde": str(sum(bedragen)), "feiten": [verslag.feit(b, w) for b, w in zip(begrippen, bedragen)]}
    return {"reden": "Het jaarverslag meldt goodwill en andere immateriële activa niet beide als XBRL-bedrag."}


def _uitkomst(verslag, totaal, totaalfeit, aftrek, reden, winst, tabel):
    posten = [{"waarde": str(a["bedrag"]), "feit": verslag.feit(a["begrip"], a["bedrag"]), "bewijs": a["bewijs"],
               "opname": a["opname"], "preferent": a["preferent"]} for a in aftrek]
    return {"boekjaar": boekjaar(date.fromisoformat(verslag.eind)), "eind": verslag.eind, "valuta": verslag.valuta,
            "eigen_vermogen": {"waarde": str(totaal), "feit": totaalfeit}, "aftrek": posten,
            "waarde": str(totaal - sum(a["bedrag"] for a in aftrek)),
            **({"grens": HOOGSTENS, "grens_reden": reden} if reden else {}),
            "immaterieel": _immaterieel(verslag, tabel), "winst": winst}


def _winst(bedrag, feiten, reden=None):
    return {"waarde": str(bedrag), "feiten": feiten, **({"grens": HOOGSTENS, "grens_reden": reden} if reden else {})}


def _open(eind, reden, **extra):
    return {"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind, "reden": reden, **extra}


# ---------------------------------------------------------------- ESEF


def esef(verzameling, onderbouwing, bron, bestanden):
    """De gegevens per aandeel en de boekwaarde. `onderbouwing`: per publicatie de rekenstaten, ankers en marges."""
    if not onderbouwing:
        return {}
    aandeel = per_aandeel.esef(onderbouwing, verzameling["per_aandeel"], verzameling["toelichtingen"][per_aandeel.TOELICHTING],
                               bron, bestanden)
    eind = aandeel["winst"]["eind"]
    een_soort = aandeel["aantal"]["enige_soort"]["stand"] == "bewezen"
    uitkomsten = [_esef(pub, eind, *onderbouwing[pub], verzameling["uitsplitsingen"][_IFRS["as"]].get(pub, ()), een_soort, bron, bestanden)
                  for pub in sorted((p for p in onderbouwing if p.verslagperiode == eind), key=lambda p: p.referentie)]
    bruikbaar = [u for u in uitkomsten if "waarde" in u]
    keuze = min(bruikbaar or uitkomsten, key=lambda u: ("grens" in u, -len(u.get("aftrek", ()))))
    if len({(u["valuta"], u["eigen_vermogen"]["waarde"]) for u in bruikbaar}) > 1:
        keuze = _open(eind, "Meer indieningen van hetzelfde jaarverslag melden een ander eigen vermogen van de aandeelhouders.")
    return {"per_aandeel": aandeel, "boekwaarde": keuze}


def _esef(pub, eind, staten, _ankers, marges, delen, een_soort, bron, bestanden):
    begrippen, lid_groep = _IFRS["eigen_vermogen"], _IFRS["aandeelhouderslid"]
    aandeelhouders, groep = begrippen["aandeelhouders"], begrippen["totaal"]
    kolommen = _kolommen(delen)
    standen = {lid: f for (begrip, start, dag), leden in kolommen.items() if (begrip, start, dag) == (groep, "", eind)
               for lid, f in leden.items()}
    feiten = bron.vindplaatsen[pub.referentie].ids
    valuta = next((v for _, dag, v, begrip in feiten if dag == eind and begrip in (aandeelhouders, groep)), None)
    # Het boekjaar is de periode waarover het verslag de winst van de groep meldt.
    start = next((s for s, dag, v, begrip in feiten if begrip == _IFRS["winst_aandeelhouders"] and dag == eind and v == valuta
                  and s and per_aandeel._jaarlang(s, eind)), None)
    bekend_op = per_aandeel._controle(pub, eind, bestanden)["bekend_op"]

    def bedrag(begrip, jaar=False):
        return _getal(feiten.get((start if jaar else "", eind, valuta, begrip), (None, None))[1])

    def feit(begrip, waarde, jaar=False, id=None):
        return per_aandeel._feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start if jaar else "", eind), begrip,
                                 waarde, valuta, id)

    verslag = _Verslag(start, eind, valuta, bedrag, lambda b: marges.get(("", eind, valuta), {}).get(b, Decimal(0)), staten, feit,
                       lambda b: bron.naam(pub.referentie, b))
    totaal, wortel = bedrag(aandeelhouders), aandeelhouders
    totaalfeit = totaal is not None and feit(aandeelhouders, totaal)
    if totaal is None and lid_groep in standen:
        # Het verslag meldt dit bedrag alleen als kolom in het verloop van het eigen vermogen.
        totaal, id = standen[lid_groep]
        totaalfeit = {**feit(groep, totaal, id=id), "lid": lid_groep}
    if totaal is None:
        return _open(eind, "Het jaarverslag meldt het eigen vermogen van de aandeelhouders niet als XBRL-bedrag.")
    if not any(s.get(wortel) for s in staten) and bedrag(groep) == totaal:
        wortel = groep  # zonder minderheidsbelang is het groepstotaal hetzelfde bedrag
    aftrek, reden = _ontleed(verslag, wortel, _IFRS, een_soort,
                             lambda begrip, w: _ander_instrument(begrip, w, standen, kolommen, lid_groep))
    alleen_gewoon = not reden and not aftrek and _alleen_gewoon(kolommen, start, eind)
    return {**_uitkomst(verslag, totaal, totaalfeit, aftrek, reden, _esef_winst(verslag, alleen_gewoon), _IFRS), "bekend_op": bekend_op}


def _kolommen(delen):
    """Het verloop van het eigen vermogen: per (begrip, start, eind) de bedragen per kolom met hun feit-id."""
    uit = {}
    for f in delen:
        if f.begrip and f.periode and f.valuta and (waarde := _getal(f.waarde)) is not None:
            lid, = f.uitsplitsing.values()
            uit.setdefault((f.begrip, f.periode[0], f.periode[1].isoformat()), {}).setdefault(lid, (waarde, f.id))
    return uit


def _ander_instrument(begrip, bedrag, standen, kolommen, lid_groep):
    """Het bewijs dat dit onderdeel geen gewoon aandelenkapitaal is, of None. Een eigen begrip is te herkennen aan de kolom
    met hetzelfde eindbedrag en aan wat standaardbegrippen over die kolom melden."""
    basis = {"begrip": begrip, "preferent": False}
    if begrip in _IFRS["andere_instrumenten"]:
        return {**basis, "bewijs": "Het standaardbegrip wijst een ander instrument dan een gewoon aandeel aan."}
    leden = [lid for lid, (w, _) in standen.items() if w == bedrag and lid != lid_groep]
    if len(leden) != 1:
        return None
    lid, = leden

    def waarde(leden_, welk):
        return leden_.get(welk, (Decimal(0), None))[0]

    for (soort, start, eind), kolom in kolommen.items():
        if not start or not waarde(kolom, lid):
            continue
        periode = f"van {start} tot en met {eind}"
        if soort in _IFRS["uitgifte_andere_instrumenten"]:
            return {**basis, "bewijs": f"Kolom {lid} heeft hetzelfde eindbedrag en meldt {soort} {periode}."}
        # Een uitgifte die geheel in deze kolom staat terwijl aandelenkapitaal en agio eigen kolommen hebben, is geen
        # uitgifte van gewone aandelen.
        if (soort == _IFRS["uitgifte"] and waarde(kolom, lid) == waarde(kolom, lid_groep)
                and all(waarde(standen, k) and not waarde(kolom, k) for k in _IFRS["kapitaalleden"])):
            return {**basis, "bewijs": f"Kolom {lid} heeft hetzelfde eindbedrag en bevat de hele {soort} {periode}. "
                                       "Aandelenkapitaal en agio hebben eigen kolommen zonder uitgifte."}
    return None


def _alleen_gewoon(kolommen, start, eind):
    """Of het verloop over het hele boekjaar alleen gewoon eigen vermogen en minderheidsbelangen toont."""
    if not start or not kolommen:
        return False
    vermogen = _IFRS["eigen_vermogen"]
    bekend = {b + "Member" for groep in ("gewoon_kapitaal", "algemeen_kapitaal", "reserves") for b in _IFRS[groep]}
    bekend |= {_IFRS["aandeelhouderslid"], vermogen["minderheid"] + "Member"}
    begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    jaar = [k for (_, van, tot), k in kolommen.items() if (van, tot) == (start, eind) or not van and tot in (begin, eind)]
    standen = {(van, tot) for begrip, van, tot in kolommen if begrip == vermogen["totaal"]}
    return {("", begin), ("", eind)} <= standen and all(lid in bekend for k in jaar for lid, (w, _) in k.items() if w)


def _esef_winst(verslag, alleen_gewoon):
    if verslag.start is None:
        return {"reden": "Het jaarverslag meldt de winst van de aandeelhouders niet als XBRL-bedrag over het boekjaar."}
    if (waarde := verslag.bedrag(_IFRS["winst_gewoon"], True)) is not None:
        return _winst(waarde, [verslag.feit(_IFRS["winst_gewoon"], waarde, True)])
    begrip = _IFRS["winst_aandeelhouders"]
    if (waarde := verslag.bedrag(begrip, True)) is None:
        return {"reden": "Het jaarverslag meldt de winst van de aandeelhouders niet als XBRL-bedrag."}
    return _winst(waarde, [verslag.feit(begrip, waarde, True)], None if alleen_gewoon else (
        "Het verslag meldt de winst van de aandeelhouders van de moedermaatschappij. De vergoeding daaruit op andere "
        "eigenvermogensinstrumenten staat niet vast."))


# ---------------------------------------------------------------- SEC


def dossier(feiten):
    """(nummer, ingediend, start, eind) van het nieuwste 10-K over het laatste boekjaar, bij voorkeur met een balans."""
    jaren = {}
    for _, _, r in per_aandeel._jaarfeiten(feiten):
        jaren[r["accn"]] = max(jaren.get(r["accn"], ("", "", "")), (r["end"], r["start"], r["filed"]))
    if not jaren:
        return None
    begrip = _US["eigen_vermogen"]["aandeelhouders"]
    met_balans = {(r["accn"], r["end"]) for tag, _, r in regels(feiten) if samengesteld(US_GAAP, tag) == begrip and not r.get("start")}
    laatste = max(j[0] for j in jaren.values())
    nummer = max((n for n, j in jaren.items() if j[0] == laatste), key=lambda n: ((n, laatste) in met_balans, jaren[n][2], n))
    eind, start, ingediend = jaren[nummer]
    return nummer, ingediend, start, eind


def sec(feiten, bestanden, cik, bron):
    """De gegevens per aandeel en de boekwaarde uit het laatste 10-K en zijn XBRL-bijlagen."""
    gevonden = dossier(feiten)
    if not gevonden:
        return {}
    aandeel = per_aandeel.sec(feiten, bron.feiten, bestanden, bron)
    return {"per_aandeel": aandeel, "boekwaarde": _sec(gevonden, feiten, bestanden, cik, bron,
                                                       aandeel["aantal"]["enige_soort"]["stand"] == "bewezen")}


def _sec(gevonden, feiten, bestanden, cik, bron, een_soort):
    nummer, ingediend, start, eind = gevonden
    gemeld = {}
    for tag, munt, r in regels(feiten):
        if r["accn"] == nummer and r["end"] == eind and r.get("start") in (None, start):
            gemeld.setdefault((samengesteld(US_GAAP, tag), r.get("start") is not None), set()).add((munt, _getal(r.get("val"))))
    aandeelhouders = _US["eigen_vermogen"]["aandeelhouders"]
    # Zonder deze bijlage bewijst de levering ook de aandelensoort op het voorblad niet; opnieuw ophalen vult haar aan.
    mist = {"bijlagen_ontbreken": True} if f"{nummer}_htm.xml" not in bestanden else {}
    if len(gemeld.get((aandeelhouders, False), ())) != 1:
        return _open(eind, "Het laatste 10-K meldt het eigen vermogen van de aandeelhouders niet als één XBRL-bedrag.", **mist)
    (valuta, totaal), = gemeld[aandeelhouders, False]
    perioden, staten = indiening(bestanden, nummer, cik)
    instantie = perioden.get((None, eind, valuta), {})

    def bedrag(begrip, jaar=False):
        uit = gemeld.get((begrip, jaar)) or {(valuta, None if jaar else instantie.get(begrip, (None,))[0])}
        munt, waarde = next(iter(uit)) if len(uit) == 1 else (None, None)
        return waarde if munt == valuta else None

    def feit(begrip, waarde, jaar=False):
        return per_aandeel._feit(bron, nummer, ingediend, ingediend, (start if jaar else None, eind), begrip, waarde, valuta)

    def ander_instrument(begrip, waarde):
        if begrip in _US["preferent"]:
            return {"begrip": begrip, "preferent": True, "bewijs": "Het standaardbegrip wijst preferente aandelen aan."}
        zelfde = next((b for b in _US["preferent"] if bedrag(b) == waarde), None)
        # Meldt het verslag hetzelfde bedrag in een standaardbegrip, dan is dat het bronbegrip.
        return zelfde and {"begrip": zelfde, "preferent": True, "bewijs": (
            f"{begrip} op de balans is op dezelfde datum precies even groot als {zelfde} in hetzelfde verslag.")}

    verslag = _Verslag(start, eind, valuta, bedrag, lambda b: instantie.get(b, (None, None))[1] or Decimal(0),
                       [cal for _, cal in staten.values()], feit, lambda b: bron.naam(nummer, b))
    aftrek, reden = _ontleed(verslag, aandeelhouders, _US, een_soort, ander_instrument)
    if mist:
        reden = _NIET_BEWEZEN + "De XBRL-bijlagen van het laatste 10-K ontbreken in deze levering."
    return {**_uitkomst(verslag, totaal, feit(aandeelhouders, totaal), aftrek, reden, _sec_winst(verslag), _US),
            "bekend_op": ingediend, **mist}


def _sec_winst(verslag):
    if (waarde := verslag.bedrag(_US["winst_gewoon"], True)) is not None:
        return _winst(waarde, [verslag.feit(_US["winst_gewoon"], waarde, True)])
    if (waarde := verslag.bedrag(_US["nettowinst"], True)) is None:
        return {"reden": "Het laatste 10-K meldt de winst van de aandeelhouders niet als XBRL-bedrag."}
    feit = verslag.feit(_US["nettowinst"], waarde, True)
    for begrip in _US["vergoeding"]:
        if (af := verslag.bedrag(begrip, True)) is not None:
            return _winst(waarde - af, [feit, {**verslag.feit(begrip, af, True), "teken": -1}])
    return _winst(waarde, [feit], "Het verslag meldt geen vergoeding op preferente aandelen; die staat dus niet vast.")


def begrens(boekwaarde, onbereikbaar):
    """Een nieuwer jaarverslag dat niet op te halen was, laat de laatste jaarbalans open."""
    nieuwer = next((b for b in onbereikbaar if b["soort"] == "jaarverslag" and b["eind"] > boekwaarde["eind"]), None)
    return _open(nieuwer["eind"], f"Het jaarverslag over {nieuwer['boekjaar']} is gepubliceerd, maar was niet op te halen.") if nieuwer else boekwaarde
