"""De herkomst van een eigen uitkomst: de formule en waar de herkomst van elke invoer staat.

Een pad wijst in dezelfde jaarrij naar het onderdeel met de herkomst; het laatste deel is de
sleutel binnen `herkomst`. Zo verwijst `("eind", "activa")` naar `rij["eind"]["herkomst"]["activa"]`.
De herkomst van de jaarcijfers gaat ongewijzigd mee.
"""


def formule(tekst, *invoer):
    return {"formule": tekst, "invoer": [{"naam": naam, "pad": list(pad)} for naam, pad in invoer]}


def met(deel, **uitkomsten):
    """Een kopie van `deel` met de herkomst van deze uitkomsten erbij; de bestaande blijft ongewijzigd."""
    return {**deel, "herkomst": {**deel.get("herkomst", {}), **uitkomsten}}
