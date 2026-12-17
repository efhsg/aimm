"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

import json

from ..brondata import Bronbestand
from .identificatie import identificatie
from . import banken, ondernemingen


def identiteit(bestanden: dict[str, Bronbestand], isin=None):
    try:
        bron = json.loads(bestanden["EODHD"].inhoud)
        return identificatie(bron, isin)
    except (KeyError, ValueError):
        raise ValueError("Ongeldige bronidentificatie voor dit aandeel.") from None


def aanvullende_bronnen(kenmerken):
    if kenmerken.bank and kenmerken.cik:
        return {"SEC": kenmerken.cik}
    return {}


def normaliseer(bestanden: dict[str, Bronbestand], sleutel=None) -> dict:
    kenmerken = identiteit(bestanden)
    if sleutel and kenmerken.onderneming and kenmerken.onderneming != sleutel:
        return {"model": None, "jaren": [], "bron": "EODHD (identificatie)",
                "opgehaald_op": bestanden["EODHD"].opgehaald_op.isoformat(),
                "reden": "De noteringen vermelden verschillende ondernemingen. De jaarcijfers zijn onzeker."}
    if kenmerken.bank:
        return banken.normaliseer(kenmerken.cik, bestanden)
    return ondernemingen.normaliseer(kenmerken.groep, bestanden["EODHD"])


def onderneming(isin, identificaties):
    """Een ISIN zonder eenduidige CIK krijgt een eigen, geïsoleerde reeks."""
    sleutels = {i.onderneming for i in identificaties if i.onderneming}
    if len(sleutels) == 1:
        return sleutels.pop()
    return f"ISIN:{isin}"


def controleer_koppeling(vorige, nieuwe):
    if vorige and vorige.startswith("CIK:") and vorige != nieuwe:
        raise ValueError("De bron bevestigt de eerder vastgestelde onderneming niet.")
