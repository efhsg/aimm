"""ESEF: de onderneming bij een ISIN (GLEIF of ESMA) en haar jaarverslagen (filings.xbrl.org)."""

import json
import re
from urllib.parse import quote, urlencode

from ..brondata import Bronbestand
from aimm.ophalen.web import Antwoord, haal

_GLEIF = "https://api.gleif.org/api/v1/lei-records"
_FIRDS = "https://registers.esma.europa.eu/solr/esma_registers_firds/select"
_REGISTER = "https://filings.xbrl.org"


def onderneming(isin: str) -> Antwoord:
    """De LEI-registratie bij dit ISIN."""
    return haal(f"{_GLEIF}?{urlencode({'filter[isin]': isin})}", "GLEIF")


def identificatie(isin):
    antwoord = onderneming(isin)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "GLEIF kon geen gegevens leveren.")
    bestanden = {"GLEIF": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}
    # Niet alle nationale ISIN-registers leveren de koppeling aan GLEIF.
    if json.loads(antwoord.inhoud).get("data") == [] and re.fullmatch("[A-Z0-9]{12}", isin):
        query = urlencode({"q": f"isin:{isin} AND latest_received_flag:1", "fl": "isin,lei",
                           "rows": 500, "wt": "json"}, quote_via=quote)
        firds = haal(f"{_FIRDS}?{query}", "ESMA FIRDS")
        if firds.inhoud is None:
            raise ValueError(firds.fout or "FIRDS kon geen gegevens leveren.")
        bestanden["FIRDS"] = Bronbestand(firds.opgehaald_op, firds.inhoud)
    return bestanden


def jaarverslagen(lei: str) -> Antwoord:
    """De lijst van ingediende verslagen; elk item noemt zijn bestand in `json_url`."""
    filter_ = json.dumps([{"name": "entity.identifier", "op": "eq", "val": lei}])
    query = urlencode({"filter": filter_, "page[size]": "200"}, quote_via=quote)
    return haal(f"{_REGISTER}/api/filings?{query}", "ESEF-register")


def jaarverslag(json_url: str) -> Antwoord:
    """Feitenbestand of bijbehorend rapportpakket."""
    if not json_url.startswith("/"):
        raise ValueError("verwacht een pad binnen het ESEF-register")
    return haal(f"{_REGISTER}{json_url}", "ESEF-register")


def register(lei):
    """Alleen de lijst van ingediende verslagen; zij bepaalt of ESEF de publicatie levert."""
    antwoord = jaarverslagen(lei)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "ESEF-register niet bereikbaar.")
    return {"ESEF-register": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}


def levering(lei):
    """Lever het register en de bestanden één voor één, identieke pakketten eenmaal."""
    verslagen = jaarverslagen(lei)
    if verslagen.inhoud is None:
        raise ValueError(verslagen.fout or "ESEF-register niet bereikbaar.")
    yield "ESEF-register", Bronbestand(verslagen.opgehaald_op, verslagen.inhoud)
    bestanden = {"ESEF-register"}
    try:
        lijst = json.loads(verslagen.inhoud)
        regels = lijst["data"]
        if lijst.get("links", {}).get("next") or lijst.get("meta", {}).get("count", len(regels)) != len(regels):
            raise ValueError("Het ESEF-register is onvolledig.")
        ontvangen = set()
        for regel in regels:
            p = regel["attributes"]
            sleutel = (p["period_end"], p.get("sha256") or p.get("json_url"))
            if sleutel in ontvangen:
                continue
            paden = [p.get("json_url")]
            if p.get("package_url"):
                paden.append(p["package_url"])
            # Alleen normalisatie weet welke ontbrekende bestanden nodig zijn.
            for pad in paden:
                if not isinstance(pad, str) or not pad.startswith(f"/{lei}/") or ".." in pad:
                    break
                if pad not in bestanden:
                    antwoord = jaarverslag(pad)
                    if antwoord.inhoud is None:
                        break
                    yield pad, Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)
                    bestanden.add(pad)
                    del antwoord
            else:
                ontvangen.add(sleutel)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
