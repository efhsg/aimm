"""De onbewerkte levering per bron."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Bronbestand:
    opgehaald_op: datetime
    inhoud: bytes


@dataclass(frozen=True)
class Levering:
    """Een opgeslagen levering en het verzoek waarvoor zij is opgehaald. Zij wijzigt niet meer."""
    onderneming: str
    isin: str | None
    code: str | None
    bestanden: dict[str, Bronbestand]
