"""De berichten van Eurex op één dag: welk aandeel een ander ISIN kreeg, en of het bericht niets anders meldt dan een nieuwe naam of een nieuw ISIN.

De tabel noemt het oude en nieuwe ISIN van het onderliggende aandeel in eigen kolommen, los van het ISIN van het derivaat (Product-ISIN). Een bericht
heet alleen administratief als zijn hele tekst uit bekende administratieve zinnen bestaat. Elke andere zin, zoals over een splitsing, overname,
uitkering of andere soort aandelen, neemt dat weg, ook als de lezer haar niet kent.

`relaties` zijn alle uitspraken van het bericht over een oud en een nieuw ISIN, ook die van een derivaat of een ongewijzigd ISIN. Het oude ISIN
ontbreekt als de zin alleen het nieuwe noemt. Of zij bij elkaar passen, beslist Analyse."""

import json
import re
from datetime import datetime
from html.parser import HTMLParser

from ...noteringen import geldig_isin

_BLOK = {"p", "div", "li", "td", "th", "tr", "h1", "h2", "h3"}
_LEEG = {"br", "img", "hr", "input", "link", "meta", "source", "wbr"}
_KOLOM = {kant: re.compile(rf"ISIN of (?:the )?underlying(?: instrument)? {kant}", re.I) for kant in ("old", "new")}
_ISIN = r"[A-Z]{2}[A-Z0-9]{9}\d"
# Een naam bestaat uit woorden met een hoofdletter. Zo past er geen andere mededeling in.
_WOORD = r"(?:(?!Further,|Accordingly,)[A-Z0-9&][\w.,&'’()/-]*|of|de|and|van|der|du)"
_NAAM = rf"{_WOORD}(?: {_WOORD}){{0,9}}"
_WIJZIGING = r"(?i:(?:an? )?(?:legal )?(?:name|ISIN)[ -]change)"
_MELDT = re.compile(rf"The company {_NAAM} has announced {_WIJZIGING}(?: (?:as well as|and) {_WIJZIGING})?\."
                    rf"|Further, as the ISIN of (?:the )?{_NAAM} shares has changed to {_ISIN},? the contracts reference data will change as specified in the following table:")
_ZINNEN = re.compile("|".join((
    _MELDT.pattern,
    rf"The company {_NAAM} has changed its name to {_NAAM}",
    r"Accordingly, the (?:ISIN of the above-mentioned contracts will change|following changes will be processed) as specified in the following table[.:]",
    r"Further details about name change and ISIN change are available on the company[’'`]s website\.",
    r"Trading in the affected contracts was suspended and is to be resumed on \w+, \d{1,2} \w+ \d{4}, as per schedule\.",
    rf"\* ?The given technical ISIN of product \w+ remains unchanged, it will be mapped to the new ISIN {_ISIN}\.")))

_TEKSTRELATIE = re.compile(rf"(?:shares has changed to|mapped to the new ISIN) ({_ISIN})")


class _Pagina(HTMLParser):
    """De dag, de titel en de inhoud van een bericht: de losse tekst en de tabellen."""

    def __init__(self, html):
        super().__init__()
        self.open, self.dag, self.titel, self.tekst, self.tabellen = [], "", "", "", []
        self.feed(html)
        self.close()

    def _in(self, klasse):
        return any(klasse in klassen for _, klassen in self.open)

    def handle_starttag(self, tag, attrs):
        if tag not in _LEEG:
            self.open.append((tag, (dict(attrs).get("class") or "").split()))
        if self._in("dbx-richtext"):
            if tag == "table":
                self.tabellen.append([])
            elif tag == "tr" and self.tabellen:
                self.tabellen[-1].append([])
            elif tag in ("td", "th") and self.tabellen and self.tabellen[-1]:
                self.tabellen[-1][-1].append("")
            self._schrijf(" ")

    def handle_endtag(self, tag):
        if self._in("dbx-richtext") and tag in _BLOK:
            self._schrijf(" ")
        while any(t == tag for t, _ in self.open):
            if self.open.pop()[0] == tag:
                break

    def handle_data(self, data):
        if self._in("dbx-richtext"):
            self._schrijf(data)
        elif self._in("dbx-article-header__heading"):
            self.titel += data
        elif self._in("dbx-tagline-date__topline"):
            self.dag += data

    def _schrijf(self, tekst):
        if any(t == "table" for t, _ in self.open) and self.tabellen and self.tabellen[-1] and self.tabellen[-1][-1]:
            self.tabellen[-1][-1][-1] += tekst
        else:
            self.tekst += tekst


def _net(tekst):
    return " ".join(tekst.split())


def _dag(tekst):
    return datetime.strptime(_net(tekst), "%b %d, %Y").date()


def _kolomparen(kop):
    """De kolommen met een oud en een nieuw ISIN van hetzelfde, zoals het aandeel of het derivaat."""
    namen = [cel.casefold() for cel in kop]
    return [(n, namen.index(f"{naam[:-4]} new")) for n, naam in enumerate(namen) if "isin" in naam and naam.endswith(" old") and f"{naam[:-4]} new" in namen]


def _bericht(dag, adres, html):
    pagina = _Pagina(html)
    titel, tekst, paren, leesbaar = _net(pagina.titel), [pagina.tekst], set(), False
    relaties = set()
    if not titel or _dag(pagina.dag) != dag:
        raise ValueError("Een beursbericht noemt een andere dag dan de lijst.")
    for tabel in pagina.tabellen:
        kop, *rijen = [[_net(cel) for cel in rij] for rij in tabel] or [[]]
        kolommen = [[n for n, cel in enumerate(kop) if patroon.fullmatch(cel)] for patroon in _KOLOM.values()]
        if [len(k) for k in kolommen] != [1, 1]:
            tekst += [cel for rij in (kop, *rijen) for cel in rij]
            continue
        leesbaar = True
        for rij in rijen:
            # Zoals het er staat, ook als het ISIN niet klopt: een schrijffout is ook tegenspraak.
            relaties |= {(rij[oud], rij[nieuw]) for oud, nieuw in _kolomparen(kop) if len(rij) == len(kop) and (rij[oud] or rij[nieuw])}
            isins = [geldig_isin(rij[k]) for k, in kolommen] if len(rij) == len(kop) else [None]
            # Een regel met een andere indeling of zonder twee geldige ISIN's is niet te duiden en telt als onbekende tekst.
            if not all(isins):
                tekst += rij
            elif isins[0] != isins[1]:
                paren.add(tuple(isins))
    tekst = _net(" ".join(tekst))
    genoemd = {isin for deel in re.findall(rf"\b{_ISIN}\b", tekst) if (isin := geldig_isin(deel))} | {isin for paar in paren for isin in paar}
    relaties |= {(None, isin) for isin in _TEKSTRELATIE.findall(tekst)}
    rest = _ZINNEN.sub(" ", tekst)
    return {"datum": dag.isoformat(), "titel": titel, "bron": adres, "wissels": sorted(paren), "isins": sorted(genoemd),
            "relaties": [{"van": van, "naar": naar} for van, naar in sorted(relaties, key=lambda r: (r[0] or "", r[1]))],
            "administratief": leesbaar and bool(_MELDT.search(tekst)) and not re.search(r"\w", rest)}


def berichten(dag, inhoud: bytes):
    """De berichten van deze dag. ValueError als de lijst of een bericht niet volledig of niet te lezen is."""
    try:
        (_, lijst), *paginas = json.loads(inhoud).items()
        aantal = re.search(r'class="result-counter">\s*(\d+) Results?\s*<', lijst)
        if not aantal or int(aantal[1]) != len(paginas):
            raise ValueError("De lijst met beursberichten is niet volledig.")
        return [_bericht(dag, adres, html) for adres, html in paginas]
    except (AttributeError, TypeError, ValueError) as fout:
        raise ValueError(f"De beursberichten van Eurex zijn niet te lezen: {fout}") from None
