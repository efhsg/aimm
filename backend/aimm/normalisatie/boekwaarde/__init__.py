"""Het eigen vermogen en de winst die aan de gewone aandeelhouders van een bank of verzekeraar toekomen.

Hier staat de publieke aanroep. Elke bron heeft een strategie in `strategieen/` die haar feiten kiest en uitlegt. Zij legt die
als `Verslag` voor aan `opbouw`, dat voor elke bron op dezelfde manier de aansluiting en de grens bepaalt.
"""

from .opbouw import openstaand
from .strategieen.esef import esef, esef_verzameling
from .strategieen.sec import dossiers, sec

__all__ = ["begrens", "dossiers", "esef", "esef_verzameling", "sec"]


def begrens(boekwaarde, onbereikbaar):
    """Een nieuwer jaarverslag dat niet op te halen was, laat de laatste jaarbalans open."""
    nieuwer = next((b for b in onbereikbaar if b["soort"] == "jaarverslag" and b["eind"] > boekwaarde["eind"]), None)
    return openstaand(nieuwer["eind"], f"Het jaarverslag over {nieuwer['boekjaar']} is gepubliceerd, maar was niet op te halen.") if nieuwer else boekwaarde
