"""Of een verversing een nieuw of gewijzigd jaarverslag opleverde, los van de vraag of de uitkomsten wijzigden.

`stukken` legt per levering vast welke jaarverslagen en aanvullingen elke geraadpleegde bron noemt en of hun cijfers binnen zijn. In het
ESEF-register wijst de SHA-256 van het pakket een verslag aan, bij de SEC het indieningsnummer. Een onderneming met jaarcijfers uit ESEF kan
ook bij de SEC indienen: daar telt elke lijst waarmee Normalisatie haar zocht. `bericht` vergelijkt twee leveringen, bron voor bron.
"""

from . import grondslag
from .lezers.sec import indieningen
from .per_aandeel import _JAARVERSLAG
from .sec_kandidaat import INDIENINGEN, JAARVERSLAG, NAMEN, kandidaten, lijst, zoekbronnen
from .xbrl import groepen

_GEEN = "Geen nieuw of gewijzigd jaarverslag."
_NIEUW = "Nieuw of gewijzigd jaarverslag verwerkt."
_ONLEESBAAR = "De lijst met ingediende verslagen ontbreekt in deze levering of is onleesbaar."
_NIET_GEZOCHT = "De zoekopdracht naar jaarverslagen bij de SEC is niet gelukt."
_ONVERGELIJKBAAR = "De vorige levering noemde niet elk ingediend verslag."
_VERVALLEN = ("AIMM vindt een eerder gebruikte bron met jaarverslagen van deze onderneming niet terug, "
              "bijvoorbeeld door een naamswijziging bij de SEC.")
_NAAMGENOOT = "Bij de SEC staat een nieuw jaarverslag onder dezelfde naam, maar niet bewezen is dat het van deze onderneming is."
_VORMEN = _JAARVERSLAG | JAARVERSLAG


def onbekend(reden):
    return f"AIMM kan niet vaststellen of er een nieuw of gewijzigd jaarverslag is. {reden}"


def stukken(kenmerken, bestanden, publicaties, reeks):
    """Per bron `stukken`: per jaarverslag een kenmerk van zijn cijfers, of None zolang die ontbreken. `reden`: waarom die opsomming onvolledig
    kan zijn. `bewezen`: of de verslagen zeker van deze onderneming zijn; een SEC-lijst die op naam is gevonden, bewijst dat niet."""
    if "SEC" in bestanden:
        return {lijst(kenmerken.cik): _bron(_sec, bestanden, publicaties)}
    uit = {"ESEF-register": _bron(_esef, bestanden)}
    if not grondslag.esef(kenmerken, bestanden):
        return uit
    try:
        ciks = None if zoekbronnen(kenmerken, bestanden) else kandidaten(kenmerken, bestanden)
    except (AttributeError, KeyError, TypeError, ValueError):
        ciks = None
    if ciks is None:
        return {**uit, NAMEN: {"stukken": {}, "reden": _NIET_GEZOCHT, "bewezen": False}}
    oordeel = (reeks.get("per_aandeel") or {}).get("voor_esef") or {}
    eigen = {v["referentie"] for verslag in oordeel.get("verslagen", ()) for v in verslag["versies"]} | {
        v["referentie"] for v in oordeel.get("bekend", ())}
    for cik in ciks:
        bron = _bron(_naast_esef, bestanden, lijst(cik))
        uit[lijst(cik)] = {**bron, "bewezen": bool(kenmerken.cik or eigen & bron["stukken"].keys())}
    return uit


def _bron(lees, *invoer):
    try:
        return {"stukken": lees(*invoer), "reden": None, "bewezen": True}
    except (AttributeError, KeyError, TypeError, ValueError):
        return {"stukken": {}, "reden": _ONLEESBAAR, "bewezen": True}


def _esef(bestanden):
    uit = {}
    for (eind, pakket), versies in groepen(bestanden["ESEF-register"]).items():
        pad = next((p["json_url"] for p in versies if p.get("json_url") in bestanden), None)
        uit[f"{eind} {pakket}"] = pad and [pad, bestanden[pad].digest]
    return uit


def _naast_esef(bestanden, naam):
    # De jaarcijfers komen uit ESEF. Loopt de SEC daarop voor, dan ontbreken de cijfers van dat jaar nog.
    laatste = max(eind for eind, _ in groepen(bestanden["ESEF-register"])).isoformat()
    return {i.nummer: ["SEC"] if i.periode <= laatste else None for i in indieningen(bestanden[naam].inhoud) if i.vorm in _VORMEN}


def _sec(bestanden, publicaties):
    # Companyfacts kan achterlopen op de lijst. Een aanvulling zonder XBRL heeft geen cijfers om op te wachten.
    genoemd = {i.nummer: None if i.xbrl else ["zonder XBRL"] for i in indieningen(bestanden[INDIENINGEN].inhoud) if i.vorm in _VORMEN}
    return {**genoemd, **{nummer: ["Companyfacts"] for nummer, p in publicaties.items() if p["verslag"] in {f"SEC {v}" for v in _VORMEN}}}


def _gewijzigd(oud, nieuw):
    # Hetzelfde pakket kan nu uit een andere indiening komen; dan is het verslag niet gewijzigd.
    return nieuw is not None and (oud is None or oud[0] == nieuw[0] and oud != nieuw)


def bericht(vorige, nieuw, vervallen, gekozen, onbereikbaar):
    """De zin na het verversen. `vorige` en `nieuw`: de uitkomst van `stukken`, `vervallen`: of een eerder
    bewezen bron nu ontbreekt, `gekozen`: of de belegger de nieuwe levering ziet,
    `onbereikbaar`: welke bestanden de bron noemt maar niet leverde, of None."""
    if onbereikbaar:
        return onbekend(onbereikbaar)
    anders, twijfel = [], []
    for naam, bron in nieuw.items():
        eerder = vorige.get(naam) or {"stukken": {}, "reden": _ONVERGELIJKBAAR}
        oud = eerder["stukken"]
        ander = [v for k, v in bron["stukken"].items() if k not in oud or _gewijzigd(oud[k], v)]
        if bron["reden"]:
            twijfel.append(bron["reden"])
        elif ander and eerder["reden"]:
            twijfel.append(_ONVERGELIJKBAAR)
        elif ander and not bron["bewezen"]:
            twijfel.append(_NAAMGENOOT)
        else:
            anders += ander
    if vervallen:
        twijfel.append(_VERVALLEN)
    if not anders:
        return onbekend(twijfel[0]) if twijfel else _GEEN
    if not gekozen:
        return "Er is een nieuw of gewijzigd jaarverslag, maar AIMM kon het niet verwerken."
    if all(v is None for v in anders):
        return "Er is een nieuw of gewijzigd jaarverslag, maar de bron levert de cijfers ervan nog niet."
    return _NIEUW
