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
    """De limieten die nu gelden, de verst gebruikte eerst. Zijn zij allemaal opnieuw begonnen, dan staan ze er zonder percentage."""
    nu, lijst = time.time(), [{"duur": int(duur), **stand} for duur, stand in (limieten or {}).items()]
    # Meldt de dienst geen tijdstip, dan is de limiet na haar eigen duur zeker opnieuw begonnen.
    geldig = [stand for stand in lijst if nu < (stand["opnieuw"] or stand["gemeten"] + 60 * stand["duur"])]
    return sorted(geldig, key=lambda stand: -stand["gebruikt"]) or [{**stand, "gebruikt": None} for stand in lijst]
