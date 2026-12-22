"""Betekenisregels die voor alle financiële modellen gelijk zijn.

Dit is modelcode. De standaardbegrippen staan in de koppeltabellen en het ontleden van de
bronbestanden staat in `lezers`. Een staat herkent de code aan haar structuur: een standaardkop
uit de koppeltabel en geen uitsplitsing naar segment of enkelvoudige jaarrekening.
"""

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal

from . import koppeltabellen
from .lezers.sec import indiening, regels as opgaven
from .lezers.xbrl import US_GAAP, samengesteld
from .xbrl import Publicatie, bereik, jaarperiode

_IFRS = koppeltabellen.ifrs("gedeeld")
_US = koppeltabellen.us_gaap("gedeeld")

# Per soort primaire staat de standaardkoppen van beide grondslagen.
STAATKOPPEN = {soort: frozenset(_IFRS["staatkoppen"][soort]) | frozenset(_US["staatkoppen"][soort])
               for soort in ("resultaat", "balans", "kasstroom")}
_KOPPEN = frozenset().union(*STAATKOPPEN.values())
# De dimensies die een toelichting per segment of een enkelvoudige jaarrekening aanwijzen.
_SEGMENTASSEN = frozenset(_IFRS["segmentassen"]) | frozenset(_US["segmentassen"])
_ENKELVOUDIG = frozenset(_IFRS["enkelvoudige_leden"]) | frozenset(_US["enkelvoudige_leden"])


def staatkoppen(pre, soort=None):
    """De standaardkoppen van primaire staten in deze presentatie, alle of van één soort."""
    return pre.keys() & (STAATKOPPEN[soort] if soort else _KOPPEN)


def _toont(pre, begrippen):
    return any(t in begrippen for t in pre.keys() | {k for regels in pre.values() for k, _, _ in regels})


def segmentstaat(pre):
    """De presentatie toont de segmentas: een uitsplitsing per segment."""
    return _toont(pre, _SEGMENTASSEN)


def uitgesplitst(pre):
    """De presentatie toont een segmentas of het lid van een enkelvoudige jaarrekening."""
    return _toont(pre, _SEGMENTASSEN | _ENKELVOUDIG)


def enkelvoudig(pre):
    """De presentatie toont het lid van een enkelvoudige jaarrekening."""
    return _toont(pre, _ENKELVOUDIG)


def groepsstaat(pre, soort=None):
    """Een primaire staat van de groep: een standaardkop en geen uitsplitsing per segment of entiteit."""
    return bool(staatkoppen(pre, soort)) and not uitgesplitst(pre)


def eigen_vermogen(stand, posten, ifrs):
    begrippen = (_IFRS if ifrs else _US)["eigen_vermogen"]
    totaal, aandeelhouders = begrippen["totaal"], begrippen["aandeelhouders"]
    activa, verplichtingen = begrippen["activa"], begrippen["verplichtingen"]
    passiva, minderheid = begrippen["passiva"], begrippen["minderheid"]

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    # Ook zonder sluitende afleiding is een gemelde balans geen lege opening.
    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if waarden:
            stand["bronposten"][tag] = ", ".join(sorted("onbekend" if v is None else str(v) for v in waarden))
        if len(waarden) == 1 and None not in waarden:
            bedragen[tag] = next(iter(waarden))
    if len(bedragen) != len(tags):
        return

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    stand.setdefault("herkomst", {})["vermogen"] = {"termen": [[totaal, 1]]} if totaal in posten else {
        "strategie": "aandeelhouders_bij_sluitende_balans", "termen": [[aandeelhouders, 1]]}
    if totaal not in posten:
        # Ook een sluitende afleiding doet een uitspraak over het groepstotaal.
        stand["afgeleid"] = {totaal: stand["vermogen"]}
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


_JAAR = {"10-K", "10-K/A"}
_BIJLAGE = {"8-K", "8-K/A"}
_WINST = set(_US["jaarwinst"])
_KAS = set(_US["operationele_kasstromen"])
_ACTIVA = _US["balanstotaal"]


def dossiers(feiten, jaarverslagen):
    # Companyfacts bevat ook de indieningen buiten submissions.recent.
    nummers = set()
    for tag, _, r in opgaven(feiten):
        vorm = r.get("form")
        if ((jaarverslagen and vorm in _JAAR) or
                (vorm in _BIJLAGE and samengesteld(US_GAAP, tag) in _KAS and r.get("start")
                 and jaarperiode(r["start"], date.fromisoformat(r["end"])))):
            nummers.add(r["accn"])
    return sorted(nummers, reverse=True)


VOOR_BELASTING = _US["voor_belasting"]
VOOR_BELASTING_OUD = _US["voor_belasting_oud"]


def groepsstaten(staten):
    return {rol: gegevens for rol, gegevens in staten.items() if groepsstaat(gegevens[0])}


def _jaarstaten(staten):
    # De drie totalen moeten onder de kop van hun eigen groepsstaat staan.
    posten = set()
    for pre, _ in groepsstaten(staten).values():
        wortels = pre.keys() - {t for regels in pre.values() for t, _, _ in regels}
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
        for kop in bereik(takken, wortels) & pre.keys():
            if kop in STAATKOPPEN["balans"]:
                tags = {_ACTIVA}
            elif kop in STAATKOPPEN["resultaat"]:
                tags = _WINST
            elif kop in STAATKOPPEN["kasstroom"]:
                tags = _KAS
            else:
                continue
            regels = bereik(takken, [kop])
            posten.update(t for t in tags if t in regels)
    return posten


def herzieningen(feiten, bestanden, cik, reeks):
    # Alleen eerder als boekjaar ingediende perioden van deze groep. Toets
    # de nettowinst en kasstroom in de instantie zonder dimensies aan Companyfacts.
    origineel = defaultdict(lambda: defaultdict(set))
    kandidaten = defaultdict(dict)
    totalen = _WINST | _KAS | {_ACTIVA}
    for naam, munt, r in opgaven(feiten):
        tag = samengesteld(US_GAAP, naam)
        if tag not in totalen:
            continue
        if tag != _ACTIVA and not r.get("start"):
            continue
        sleutel = r.get("start"), r["end"], munt
        if r.get("form") in _JAAR and tag in _WINST:
            origineel[sleutel, tag][r["filed"]].add(r.get("val"))
        elif r.get("form") in _BIJLAGE and (tag == _ACTIVA or jaarperiode(r["start"], date.fromisoformat(r["end"]))):
            posten = kandidaten[r["accn"], r["filed"]].setdefault(sleutel, defaultdict(set))
            posten[tag].add(r.get("val"))

    def sluit_aan(sleutel, datum, waarden):
        # Een herindeling mag geen gecorrigeerde nettowinst terugdraaien.
        ankers = []
        for tag in _WINST & waarden.keys():
            eerder = origineel[sleutel, tag]
            laatste = max((d for d in eerder if d < datum), default=None)
            if laatste:
                ankers.append(eerder[laatste] == {waarden[tag]})
        return bool(ankers) and all(ankers)

    geldig = {}
    ontbrekend = []
    for (nummer, datum), perioden in kandidaten.items():
        instantie, staten = indiening(bestanden, nummer, cik)
        if not instantie or not any(pre for pre, _ in staten.values()):
            for sleutel, posten in perioden.items():
                start, eind, munt = sleutel
                if not start or (None, eind, munt) not in perioden or _KAS.isdisjoint(posten):
                    continue
                if any(d < datum for t in _WINST & posten.keys() for d in origineel[sleutel, t]):
                    ontbrekend.append(nummer)
                    break
            continue
        gemeld = _jaarstaten(staten)
        bevestigd = set()
        balansen = set()
        for sleutel, posten in perioden.items():
            waarden = {}
            for tag, bedragen in posten.items():
                waarde = instantie.get(sleutel, {}).get(tag, (None,))[0]
                if tag in gemeld and waarde is not None and bedragen == {waarde}:
                    waarden[tag] = waarde
            if _ACTIVA in waarden and not sleutel[0]:
                balansen.add(sleutel[1:])
            if not _KAS.isdisjoint(waarden) and sluit_aan(sleutel, datum, waarden):
                bevestigd.add(sleutel)
        if any(s[1:] in balansen for s in bevestigd):
            datums = {(None, dag, munt) for start, eind, munt in bevestigd
                      for dag in (eind, (date.fromisoformat(start) - timedelta(days=1)).isoformat())}
            geldig[nummer, datum] = {k: instantie.get(k, {}) for k in bevestigd | datums}
    if ontbrekend:
        reeks["waarschuwing"] = (
            "Een mogelijke herziening kon niet worden gecontroleerd. Geen bruikbare XBRL-bijlagen voor "
            + ", ".join(sorted(ontbrekend)) + ". Haal de jaarcijfers opnieuw op.")
    return geldig


def sec(feiten, herzien):
    for tag, valuta, r in opgaven(feiten):
        nummer, datum = r["accn"], r["filed"]
        waarde = r.get("val")
        if r.get("form") not in _JAAR:
            periode = r.get("start"), r["end"], valuta
            posten = herzien.get((nummer, datum), {}).get(periode)
            if r.get("form") not in _BIJLAGE or posten is None:
                continue
            if posten.get(samengesteld(US_GAAP, tag), (None,))[0] != waarde:
                waarde = None
        publicatie = Publicatie("", datum, nummer, datum)
        yield publicatie, r.get("start"), r["end"], valuta, samengesteld(US_GAAP, tag), waarde
