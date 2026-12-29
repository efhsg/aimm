"""Duiding: het gesprek met een AI-specialist over opgeslagen cijfers.

Deze module stelt de opdracht op en voert de beurt uit met Codex. Ze krijgt de cijfers als tekst van de applicatie,
die alles via Opslag leest en bewaart. Ze kent geen database, broncache of andere module.
"""

from .codex import Antwoord, modellen, voer_uit
from .opdracht import DIENST, SCHEMAVERSIE, Opdracht, standaarddenktijd, stel_op
from .verwijzing import aangewezen
from .vraag import Bronnen, Opdrachtfout, geciteerd

__all__ = ["DIENST", "SCHEMAVERSIE", "Antwoord", "Bronnen", "Opdracht", "Opdrachtfout", "aangewezen", "geciteerd", "modellen", "standaarddenktijd", "stel_op", "voer_uit"]
