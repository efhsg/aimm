"""De onbewerkte levering per bron."""

from dataclasses import dataclass
from datetime import datetime
from functools import cached_property
from hashlib import sha256


@dataclass(frozen=True)
class Bronbestand:
    opgehaald_op: datetime
    buffer: bytes | memoryview

    @property
    def inhoud(self) -> bytes:
        """Geef alleen voor lezers die bytes vereisen een kopie van een venster."""
        return bytes(self.buffer)

    @cached_property
    def digest(self) -> str:
        """Eén inhoudscontrole per onveranderlijk bestand, ook bij later hergebruik."""
        return sha256(self.buffer).hexdigest()


@dataclass(frozen=True)
class Levering:
    """Een opgeslagen levering en het verzoek waarvoor zij is opgehaald. Zij wijzigt niet meer."""
    onderneming: str
    isin: str | None
    code: str | None
    bestanden: dict[str, Bronbestand]
