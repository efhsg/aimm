"""ESEF: de onderneming bij een ISIN (GLEIF of ESMA) en haar jaarverslagen (filings.xbrl.org)."""

import json
import re
from datetime import date, datetime
from urllib.parse import quote, urlencode

from ..brondata import Bronbestand
from aimm.koppelingen.web import Antwoord, haal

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


def _verslagen(lijst):
    regels = lijst["data"]
    if lijst.get("links", {}).get("next") or lijst.get("meta", {}).get("count", len(regels)) != len(regels):
        raise ValueError("Het ESEF-register is onvolledig.")
    perioden = [(date.fromisoformat(r["attributes"]["period_end"]), r["attributes"]) for r in regels]
    laatste = max((eind for eind, _ in perioden), default=None)
    uniek = {}
    for eind, p in perioden:
        if round((laatste - eind).days / 365.25) > 4:
            continue
        # Landen kunnen precies hetzelfde pakket indienen. Bewaar de nieuwste
        # gedateerde vermelding, zodat een latere import geen herziening lijkt.
        datum = datetime.fromisoformat(p.get("published") or p["date_added"])
        volgorde = (bool(p.get("published")), datum, p["fxo_id"])
        sleutel = (eind, p.get("sha256") or p["json_url"])
        if sleutel not in uniek or volgorde > uniek[sleutel][0]:
            uniek[sleutel] = volgorde, p
    return [p for _, p in uniek.values()]


def levering(lei):
    """Bewaar register, feiten en rapportpakketten samen."""
    register = jaarverslagen(lei)
    if register.inhoud is None:
        raise ValueError(register.fout or "ESEF-register niet bereikbaar.")
    bestanden = {"ESEF-register": Bronbestand(register.opgehaald_op, register.inhoud)}
    try:
        for p in _verslagen(json.loads(register.inhoud)):
            paden = [p["json_url"]]
            if p.get("package_url"):
                paden.append(p["package_url"])
            for pad in paden:
                if not pad or not pad.startswith(f"/{lei}/") or ".." in pad:
                    raise ValueError("ESEF-bestand ontbreekt of hoort bij een andere onderneming.")
                if pad in bestanden:
                    continue
                antwoord = jaarverslag(pad)
                if antwoord.inhoud is None:
                    raise ValueError(antwoord.fout or "ESEF-jaarverslag ontbreekt.")
                bestanden[pad] = Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
    return bestanden
