"""Modelkeuze en normalisatie van de lokaal bewaarde bronbestanden."""

import json
import re
from dataclasses import replace

from ..brondata import Bronbestand
from .identificatie import Identificatie, identificatie, sec_bron
from . import banken, ondernemingen, sec_xbrl, verzekeraars


def identiteit(bestanden: dict[str, Bronbestand], isin=None, code=None):
    try:
        eodhd = json.loads(bestanden["EODHD"].inhoud)
        kenmerken = identificatie(eodhd, isin, code)
    except (KeyError, ValueError):
        return Identificatie("", None, "Ongeldige bronidentificatie voor dit aandeel.")
    if "SEC" in bestanden and not kenmerken.fout:
        try:
            sec_bron(bestanden["SEC"], kenmerken.cik)
        except ValueError as fout:
            return Identificatie(kenmerken.groep, None, str(fout))
    if "GLEIF" in bestanden and not kenmerken.fout:
        try:
            records = json.loads(bestanden["GLEIF"].inhoud)["data"]
            if records:
                record, = records
                lei = record["id"]
                if record["attributes"]["lei"] != lei:
                    raise ValueError
            elif "FIRDS" in bestanden:
                algemeen = eodhd["General"]
                isin = isin or algemeen.get("ISIN") or algemeen.get("Isin")
                resultaat = json.loads(bestanden["FIRDS"].inhoud)["response"]
                regels = resultaat["docs"]
                if resultaat["numFound"] != len(regels) or any(r["isin"] != isin for r in regels):
                    raise ValueError
                nummers = {r["lei"] for r in regels if r.get("lei")}
                if not nummers:
                    return kenmerken
                lei, = nummers
            else:
                return kenmerken
            if not re.fullmatch("[A-Z0-9]{20}", lei):
                raise ValueError
            return replace(kenmerken, lei=lei)
        except (KeyError, TypeError, ValueError, AttributeError):
            return Identificatie(kenmerken.groep, None, "Geen eenduidige LEI bij dit ISIN.")
    return kenmerken


def identificatiebronnen(kenmerken, isin):
    if not kenmerken.fout and not isin.startswith("US"):
        return {"GLEIF": isin}
    return {}


def aanvullende_bronnen(kenmerken):
    if kenmerken.fout or not kenmerken.model:
        return {}
    if kenmerken.lei:
        return {"ESEF": kenmerken.lei}
    return {"SEC": kenmerken.cik} if kenmerken.cik else {}


def bijlagen(kenmerken, bestanden):
    if "SEC" not in bestanden:
        return {}
    bron = sec_bron(bestanden["SEC"], kenmerken.cik)
    dossiers = sec_xbrl.dossiers(bron["facts"].get("us-gaap", {}), kenmerken.model == "onderneming")
    return {"SEC-bijlagen": (kenmerken.cik, dossiers)} if dossiers else {}


PUBLICATIEKEUZE = 58


def verouderd(reeks):
    return not reeks or reeks.get("publicatiekeuze") != PUBLICATIEKEUZE


def normaliseer(bestanden: dict[str, Bronbestand], sleutel=None, kenmerken=None) -> dict:
    return {**_normaliseer(bestanden, sleutel, kenmerken), "publicatiekeuze": PUBLICATIEKEUZE}


def _normaliseer(bestanden, sleutel, kenmerken):
    kenmerken = kenmerken or identiteit(bestanden)
    if kenmerken.fout or (sleutel and kenmerken.onderneming and kenmerken.onderneming != sleutel):
        return {"model": None, "jaren": [], "bron": " en ".join(sorted(bestanden)) + " (identificatie)",
                "opgehaald_op": max(b.opgehaald_op for b in bestanden.values()).isoformat(),
                "reden": kenmerken.fout or "De noteringen vermelden verschillende ondernemingen. De jaarcijfers zijn onzeker."}
    if not kenmerken.model:
        return {"model": None, "jaren": [], "bron": "EODHD (alleen identificatie)",
                "opgehaald_op": bestanden["EODHD"].opgehaald_op.isoformat(),
                "reden": f"Geen passend rekenmodel voor deze bedrijfsgroep ({kenmerken.groep or 'onzeker'})."}
    if kenmerken.model == "verzekeraar":
        return verzekeraars.normaliseer(kenmerken, bestanden)
    if kenmerken.model == "bank":
        return banken.normaliseer(kenmerken, bestanden)
    return ondernemingen.normaliseer(kenmerken, bestanden)


def onderneming(isin, identificaties):
    """Een ISIN zonder eenduidige identificatie krijgt een eigen, geïsoleerde reeks."""
    sleutels = {i.onderneming for i in identificaties if i.onderneming}
    if len(sleutels) == 1:
        return sleutels.pop()
    return f"ISIN:{isin}"


def koppelingen(isin, kenmerken):
    sleutel = onderneming(isin, kenmerken.values())
    bevestigd = {code: i for code, i in kenmerken.items() if i.onderneming == sleutel}
    return sleutel, bevestigd or kenmerken


def controleer_koppeling(vorige, nieuwe, kenmerken):
    # Een bestaande CIK-registratie mag alleen bij bevestiging naar de LEI overgaan.
    if (not kenmerken.fout and kenmerken.lei and kenmerken.cik
            and vorige == f"CIK:{kenmerken.cik}" and nieuwe == f"LEI:{kenmerken.lei}"):
        return
    if vorige and vorige.startswith(("CIK:", "LEI:")) and vorige != nieuwe:
        raise ValueError(kenmerken.fout or "De bron bevestigt de eerder vastgestelde onderneming niet.")
