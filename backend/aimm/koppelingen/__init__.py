"""Jaarleveringen ophalen voor één notering."""

import json
import os

from ..brondata import Bronbestand, identificatie
from .eodhd import Eodhd
from .sec import Sec


def haal_jaarcijfers(code: str) -> dict[str, Bronbestand]:
    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).jaarcijfers(code)
    if antwoord.inhoud is None:
        raise ValueError("EODHD kon geen jaarcijfers leveren.")
    bestanden = {"EODHD": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}
    try:
        cik = identificatie(json.loads(antwoord.inhoud)).sec_nummer
    except ValueError:
        raise ValueError("Ongeldige levering.") from None
    if cik:
        sec = Sec(os.getenv("SEC_CONTACT", "")).cijfers(cik)
        if sec.inhoud is None:
            raise ValueError(sec.fout or "SEC kon geen jaarcijfers leveren.")
        bestanden["SEC"] = Bronbestand(sec.opgehaald_op, sec.inhoud)
    return bestanden
