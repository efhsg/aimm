"""De onbewerkte levering per bron."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Bronbestand:
    opgehaald_op: datetime
    inhoud: bytes
