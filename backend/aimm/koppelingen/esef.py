"""ESEF: de onderneming bij een ISIN (GLEIF) en haar jaarverslagen (filings.xbrl.org)."""

import json
from urllib.parse import quote, urlencode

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
