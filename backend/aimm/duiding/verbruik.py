"""Hoeveel van het abonnement en van het geheugen van een gesprek is gebruikt, voor elke dienst in dezelfde vorm.

AIMM kent alleen wat de dienst zelf meldt. Een limiet staat onder haar duur in minuten; zonder bekende duur telt zij niet mee.
"""

import time


def limiet(gebruikt, opnieuw):
    """`gebruikt` in hele procenten, `opnieuw` als tijdstip in seconden waarop zij opnieuw begint, met het moment van deze melding."""
    return {"gebruikt": round(gebruikt), "opnieuw": opnieuw if opnieuw is None else int(opnieuw), "gemeten": int(time.time())}


def context(gebruikt, ruimte):
    """Het deel van het geheugen dat de laatste stap van een beurt gebruikte, of None als de dienst dat niet meldt."""
    return {"deel": round(100 * gebruikt / ruimte), "gebruikt": int(gebruikt), "ruimte": int(ruimte)} if gebruikt is not None and ruimte else None


def geldend(limieten):
    """Welke limieten nu gelden en na elk later moment waarop er een vervalt, oplopend in de tijd: `vanaf` in seconden met de `limieten`, de verst
    gebruikte eerst. Zijn zij allemaal opnieuw begonnen, dan staan ze er zonder percentage. Zo volstaat voor wie ze toont de klok."""
    nu, lijst = time.time(), [{"duur": int(duur), **stand} for duur, stand in (limieten or {}).items()]

    def vervalt(stand):
        # Meldt de dienst geen tijdstip, dan is de limiet na haar eigen duur zeker opnieuw begonnen.
        return stand["opnieuw"] or stand["gemeten"] + 60 * stand["duur"]

    def op(moment):
        geldig = [stand for stand in lijst if moment < vervalt(stand)]
        return sorted(geldig, key=lambda stand: -stand["gebruikt"]) or [{**stand, "gebruikt": None} for stand in lijst]

    return [{"vanaf": int(moment), "limieten": op(moment)} for moment in (nu, *sorted({vervalt(stand) for stand in lijst if vervalt(stand) > nu}))]
