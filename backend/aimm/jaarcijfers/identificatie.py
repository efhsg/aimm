"""Bedrijfsgroep en bronidentificatie uit de opgeslagen leveringen."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal


def cik(waarde):
    tekst = str(waarde).strip()
    if re.fullmatch(r"[0-9]{1,10}", tekst):
        return int(tekst) or None


@dataclass(frozen=True)
class Identificatie:
    groep: str
    cik: int | None
    fout: str | None = None

    @property
    def bank(self):
        return self.groep == "Banks"

    @property
    def onderneming(self):
        return f"CIK:{self.cik}" if self.cik else None


def identificatie(bron, isin=None) -> Identificatie:
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")
    algemeen = bron.get("General")
    if not isinstance(algemeen, dict):
        return Identificatie("", None)
    groep = algemeen.get("GicGroup")
    groep = groep.strip() if isinstance(groep, str) else ""
    nummers = {str(algemeen[k]).strip().upper() for k in ("ISIN", "Isin") if algemeen.get(k)}
    if isin and nummers != {isin}:
        return Identificatie(groep, None, "Het ISIN ontbreekt of wijkt af bij EODHD.")
    return Identificatie(groep, cik(algemeen.get("CIK")))


def sec_bron(sec, verwacht):
    try:
        bron = json.loads(sec.inhoud, parse_float=Decimal)
        if verwacht and cik(bron.get("cik")) == verwacht:
            return bron
    except (ValueError, AttributeError):
        pass
    raise ValueError("De SEC-identificatie ontbreekt of wijkt af van EODHD.")
