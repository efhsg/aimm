"""Wat Normalisatie van een eerder verwerkte levering overneemt in plaats van het opnieuw af te leiden.

Zijn alle verslagen, cijferberichten en rekenregels gelijk, dan is ook de uitkomst gelijk. `invoer` legt vast waar de uitkomst op rust: elk
bestand met zijn SHA-256, en van de bestanden die ook zonder nieuwe cijfers wijzigen alleen wat de regels eruit gebruiken. Een
nieuw of gewijzigd verslag of cijferbericht vraagt altijd volledige verwerking over alle verslagen samen.

Buiten `invoer` valt alleen wat `neem_over` zelf uit de nieuwe levering haalt: het aantal aandelen bij EODHD en de zoek- en ophaaldatums.
Gebruikt een regel voortaan iets anders uit een bestand in `_WISSELEND` of uit een lijst met indieningen, dan hoort dat in een van beide.
"""

import json
from dataclasses import asdict
from hashlib import sha256

from . import grondslag, per_aandeel
from .lezers.esef import opgave, register
from .lezers.identificatie import groepsbedragen
from .lezers.sec import indieningen, opgeslagen_instanties, oudere_lijsten
from .ondernemingen import tussentijds
from .sec_kandidaat import INDIENINGEN, JAARVERSLAG, NAMEN, kandidaten, lijst

_REGISTER = "ESEF-register"
_WISSELEND = {"EODHD", "GLEIF", "FIRDS", NAMEN, _REGISTER}
_JAARVERSLAGEN = per_aandeel._JAARVERSLAG | JAARVERSLAG


def _telt(indiening, nummers):
    """Of een regel deze indiening gebruikt: op haar vorm, of als vindplaats bij een nummer waarvan de levering cijfers bevat."""
    return (indiening.nummer in nummers or indiening.vorm in _JAARVERSLAGEN
            or indiening.xbrl and indiening.vorm in tussentijds.VORMEN)


def invoer(sleutel, kenmerken, bestanden):
    """De SHA-256 van alles wat de uitkomst van deze levering bepaalt, of None als dat niet vaststaat."""
    try:
        publicaties = grondslag.sec(kenmerken, bestanden)
        verslagen = register(bestanden[_REGISTER].inhoud) if _REGISTER in bestanden else []
        # De regels weren een publicatie van na de ophaaldag. Alleen dan zou die dag de uitkomst mee bepalen.
        if (any(p["ingediend"] > bestanden["SEC"].opgehaald_op.date().isoformat() for p in publicaties.values())
                or any(opgave(v).date() > bestanden[_REGISTER].opgehaald_op.date() for v in verslagen)):
            return None
        ciks = kandidaten(kenmerken, bestanden) if kenmerken.cik or NAMEN in bestanden else []
        recent = {naam: oudere_lijsten(bestanden[naam].inhoud) for naam in (INDIENINGEN, *map(lijst, ciks)) if naam in bestanden}
        lijsten = {*recent, *(naam for ouder in recent.values() for naam in ouder)} & bestanden.keys()
        nummers = publicaties.keys() | opgeslagen_instanties(bestanden)
        # Bij parallelle valuta's in een ESEF-verslag wegen de groepsbedragen van EODHD mee in de keuze.
        eodhd = groepsbedragen(bestanden["EODHD"].inhoud) if verslagen else {}
        delen = [sleutel, asdict(kenmerken), ciks, verslagen, recent,
                 {f"{dag}": {naam: f"{bedrag:f}" for naam, bedrag in posten.items()} for dag, posten in eodhd.items()},
                 {naam: [i for i in indieningen(bestanden[naam].inhoud) if _telt(i, nummers)] for naam in lijsten},
                 {naam: None if naam in _WISSELEND | lijsten else b.digest for naam, b in bestanden.items()}]
    except (AttributeError, KeyError, TypeError, ValueError):
        return None  # een onleesbaar bestand bewijst geen gelijkheid
    return sha256(json.dumps(delen, sort_keys=True).encode()).hexdigest()


def neem_over(reeks, kenmerken, bestanden):
    """De uitkomst van een eerdere levering met dezelfde rekenregels en `invoer`, met het aantal en de datums van deze levering."""
    # Een bank in Companyfacts noemt de ophaaltijd van dat bestand zelf; elke andere reeks de laatste van de levering.
    tellend = [bestanden["SEC"]] if reeks["model"] == "bank" and "SEC" in bestanden else bestanden.values()
    reeks = {**reeks, "opgehaald_op": max(b.opgehaald_op for b in tellend).isoformat()}
    if aandeel := reeks.get("per_aandeel"):
        reeks["per_aandeel"] = aandeel = {**aandeel, "aantal": per_aandeel.aantal(aandeel["aantal"], bestanden["EODHD"], aandeel["verslagen"])}
        if "gezocht_op" in (stand := aandeel.get("tussentijds") or {}):
            aandeel["tussentijds"] = {**stand, "gezocht_op": tussentijds.gezocht_op(kenmerken, bestanden)}
    return reeks
