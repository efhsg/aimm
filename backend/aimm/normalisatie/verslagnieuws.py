"""Of een verversing een nieuw of gewijzigd jaarverslag opleverde, los van de vraag of de uitkomsten wijzigden.

`stukken` legt per levering vast welke jaarverslagen en aanvullingen de bron noemt en of hun cijfers binnen zijn. In het ESEF-register wijst de
SHA-256 van het pakket een verslag aan, bij de SEC het indieningsnummer. `bericht` vergelijkt twee leveringen.
"""

from .lezers.sec import indieningen
from .per_aandeel import _JAARVERSLAG
from .sec_kandidaat import INDIENINGEN, JAARVERSLAG
from .xbrl import groepen

_GEEN = "Geen nieuw of gewijzigd jaarverslag."
_NIEUW = "Nieuw of gewijzigd jaarverslag verwerkt."


def onbekend(reden):
    return f"AIMM kan niet vaststellen of er een nieuw of gewijzigd jaarverslag is. {reden}"


def stukken(bestanden, publicaties):
    """`stukken`: per jaarverslag een kenmerk van zijn cijfers, of None zolang die ontbreken. `reden`: waarom die opsomming onvolledig kan zijn."""
    try:
        return {"stukken": (_sec if "SEC" in bestanden else _esef)(bestanden, publicaties), "reden": None}
    except (AttributeError, KeyError, TypeError, ValueError):
        return {"stukken": {}, "reden": "De lijst met ingediende verslagen ontbreekt in deze levering of is onleesbaar."}


def _esef(bestanden, _):
    uit = {}
    for (eind, pakket), versies in groepen(bestanden["ESEF-register"]).items():
        pad = next((p["json_url"] for p in versies if p.get("json_url") in bestanden), None)
        uit[f"{eind} {pakket}"] = pad and [pad, bestanden[pad].digest]
    return uit


def _sec(bestanden, publicaties):
    # Companyfacts kan achterlopen op de lijst. Een aanvulling zonder XBRL heeft geen cijfers om op te wachten.
    vormen = _JAARVERSLAG | JAARVERSLAG
    lijst = {i.nummer: None if i.xbrl else ["zonder XBRL"] for i in indieningen(bestanden[INDIENINGEN].inhoud) if i.vorm in vormen}
    return {**lijst, **{nummer: ["Companyfacts"] for nummer, p in publicaties.items() if p["verslag"] in {f"SEC {v}" for v in vormen}}}


def _gewijzigd(oud, nieuw):
    # Hetzelfde pakket kan nu uit een andere indiening komen; dan is het verslag niet gewijzigd.
    return nieuw is not None and (oud is None or oud[0] == nieuw[0] and oud != nieuw)


def bericht(vorige, nieuw, gekozen, onbereikbaar):
    """De zin na het verversen. `vorige` en `nieuw`: de uitkomst van `stukken`, `gekozen`: of de belegger de nieuwe levering ziet,
    `onbereikbaar`: welke bestanden de bron noemt maar niet leverde, of None."""
    if reden := onbereikbaar or nieuw["reden"]:
        return onbekend(reden)
    oud = vorige["stukken"]
    ander = [k for k, v in nieuw["stukken"].items() if k not in oud or _gewijzigd(oud[k], v)]
    if not ander:
        return _GEEN
    if vorige["reden"]:
        return onbekend("De vorige levering noemde niet elk ingediend verslag.")
    if not gekozen:
        return "Er is een nieuw of gewijzigd jaarverslag, maar AIMM kon het niet verwerken."
    if all(nieuw["stukken"][k] is None for k in ander):
        return "Er is een nieuw of gewijzigd jaarverslag, maar de bron levert de cijfers ervan nog niet."
    return _NIEUW
