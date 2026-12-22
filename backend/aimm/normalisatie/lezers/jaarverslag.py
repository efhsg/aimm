"""Het volledige ESEF-jaarverslag als tekst: wat de onderneming zegt over de soorten aandelen die uitstaan.

Alleen een uitdrukkelijke verklaring in de tegenwoordige tijd telt. Eén klasse gewone aandelen sluit alleen andere
gewone klassen uit; daarnaast moet een tabel over het geplaatste kapitaal op het verslageinde gewone aandelen als enige
regel met 100% noemen. Wat elders in het verslag op een andere uitstaande soort wijst, gaat voor.
"""

import re
from html import unescape
from typing import NamedTuple
from zipfile import BadZipFile, ZipFile

from .esef import _Pakket
from .toelichting import _MOMENT, _Html, _op, _raster

_BLOK = re.compile(rb"(?i)</?(?:p|div|td|th|tr|table|h[1-6]|li|br)\b[^>]*>")
_OPMAAK = re.compile(rb"(?is)<(style|script)\b.*?</\1\s*>")
_MAX = 512 * 1024 * 1024

# Een zin loopt tot een punt die geen decimaalpunt is; in een opgemaakt verslag kan hij over meer regels lopen.
_REST = r"(?:[^.]|\.(?=\d)){0,600}\."
_VERKLARING = re.compile(r"(?:^|(?<=[.!?]\s))The\s+Company\s+has\s+(?:only\s+)?(?:one|a)\s+(?:single\s+)?class\s+of\s+"
                         r"(?P<gewoon>(?:ordinary|common)\s+)?shares?\b(?P<rest>" + _REST + ")", re.M)
_VERVOLG = re.compile(r"\s+(All\s+(?:the\s+)?shares\s+are\s+(?:listed|traded|admitted)" + _REST + ")")
_VOORBEHOUD = re.compile(r"(?i)\b(?:prefer\w+|deferred|special|authori[sz]\w+|(?:an)?other|second|two|except|and\s+(?:one|a))\b")
_MEER_KLASSEN = re.compile(r"(?:^|(?<=[.!?]\s))The\s+Company(?:['\u2019]s\s+(?:issued\s+)?share\s+capital)?\s+(?:has|consists\s+of|comprises|is\s+"
                           r"divided\s+into)\s+(?:two|three|four|five|several|multiple|different)\s+(?:\w+\s+)?class(?:es)?\s+of\s+"
                           r"(?:\w+\s+)?shares?\b" + _REST, re.M)
_ANDERE_SOORT = re.compile(r"\b(?:preference|preferred|deferred)\s+shares\b", re.I)
_UITSTAAND = re.compile(r"\b(?:in\s+issue|outstanding|(?:are|were|has|have|had)\s+(?:been\s+)?issued)\b", re.I)
# Een ontkenning, een bevoegdheid, een eerdere stand of een belang in een andere onderneming zegt niets over nu.
_GEEN_STAND = re.compile(r"\b(?:no|not|none|nil|never|without|may|might|could|would|can|if|when|upon|authori[sz]\w+|option|"
                         r"rights?|redeemed|cancel\w+|converted|former\w*|subsidiar\w+|associates?|ventures?|ownership|held\s+in|"
                         r"investments?|interests?)\b", re.I)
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


def klassen(pakket, eind):
    """Wat het jaarverslag in dit pakket over de uitstaande soorten aandelen op het verslageinde zegt, of None als het
    geen verklaring over één klasse bevat."""
    for pad, html in verslagen(pakket):
        if oordeel := _klassen(pad, html, eind):
            return oordeel
    return None


def _klassen(pad, html, eind):
    tekst = _tekst(html)
    verklaring = next((m for m in _VERKLARING.finditer(tekst) if not _VOORBEHOUD.search(m["rest"])), None)
    if verklaring is None:
        return None
    vervolg = _VERVOLG.match(tekst, verklaring.end())
    kop = tekst[:verklaring.start()].rstrip().rpartition("\n")[2]
    citaat = _schoon(verklaring[0] + (" " + vervolg[1] if vervolg else ""))
    passages = [("Verklaring over één klasse aandelen", pad, kop if len(kop) < 100 and not kop.endswith(".") else None, citaat)]

    tabellen = list(_klassentabellen(html, eind))
    if strijd := _strijdig(tekst) or next((t[1] for t in tabellen if not t[0]), None):
        return Klassen("meer", "Het jaarverslag noemt ook een andere uitstaande soort aandelen.",
                       [*passages, ("Andere soort aandelen", pad, None, strijd)])
    if not verklaring["gewoon"]:
        return Klassen("bewezen", None, passages)
    if not tabellen:
        return Klassen("open", "Het jaarverslag verklaart dat er één klasse gewone aandelen is, maar toont niet aan dat er op "
                       "het verslageinde geen andere soort aandelen uitstaat.", passages)
    return Klassen("bewezen", None, [*passages, ("Alleen gewone aandelen in het geplaatste kapitaal", pad, None, tabellen[0][1])])


def _strijdig(tekst):
    """Een zin die zegt dat er meer klassen of ook preferente of uitgestelde aandelen uitstaan, of None."""
    if meer := _MEER_KLASSEN.search(tekst):
        return _schoon(meer[0])
    for m in _ANDERE_SOORT.finditer(tekst):
        begin = max(tekst.rfind(". ", 0, m.start()), tekst.rfind(".\n", 0, m.start())) + 1
        einde = re.compile(r"\.(?!\d)").search(tekst, m.end())
        zin = _schoon(tekst[begin:einde.end() if einde else len(tekst)])
        if len(zin) < 600 and _UITSTAAND.search(zin) and not _GEEN_STAND.search(zin):
            return zin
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
