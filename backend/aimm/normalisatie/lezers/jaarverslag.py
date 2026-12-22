"""Het volledige ESEF-jaarverslag als tekst: wat de onderneming zegt over de soorten aandelen die uitstaan, en of zij
haar aandelen op een genoemde dag door andere verving.

Alleen een uitdrukkelijke verklaring in de tegenwoordige tijd telt. Eén klasse gewone aandelen sluit alleen andere
gewone klassen uit; daarnaast moet een tabel over het geplaatste kapitaal op het verslageinde gewone aandelen als enige
regel met 100% noemen. Wat elders in het verslag op een andere uitstaande soort wijst, gaat voor.
"""

import re
from datetime import date
from html import unescape
from typing import NamedTuple
from zipfile import BadZipFile, ZipFile

from . import aandelensoort
from .esef import _Pakket
from .toelichting import _MAANDEN, _MOMENT, _Html, _op, _raster

_BLOK = re.compile(rb"(?i)</?(?:p|div|td|th|tr|table|h[1-6]|li|br)\b[^>]*>")
_OPMAAK = re.compile(rb"(?is)<(style|script)\b.*?</\1\s*>")
_PUNT = re.compile(r"\.(?!\d)")
_MAX = 512 * 1024 * 1024

# Een zin loopt tot een punt die geen decimaalpunt is; in een opgemaakt verslag kan hij over meer regels lopen.
_REST = r"(?:[^.]|\.(?=\d)){0,600}\."
_VERKLARING = re.compile(r"(?:^|(?<=[.!?]\s))The\s+Company\s+has\s+(?:only\s+)?(?:one|a)\s+(?:single\s+)?class\s+of\s+"
                         r"(?P<gewoon>(?:ordinary|common)\s+)?shares?\b(?P<rest>" + _REST + ")", re.M)
_VERVOLG = re.compile(r"\s+(All\s+(?:the\s+)?shares\s+are\s+(?:listed|traded|admitted)" + _REST + ")")
_VOORBEHOUD = re.compile(r"(?i)\b(?:special|authori[sz]\w+|(?:an)?other|second|two|except|and\s+(?:one|a))\b")
_MEER_KLASSEN = re.compile(r"(?:^|(?<=[.!?]\s))The\s+Company(?:['\u2019]s\s+(?:issued\s+)?share\s+capital)?\s+(?:has|consists\s+of|comprises|is\s+"
                           r"divided\s+into)\s+(?:two|three|four|five|several|multiple|different)\s+(?:\w+\s+)?class(?:es)?\s+of\s+"
                           r"(?:\w+\s+)?shares?\b" + _REST, re.M)
# Aandelen of certificaten van de onderneming die op een genoemde dag door andere zijn vervangen.
_EFFECT = r"\b(?:shares?|receipts?|certificates?)\b"
_VERVANGEN = re.compile(r"\b(?:assimilation|unification|reclassification|consolidation|conversion|exchange|replacement)\s+of\s+[^.]{0,80}?" + _EFFECT
                        + r"[^.]{0,40}?\b(?:into|for|by)\s+(?:one|a|the|new|\d+)\b[^.]{0,60}?(?:\bclass\b|" + _EFFECT + ")|"
                        + _EFFECT + r"\s+(?:were|was)\s+(?:\w+\s+)?(?:assimilated|unified|reclassified|consolidated|converted|exchanged|replaced)\s+"
                        r"(?:into|for|by)\s+(?:one|a|the|new|\d+)\b[^.]{0,60}?(?:\bclass\b|" + _EFFECT + ")", re.I)
_VOLTOOID = re.compile(r"\b(?:completed|effected|implemented|became\s+effective|took\s+effect|was|were)\b", re.I)
_GEEN_VERVANGING = re.compile(r"\b(?:may|might|could|would|will|if|propos\w+|authori[sz]\w+|options?|awards?|bonds?|notes?|treasury|subsidiar\w+|"
                              r"bearer|registered)\b", re.I)
_KLASSENKOP = re.compile(r"(?i)(?:share class|class(?:es)? of shares?)")
_KOPCEL = re.compile(rb"(?i)>\s*(?:share\s+class|class(?:es)?\s+of\s+shares?)\s*<")
_KAPITAAL = re.compile(r"(?i)\b(?:issued\s+)?share\s+capital\b")
_GEWOON = re.compile(r"(?i)(?:ordinary|common)(?: shares?)?")


class Klassen(NamedTuple):
    """Het oordeel (`bewezen`, `meer` of `open`), de reden en per passage (naam, bestand, kop erboven, citaat)."""
    stand: str
    reden: str | None
    passages: list


def _tekst(html):
    regels = (re.sub(r"[ \t\u00a0\u200b]+", " ", r).strip() for r in
              unescape(re.sub(rb"<[^>]*>", b"", _BLOK.sub(b"\n", html)).decode("utf-8", "replace")).splitlines())
    return "\n".join(r for r in regels if r)


def _schoon(tekst):
    return " ".join(tekst.split())


def verslagen(pakket):
    """De leesbare verslagen in het rapportpakket als (pad, bytes zonder opmaak en scripts)."""
    try:
        with ZipFile(_Pakket(pakket.buffer)) as zipbestand:
            for info in zipbestand.infolist():
                naam = info.filename.lower()
                if "/reports/" in f"/{naam}" and naam.endswith((".xhtml", ".html", ".htm")) and info.file_size <= _MAX:
                    yield info.filename, _OPMAAK.sub(b"", zipbestand.read(info))
    except BadZipFile:
        return


class Verklaringen(NamedTuple):
    """Wat één jaarverslag over de aandelen verklaart; None waar het niets herkenbaars zegt."""
    klassen: Klassen | None
    vervanging: dict | None


def verklaringen(pakket, eind):
    """De verklaringen over de aandelen in het jaarverslag in dit pakket; `eind` is het verslageinde."""
    klassen = vervanging = None
    for pad, html in verslagen(pakket):
        tekst = _tekst(html)
        klassen = klassen or _klassen(pad, html, tekst, eind)
        vervanging = max(filter(None, (vervanging, _vervanging(tekst))), key=lambda v: v["datum"], default=None)
    return Verklaringen(klassen, vervanging)


def _zin(tekst, begin, eind):
    """De hele zin om een vindplaats."""
    start = max(tekst.rfind(". ", 0, begin), tekst.rfind(".\n", 0, begin)) + 1
    slot = _PUNT.search(tekst, eind)
    return tekst[start:slot.end() if slot else len(tekst)]


def _vervanging(tekst):
    """De laatst gemelde voltooide vervanging als datum en citaat, of None."""
    gevonden = []
    for m in _VERVANGEN.finditer(tekst):
        zin = _schoon(_zin(tekst, m.start(), m.end()))
        kern = zin.find(_schoon(m[0]))
        dagen = [(d.start(), dag) for d in _MOMENT.finditer(zin) if (dag := _dag(d))]
        if len(zin) < 600 and dagen and _VOLTOOID.search(zin) and not _GEEN_VERVANGING.search(zin):
            # De datum van de vervanging staat meestal ervoor; een latere datum kan over iets anders gaan.
            ervoor = [dag for plek, dag in dagen if plek < kern]
            gevonden.append({"datum": ervoor[-1] if ervoor else dagen[0][1], "citaat": zin})
    return max(gevonden, key=lambda v: v["datum"], default=None)


def _dag(moment):
    maand, dag = (moment[1], moment[2]) if moment[1] else (moment[4], moment[3])
    nummer = _MAANDEN.get((maand or "").lower())
    try:
        return date(int(moment[5]), nummer, int(dag)).isoformat() if nummer else None
    except ValueError:
        return None


def _klassen(pad, html, tekst, eind):
    verklaring = next((m for m in _VERKLARING.finditer(tekst) if not _VOORBEHOUD.search(m["rest"])), None)
    if verklaring is None:
        return None
    vervolg = _VERVOLG.match(tekst, verklaring.end())
    kop = tekst[:verklaring.start()].rstrip().rpartition("\n")[2]
    citaat = _schoon(verklaring[0] + (" " + vervolg[1] if vervolg else ""))
    passages = [("Verklaring over één klasse aandelen", pad, kop if len(kop) < 100 and not kop.endswith(".") else None, citaat)]

    tabellen = list(_klassentabellen(html, eind))
    meer = _MEER_KLASSEN.search(tekst)
    if strijd := _schoon(meer[0]) if meer else next((t[1] for t in tabellen if not t[0]), None):
        return Klassen("meer", "Het jaarverslag noemt ook een andere uitstaande soort aandelen.",
                       [*passages, ("Andere soort aandelen", pad, None, strijd)])
    if zin := _onverklaard(tekst):
        return Klassen("open", "Het jaarverslag noemt ook preferente of uitgestelde aandelen. Daarvan staat niet vast dat de "
                       "onderneming ze niet heeft uitstaan.", [*passages, ("Preferente of uitgestelde aandelen", pad, None, zin)])
    if not verklaring["gewoon"]:
        return Klassen("bewezen", None, passages)
    if not tabellen:
        return Klassen("open", "Het jaarverslag verklaart dat er één klasse gewone aandelen is, maar toont niet aan dat er op "
                       "het verslageinde geen andere soort aandelen uitstaat.", passages)
    return Klassen("bewezen", None, [*passages, ("Alleen gewone aandelen in het geplaatste kapitaal", pad, None, tabellen[0][1])])


def _onverklaard(tekst):
    """De eerste zin met preferente of uitgestelde aandelen die de vraag openlaat, of None."""
    for m in aandelensoort.vermeldingen(tekst):
        zin = _schoon(_zin(tekst, m.start(), m.end()))
        if aandelensoort.onverklaard(zin):
            return zin[-600:]
    return None


def _klassentabellen(html, eind):
    """Per tabel over het geplaatste kapitaal per klasse op het verslageinde: of gewone aandelen alles zijn, en haar tekst."""
    for m in _KOPCEL.finditer(html):
        start, einde = html.rfind(b"<table", 0, m.start()), html.find(b"</table>", m.end())
        if start < 0 or einde < 0:
            continue
        ervoor = _tekst(html[html.find(b">", max(0, start - 8000), start) + 1:start])[-600:]
        momenten = list(_MOMENT.finditer(ervoor))
        if not _KAPITAAL.search(ervoor) or not momenten or not _op(momenten[-1], eind):
            continue
        lezer = _Html()
        lezer.feed(html[start:einde + 8].decode("utf-8", "replace"))
        rijen = [list(rij.values()) for tabel in lezer.delen[1::2] for rij in _raster(tabel) if rij]
        if len(rijen) < 2 or not _KLASSENKOP.fullmatch(rijen[0][0]) or "%" not in " ".join(rijen[0]):
            continue
        titel = _schoon(ervoor).rpartition(". ")[2]
        enige = (len(rijen) == 2 and bool(_GEWOON.fullmatch(rijen[1][0]))
                 and re.fullmatch(r"100(?:\.0+)? ?%?", rijen[1][-1]) is not None)
        yield enige, f"{titel}: " + "; ".join(" ".join(rij) for rij in rijen[1:])
