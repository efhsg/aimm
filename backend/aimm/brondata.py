"""De onbewerkte levering per bron."""

from collections.abc import Callable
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
class Bewaard:
    """Een bronbestand uit een eerdere levering. `lees` geeft het pas op verzoek, gecontroleerd en met zijn eigen
    ophaaltijd, of None als het niet te lezen is."""
    sha256: str
    lees: Callable[[], Bronbestand | None]


# De bestanden die een notering aan een onderneming koppelen.
IDENTIFICATIE = ("EODHD", "GLEIF", "FIRDS")


@dataclass(frozen=True)
class Levering:
    """Een opgeslagen levering en het verzoek waarvoor zij is opgehaald. Zij wijzigt niet meer.

    Leverde de notering alleen een CIK op, dan is `bevestiging` de eerdere levering die de LEI bij die CIK
    bevestigde, met haar eigen verzoek en alleen haar identificatiebestanden."""
    onderneming: str
    isin: str | None
    code: str | None
    bestanden: dict[str, Bronbestand]
    bevestiging: "Levering | None" = None
