"""Jaarleveringen ophalen op basis van een bronidentificatie."""

import os

from ..brondata import Bronbestand
from .eodhd import Eodhd
from .sec import Sec
from . import esef


def zoek_noteringen(tekst: str, beurs: str | None):
    return Eodhd(os.environ["EODHD_API_KEY"]).zoek(tekst, beurs)


def haal_jaarcijfers(code: str) -> dict[str, Bronbestand]:
    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).jaarcijfers(code)
    if antwoord.inhoud is None:
        raise ValueError("EODHD kon geen jaarcijfers leveren.")
    return {"EODHD": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}


def haal_aanvulling(bron: str, identificatie: int | str) -> dict[str, Bronbestand]:
    if bron in ("ESEF", "ESEF-feiten"):
        return esef.levering(str(identificatie), pakketten=bron == "ESEF")
    if bron == "GLEIF":
        return esef.identificatie(str(identificatie))
    elif bron == "SEC":
        antwoord = Sec(os.getenv("SEC_CONTACT", "")).cijfers(int(identificatie))
    else:
        raise ValueError(f"Onbekende bron: {bron}")
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or f"{bron} kon geen gegevens leveren.")
    return {bron: Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}
