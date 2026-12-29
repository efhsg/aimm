"""Duiding: het gesprek met een AI-specialist over opgeslagen cijfers.

Deze module stelt de opdracht op en voert de beurt uit met de dienst die de belegger kiest. Ze krijgt de cijfers als tekst van de
applicatie, die alles via Opslag leest en bewaart. Ze kent geen database, broncache of andere module.
"""

from .claude import Claude
from .codex import Codex
from .opdracht import SCHEMAVERSIE, Opdracht, standaarddenktijd, stel_op
from .programma import Antwoord, Gestopt, Mislukt
from .verwijzing import aangewezen
from .vraag import Bronnen, Opdrachtfout, geciteerd

__all__ = ["DIENSTEN", "SCHEMAVERSIE", "Antwoord", "Bronnen", "Opdracht", "Opdrachtfout", "aangewezen", "geciteerd", "modellen", "standaarddenktijd", "stel_op", "voer_uit"]

_DIENSTEN = {dienst.naam: dienst for dienst in (Codex, Claude)}
DIENSTEN = tuple(_DIENSTEN)  # in de volgorde van de keuze; de eerste geldt zolang de belegger er geen koos


def modellen(dienst):
    """(lijst, fout): de modellen van dit abonnement met hun denktijden, of waarom die er nu niet zijn."""
    try:
        with _DIENSTEN[dienst]() as programma:
            return programma.modellen(), None
    except Mislukt as fout:
        return None, str(fout)


def voer_uit(dienst, tekst, sessie, model, denktijd, begonnen, omgeleid, deel, geraadpleegd):
    """Stuur `tekst` in de sessie, of in een nieuwe als `sessie` None is, naar `model`, of naar het standaardmodel van de dienst als dat None is.

    `begonnen(sessie, model, denktijd)` meldt zodra de dienst de beurt aanneemt de sessie en wat AIMM vroeg. `omgeleid(model)` meldt het
    model dat volgens de dienst in plaats daarvan antwoordt. `deel(tekst)` krijgt elke fractie van een
    seconde de nieuwe tekst, ook als die leeg is, en geeft False als de beurt moet stoppen. `geraadpleegd(stand)` krijgt bij het begin en na
    elke stap op het web alles wat tot dan is gezocht en geopend."""
    try:
        with _DIENSTEN[dienst](deel, geraadpleegd) as programma:
            return programma.beurt(tekst, sessie, model, denktijd or standaarddenktijd(), begonnen, omgeleid)
    except Gestopt:
        return Antwoord("gestopt")
    except Mislukt as fout:
        return Antwoord("mislukt", str(fout), sessie_verloren=fout.sessie_verloren)
