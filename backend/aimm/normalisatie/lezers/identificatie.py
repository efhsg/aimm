"""Identificatie: EODHD, GLEIF en FIRDS, de nummers CIK, ISIN en LEI, en de noteringscode."""

import json
import re
from typing import NamedTuple


def cik(waarde):
    """Een CIK van één tot tien cijfers, of None."""
    tekst = str(waarde).strip()
    if re.fullmatch(r"[0-9]{1,10}", tekst):
        return int(tekst) or None


def lei(waarde):
    """Een LEI van twintig hoofdletters of cijfers; anders ValueError."""
    if not isinstance(waarde, str) or not re.fullmatch("[A-Z0-9]{20}", waarde):
        raise ValueError("Ongeldig LEI.")
    return waarde


def isin(waarde):
    """Een ISIN zoals EODHD het vermeldt, zonder witruimte en in hoofdletters."""
    return str(waarde).strip().upper()


def land(isin):
    """De landcode waarmee een ISIN begint."""
    return isin[:2]


def noteringscode(code):
    """De code zonder beursachtervoegsel: `AAPL` uit `AAPL.US`."""
    return code.rsplit(".", 1)[0]


def sleutelsoort(tekst):
    """De soort van een opgeslagen AIMM-sleutel: `CIK` uit `CIK:320193`; leeg zonder soort."""
    soort, scheiding, _ = tekst.partition(":")
    return soort if scheiding else ""


class Eodhd(NamedTuple):
    """De algemene kenmerken van een aandeel bij EODHD."""
    groep: str
    sector: object
    industrie: object
    isins: frozenset
    isin: object          # het eerste vermelde ISIN zoals EODHD het levert
    hoofdticker: object
    code: object
    cik: int | None


def eodhd(inhoud):
    """De algemene kenmerken, of None als EODHD ze niet levert. ValueError bij een ongeldige levering."""
    bron = json.loads(inhoud)
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")
    algemeen = bron.get("General")
    if not isinstance(algemeen, dict):
        return None
    groep = algemeen.get("GicGroup")
    nummers = {isin(algemeen[k]) for k in ("ISIN", "Isin") if algemeen.get(k) is not None}
    nummers.discard("")
    return Eodhd(groep.strip() if isinstance(groep, str) else "", algemeen.get("GicSector"),
                 algemeen.get("GicIndustry"), frozenset(nummers), algemeen.get("ISIN") or algemeen.get("Isin"),
                 algemeen.get("PrimaryTicker"), algemeen.get("Code"), cik(algemeen.get("CIK")))


def gleif(inhoud):
    """Het LEI van elk GLEIF-record. ValueError als een record zijn eigen LEI niet bevestigt."""
    nummers = []
    records = json.loads(inhoud)["data"]
    for record in records or ():
        if record["attributes"]["lei"] != record["id"]:
            raise ValueError("Het GLEIF-record bevestigt zijn LEI niet.")
        nummers.append(lei(record["id"]))
    return nummers


def firds(inhoud):
    """Per FIRDS-regel het ISIN en het LEI, of None zonder LEI. ValueError als het aantal regels niet klopt."""
    resultaat = json.loads(inhoud)["response"]
    regels = resultaat["docs"]
    if resultaat["numFound"] != len(regels):
        raise ValueError("Onvolledige FIRDS-levering.")
    return [(r["isin"], lei(r["lei"]) if r.get("lei") else None) for r in regels]
