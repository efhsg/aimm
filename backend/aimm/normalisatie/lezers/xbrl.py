"""Onderdelen van XBRL-begrippen, rollen, eenheden en perioden."""

import re
from datetime import date

# Het voorvoegsel waaronder AIMM een standaardtaxonomie kent, en de namespaces die het bewijzen.
IFRS = "ifrs-full"
US_GAAP = "us-gaap"
SRT = "srt"
_IFRS_NAMESPACE = re.compile(r"https?://xbrl.ifrs.org/taxonomy/([^/]+)/ifrs-full")
_IFRS_SCHEMA = re.compile(r"https?://xbrl.ifrs.org/taxonomy/")
_FASB = {
    US_GAAP: re.compile(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/\d{4}(?:-\d\d-\d\d)?"),
    SRT: re.compile(r"https?://(?:xbrl\.)?fasb\.org/srt/\d{4}(?:-\d\d-\d\d)?"),
}
_FASB_SCHEMA = re.compile(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/")
ISO4217 = "http://www.xbrl.org/2003/iso4217"
LEI = "http://standards.iso.org/iso/17442"
INSTANTIE = "http://www.xbrl.org/2003/instance"
DEI = "dei"
_DEI_NAMESPACE = re.compile(r"https?://xbrl\.sec\.gov/dei/\d{4}(?:q\d)?(?:-\d\d-\d\d)?")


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


def in_woorden(begrip):
    """De naam van het begrip met een spatie op elke woordgrens; verder ongewijzigd."""
    return re.sub(r"([a-z0-9])(?=[A-Z])|([A-Z])(?=[A-Z][a-z])", r"\1\2 ", naam(begrip))


def lidnaam(lid):
    """De naam van een lid in woorden, zonder de vaste uitgang `Member`."""
    return in_woorden(naam(lid).removesuffix("Member"))


def aandelensoort(lid):
    """Hoe een soort aandelen heet voor de belegger: `soort A` als de naam van het lid op `Class A` eindigt, anders die naam. Alleen voor weergave."""
    gevonden = re.search(r"\bClass ([A-Z])$", woorden := lidnaam(lid))
    return f"soort {gevonden.group(1)}" if gevonden else woorden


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


def per_aandeel(eenheid):
    """De valutacode uit de eenheid van Companyfacts voor een bedrag per aandeel (`USD/shares`), of None."""
    munt, _, deler = eenheid.partition("/")
    return valuta(munt) if deler == "shares" else None


def dei_namespace(namespace):
    return bool(_DEI_NAMESPACE.fullmatch(namespace))


def ifrs_namespace(namespace):
    return bool(_IFRS_NAMESPACE.fullmatch(namespace))


def ifrs_versie(namespace):
    """De versie van de IFRS-taxonomie uit haar namespace (2024-03-27), of None."""
    gevonden = _IFRS_NAMESPACE.fullmatch(namespace)
    return gevonden and gevonden.group(1)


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


def jaarperiode(start, eind):
    return (eind - date.fromisoformat(start)).days in (363, 364, 365, 370)


# Hoe een verslag een valuta in woorden noemt. Een valutacode herkent AIMM altijd; een andere naam blijft onherkend.
_VALUTANAMEN = {
    "USD": r"US ?\$|\b(?:U\.?S\.?|United States|American|Amerikaanse)[ -]dollars?\b", "EUR": r"€|\beuro(?:s|'s|’s)?\b",
    "GBP": r"£|\bpounds? sterling\b|\bsterling\b", "KRW": r"₩|\bwon\b", "JPY": r"\byen\b", "CNY": r"\brenminbi\b|\byuan\b",
    "CHF": r"\bSwiss francs?\b|\bZwitserse frank(?:en)?\b"}


def genoemde_valuta(tekst):
    """De valutacodes die een korte omschrijving van een valuta noemt; leeg als AIMM er geen herkent."""
    return set(re.findall(r"\b[A-Z]{3}\b", tekst)) | {code for code, naam in _VALUTANAMEN.items() if re.search(naam, tekst, re.I)}


def zelfde_bedrag(bedrag, marge, ander, andere_marge):
    """Of twee opgaven binnen hun eigen afronding hetzelfde bedrag kunnen zijn. Twee afrondingen van één bedrag liggen nooit
    een volle stap uit elkaar: 2.035 en 2.036 miljoen spreken elkaar tegen."""
    verschil, ruimte = abs(bedrag - ander), marge + andere_marge
    return verschil < ruimte or (verschil == ruimte and not (marge and andere_marge))


_XLINK = "{http://www.w3.org/1999/xlink}"
STANDAARDLABEL = "http://www.xbrl.org/2003/role/label"


def labelregels(wortel, begrip):
    """(begrip, soort, taal, tekst) van elk label in een linkbase. `begrip(schema, fragment)` vertaalt een verwijzing, of geeft None."""
    for link in wortel.iter("{http://www.xbrl.org/2003/linkbase}labelLink"):
        namen, teksten = {}, {}
        for loc in link.findall("{*}loc"):
            schema, _, fragment = loc.attrib[_XLINK + "href"].partition("#")
            if tag := begrip(schema, fragment):
                namen[loc.attrib[_XLINK + "label"]] = tag
        for label in link.findall("{*}label"):
            if tekst := " ".join((label.text or "").split()):
                teksten.setdefault(label.get(_XLINK + "label"), []).append(
                    (label.get(_XLINK + "role", STANDAARDLABEL),
                     (label.get("{http://www.w3.org/XML/1998/namespace}lang") or "").lower().partition("-")[0], tekst))
        for arc in link.findall("{*}labelArc"):
            if arc.get("use") != "prohibited" and arc.get(_XLINK + "from") in namen:
                for regel in teksten.get(arc.get(_XLINK + "to"), ()):
                    yield namen[arc.get(_XLINK + "from")], *regel


def kies_label(opties, soort=None):
    """Het label van de gevraagde soort, anders het standaardlabel. Nederlands gaat voor, dan Engels, dan het eerste dat er is."""
    for gezocht in (soort, STANDAARDLABEL):
        if passend := [(taal, tekst) for s, taal, tekst in opties if s == gezocht]:
            talen = dict(reversed(passend))
            return talen.get("nl") or talen.get("en") or passend[0][1]
    return None


def beste_feit(waarden):
    """(bedrag, marge) uit alle opgaven van hetzelfde feit, los van hun volgorde; (None, None) als zij elkaar tegenspreken."""
    # XBRL OIM §6.2.1: alle afrondingsintervallen moeten elkaar overlappen.
    # Bij gelijke precisie moeten ook de gerapporteerde bedragen gelijk zijn.
    if len(waarden) == 1:
        return waarden[0]
    per_marge = {}
    for bedrag, marge in waarden:
        if bedrag is None or per_marge.setdefault(marge, bedrag) != bedrag:
            return None, None
    if max(b - m for m, b in per_marge.items()) > min(b + m for m, b in per_marge.items()):
        return None, None
    kleinste = min(per_marge)
    return per_marge[kleinste], kleinste
