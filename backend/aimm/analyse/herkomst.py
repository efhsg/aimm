"""De herkomst van een eigen uitkomst: de formule en waar de herkomst van elke invoer staat.

Een pad wijst in dezelfde jaarrij naar het onderdeel met de herkomst; het laatste deel is de
sleutel binnen `herkomst`. Zo verwijst `("eind", "activa")` naar `rij["eind"]["herkomst"]["activa"]`.
Een pad kan ook naar een cijfer (`cijfer.py`) met een eigen herkomst wijzen. Bij een reeks wijst het naar een andere
reeks van dezelfde kaart; daar telt het punt van dezelfde dag of het punt dat dan geldt. `jaar` noemt de jaarrij als dat niet dezelfde is.
Bij een `saldo` heeft elke invoer een `teken`: samen tellen zij op tot de uitkomst. Bij teken 0 telt het bedrag niet mee.
De herkomst van de jaarcijfers gaat ongewijzigd mee.

`stappen`: de berekening uitgeschreven met haar bedragen, een regel per stap. `bronnen`: wie een gegeven leverde en wanneer (`bron`).
Bij een reeks staan de bronnen eenmaal bij de reeks.
"""


def formule(tekst, *invoer):
    return {"formule": tekst, "invoer": [{"naam": naam, "pad": list(pad), **({"jaar": jaar[0]} if jaar else {})} for naam, pad, *jaar in invoer]}


def saldo(tekst, *invoer):
    """Een formule die alleen optelt en aftrekt: naam, pad en teken per invoer."""
    delen = formule(tekst, *((naam, pad) for naam, pad, _ in invoer))
    return {**delen, "invoer": [{**deel, "teken": teken} for deel, (_, _, teken) in zip(delen["invoer"], invoer)]}


def met(deel, **uitkomsten):
    """Een kopie van `deel` met de herkomst van deze uitkomsten erbij; de bestaande blijft ongewijzigd."""
    return {**deel, "herkomst": {**deel.get("herkomst", {}), **uitkomsten}}


def bron(naam, *regels, kop=None, opgehaald_op=None):
    """Eén bron: `naam` en `opgehaald_op` om op te zoeken, `regels` om te lezen. In een regel staat technische tekst tussen `; een regel met
    een `link` is een paar (tekst, link, linktekst)."""
    return {"naam": naam, **({"kop": kop} if kop else {}), **({"opgehaald_op": opgehaald_op} if opgehaald_op else {}),
            "regels": [r if isinstance(r, str) else dict(zip(("tekst", "link", "linktekst"), r)) for r in regels]}
