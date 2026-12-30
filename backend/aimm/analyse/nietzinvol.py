"""Een verhouding die vaststaat maar niets zegt, omdat haar noemer nul of negatief is. Dat is geen ontbrekend cijfer: het bedrag is bekend."""

NIET_ZINVOL = "niet zinvol"


def niet_zinvol(verhouding, noemer, bedrag):
    """De uitkomst zonder waarde. `reden` noemt de noemer met zijn jaar of dag en zijn bedrag met eenheid."""
    return {"reden": f"{noemer} is {bedrag}. {verhouding} is dan {NIET_ZINVOL}.", "niet_zinvol": True}


def woorden(uitkomst):
    """Wat er op de plaats van het getal staat, of None als er een getal is of de uitkomst open is."""
    return NIET_ZINVOL if uitkomst.get("niet_zinvol") else None
