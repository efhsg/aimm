"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

import json
from decimal import Decimal

from ..brondata import Bronbestand, identificatie
from . import banken, ondernemingen


def normaliseer(bestanden: dict[str, Bronbestand], *, ververs=False, vorige=None) -> dict:
    reeks = _jaarreeks(bestanden)
    if ververs:
        if reeks["model"] == "bank" and reeks["reden"]:
            raise ValueError(reeks["reden"])
        if vorige and vorige["model"] == "bank" and reeks["model"] != "bank":
            raise ValueError(reeks["reden"] or "De nieuwe levering bevat geen bankcijfers.")
    return reeks


def _jaarreeks(bestanden):
    levering = bestanden["EODHD"]
    bron = json.loads(levering.inhoud, parse_float=Decimal)
    identiteit = identificatie(bron)
    if identiteit.bankgroep:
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
