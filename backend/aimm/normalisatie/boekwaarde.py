"""Het eigen vermogen en de winst die aan de gewone aandeelhouders van een bank of verzekeraar toekomen.

Uit het laatste jaarverslag, met de winst per aandeel en het aantal aandelen uit `per_aandeel`. Elk bedrag wordt op eigen
bewijs beoordeeld: ontbreekt of verspringt het ene, dan blijft het andere staan.

Van het gemelde eigen vermogen van de aandeelhouders gaat alleen af wat er aantoonbaar in zit én aantoonbaar een ander
instrument is dan een gewoon aandeel. Dat blijkt alleen uit een standaardbegrip dat zelf de stand op de balansdatum meldt: een
post in de rekenrelaties van het totaal, of bij SEC de standaardkolom voor preferente aandelen. Een naam, een gelijk bedrag of
een mutatie zoals een uitgifte bewijst niet wat er op de balansdatum in een post zit. De boekwaarde staat vast als daarna alleen
standaardbegrippen overblijven die aan gewone aandeelhouders toekomen. Anders heeft zij de grens `hoogstens`.

Bij een Europese bank telt ook wat een toelichting in het verslag zelf aanwijst en wat aansluit op de XBRL-feiten; dat beslist
`toelichtingsbewijs`. Een rechtstreeks XBRL-bedrag gaat voor.
"""

from datetime import date
from decimal import Decimal
from typing import NamedTuple

from . import koppeltabellen, per_aandeel, toelichtingsbewijs
from .lezers.sec import indiening, regels
from .lezers.xbrl import US_GAAP, beste_feit, boekjaar, samengesteld
from .per_aandeel import _getal

_IFRS = {**koppeltabellen.ifrs("gedeeld")["boekwaarde"], **{k: koppeltabellen.ifrs("gedeeld")[k] for k in (
    "eigen_vermogen", "winst_aandeelhouders")}}
_US = {**koppeltabellen.us_gaap("gedeeld")["boekwaarde"], **{k: koppeltabellen.us_gaap("gedeeld")[k] for k in (
    "eigen_vermogen", "nettowinst")}}
HOOGSTENS = "hoogstens"
_TEGENSTRIJDIG = "Het jaarverslag meldt tegenstrijdige bedragen voor het eigen vermogen van de aandeelhouders."
_NIET_BEWEZEN = "Niet bewezen dat het hele bedrag aan gewone aandeelhouders toekomt. "


class _Verslag(NamedTuple):
    """De feiten zonder uitsplitsing en de rekenstaten van één publicatie."""
    eind: str
    valuta: str
    bekend_op: str
    gemeld: object   # (begrip, over een jaar) -> of het verslag het begrip meldt
    bedrag: object   # (begrip, over een jaar) -> bedrag, of None als het ontbreekt of zichzelf tegenspreekt
    marge: object    # begrip -> afrondingsmarge van de balansstand
    staten: list
    feit: object     # (begrip, bedrag, over een jaar) -> feit met vindplaats
    naam: object     # begrip -> naam voor de belegger


class _Aftrek(NamedTuple):
    """Een instrument binnen het eigen vermogen dat geen gewoon aandeel is."""
    bedrag: Decimal
    feit: object
    preferent: bool
    bewijs: str
    opname: str
    toelichting: dict | None = None   # de tabelregel die het instrument noemt


def esef_verzameling(*, bank=False):
    """Wat de ESEF-lezer naast de groepsfeiten moet bewaren; `esef` verwerkt het. Alleen bij een bank tellen de toelichtingen
    op winst en eigen vermogen mee."""
    blokken = {toelichtingsbewijs.WINST, *toelichtingsbewijs.VERMOGEN} if bank else ()
    return {"toelichtingen": {b: {} for b in (per_aandeel.TOELICHTING, *blokken)}, "per_aandeel": {},
            "uitsplitsingen": {_IFRS["as"]: {}, None: {}}}


# ---------------------------------------------------------------- Wat aan gewone aandeelhouders toekomt


def _ontleed(verslag, wortel, tabel, een_soort, instrumenten, preferent, kolommen, toegelicht={}):
    """(aftrek, reden) volgens de rekenstaat met de meeste duidelijkheid. Zonder reden komt het restant vast aan gewone
    aandeelhouders toe. `instrumenten`: de standaardbegrippen voor andere instrumenten. `kolommen`: de bewezen aftrek uit het
    verloop van het eigen vermogen. Beide kunnen hetzelfde instrument melden; daarom telt één van de twee, de volledigste.
    `toegelicht`: per eigen begrip de tabelregel die het als ander instrument aanwijst."""
    pogingen = [_staat(verslag, wortel, staat, tabel, een_soort, instrumenten, preferent, kolommen, toegelicht)
                for staat in verslag.staten if staat.get(wortel)]
    return min(pogingen, key=lambda p: (bool(p[1]), -_som(p[0])),
               default=(kolommen, _NIET_BEWEZEN + "Een uitsplitsing van dit totaal in rekenrelaties ontbreekt."))


def _som(aftrek):
    return sum((a.bedrag for a in aftrek), Decimal(0))


def _staat(verslag, wortel, staat, tabel, een_soort, instrumenten, preferent, kolommen, toegelicht):
    gewoon, algemeen = {*tabel["gewoon_kapitaal"], *tabel["reserves"]}, set(tabel["algemeen_kapitaal"])
    gemeld, onbekend, kapitaal, open_, gezien = [], {}, [], [], {wortel}

    def loop(totaal, gewicht):
        som, ruimte = Decimal(0), verslag.marge(totaal)
        for deel, factor in staat[totaal].items():
            bedrag = verslag.bedrag(deel)
            if bedrag is None or deel in gezien:
                open_.append(deel)
                continue
            gezien.add(deel)
            som, ruimte = som + factor * bedrag, ruimte + abs(factor) * verslag.marge(deel)
            if deel in gewoon or not bedrag:
                continue
            if deel in algemeen:
                kapitaal.append(deel)
            elif (deel in instrumenten or deel in toegelicht) and gewicht * factor == 1 and bedrag > 0:
                bewijs = ("De toelichting op het eigen vermogen noemt deze stand zelf als ander instrument." if deel in toegelicht else
                          "Het standaardbegrip wijst een ander instrument dan een gewoon aandeel aan.")
                gemeld.append(_Aftrek(bedrag, verslag.feit(deel, bedrag), preferent, bewijs,
                                      f"{deel} telt volgens de rekenrelaties van het verslag mee in {totaal}.", toegelicht.get(deel)))
            elif staat.get(deel):
                loop(deel, gewicht * factor)
            else:
                onbekend[deel] = gewicht * factor * bedrag
        if abs(verslag.bedrag(totaal) - som) > ruimte:
            open_.append(totaal)

    loop(wortel, Decimal(1))
    aftrek = max(gemeld, kolommen, key=_som)
    # De bewezen instrumenten zitten in het totaal en niet in de gewone onderdelen, dus in de rest. Is de rest precies even
    # groot, dan blijft er niets onbekends over.
    verklaard = all(w > 0 for w in onbekend.values()) and _som(gemeld) + sum(onbekend.values()) == _som(aftrek)
    if open_:
        reden = f"De onderdelen sluiten niet aantoonbaar aan bij {_opsomming(verslag, open_)}."
    elif not verklaard and not onbekend:
        reden = "De opbouw van het totaal laat niet zien waar de afgetrokken instrumenten in zitten."
    elif not verklaard:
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
        if all(verslag.gemeld(b) for b in begrippen):
            bedragen = [verslag.bedrag(b) for b in begrippen]
            if None in bedragen:
                return {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor goodwill en andere immateriële activa."}
            return {"waarde": str(sum(bedragen)), "feiten": [verslag.feit(b, w) for b, w in zip(begrippen, bedragen)]}
    return {"reden": "Het jaarverslag meldt goodwill en andere immateriële activa niet beide als XBRL-bedrag."}


def _winst(verslag, tabel, moeder, teller=None, toelichting=None):
    """De winst voor gewone aandeelhouders. Zonder rechtstreeks bedrag, gemelde vergoeding op andere instrumenten of bewezen
    teller is de winst van de moedermaatschappij een bovengrens: dat een vergoeding ontbreekt, bewijst niet dat zij over het
    jaar nul was. `teller`: bij een bank het `Winstbewijs` uit de toelichtingen."""
    begrip = next((b for b in (tabel["winst_gewoon"], moeder) if verslag.gemeld(b, True)), None)
    if begrip is None:
        return {"reden": "Het jaarverslag meldt de winst van de aandeelhouders niet als één XBRL-bedrag over het boekjaar."}
    waarde = verslag.bedrag(begrip, True)
    if waarde is None:
        return {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor de winst van de aandeelhouders."}
    feiten = [verslag.feit(begrip, waarde, True)]
    if begrip == tabel["winst_gewoon"]:
        return {"waarde": str(waarde), "feiten": feiten}
    if teller and not teller.reden:
        return {"waarde": f"{teller.waarde:f}", "feiten": feiten, "toelichting": toelichting}
    for vergoeding in tabel.get("vergoeding", ()):
        if (af := verslag.bedrag(vergoeding, True)) is not None:
            return {"waarde": str(waarde - af), "feiten": [*feiten, {**verslag.feit(vergoeding, af, True), "teken": -1}]}
    return {"waarde": str(waarde), "feiten": feiten, "grens": HOOGSTENS, "grens_reden": (
        "Het verslag meldt de winst van de aandeelhouders van de moedermaatschappij. De vergoeding daaruit op andere "
        "eigenvermogensinstrumenten staat niet vast." + (f" {teller.reden}" if teller else ""))}


def _strijdig(boeken, eind, teller):
    """Waarom het rechtstreekse bedrag voor gewone aandeelhouders in deze indieningen samen niet kan kloppen, of None."""
    def meldt(begrip):
        return [(valuta, waarde, marge) for boek in boeken.values() for (b, start, dag, valuta, lid), (waarde, marge, _) in boek.items()
                if (b, dag, lid) == (begrip, eind, None) and start and per_aandeel._jaarlang(start, eind)]

    gewoon, moeder = meldt(_IFRS["winst_gewoon"]), meldt(_IFRS["winst_aandeelhouders"])
    if not gewoon:
        return None
    if len({valuta for valuta, *_ in (*gewoon, *moeder)}) > 1 or beste_feit([g[1:] for g in gewoon])[0] is None:
        return "Het verslag meldt tegenstrijdige XBRL-bedragen voor gewone aandeelhouders."
    if any(m[1] is not None and g[1] > m[1] for g in gewoon for m in moeder):
        return "Het XBRL-bedrag voor gewone aandeelhouders is hoger dan de winst van alle aandeelhouders."
    if not all(b.past(waarde, marge) for b in teller.genoemd for _, waarde, marge in gewoon):
        return "De toelichting op de winst per aandeel noemt een andere teller dan het XBRL-bedrag voor gewone aandeelhouders."
    return None


def _uitkomst(verslag, tabel, moeder, vermogen, *winstbewijs):
    """`vermogen`: (totaal, feit, aftrek, reden van de grens), of de reden waarom het totaal openblijft."""
    uit = {"boekjaar": boekjaar(date.fromisoformat(verslag.eind)), "eind": verslag.eind, "valuta": verslag.valuta,
           "bekend_op": verslag.bekend_op, "immaterieel": _immaterieel(verslag, tabel), "winst": _winst(verslag, tabel, moeder, *winstbewijs)}
    if isinstance(vermogen, str):
        return {**uit, "reden": vermogen}
    totaal, feit, aftrek, reden, *minderheid = vermogen
    return {**uit, "eigen_vermogen": {"waarde": str(totaal), "feit": feit, **({"minderheid": minderheid[0]} if minderheid else {})},
            "waarde": str(totaal - _som(aftrek)),
            "aftrek": [{"waarde": str(a.bedrag), "feit": a.feit, "preferent": a.preferent, "bewijs": a.bewijs, "opname": a.opname,
                        **({"toelichting": a.toelichting} if a.toelichting else {})} for a in aftrek],
            **({"grens": HOOGSTENS, "grens_reden": reden} if reden else {})}


def _zonder_vermogen(uitkomst, reden):
    velden = ("eigen_vermogen", "aftrek", "waarde", "grens", "grens_reden")
    return {**{k: v for k, v in uitkomst.items() if k not in velden}, "reden": reden}


def _open(eind, reden):
    return {"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind, "reden": reden, "winst": {"reden": reden}}


# ---------------------------------------------------------------- ESEF


def esef(verzameling, onderbouwing, bron, bestanden):
    """De gegevens per aandeel en de boekwaarde. `onderbouwing`: per publicatie de rekenstaten, ankers en marges."""
    if not onderbouwing:
        return {}
    aandeel = per_aandeel.esef(onderbouwing, verzameling["per_aandeel"], verzameling["toelichtingen"][per_aandeel.TOELICHTING],
                               bron, bestanden)
    eind = aandeel["winst"]["eind"]
    een_soort = aandeel["aantal"]["enige_soort"]["stand"] == "bewezen"
    publicaties = sorted((p for p in onderbouwing if p.verslagperiode == eind), key=lambda p: p.referentie)
    boeken = {pub: _feitenboek(verzameling["uitsplitsingen"], pub) for pub in publicaties}
    teller, toegelicht = None, {}
    if toelichtingsbewijs.WINST in verzameling["toelichtingen"]:
        teller = toelichtingsbewijs.winst(publicaties, verzameling, boeken, eind, bron, bestanden)
        # Tegenspraak geldt voor alle indieningen samen, vóór de keuze ertussen: anders wint de versie die haar niet noemt.
        if strijd := _strijdig(boeken, eind, teller):
            teller = toelichtingsbewijs.Winstbewijs(None, None, {}, strijd)
            boeken = {pub: {k: v for k, v in boek.items() if k[0] != _IFRS["winst_gewoon"]} for pub, boek in boeken.items()}
        toegelicht = toelichtingsbewijs.instrumenten(publicaties, verzameling, boeken, onderbouwing, eind, bron)
    uitkomsten = [_esef(pub, eind, onderbouwing[pub][0], boeken[pub], een_soort, bron, bestanden, teller, toegelicht.get(pub, {}))
                  for pub in publicaties]
    return {"per_aandeel": aandeel, "boekwaarde": _samen(uitkomsten)}


def _samen(uitkomsten):
    """Eén uitkomst uit alle indieningen van hetzelfde verslag. Wat zij verschillend melden, blijft open; de rest blijft staan."""
    keuze = min(uitkomsten, key=lambda u: ("waarde" not in u, "grens" in u, -len(u.get("aftrek", ())), "waarde" not in u["winst"]))
    reden = "Meer indieningen van hetzelfde jaarverslag melden een ander bedrag voor {} van de aandeelhouders."
    if any(u.get("reden") == _TEGENSTRIJDIG for u in uitkomsten):
        keuze = _zonder_vermogen(keuze, _TEGENSTRIJDIG)
    elif len({(u["valuta"], Decimal(u["eigen_vermogen"]["waarde"])) for u in uitkomsten if "waarde" in u}) > 1:
        keuze = _zonder_vermogen(keuze, reden.format("het eigen vermogen"))
    winsten = {(u["valuta"], u["winst"]["feiten"][0]["begrip"], Decimal(u["winst"]["waarde"])) for u in uitkomsten if "waarde" in u["winst"]}
    if len({(valuta, begrip) for valuta, begrip, _ in winsten}) < len(winsten):
        keuze = {**keuze, "winst": {"reden": reden.format("de winst")}}
    return keuze


def _feitenboek(uitsplitsingen, pub):
    """Per (begrip, start, eind, valuta, kolom) het bedrag, zijn marge en zijn feit-id. Spreken herhalingen elkaar tegen, dan
    is het bedrag None, ongeacht welke het eerst in het verslag staat."""
    opgaven = {}
    for per_pub in uitsplitsingen.values():
        for f in per_pub.get(pub, ()):
            if f.begrip and f.periode and f.valuta:
                marge = Decimal("0.5").scaleb(-f.decimalen) if type(f.decimalen) is int else Decimal(0)
                lid = next(iter(f.uitsplitsing.values()), None)
                opgaven.setdefault((f.begrip, f.periode[0], f.periode[1].isoformat(), f.valuta, lid), []).append((_getal(f.waarde), marge, f.id))
    boek = {}
    for sleutel, gemeld in opgaven.items():
        if all(w is None for w, *_ in gemeld):
            continue  # leeg gelaten in het verslag
        waarde, marge = beste_feit([g[:2] for g in gemeld])
        boek[sleutel] = waarde, marge, next((id for w, m, id in gemeld if (w, m) == (waarde, marge)), None)
    return boek


def _esef(pub, eind, staten, boek, een_soort, bron, bestanden, teller, toegelicht):
    groep, aandeelhouders, minderheid = (_IFRS["eigen_vermogen"][k] for k in ("totaal", "aandeelhouders", "minderheid"))
    lid_groep, winsten = _IFRS["aandeelhouderslid"], (_IFRS["winst_gewoon"], _IFRS["winst_aandeelhouders"])
    munten = {v for begrip, _, dag, v, _ in boek if dag == eind and begrip in (aandeelhouders, groep, *winsten)}
    if len(munten) != 1:
        return {**_open(eind, "Het jaarverslag meldt eigen vermogen en winst van de aandeelhouders niet in één valuta als XBRL-bedrag."),
                "valuta": None}
    valuta, = munten
    # Het boekjaar is de periode waarover het verslag de winst van de aandeelhouders meldt.
    starts = {s for begrip, s, dag, v, lid in boek if begrip in winsten and (dag, v, lid) == (eind, valuta, None)
              and s and per_aandeel._jaarlang(s, eind)}
    start = starts.pop() if len(starts) == 1 else None

    def lees(begrip, jaar=False, lid=None):
        return boek.get((begrip, (start or "?") if jaar else "", eind, valuta, lid), (None, None, None))

    def gemeld(begrip, jaar=False):
        return (begrip, (start or "?") if jaar else "", eind, valuta, None) in boek

    def feit(begrip, waarde, jaar=False, lid=None):
        uit = per_aandeel._feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start if jaar else "", eind), begrip,
                                waarde, valuta, lees(begrip, jaar, lid)[2])
        return {**uit, "lid": lid} if lid else uit

    verslag = _Verslag(eind, valuta, per_aandeel._controle(pub, eind, bestanden)["bekend_op"], gemeld, lambda b, jaar=False: lees(b, jaar)[0],
                       lambda b: lees(b)[1] or Decimal(0), staten, feit, lambda b: bron.naam(pub.referentie, b))

    def vermogen():
        if gemeld(aandeelhouders):
            totaal = lees(aandeelhouders)[0]
            totaalfeit = totaal is not None and feit(aandeelhouders, totaal)
        elif (groep, "", eind, valuta, lid_groep) in boek:
            # Het verslag meldt dit bedrag alleen als kolom in het verloop van het eigen vermogen.
            totaal = lees(groep, lid=lid_groep)[0]
            totaalfeit = totaal is not None and feit(groep, totaal, lid=lid_groep)
        elif (delen := [s for s in staten if s.get(groep, {}).get(minderheid) == 1]) and gemeld(groep) and gemeld(minderheid):
            heel, deel = lees(groep)[0], lees(minderheid)[0]
            if None in (heel, deel):
                return _TEGENSTRIJDIG
            # De rekenrelaties tellen het minderheidsbelang mee in het groepstotaal; dat gaat er precies eenmaal af.
            tabel = {**_IFRS, "reserves": [*_IFRS["reserves"], minderheid]}
            aftrek, reden = _ontleed(verslag._replace(staten=delen), groep, tabel, een_soort, _IFRS["andere_instrumenten"], False, [], toegelicht)
            return heel - deel, feit(groep, heel), aftrek, reden, {"waarde": str(deel), "feit": feit(minderheid, deel)}
        else:
            return "Het jaarverslag meldt het eigen vermogen van de aandeelhouders niet als XBRL-bedrag."
        if totaal is None:
            return _TEGENSTRIJDIG
        # Zonder minderheidsbelang is het groepstotaal hetzelfde bedrag.
        wortel = groep if lees(groep)[0] == totaal and not any(s.get(aandeelhouders) for s in staten) else aandeelhouders
        if lees(wortel)[0] is None:
            wortel = None
        return totaal, totaalfeit, *_ontleed(verslag, wortel, _IFRS, een_soort, _IFRS["andere_instrumenten"], False, [], toegelicht)

    toelichting = teller.toelichtingen.get(pub) if teller else None
    return _uitkomst(verslag, _IFRS, _IFRS["winst_aandeelhouders"], vermogen(), teller, toelichting)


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


# Een feit telt als kolom als het alleen naar onderdelen van het eigen vermogen is uitgesplitst.
_KOLOMMEN = (lambda leden, stroom: leden[0].standaardlid if leden and len(leden) == 1 and leden[0].as_ == _US["as"] and not stroom else None,
             lambda begrip, stroom: begrip == _US["eigen_vermogen"]["aandeelhouders"])


def _sec(gevonden, feiten, bestanden, cik, bron, een_soort):
    nummer, ingediend, start, eind = gevonden
    aandeelhouders, moeder = _US["eigen_vermogen"]["aandeelhouders"], _US["nettowinst"]
    opgaven = {}
    for tag, munt, r in regels(feiten):
        if r["accn"] == nummer and r["end"] == eind and r.get("start") in (None, start):
            opgaven.setdefault((samengesteld(US_GAAP, tag), r.get("start") is not None), set()).add((munt, _getal(r.get("val"))))
    # Het voorblad en de kolommen staan in de instantie, de rekenrelaties in een eigen bestand of in het schema.
    mist = nummer + "_htm.xml" not in bestanden or not {nummer + "_cal.xml", nummer + ".xsd"} & bestanden.keys()
    ontbreekt = {"bijlagen_ontbreken": True} if mist else {}
    munten = {munt for sleutel in ((aandeelhouders, False), (moeder, True), (_US["winst_gewoon"], True))
              for munt, _ in opgaven.get(sleutel, ())}
    if len(munten) != 1:
        return {**_open(eind, "Het laatste 10-K meldt eigen vermogen en winst van de aandeelhouders niet in één valuta als XBRL-bedrag."), **ontbreekt}
    valuta, = munten
    kolommen = {}
    perioden, staten = indiening(bestanden, nummer, cik, kolommen, _KOLOMMEN)

    def lees(begrip, jaar=False):
        # De instantie weegt alle herhalingen met hun precisie; zonder haar telt Companyfacts als het één bedrag noemt.
        gelezen = perioden.get((start if jaar else None, eind, valuta), {}).get(begrip)
        if gelezen:
            return gelezen
        waarden = {w for munt, w in opgaven.get((begrip, jaar), ()) if munt == valuta}
        return (waarden.pop(), Decimal(0)) if len(waarden) == 1 else (None, None)

    def gemeld(begrip, jaar=False):
        return (begrip, jaar) in opgaven or begrip in perioden.get((start if jaar else None, eind, valuta), {})

    def feit(begrip, waarde, jaar=False):
        return per_aandeel._feit(bron, nummer, ingediend, ingediend, (start if jaar else None, eind), begrip, waarde, valuta)

    verslag = _Verslag(eind, valuta, ingediend, gemeld, lambda b, jaar=False: lees(b, jaar)[0], lambda b: lees(b)[1] or Decimal(0),
                       [cal for _, cal in staten.values()], feit, lambda b: bron.naam(nummer, b))
    totaal = lees(aandeelhouders)[0]
    if totaal is None:
        vermogen = ("Het laatste 10-K meldt tegenstrijdige bedragen voor het eigen vermogen van de aandeelhouders." if gemeld(aandeelhouders)
                    else "Het laatste 10-K meldt het eigen vermogen van de aandeelhouders niet als XBRL-bedrag.")
    else:
        lid = _US["preferent_lid"]
        waarde = kolommen.get((eind, valuta, aandeelhouders), {}).get(lid)
        aftrek, reden = _ontleed(verslag, aandeelhouders, _US, een_soort, _US["preferent"], True, [_Aftrek(
            waarde, {**feit(aandeelhouders, waarde), "lid": lid}, True, f"De standaardkolom {lid} bevat preferente aandelen.",
            f"Het verslag splitst {aandeelhouders} zelf uit naar deze kolom.")] if waarde and waarde > 0 else [])
        if reden and mist:
            reden = _NIET_BEWEZEN + "XBRL-bijlagen van het laatste 10-K ontbreken in deze levering."
        vermogen = totaal, feit(aandeelhouders, totaal), aftrek, reden
    return {**_uitkomst(verslag, _US, moeder, vermogen), **ontbreekt}


def begrens(boekwaarde, onbereikbaar):
    """Een nieuwer jaarverslag dat niet op te halen was, laat de laatste jaarbalans open."""
    nieuwer = next((b for b in onbereikbaar if b["soort"] == "jaarverslag" and b["eind"] > boekwaarde["eind"]), None)
    return _open(nieuwer["eind"], f"Het jaarverslag over {nieuwer['boekjaar']} is gepubliceerd, maar was niet op te halen.") if nieuwer else boekwaarde
