"""Bedrijfsgroep en bronidentificatie uit de opgeslagen leveringen."""

import re
from dataclasses import dataclass


def cik(waarde):
    tekst = str(waarde).strip()
    if re.fullmatch(r"[0-9]{1,10}", tekst):
        return int(tekst) or None


@dataclass(frozen=True)
class Identificatie:
    groep: str
    cik: int | None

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
    bron_isin = algemeen.get("ISIN") or algemeen.get("Isin")
    if isin and bron_isin and str(bron_isin).strip().upper() != isin:
        raise ValueError("Afwijkend ISIN.")
    groep = algemeen.get("GicGroup")
    return Identificatie(groep.strip() if isinstance(groep, str) else "", cik(algemeen.get("CIK")))
