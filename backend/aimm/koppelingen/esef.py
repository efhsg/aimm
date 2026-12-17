"""ESEF: de onderneming bij een ISIN (GLEIF) en haar jaarverslagen (filings.xbrl.org)."""

import json
from urllib.parse import quote, urlencode

from ..brondata import Bronbestand
from aimm.koppelingen.web import Antwoord, haal

_GLEIF = "https://api.gleif.org/api/v1/lei-records"
_REGISTER = "https://filings.xbrl.org"


def onderneming(isin: str) -> Antwoord:
    """De LEI-registratie bij dit ISIN."""
    return haal(f"{_GLEIF}?{urlencode({'filter[isin]': isin})}", "GLEIF")


def jaarverslagen(lei: str) -> Antwoord:
    """De lijst van ingediende verslagen; elk item noemt zijn bestand in `json_url`."""
    filter_ = json.dumps([{"name": "entity.identifier", "op": "eq", "val": lei}])
    query = urlencode({"filter": filter_, "page[size]": "200"}, quote_via=quote)
    return haal(f"{_REGISTER}/api/filings?{query}", "ESEF-register")


def jaarverslag(json_url: str) -> Antwoord:
    """Eén volledig verslag (xBRL-JSON), met alle feiten."""
    if not json_url.startswith("/"):
        raise ValueError("verwacht een pad binnen het ESEF-register")
    return haal(f"{_REGISTER}{json_url}", "ESEF-register")


def levering(lei):
    """Bewaar het register en de bijbehorende feitenbestanden samen."""
    register = jaarverslagen(lei)
    if register.inhoud is None:
        raise ValueError(register.fout or "ESEF-register niet bereikbaar.")
    bestanden = {"ESEF-register": Bronbestand(register.opgehaald_op, register.inhoud)}
    try:
        publicaties = [r["attributes"] for r in json.loads(register.inhoud)["data"]]
        perioden = sorted({p["period_end"] for p in publicaties}, reverse=True)[:5]
        for p in publicaties:
            if p["period_end"] not in perioden:
                continue
            pad = p["json_url"]
            if not pad or not pad.startswith(f"/{lei}/"):
                raise ValueError("ESEF-bestand ontbreekt of hoort bij een andere onderneming.")
            antwoord = jaarverslag(pad)
            if antwoord.inhoud is None:
                raise ValueError(antwoord.fout or "ESEF-jaarverslag ontbreekt.")
            bestanden[pad] = Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
    return bestanden
