"""Tabellen in een XBRL-tekstblok: per regel het groepsbedrag per boekjaar, in de eenheid van de tabel.

Een tekstblok zegt zelf niet waar een bedrag bij hoort. Deze lezer geeft een bedrag alleen als de tabel
boekjaar, kolom, valuta en schaal elk op precies één manier aanwijst; anders ontbreekt het. Wat een regel
betekent, volgt uit haar tekst, haar kop en haar voetnoot. De woordenlijst is Engels. Welke regel telt,
beslist de modelcode.
"""

import re
from decimal import Decimal
from html.parser import HTMLParser
from typing import NamedTuple

_JAAR = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)")
_JANUARI = re.compile(r"\bjan(?:uary)?\b", re.I)
_BEDRAG = re.compile(r"\(?(?:\d{1,3}(?:,\d{3})+|\d{1,3})(?:\.\d+)?\)?")
_NIHIL = {"-", "\u2013", "\u2014"}
_MERK = re.compile(r"\s*\[(\w{1,2})\]")
_SCHAAL = {"thousand": 3, "million": 6, "billion": 9}
_SCHAALWOORD = re.compile(r"\b(thousand|million|billion)s?\b", re.I)
_VALUTATEKEN = {"\u20ac": "EUR", "\u00a3": "GBP", "$": "USD", "US$": "USD"}
_VALUTA = re.compile(r"[A-Z]*\$|[\u20ac\u00a3]|\b(?:EUR|USD|GBP|CHF|SEK|DKK|NOK|PLN)\b")

# Wat de woorden van een regel of kop noemen.
_WOORDEN = {
    "afschrijving": re.compile(r"\b(?:depreciation|amorti[sz]ation|depletion)\b", re.I),
    "waardevermindering": re.compile(r"\b(?:impairments?|write-?downs?)\b", re.I),
    "terugneming": re.compile(r"\breversals?\b", re.I),
    "gebruiksrecht": re.compile(r"\bright-of-use\b|\bROU\b", re.I),
    "waarvan": re.compile(r"\b(?:of which|thereof)\b", re.I),
}
_LAST = (r"(?:depreciation|amorti[sz]ation|depletion)(?:(?:,| and|, and)? (?:depreciation|amorti[sz]ation|depletion))*"
         r"(?: charges?| expenses?)?")
# De hele jaarlast op gebruiksrechten in één regel, of de jaarlast in een mutatiestaat.
_DIRECTE_LEASELAST = re.compile(_LAST + r"(?: (?:for|of|on|relating to|related to))?(?: the)? right-of-use assets", re.I)
_JAARLAST = re.compile(r"(?:" + _LAST + r"|charge)(?: for the (?:year|period))?", re.I)
_VERWIJZING = re.compile(r"\(\s*see notes?[^)]*\)", re.I)
_GELD = r"\(\s*((?:US)?\$|\u20ac|\u00a3|[A-Z]{3})\s?([\d,.]*\d)\s(thousand|million|billion)\s*\)"
_CORRECTIE = re.compile(r"includes impairment (?:losses|charges) " + _GELD
                        + r"(?: and (?:impairment )?reversals " + _GELD + r")?", re.I)


class Regel(NamedTuple):
    """Eén tabelregel. `bedragen` noemt per boekjaar alleen het eenduidige groepsbedrag met zijn kolom."""
    tekst: str
    kop: str
    soort: frozenset      # sleutels van _WOORDEN, plus "directe_leaselast" en "jaarlast"
    in_leasetabel: bool   # de tabel gaat volgens haar inleiding over gebruiksrechten
    bedragen: dict        # boekjaar -> (bedrag in hele valuta, zoals gedrukt, kolomkop)
    valuta: str | None
    eenheid: str
    stap: Decimal | None  # de kleinste gedrukte eenheid van deze regel, in hele valuta
    voetnoot: str | None
    correctie: tuple | None  # (bijzondere verliezen, terugnemingen) uit de voetnoot
    onverklaard: bool        # de regel heeft een voetnoot die deze lezer niet kan duiden


def _schoon(tekst):
    return re.sub(r"[\s\u00a0\u200b]+", " ", re.sub("[\u2010\u2011]", "-", tekst)).strip()


def _zonder_merk(tekst):
    return _MERK.sub("", tekst).strip().rstrip(":").strip()


class _Html(HTMLParser):
    """Verdeel het blok in tekst en tabellen; een tabel is een lijst rijen van (tekst, colspan, rowspan)."""

    _BLOK = {"div", "p", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__()
        self.delen = [""]
        self._open = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self._open.append([])
        elif self._open and tag == "tr":
            self._open[-1].append([])
        elif self._open and tag in ("td", "th"):
            if not self._open[-1]:
                self._open[-1].append([])
            span = [int(attrs.get(k) or 1) if (attrs.get(k) or "1").isdigit() else 1 for k in ("colspan", "rowspan")]
            self._open[-1][-1].append(["", *span])
        elif tag == "sup":
            self._schrijf(" [")
        elif tag in self._BLOK:
            self._schrijf(" ")

    def handle_endtag(self, tag):
        if tag == "table" and self._open:
            self.delen.extend((self._open.pop(), ""))
        elif tag == "sup":
            self._schrijf("] ")
        elif tag in self._BLOK:
            self._schrijf(" ")

    def handle_data(self, data):
        self._schrijf(data)

    def _schrijf(self, tekst):
        if not self._open:
            self.delen[-1] += tekst
        elif self._open[-1] and self._open[-1][-1]:
            self._open[-1][-1][-1][0] += tekst


def _raster(rijen):
    """Elke rij als {kolom: tekst}; een cel over meer kolommen of rijen staat in elk daarvan."""
    raster, bezet = [{} for _ in rijen], set()
    for r, cellen in enumerate(rijen):
        kolom = 0
        for tekst, breed, hoog in cellen:
            while (r, kolom) in bezet:
                kolom += 1
            tekst = _schoon(tekst)
            for dr in range(min(hoog, len(rijen) - r)):
                for dk in range(breed):
                    bezet.add((r + dr, kolom + dk))
                    if tekst:
                        raster[r + dr][kolom + dk] = tekst
            kolom += breed
    return raster


def _bedrag(tekst):
    tekst = tekst.replace(" ", "")
    if tekst in _NIHIL:
        return Decimal(0)
    if not _BEDRAG.fullmatch(tekst) or tekst.startswith("(") != tekst.endswith(")"):
        return None
    getal = Decimal(tekst.strip("()").replace(",", ""))
    return -getal if tekst.startswith("(") else getal


def _valutacode(teken):
    return _VALUTATEKEN.get(teken, teken if teken.isalpha() else None)


def _eenheid(kopteksten):
    """(valuta, macht van tien, zoals gedrukt), of (None, None, "") als de kop niet precies één eenheid noemt."""
    schalen = {m.lower() for t in kopteksten for m in _SCHAALWOORD.findall(t)}
    munten = {_valutacode(m) for t in kopteksten for m in _VALUTA.findall(t)}
    if len(schalen) != 1 or len(munten) != 1 or None in munten:
        return None, None, ""
    gedrukt = next(t for t in kopteksten if _SCHAALWOORD.search(t))
    return munten.pop(), _SCHAAL[schalen.pop()], gedrukt


def _jaren(tekst):
    return {int(j) for j in _JAAR.findall(tekst)}


def _boekjaren(kop):
    # Een datum in januari kan het slot van het vorige boekjaar of een beginstand zijn.
    return set() if _JANUARI.search(kop) else _jaren(kop)


def _voetnoten(tekst):
    """De voetnoten direct onder een tabel, per merk; een dubbel merk vervalt."""
    gevonden = {}
    delen = _MERK.split(_schoon(tekst))
    if delen[0].strip():
        return {}
    for merk, uitleg in zip(delen[1::2], delen[2::2]):
        gevonden[merk] = None if merk in gevonden else uitleg.strip()
    return {m: u for m, u in gevonden.items() if u}


def _correctie(uitleg, valuta):
    """(verliezen, terugnemingen) als de voetnoot uitsluitend die bedragen noemt, in dezelfde valuta."""
    treffer = _CORRECTIE.fullmatch(_schoon(_VERWIJZING.sub("", uitleg)).rstrip(". "))
    if not treffer:
        return None
    bedragen = []
    for teken, getal, schaal in (treffer.groups()[:3], treffer.groups()[3:]):
        waarde = _bedrag(getal) if teken else Decimal(0)
        if waarde is None or (teken and _valutacode(teken.upper()) != valuta):
            return None
        bedragen.append(waarde * 10 ** _SCHAAL[schaal.lower()] if teken else waarde)
    return tuple(bedragen)


def _koppen(raster):
    """Het aantal koprijen: alles vóór de eerste rij met een bedrag."""
    for r, rij in enumerate(raster):
        if any(_bedrag(t) is not None for k, t in rij.items() if k != min(rij)):
            return r
    return len(raster)


def _kolomkoppen(raster, koprijen):
    """De onderste gevulde kopcel benoemt de kolom."""
    return {k: _zonder_merk(t) for rij in raster[:koprijen] for k, t in rij.items()}


def _kolomjaren(raster, koprijen, titeljaar):
    """Per kolom het ene boekjaar uit de kolomkop. Zonder jaar in de koppen geldt de titel erboven."""
    kolommen = {k for rij in raster for k in rij}
    jaren = {k: set().union(*(_boekjaren(rij.get(k, "")) for rij in raster[:koprijen])) for k in kolommen}
    if any(jaren.values()):
        return {k: next(iter(j)) for k, j in jaren.items() if len(j) == 1}
    # Een tabel die zelf andere jaren noemt, heeft geen jaar in haar titel.
    elders = set().union(*(_jaren(t) for rij in raster[koprijen:] for t in rij.values()))
    return dict.fromkeys(kolommen, titeljaar) if titeljaar and elders <= {titeljaar} else {}


def _groepsbedrag(cellen, koppen, enige):
    """De enige bedragkolom van het jaar, of de kolom Total waarvan de andere kolommen de som bevestigen."""
    if enige:
        return next(iter(cellen))
    totalen = [k for k in cellen if koppen.get(k, "").lower() == "total"]
    if len(totalen) != 1:
        return None
    totaal, = totalen
    delen = [v for k, v in cellen.items() if k != totaal]
    stap = min(Decimal(1).scaleb(v.as_tuple().exponent) for v in cellen.values())
    if abs(sum(delen) - cellen[totaal]) > stap * (len(delen) + 1) / 2:
        return None
    return totaal


def _regels(raster, titeljaar, leasetabel, voetnoten):
    koprijen = _koppen(raster)
    valuta, macht, eenheid = _eenheid(list(dict.fromkeys(t for rij in raster[:koprijen] for t in rij.values())))
    jaren = _kolomjaren(raster, koprijen, titeljaar)
    koppen = _kolomkoppen(raster, koprijen)
    gevuld = {k for rij in raster for k, t in rij.items() if k != min(rij) and _bedrag(t) is not None}
    regels, kop = [], ""
    for r, rij in enumerate(raster):
        if not rij:
            continue
        eerste = min(rij)
        tekst = rij[eerste]
        cellen = {k: b for k, t in rij.items() if k != eerste and (b := _bedrag(t)) is not None}
        if _bedrag(tekst) is not None:
            continue
        if not cellen:
            if eerste == 0 and (r >= koprijen or len(set(rij.values())) == 1):
                kop = tekst
            continue
        bedragen = {}
        # Een tussenkop met een eigen jaartal maakt het jaar van de kolom onzeker.
        if valuta and not _jaren(kop):
            for jaar in {jaren[k] for k in cellen if k in jaren}:
                van_jaar = {k: b for k, b in cellen.items() if jaren.get(k) == jaar}
                kolom = _groepsbedrag(van_jaar, koppen, sum(jaren.get(k) == jaar for k in gevuld) == 1)
                if kolom is not None:
                    benoemd = koppen.get(kolom, "")
                    bedragen[jaar] = (van_jaar[kolom] * 10 ** macht, rij[kolom],
                                      benoemd if str(jaar) in benoemd else f"{jaar} \u00b7 {benoemd}")
        kaal = _zonder_merk(tekst)
        soort = {s for s, woord in _WOORDEN.items() if woord.search(kaal)}
        if _DIRECTE_LEASELAST.fullmatch(kaal):
            soort.add("directe_leaselast")
        elif _JAARLAST.fullmatch(kaal):
            soort.add("jaarlast")
            soort |= {s for s in ("afschrijving", "waardevermindering", "gebruiksrecht") if _WOORDEN[s].search(kop)}
        # Een merk staat achter de tekst of in een eigen cel achter het bedrag.
        merken = _MERK.findall(tekst) + [m[1] for t in rij.values() if t != tekst and (m := _MERK.fullmatch(t))]
        uitleg = voetnoten.get(merken[0]) if len(merken) == 1 else None
        correctie = _correctie(uitleg, valuta) if uitleg else None
        stap = min(Decimal(1).scaleb(b.as_tuple().exponent) for b in cellen.values()) * 10 ** macht if valuta else None
        regels.append(Regel(tekst, kop, frozenset(soort), leasetabel, bedragen, valuta, eenheid, stap,
                            f"[{merken[0]}] {uitleg}" if correctie else None, correctie,
                            bool(merken) and correctie is None))
    return regels


def tabellen(html):
    """De regels per tabel van een tekstblok, in de volgorde van de publicatie."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    delen = lezer.delen
    uitkomst = []
    titeljaar, tussen, inleiding, vorige_koppen = None, "", "", None
    # Tekst en tabel wisselen elkaar af; het laatste deel is altijd tekst.
    for i in range(1, len(delen), 2):
        raster = _raster(delen[i])
        voor = _schoon(delen[i - 1])
        tussen = f"{tussen} {voor}".strip()
        koprijen = _koppen(raster)
        if koprijen == len(raster):
            # Een tabel zonder bedragen kan alleen de titel van de volgende zijn.
            inhoud = " ".join(dict.fromkeys(t for rij in raster for t in rij.values()))
            titeljaar = int(inhoud) if _JAAR.fullmatch(inhoud) else None
            continue
        if voor:
            titeljaar = None
        # Na alleen voetnoten en dezelfde kolomnamen loopt de vorige tabel door, met haar inleiding.
        koppen = {t for t in _kolomkoppen(raster, koprijen).values() if not _jaren(t) and not _SCHAALWOORD.search(t)}
        if tussen and not (_voetnoten(tussen) and koppen and koppen == vorige_koppen):
            inleiding = tussen
        leasetabel = bool(_WOORDEN["gebruiksrecht"].search(_laatste_zin(inleiding)))
        uitkomst.append(_regels(raster, titeljaar, leasetabel, _voetnoten(delen[i + 1])))
        titeljaar, tussen, vorige_koppen = None, "", koppen
    return uitkomst


def _laatste_zin(tekst):
    """De zin die een tabel inleidt; eerdere zinnen kunnen over iets anders gaan."""
    return re.split(r"(?<=[.!?])\s", tekst)[-1]
