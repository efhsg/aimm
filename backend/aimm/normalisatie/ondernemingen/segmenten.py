"""Welke SEC-contexten per segment tellen: de consolidatie-uitsplitsing en de segmentstroom."""

from .. import koppeltabellen
from ..lezers.xbrl import lokale_naam

# De SEC-lezer levert assen en leden uit US GAAP en SRT met alleen hun lokale naam.
_TABEL = koppeltabellen.us_gaap("ondernemingen")["segmenten"]
_SEGMENT = lokale_naam(_TABEL["segmentas"])
_GEBIED = lokale_naam(_TABEL["gebiedsas"])
_CONSOLIDATIE = lokale_naam(_TABEL["consolidatieas"])
_BEDRIJFSSEGMENTEN = lokale_naam(_TABEL["bedrijfssegmenten"])
_OVERIG = tuple(map(lokale_naam, _TABEL["overige_leden"]))
_STROOM = _TABEL["stroom"]
_STANDEN = tuple(_TABEL["standen"])


def lid(leden, stroom):
    # De gewone bedrijfssegmenten kunnen een andere verdeling van bijvoorbeeld
    # goodwill hebben. Alleen de expliciete consolidatie-uitsplitsing telt.
    if leden is None or len(leden) not in (1, 2):
        return None
    assen = {}
    toegestaan = {_SEGMENT, _GEBIED if stroom else _CONSOLIDATIE}
    for gegeven in leden:
        if gegeven.as_ not in toegestaan or gegeven.as_ in assen:
            return None
        assen[gegeven.as_] = gegeven
    if stroom:
        if _SEGMENT not in assen:
            return None
        uitkomst = []
        for asnaam in (_SEGMENT, _GEBIED):
            if asnaam in assen:
                if assen[asnaam].lid is None:
                    return None
                uitkomst.append(assen[asnaam].lid)
        return tuple(uitkomst)
    soort = assen[_CONSOLIDATIE].standaardlid if _CONSOLIDATIE in assen else None
    if soort == _BEDRIJFSSEGMENTEN:
        if _SEGMENT in assen and assen[_SEGMENT].lid:
            return soort, assen[_SEGMENT].lid
    elif len(assen) == 1 and soort in _OVERIG:
        return soort, ""


def telt(tag, stroom):
    """Per segment telt alleen de aankoop van materiële activa en de stand van activa en kortlopende schulden."""
    if stroom:
        return tag == _STROOM
    return tag in _STANDEN


REGELS = lid, telt
