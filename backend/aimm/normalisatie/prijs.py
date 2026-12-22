"""De gegevens bij een beursnotering: slotkoers, wisselkoers, splitsingen en de verhandelde eenheid.

Zij staan los van de jaarcijfers. De applicatie haalt de bronnen op die `bronnen` noemt en bewaart ze per notering.
"""

from ..noteringen import hoofdvaluta
from .lezers import identificatie as lezer
from .lezers.prijs import slotkoersen, splitsingen

KOERS, SPLITSINGEN, EENHEID = "koers", "splitsingen", "eenheid"
_NIET_GEDEKT = ("bank", "verzekeraar")


def bronnen(reeks, isin, code, valuta):
    """Per bron van deze notering haar soort en identificatie. Leeg bij een model dat Prijs niet dekt."""
    if reeks and reeks["model"] in _NIET_GEDEKT:
        return {}
    uit = {KOERS: ("koersen", code), SPLITSINGEN: ("splitsingen", code), EENHEID: ("effect", isin)}
    if paar := _paar(reeks, valuta):
        uit[_wisselbron(paar)] = ("koersen", f"{''.join(paar)}.FOREX")
    return uit


def _paar(reeks, valuta):
    """(koersvaluta, winstvaluta) als die verschillen: de wisselkoers geeft één koersvaluta in de winstvaluta."""
    van = hoofdvaluta(valuta)[0]
    naar = ((reeks or {}).get("per_aandeel") or {}).get("winst", {}).get("valuta")
    return (van, naar) if naar and naar != van else None


def _wisselbron(paar):
    # Met het valutapaar in de naam telt een bewaarde koers nooit voor een andere valuta.
    return f"wisselkoers {''.join(paar)}"


def onvolledig(bron, bestanden):
    """Of een bewaarde wisselkoers de koersdatum mist. De bron kan die dag later alsnog leveren."""
    if bron in (KOERS, SPLITSINGEN, EENHEID) or not {KOERS, bron} <= bestanden.keys():
        return False
    return max(slotkoersen(bestanden[KOERS].inhoud)) not in slotkoersen(bestanden[bron].inhoud)


def controleer(soort, bestand):
    """ValueError als een zojuist opgehaald bestand niet bruikbaar is; het vervangt dan geen eerder bestand."""
    if soort == "koersen":
        if not slotkoersen(bestand.inhoud):
            raise ValueError("EODHD noemt geen slotkoers in de laatste 30 dagen.")
    elif soort == "splitsingen":
        splitsingen(bestand.inhoud)
    else:
        lezer.cfi(bestand.inhoud)


def normaliseer(bestanden, reeks, isin, code, valuta):
    """De bewaarde bestanden van één notering in één vorm. Wat ontbreekt, heeft een reden."""
    koers = _koers(bestanden.get(KOERS), valuta)
    paar = _paar(reeks, valuta)
    return {"notering": {"isin": isin, "code": code, "valuta": valuta}, "koers": koers,
            "wisselkoers": _wisselkoers(bestanden.get(_wisselbron(paar)), koers, paar) if paar else None,
            "splitsingen": _splitsingen(bestanden.get(SPLITSINGEN)),
            "eenheid": _eenheid(bestanden.get(EENHEID), isin)}


def _koers(bestand, valuta):
    if bestand is None:
        return {"reden": "Er is nog geen slotkoers opgehaald."}
    datum, bron = max(slotkoersen(bestand.inhoud).items())
    hoofd, deler = hoofdvaluta(valuta)
    return {"waarde": str(bron / deler), "valuta": hoofd, "bronwaarde": str(bron), "bronvaluta": valuta,
            "datum": datum, "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _wisselkoers(bestand, koers, paar):
    if "reden" in koers:
        return {"reden": koers["reden"]}
    van, naar = paar
    stand = {"van": van, "naar": naar, "datum": koers["datum"]}
    waarde = slotkoersen(bestand.inhoud).get(koers["datum"]) if bestand else None
    if waarde is None:
        return {**stand, "reden": f"De wisselkoers van {van} naar {naar} op de koersdatum ontbreekt."}
    return {**stand, "waarde": str(waarde), "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _splitsingen(bestand):
    if bestand is None:
        return {"reden": "De splitsingshistorie is niet opgehaald."}
    return {"tot": bestand.opgehaald_op.date().isoformat(), "opgehaald_op": bestand.opgehaald_op.isoformat(),
            "lijst": [{"datum": datum, "nieuw": str(nieuw), "oud": str(oud)}
                      for datum, nieuw, oud in splitsingen(bestand.inhoud)]}


def _eenheid(bestand, isin):
    if bestand is None:
        return {"isin": isin, "soort": None, "reden": "De CFI-code is niet opgehaald bij ESMA FIRDS."}
    stand = {"isin": isin, "opgehaald_op": bestand.opgehaald_op.isoformat()}
    try:
        codes = lezer.cfi(bestand.inhoud, isin)
    except (KeyError, TypeError, ValueError):
        return {**stand, "soort": None, "reden": "ESMA FIRDS gaf geen eenduidig antwoord bij dit ISIN."}
    soorten = {lezer.effectsoort(code) for code in codes}
    if not codes:
        reden = "ESMA FIRDS noemt geen CFI-code bij dit ISIN."
    elif len(soorten) > 1:
        reden = "ESMA FIRDS noemt verschillende soorten effecten bij dit ISIN."
    elif soorten == {None}:
        reden = "De CFI-code wijst geen gewoon aandeel, preferent aandeel of certificaat aan."
    else:
        return {**stand, "cfi": codes, "soort": soorten.pop()}
    return {**stand, "cfi": codes, "soort": None, "reden": reden}
