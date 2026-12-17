"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

import json
from decimal import Decimal

from ..brondata import Bronbestand
from .identificatie import identificatie
from . import banken, ondernemingen


def _bank(identiteit):
    return identiteit.groep == "Banks"


def aanvullende_bronnen(bestanden: dict[str, Bronbestand]) -> dict[str, int | str]:
    try:
        identiteit = identificatie(json.loads(bestanden["EODHD"].inhoud))
    except ValueError:
        raise ValueError("Ongeldige levering.") from None
    return {"SEC": identiteit.cik} if _bank(identiteit) and identiteit.cik else {}


def normaliseer(bestanden: dict[str, Bronbestand]) -> dict:
    levering = bestanden["EODHD"]
    bron = json.loads(levering.inhoud, parse_float=Decimal)
    identiteit = identificatie(bron)
    if _bank(identiteit):
        return banken.normaliseer(identiteit.cik, bestanden)
    groep = identiteit.groep
    if groep == "Insurance":
        reeks = {"reden": "Het model geldt niet voor verzekeraars.", "jaren": []}
    else:
        reden = None if groep else "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."
        reeks = ondernemingen.normaliseer(bron, levering.opgehaald_op.date(), reden)
    return {**reeks, "model": "onderneming" if not reeks["reden"] else None,
            "bron": "EODHD", "opgehaald_op": levering.opgehaald_op.isoformat(),
            "toelichting": "Niet getoetst aan het jaarverslag.",
            "waarschuwing": ("EODHD kan jaren verschillend bepalen en eenmalige posten tellen mee. "
                             "De trend kan zelfs omgekeerd zijn.") if reeks["jaren"] else None}
