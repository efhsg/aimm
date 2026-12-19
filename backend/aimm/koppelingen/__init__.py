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


def haal_aanvulling(bron: str, identificatie: int | str | tuple[int, list[str]]) -> dict[str, Bronbestand]:
    if bron == "ESEF":
        return esef.levering(str(identificatie))
    if bron == "GLEIF":
        return esef.identificatie(str(identificatie))
    if bron in ("SEC", "SEC-bijlagen"):
        sec = Sec(os.getenv("SEC_CONTACT", ""))
        if bron == "SEC-bijlagen":
            return sec.bijlagen(*identificatie)
        return sec.levering(int(identificatie))
    raise ValueError(f"Onbekende bron: {bron}")
