"""EODHD-zoekresultaten per aandeel, met de primaire notering vooraan."""

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from io import BytesIO
from zipfile import ZipFile

# EODHD-beurscodes voor Europa en de VS (exchanges-list, 16 december 2026).
# `US` bundelt meerdere Amerikaanse beurzen.
BEURSNAMEN = {
    "AS": "Euronext Amsterdam",
    "AT": "Athene",
    "BR": "Euronext Brussel",
    "BUD": "Boedapest",
    "CO": "Kopenhagen",
    "DU": "Düsseldorf",
    "F": "Frankfurt",
    "HA": "Hannover",
    "HE": "Helsinki",
    "HM": "Hamburg",
    "IR": "Dublin",
    "LS": "Euronext Lissabon",
    "LSE": "Londen",
    "LU": "Luxemburg",
    "MC": "Madrid",
    "MU": "München",
    "OL": "Oslo",
    "PA": "Euronext Parijs",
    "PR": "Praag",
    "RO": "Boekarest",
    "ST": "Stockholm",
    "STU": "Stuttgart",
    "SW": "SIX Zwitserland",
    "US": "Verenigde Staten",
    "VI": "Wenen",
    "WAR": "Warschau",
    "XETRA": "Xetra",
    "ZSE": "Zagreb",
}
# De handelsplaatsen (MIC) van een beurs zoals ESMA FIRDS ze noemt. Zonder regel levert FIRDS die beurs niet:
# de VS en Zwitserland nooit, Londen alleen tot en met 2020.
HANDELSPLAATSEN = {
    "AS": ("XAMS",), "AT": ("XATH",), "BR": ("XBRU",), "BUD": ("XBUD",), "CO": ("XCSE",), "DU": ("DUSA", "DUSB"),
    "F": ("FRAA", "FRAB"), "HA": ("HANA", "HANB"), "HE": ("XHEL",), "HM": ("HAMA", "HAMB"), "IR": ("XMSM",),
    "LS": ("XLIS",), "LSE": ("XLON",), "LU": ("XLUX",), "MC": ("XMAD",), "MU": ("MUNA", "MUNB"), "OL": ("XOSL",),
    "PA": ("XPAR",), "PR": ("XPRA",), "RO": ("XBSE",), "ST": ("XSTO",), "STU": ("STUA", "STUB"), "VI": ("WBAH", "WBDM"),
    "WAR": ("XWAR",), "XETRA": ("XETA", "XETB"), "ZSE": ("XZAG",),
}
# De korte keuzelijst bij het zoeken, in deze volgorde; de rest vind je via alle beurzen.
ZOEKBEURZEN = ("AS", "BR", "PA", "LSE", "XETRA", "F", "STU", "US")


# Valuta waarin een beurs in honderdsten noteert: Londen in pence.
_HONDERDSTEN = {"GBX": "GBP"}


def hoofdvaluta(valuta: str) -> tuple[str, int]:
    """De valuta van een bedrag en het aantal noteringseenheden daarin: GBX geeft (GBP, 100)."""
    return (_HONDERDSTEN[valuta], 100) if valuta in _HONDERDSTEN else (valuta, 1)


def beursnaam(code: str) -> str | None:
    """De leesbare beursnaam; None bij een onbekende code."""
    return BEURSNAMEN.get(code)


@dataclass(frozen=True)
class Notering:
    isin: str
    naam: str
    ticker: str
    beurs: str
    valuta: str

    @property
    def code(self) -> str:
        return f"{self.ticker}.{self.beurs}"


@dataclass
class Treffer:
    notering: Notering
    primair: bool
    ontbreekt: list[str]


@dataclass
class Groep:
    isin: str
    naam: str
    treffers: list[Treffer] = field(default_factory=list)


def geldig_isin(tekst: str) -> str | None:
    """De tekst als ISIN, of None als de vorm of het controlecijfer (ISO 6166) niet klopt."""
    isin = tekst.strip().upper()
    if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", isin):
        return None
    cijfers = "".join(str(int(teken, 36)) for teken in isin)[::-1]
    som = sum(int(c) for c in cijfers[::2]) + sum(sum(divmod(2 * int(c), 10)) for c in cijfers[1::2])
    return isin if som % 10 == 0 else None


def lees_bron(lees, inhoud: bytes):
    """Wat `lees` uit een bronantwoord haalt. ValueError bij elke leesfout: welke fouten beschadigde invoer geeft,
    verschilt per bibliotheek en staat nergens volledig, dus een opsomming laat er altijd een door."""
    try:
        return lees(inhoud)
    except Exception as fout:
        raise ValueError(f"Onleesbaar bronantwoord ({type(fout).__name__})") from fout


def _secregels(inhoud):
    """De regels van een SEC-bestand met mislukte leveringen."""
    with ZipFile(BytesIO(inhoud)) as pakket:
        regels = pakket.read(pakket.namelist()[0]).decode("latin-1").splitlines()
    if not regels or regels[0].split("|")[1:3] != ["CUSIP", "SYMBOL"]:
        raise ValueError("Ongeldig SEC-bestand")
    return [r for regel in regels[1:] if len(r := regel.split("|")) > 2]


def isins_uit_cusips(bestanden: Iterable[bytes], codes: set[str]) -> tuple[dict[str, str], bool]:
    """Per Amerikaanse noteringscode het ISIN dat volgt uit de CUSIP die de SEC bij precies die ticker noemt, en of elk
    gevraagd bestand te lezen was. Bij een fout stopt het lezen en blijft staan wat de nieuwere bestanden al noemden.

    Het nieuwste bestand met de ticker beslist; noemt het er twee CUSIP's bij, dan volgt er geen ISIN. De SEC schrijft
    BRK-B als BRKB. Een CUSIP die met een letter begint is van een buitenlands effect en zit meestal niet in het ISIN."""
    tickers = {re.sub(r"[^A-Z0-9]", "", code.removesuffix(".US")): code for code in codes if code.endswith(".US")}
    isins, volledig = {}, True
    try:
        for inhoud in bestanden:
            cusips = {}
            for _, cusip, ticker, *_ in lees_bron(_secregels, inhoud):
                if ticker in tickers:
                    cusips.setdefault(tickers[ticker], set()).add(cusip)
            for code, genoemd in cusips.items():
                isins.setdefault(code, genoemd)
            if len(isins) == len(tickers):
                break
    except ValueError:
        volledig = False
    return {code: next(i for c in range(10) if (i := geldig_isin(f"US{cusip}{c}"))) for code, (cusip, *rest) in isins.items()
            if not rest and re.fullmatch(r"[0-9][A-Z0-9]{7}[0-9]", cusip)}, volledig


def kenmerken(inhoud: bytes) -> tuple[set[str], set[str]]:
    """De LEI's en de ISIN's die EODHD in ID Mapping noemt bij een vraag op noteringscode. Het ISIN is daar meestal leeg."""
    rijen = _koppelrijen(inhoud)
    return ({lei for r in rijen if re.fullmatch("[A-Z0-9]{20}", lei := str(r.get("lei")))},
            {str(r["isin"]).strip().upper() for r in rijen if r.get("isin")})


def isins_uit_firds(inhoud: bytes) -> set[str]:
    """De geldige ISIN's uit de telling van ESMA FIRDS, die ze in kleine letters geeft."""
    telling = json.loads(inhoud)["facet_counts"]["facet_fields"]["isin"]
    return {isin for tekst in telling[::2] if (isin := geldig_isin(tekst))}


def _koppelrijen(inhoud):
    antwoord = json.loads(inhoud)
    rijen = antwoord.get("data") if isinstance(antwoord, dict) else None
    if not isinstance(rijen, list) or not all(isinstance(r, dict) and isinstance(r.get("symbol"), str) for r in rijen):
        raise ValueError("Ongeldige koppeling")
    return rijen


def gekoppeld(inhoud: bytes, isin: str) -> dict[str, set[str]]:
    """De ISIN's per noteringscode die EODHD in ID Mapping aan dit ISIN koppelt: dit ISIN en elk ander dat erbij staat.

    Alleen voor de beurzen van AIMM: daarbuiten koppelt EODHD ook certificaten met een eigen ISIN, zoals NKE.BA."""
    koppeling = {}
    for r in _koppelrijen(inhoud):
        if beursnaam(r["symbol"].rpartition(".")[2]):
            koppeling.setdefault(r["symbol"], {isin}).add(str(r.get("isin") or isin).strip().upper())
    return koppeling


def normaliseer(inhoud: bytes, koppeling: dict[str, set[str]] | None = None) -> list[Groep]:
    """De treffers per aandeel. Een notering heeft alleen een ISIN als elke rij van het zoekantwoord en de `koppeling`
    uit ID Mapping samen precies één geldig ISIN noemen. Een rij zonder ISIN telt mee, tenzij de koppeling haar aanvult."""
    rijen = json.loads(inhoud)
    if not isinstance(rijen, list) or not all(isinstance(r, dict) for r in rijen):
        raise ValueError("Ongeldig zoekantwoord")

    def notering(rij):
        def tekst(veld):
            waarde = rij.get(veld)
            return waarde.strip() if isinstance(waarde, str) else ""

        return Notering(tekst("ISIN").upper(), tekst("Name"), tekst("Code"), tekst("Exchange"), tekst("Currency"))

    noteringen = [notering(rij) for rij in rijen]
    isins = {code: set(genoemd) for code, genoemd in (koppeling or {}).items()}
    for n in noteringen:
        if n.isin or n.code not in (koppeling or {}):
            isins.setdefault(n.code, set()).add(n.isin)

    groepen = {}
    codes = {}
    for i, (rij, n) in enumerate(zip(rijen, noteringen)):
        genoemd = isins[n.code]
        n = replace(n, isin=geldig_isin(next(iter(genoemd))) or "" if len(genoemd) == 1 else "")
        ontbreekt = [label for label, waarde in (
            ("ISIN" if genoemd == {""} else "Eenduidig ISIN", n.isin), ("Naam", n.naam), ("Ticker", n.ticker),
            ("Beurs", n.beurs), ("Valuta", n.valuta)
        ) if not waarde]
        treffer = Treffer(n, rij.get("isPrimary", rij.get("IsPrimary")) is True, ontbreekt)
        groep = groepen.setdefault(n.isin or i, Groep(n.isin, n.naam))
        if not groep.naam:
            groep.naam = n.naam
        if n.isin and n.ticker and n.beurs:
            sleutel = (n.isin, n.code)
            if vorige := codes.get(sleutel):
                vorige.primair |= treffer.primair
                if len(ontbreekt) < len(vorige.ontbreekt):
                    vorige.notering = n
                    vorige.ontbreekt = ontbreekt
                continue
            codes[sleutel] = treffer
        groep.treffers.append(treffer)

    for groep in groepen.values():
        groep.treffers.sort(key=lambda t: not t.primair)
    return list(groepen.values())
