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


def kies(deel, velden):
    """Alleen de genoemde velden van opgeslagen gegevens, ook binnen lijsten; None neemt een veld in zijn geheel mee. Rekent niet en
    keurt niets: wat ontbreekt of een andere vorm heeft, blijft zo. Een gebrek raakt daardoor alleen wie dat veld leest."""
    if velden is None or not isinstance(deel, dict | list):
        return deel
    if isinstance(deel, list):
        return [kies(d, velden) for d in deel]
    return {k: kies(deel[k], onder) for k, onder in velden.items() if k in deel}


@dataclass(frozen=True)
class Bronstand:
    """Een bewaard bestand zonder zijn inhoud: wanneer het is opgehaald en de kern die Normalisatie eruit bewaarde.
    `lees` haalt de inhoud alsnog op voor een regel die meer nodig heeft dan de kern."""
    opgehaald_op: datetime
    kern: list | None
    lees: Callable[[], bytes]

    @cached_property
    def inhoud(self) -> bytes:
        return self.lees()


# Het bestand waarmee EODHD de notering koppelt; elke levering heeft er één. `EODHD` is het Fundamentals-bestand van een oudere levering.
KOPPELING = ("EODHD-koppeling", "EODHD")
# De bestanden die een notering aan een onderneming koppelen, met de indeling van die onderneming.
IDENTIFICATIE = (*KOPPELING, "EODHD-zoeken", "FinanceDatabase", "FinanceDatabase eerder", "EODHD eerder", "GLEIF", "FIRDS")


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
