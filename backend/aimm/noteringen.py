"""EODHD-zoekresultaten per aandeel, met de primaire notering vooraan."""

import json
import re
from dataclasses import dataclass, field, replace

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


def volledig_isin(tekst: str) -> str | None:
    """De zoekterm als ISIN, of None als hij daar de vorm niet van heeft."""
    isin = tekst.strip().upper()
    return isin if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", isin) else None


def gekoppeld(inhoud: bytes, isin: str) -> dict[str, str]:
    """Het ISIN per noteringscode die EODHD er in ID Mapping aan koppelt.

    Alleen voor de beurzen van AIMM: daarbuiten koppelt EODHD ook certificaten met een eigen ISIN, zoals NKE.BA.
    Een notering waarbij EODHD ook een ander ISIN noemt, telt niet."""
    antwoord = json.loads(inhoud)
    rijen = antwoord.get("data") if isinstance(antwoord, dict) else None
    if not isinstance(rijen, list) or not all(isinstance(r, dict) and isinstance(r.get("symbol"), str) for r in rijen):
        raise ValueError("Ongeldige koppeling")
    strijdig = {r["symbol"] for r in rijen if r.get("isin") not in (None, "", isin)}
    return {r["symbol"]: isin for r in rijen
            if r["symbol"] not in strijdig and beursnaam(r["symbol"].rpartition(".")[2])}


def normaliseer(inhoud: bytes, koppeling: dict[str, str] | None = None) -> list[Groep]:
    """De treffers per aandeel. `koppeling` geeft het bewezen ISIN bij een notering waar het zoeken er geen noemt."""
    rijen = json.loads(inhoud)
    if not isinstance(rijen, list) or not all(isinstance(r, dict) for r in rijen):
        raise ValueError("Ongeldig zoekantwoord")

    groepen = {}
    codes = {}
    for i, rij in enumerate(rijen):
        def tekst(veld):
            waarde = rij.get(veld)
            return waarde.strip() if isinstance(waarde, str) else ""

        n = Notering(tekst("ISIN").upper(), tekst("Name"), tekst("Code"),
                     tekst("Exchange"), tekst("Currency"))
        if not n.isin and koppeling:
            n = replace(n, isin=koppeling.get(n.code, ""))
        ontbreekt = [label for label, waarde in (
            ("ISIN", n.isin), ("Naam", n.naam), ("Ticker", n.ticker),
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
