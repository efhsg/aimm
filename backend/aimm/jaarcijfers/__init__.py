"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

import json

from ..brondata import Bronbestand
from .identificatie import Identificatie, identificatie, sec_bron
from . import banken, ondernemingen


def identiteit(bestanden: dict[str, Bronbestand], isin=None, code=None):
    try:
        kenmerken = identificatie(json.loads(bestanden["EODHD"].inhoud), isin, code)
    except (KeyError, ValueError):
        return Identificatie("", None, "Ongeldige bronidentificatie voor dit aandeel.")
    if "SEC" in bestanden and not kenmerken.fout:
        try:
            sec_bron(bestanden["SEC"], kenmerken.cik)
        except ValueError as fout:
            return Identificatie(kenmerken.groep, None, str(fout))
    return kenmerken


def aanvullende_bronnen(kenmerken):
    if kenmerken.bank and kenmerken.cik:
        return {"SEC": kenmerken.cik}
    return {}


def normaliseer(bestanden: dict[str, Bronbestand], sleutel=None, kenmerken=None) -> dict:
    kenmerken = kenmerken or identiteit(bestanden)
    if kenmerken.fout or (sleutel and kenmerken.onderneming and kenmerken.onderneming != sleutel):
        return {"model": None, "jaren": [], "bron": " en ".join(sorted(bestanden)) + " (identificatie)",
                "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                "reden": kenmerken.fout or "De noteringen vermelden verschillende ondernemingen. De jaarcijfers zijn onzeker."}
    if kenmerken.bank:
        return banken.normaliseer(kenmerken.cik, bestanden)
    return ondernemingen.normaliseer(kenmerken.groep, bestanden["EODHD"])


def onderneming(isin, identificaties):
    """Een ISIN zonder eenduidige CIK krijgt een eigen, geïsoleerde reeks."""
    sleutels = {i.onderneming for i in identificaties if i.onderneming}
    if len(sleutels) == 1:
        return sleutels.pop()
    return f"ISIN:{isin}"


def koppelingen(isin, kenmerken):
    sleutel = onderneming(isin, kenmerken.values())
    bevestigd = {code: i for code, i in kenmerken.items() if i.onderneming == sleutel}
    return sleutel, bevestigd or kenmerken


def controleer_koppeling(vorige, nieuwe, fout=None):
    if vorige and vorige.startswith("CIK:") and vorige != nieuwe:
        raise ValueError(fout or "De bron bevestigt de eerder vastgestelde onderneming niet.")
