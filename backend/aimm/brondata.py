"""De onbewerkte levering per bron en de identificatie uit EODHD."""

import re
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Bronbestand:
    opgehaald_op: datetime
    inhoud: bytes


def cik(waarde):
    tekst = str(waarde).strip()
    return int(tekst) if re.fullmatch(r"[0-9]{1,10}", tekst) else None


@dataclass(frozen=True)
class Identificatie:
    groep: str
    cik: int | None

    @property
    def bankgroep(self):
        return self.groep == "Banks"

    @property
    def sec_nummer(self):
        return self.cik if self.bankgroep else None


def identificatie(bron) -> Identificatie:
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")
    algemeen = bron.get("General")
    if not isinstance(algemeen, dict):
        return Identificatie("", None)
    groep = algemeen.get("GicGroup")
    return Identificatie(groep.strip() if isinstance(groep, str) else "", cik(algemeen.get("CIK")))
