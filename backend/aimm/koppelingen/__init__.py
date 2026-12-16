"""Jaarleveringen ophalen op basis van een bronidentificatie."""

import os

from ..brondata import Bronbestand
from .eodhd import Eodhd
from .sec import Sec


def zoek_noteringen(tekst: str, beurs: str | None):
    return Eodhd(os.environ["EODHD_API_KEY"]).zoek(tekst, beurs)


def haal_jaarcijfers(code: str) -> Bronbestand:
    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).jaarcijfers(code)
    if antwoord.inhoud is None:
        raise ValueError("EODHD kon geen jaarcijfers leveren.")
    return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)


def haal_sec(cik: int) -> Bronbestand:
    antwoord = Sec(os.getenv("SEC_CONTACT", "")).cijfers(cik)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "SEC kon geen jaarcijfers leveren.")
    return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)
