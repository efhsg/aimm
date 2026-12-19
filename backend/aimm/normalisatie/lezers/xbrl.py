"""Onderdelen van XBRL-begrippen, rollen, eenheden en perioden."""

import re

# Het voorvoegsel waaronder AIMM een standaardtaxonomie kent, en de namespaces die het bewijzen.
IFRS = "ifrs-full"
US_GAAP = "us-gaap"
SRT = "srt"
_IFRS_NAMESPACE = re.compile(r"https?://xbrl.ifrs.org/taxonomy/[^/]+/ifrs-full")
_IFRS_SCHEMA = re.compile(r"https?://xbrl.ifrs.org/taxonomy/")
_FASB = {
    US_GAAP: re.compile(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/\d{4}(?:-\d\d-\d\d)?"),
    SRT: re.compile(r"https?://(?:xbrl\.)?fasb\.org/srt/\d{4}(?:-\d\d-\d\d)?"),
}
_FASB_SCHEMA = re.compile(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/")
ISO4217 = "http://www.xbrl.org/2003/iso4217"
LEI = "http://standards.iso.org/iso/17442"


def samengesteld(voorvoegsel, naam):
    """Het begrip als voorvoegsel:naam."""
    return f"{voorvoegsel}:{naam}"


def voorvoegsel(begrip):
    """Het voorvoegsel van een begrip; leeg zonder dubbele punt."""
    deel, scheiding, _ = begrip.partition(":")
    return deel if scheiding else ""


def naam(begrip):
    """De tekst na de laatste dubbele punt; zonder voorvoegsel het hele begrip.

    Zo blijft ook een begrip dat het pakket niet verklaart (`#pad#fragment`) herkenbaar.
    """
    return begrip.rpartition(":")[2]


def lokale_naam(begrip):
    """De naam na het voorvoegsel; leeg zonder voorvoegsel."""
    return begrip.partition(":")[2]


def is_kop(begrip):
    """Een kop in de presentatie draagt geen bedrag (`…Abstract`)."""
    return begrip.endswith("Abstract")


def rolnaam(rol):
    """Het laatste niet-lege paddeel van een rol-URI; een afsluitende `/` telt niet mee."""
    return rol.rstrip("/").rpartition("/")[2]


def laatste_paddeel(rol):
    """Het laatste paddeel van een rol-URI; leeg na een afsluitende `/`."""
    return rol.rpartition("/")[2]


def valuta(eenheid):
    """De valutacode uit een eenheid, of None als de eenheid geen valutacode van drie letters is."""
    return eenheid if re.fullmatch("[A-Z]{3}", eenheid) else None


def ifrs_namespace(namespace):
    return bool(_IFRS_NAMESPACE.fullmatch(namespace))


def ifrs_schema(schema):
    return bool(_IFRS_SCHEMA.match(schema))


def fasb_namespace(namespace, taxonomie=None):
    """Of de namespace bij US GAAP of SRT hoort, of bij de opgegeven van beide."""
    return any(patroon.fullmatch(namespace) for t, patroon in _FASB.items() if taxonomie in (None, t))


def fasb_schema(schema):
    return bool(_FASB_SCHEMA.match(schema))


def boekjaar(eind):
    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    return eind.year - int(eind.month == 1 and eind.day <= 7)
