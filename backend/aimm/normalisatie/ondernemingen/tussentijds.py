"""De winst per aandeel sinds het jaarverslag, uit het laatste tussentijdse XBRL-bericht bij de SEC.

Bij een SEC-levering is dat het 10-Q uit Companyfacts, of uit het bericht zelf als Companyfacts het nog mist. Een
Europese onderneming heeft haar jaarcijfers in ESEF. Haar 6-K telt alleen als haar jaarverslag bij de SEC over hetzelfde
boekjaar dezelfde winst meldt: ESEF kent de LEI en de SEC een eigen nummer, dus een naam levert alleen een kandidaat op.

`bronnen` noemt wat de applicatie daarvoor nog moet ophalen. `sec` en `esef` geven de `stand` van de zoekopdracht en, als
die `gevonden` is, de winst van het lopende boekjaar en van dezelfde periode een jaar eerder. Beide komen uit het nieuwste
bericht en staan in het begrip van de jaarwinst. Wat een stand betekent voor de belegger, beslist de analyse.
"""

from datetime import date, timedelta
from typing import NamedTuple

from .. import grondslag, herkomst
from ..lezers import identificatie as naamlezer
from ..lezers.esef import register
from ..lezers.sec import indieningen, naamgenoten, regels, verslagfeiten
from ..lezers.xbrl import US_GAAP, boekjaar, per_aandeel as per_stuk, samengesteld
from . import per_aandeel as jaarwinst
from .per_aandeel import _IFRS, _US, _getal

NAMEN, INDIENINGEN, BERICHTEN, ZOEKFOUT = "SEC-namen", "SEC-indieningen", "SEC-berichten", "SEC-zoekfout"
_KWARTAALBERICHT, _JAARVERSLAG = {"10-Q", "10-Q/A"}, {"10-K", "10-K/A"}
_BUITENLANDS, _BUITENLANDS_JAARVERSLAG = {"6-K", "6-K/A"}, {"20-F", "20-F/A", "40-F", "40-F/A"}
_WINST = {b for tabel in (_IFRS, _US) for groep in ("winst", "winst_voortgezet") for b in tabel[groep]}
# Van meer SEC-kandidaten telt de eerste stand in deze volgorde.
_VOLGORDE = ("gevonden", "mislukt", "koppeling", "geen_nieuwer", "geen")
# Korter is geen verslagperiode, zoals de dagen na het einde van een kwartaal.
_KORTST = timedelta(days=80)
# In een wekenjaar kan dezelfde periode een week meer tellen.
_WEEK = timedelta(days=8)
_DAG, _MAAND, _JAAR = timedelta(days=1), timedelta(days=31), timedelta(days=370)


class _Bericht(NamedTuple):
    nummer: str
    vorm: str
    ingediend: str
    eind: str       # het einde van de verslagperiode, of leeg
    winst: list     # (begrip, start, eind, valuta, soort, waarde) per aandeel


def bronnen(kenmerken, bestanden):
    """De volgende bron voor de zoekopdracht, of leeg."""
    if kenmerken.fout or kenmerken.model != "onderneming":
        return {}
    if not grondslag.esef(kenmerken, bestanden):
        gemist = _achterstand(kenmerken, bestanden)
        return {BERICHTEN: {kenmerken.cik: [gemist.nummer]}} if gemist else {}
    if not kenmerken.cik and NAMEN not in bestanden:
        return {NAMEN: None}
    kandidaten = _kandidaten(kenmerken, bestanden)
    if any(_lijst(cik) not in bestanden for cik in kandidaten):
        return {INDIENINGEN: kandidaten}
    eind = max(r["period_end"] for r in register(bestanden["ESEF-register"].inhoud))
    nodig = {}
    for cik in kandidaten:
        berichten, jaarverslagen = _nodig(indieningen(bestanden[_lijst(cik)].inhoud), eind)
        if berichten:
            nodig[cik] = [i.nummer for i in berichten + jaarverslagen]
    return {BERICHTEN: nodig} if nodig else {}


def _lijst(cik):
    return f"{INDIENINGEN} {cik}"


def _instantie(nummer):
    return f"{nummer}_htm.xml"


def _dag(tekst):
    return date.fromisoformat(tekst)


def _kandidaten(kenmerken, bestanden):
    if kenmerken.cik:
        return [kenmerken.cik]
    gleif = bestanden.get("GLEIF")
    return naamgenoten(bestanden[NAMEN].inhoud, naamlezer.namen(bestanden["EODHD"].inhoud, gleif and gleif.inhoud))


def _nodig(lijst, eind):
    """De tussentijdse XBRL-berichten van na het boekjaar en de XBRL-jaarverslagen erover, nieuwste eerst."""
    lijst = sorted((i for i in lijst if i.xbrl), key=lambda i: (i.ingediend, i.nummer), reverse=True)
    return ([i for i in lijst if i.vorm in _BUITENLANDS and i.ingediend > eind],
            [i for i in lijst if i.vorm in _BUITENLANDS_JAARVERSLAG and i.periode == eind])


def _achterstand(kenmerken, bestanden):
    """Het nieuwste 10-Q van na het laatste 10-K als Companyfacts het nog niet bevat, of None."""
    if not kenmerken.cik or not {"SEC", INDIENINGEN} <= bestanden.keys():
        return None
    lijst = [i for i in indieningen(bestanden[INDIENINGEN].inhoud) if i.xbrl]
    nieuwste = max((i for i in lijst if i.vorm in _KWARTAALBERICHT), key=lambda i: (i.periode, i.ingediend), default=None)
    if nieuwste is None or nieuwste.periode <= max((i.periode for i in lijst if i.vorm in _JAARVERSLAG), default=""):
        return None
    return None if nieuwste.nummer in grondslag.sec(kenmerken, bestanden) else nieuwste


# ---------------------------------------------------------------- de zoekopdracht


def _leesbaar(zoek):
    """Een onleesbaar SEC-bestand houdt alleen de tussentijdse winst open, nooit de jaarcijfers."""
    def veilig(*argumenten):
        try:
            return zoek(*argumenten)
        except (AttributeError, KeyError, TypeError, ValueError):
            return {"stand": "mislukt", "fout": "De SEC gaf een onleesbaar antwoord."}
    return veilig


@_leesbaar
def sec(kenmerken, winst, feiten, bestanden, bron):
    """Uit de 10-Q's van een SEC-levering. `feiten`: de us-gaap-feiten van Companyfacts."""
    per_bericht = {}
    for tag, eenheid, r in regels(feiten):
        if r.get("form") in _KWARTAALBERICHT and r.get("start"):
            per_bericht.setdefault((r["accn"], r["form"], r["filed"]), []).append(
                (samengesteld(US_GAAP, tag), r["start"], r["end"], per_stuk(eenheid), "alle", _getal(r.get("val"))))
    berichten = [_bericht(*sleutel, opgaven) for sleutel, opgaven in per_bericht.items()]
    if gemist := _achterstand(kenmerken, bestanden):
        if _instantie(gemist.nummer) not in bestanden:
            return _onbereikbaar(gemist)
        berichten.append(_lees(gemist, bestanden, kenmerken.cik))
    return {"gezocht_op": bestanden["SEC"].opgehaald_op.isoformat(), **_uitkomst(berichten, winst, bron)}


@_leesbaar
def esef(kenmerken, winst, vindplaatsen, bestanden):
    """Uit de 6-K's van de SEC-kandidaat waarvan het jaarverslag dezelfde winst meldt als dat in ESEF."""
    if ZOEKFOUT in bestanden:
        return {"stand": "mislukt", "fout": naamlezer.tekst(bestanden[ZOEKFOUT].inhoud)}
    if not kenmerken.cik and NAMEN not in bestanden:
        return {"stand": "niet_gezocht"}
    kandidaten = _kandidaten(kenmerken, bestanden)
    if any(_lijst(cik) not in bestanden for cik in kandidaten):
        return {"stand": "niet_gezocht"}
    gezocht = [bestanden[naam].opgehaald_op for naam in (NAMEN, *map(_lijst, kandidaten)) if naam in bestanden]
    standen = [_kandidaat(cik, winst, vindplaatsen, bestanden) for cik in kandidaten]
    beste = min(standen, default={"stand": "geen"}, key=lambda s: _VOLGORDE.index(s["stand"]))
    return beste if beste["stand"] == "mislukt" else {"gezocht_op": max(gezocht).isoformat(), **beste}


def _onbereikbaar(indiening):
    return {"stand": "mislukt", "gemist": {"soort": indiening.vorm, "bekend_op": indiening.ingediend}}


def _kandidaat(cik, winst, vindplaatsen, bestanden):
    lijst = indieningen(bestanden[_lijst(cik)].inhoud)
    nieuw, jaarverslagen = _nodig(lijst, winst["eind"])
    if not nieuw:
        return {"stand": "geen_nieuwer" if any(i.xbrl and i.vorm in _BUITENLANDS for i in lijst) else "geen"}
    if gemist := next((i for i in nieuw + jaarverslagen if _instantie(i.nummer) not in bestanden), None):
        return _onbereikbaar(gemist)
    bron = herkomst.sec_berichten("ondernemingen", cik, bestanden[_lijst(cik)])
    uitkomst = _uitkomst([_lees(i, bestanden, cik) for i in nieuw], winst, bron)
    if "lopend" not in uitkomst:
        return uitkomst
    koppeling = _koppeling(winst, vindplaatsen, [
        (i, _per_sleutel(verslagfeiten(bestanden[_instantie(i.nummer)].inhoud, cik))) for i in jaarverslagen], bron)
    return {**uitkomst, "koppeling": koppeling} if "bedragen" in koppeling else {"stand": "koppeling", "koppeling": koppeling}


def _koppeling(winst, vindplaatsen, jaarverslagen, bron):
    """Het bewijs dat deze SEC-onderneming ook het ESEF-verslag indiende: hun jaarverslagen over hetzelfde boekjaar melden
    dezelfde winst per aandeel en dezelfde winst, in elk winstbegrip en elk van beide jaren dat zij allebei noemen.

    Andere posten tellen niet: Shell gebruikt hetzelfde begrip voor bedrijfslasten in beide verslagen voor een ander totaal."""
    hier, perioden = {}, set()
    for j in winst["jaren"]:
        for soort, bedrag in j["bedragen"].items():
            if f := bedrag.get("feit"):
                hier[f["begrip"], f["start"], f["eind"], winst["valuta"], soort] = _getal(bedrag["waarde"])
                perioden.add((f["start"], f["eind"]))
                referentie = f["referentie"]
    for (start, eind, munt, begrip), (_, waarde) in vindplaatsen[referentie].ids.items():
        if begrip in _IFRS["koppeling"] and munt == winst["valuta"] and (start, eind) in perioden:
            hier[begrip, start, eind, munt, "alle"] = _getal(waarde)
    jaar = boekjaar(_dag(winst["eind"]))
    for indiening, daar in jaarverslagen:
        samen = [s for s in hier if s in daar]
        soorten = {s[0] in _WINST for s in samen if s[2] == winst["eind"]}
        if True not in soorten:
            continue  # een aanvulling zonder jaarrekening
        bedragen = [{"begrip": s[0], "per_aandeel": s[0] in _WINST, "jaar": boekjaar(_dag(s[2])), "valuta": s[3],
                     "esef": str(hier[s]), "sec": None if daar[s] is None else str(daar[s])} for s in samen]
        if afwijking := next((b for b, s in zip(bedragen, samen) if hier[s] != daar[s]), None):
            return {"soort": indiening.vorm, "jaar": jaar, "afwijking": afwijking}
        if False not in soorten:
            return {"soort": indiening.vorm, "jaar": jaar, "ontbreekt": "winst"}
        _, _, link, reden = bron.feit(indiening.nummer, None, winst["eind"], None, None)
        return {"soort": indiening.vorm, "jaar": jaar, "referentie": indiening.nummer, "bekend_op": indiening.ingediend,
                "link": link, "link_reden": reden, "bedragen": bedragen}
    return {"jaar": jaar, "ontbreekt": "jaarverslag"}


# ---------------------------------------------------------------- het bericht


def _per_sleutel(feiten):
    """De bedragen van de groep, ook per soort aandelen, zonder andere uitsplitsing."""
    uit = {}
    for f, waarde in feiten.items():
        if (f.begrip in _WINST) != f.per_aandeel:
            continue
        if not f.uitsplitsing:
            uit[f.begrip, f.start, f.eind, f.valuta, "alle"] = waarde
        elif len(f.uitsplitsing) == 1 and f.uitsplitsing[0][0] == _IFRS["soortas"]:
            soort = jaarwinst._SOORTEN.get(f.uitsplitsing[0][1], "onbekend")
            uit[f.begrip, f.start, f.eind, f.valuta, soort] = waarde
    return uit


def _lees(indiening, bestanden, cik):
    feiten = verslagfeiten(bestanden[_instantie(indiening.nummer)].inhoud, cik)
    return _bericht(indiening.nummer, indiening.vorm, indiening.ingediend,
                    [(*sleutel, waarde) for sleutel, waarde in _per_sleutel(feiten).items()])


def _bericht(nummer, vorm, ingediend, opgaven):
    perioden = {(o[1], o[2]) for o in opgaven}
    eind = max((e for s, e in perioden if e <= ingediend and _dag(e) - _dag(s) >= _KORTST), default="")
    return _Bericht(nummer, vorm, ingediend, eind, [o for o in opgaven if o[0] in _WINST and o[3]])


def _uitkomst(berichten, winst, bron):
    if not berichten:
        return {"stand": "geen"}
    # Een aanvulling zonder winst per aandeel is geen nieuwere versie van het bericht.
    laatste = max(berichten, key=lambda b: (b.eind, bool(b.winst), b.ingediend, b.nummer))
    if laatste.eind <= winst["eind"]:
        return {"stand": "geen_nieuwer"}
    uit = {"stand": "gevonden", "bericht": {"soort": laatste.vorm, "referentie": laatste.nummer, "eind": laatste.eind,
                                            "bekend_op": laatste.ingediend}}
    jaar = next((b["feit"] for b in winst["jaren"][0]["bedragen"].values() if "feit" in b), None) if "jaren" in winst else None
    if jaar is None:
        return uit  # zonder jaarwinst is er geen begrip en geen periode om op aan te sluiten
    opgaven, munt = [o for o in laatste.winst if o[0] == jaar["begrip"]], winst["valuta"]
    begin, eind = _dag(jaar["eind"]) + _DAG, _dag(laatste.eind)

    def deel(start, eind, speling):
        periode = _periode(opgaven, start, eind, munt, speling)
        if "ontbreekt" in periode or "sluit_niet_aan" in periode:
            return periode
        return {**periode, "bedragen": jaarwinst._per_soort([
            (soort, waarde, jaarwinst._feit(bron, laatste.nummer, laatste.ingediend, laatste.ingediend, (s, e), b, waarde, m))
            for b, s, e, m, soort, waarde in opgaven if (s, e, m) == (periode["start"], periode["eind"], munt)])}

    if eind - begin >= _JAAR:
        # Er is een boekjaar tussenuit gevallen.
        lopend = {"start": begin.isoformat(), "eind": laatste.eind, "sluit_niet_aan": True}
        return {**uit, "lopend": lopend}
    start = _dag(jaar["start"])
    return {**uit, "lopend": deel(begin, eind, timedelta(0)), "vorig": deel(start, start + (eind - begin), _WEEK)}


def _periode(opgaven, start, eind, munt, speling):
    """De gemelde periode die op `start` begint, of wat daarvoor ontbreekt."""
    uit = {"start": start.isoformat(), "eind": eind.isoformat()}
    passend = [o for o in opgaven if abs(_dag(o[2]) - eind) <= speling]
    if rijen := [o for o in passend if o[1] == uit["start"]]:
        uit["eind"] = min({o[2] for o in rijen}, key=lambda dag: abs(_dag(dag) - eind))
        munten = {o[3] for o in rijen if o[2] == uit["eind"]}
        return uit if munt in munten else {**uit, "ontbreekt": True, "andere_valuta": min(munten)}
    # Een begin dat enkele dagen verschilt, is dezelfde periode die niet aansluit; een los kwartaal is dat niet.
    if anders := next((o for o in passend if abs(_dag(o[1]) - start) <= _MAAND), None):
        return {**uit, "sluit_niet_aan": True, "gemeld": [anders[1], anders[2]]}
    return {**uit, "ontbreekt": True}
