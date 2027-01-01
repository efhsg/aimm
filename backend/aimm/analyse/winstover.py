"""Wat van de winst voor de aandeelhouders van de moedermaatschappij overbleef na dividend en inkoop, tegenover het extra kapitaal dat de
groei in de koers vraagt als het kapitaal even hard groeit.

Elk bedrag is een paar (laagst, hoogst); None is een kant zonder grens. Een betaling is nooit negatief en open is geen nul. Winst, dividend en
inkoop zijn elk jaar van de hele groep, dus alle jaren gaan over dezelfde activiteiten. De vereiste groei is die van de kaart Vereiste groei.
Rekent met onafgeronde bedragen en kiest geen rendementseis.
"""

from decimal import Decimal

GENOEG, TE_WEINIG, OPEN = "genoeg", "te weinig", "open"
MINIMUM = 2
_SOORTEN = ("dividend", "inkoop")


def winst_over(boekjaren, uitkeringen, kapitaal, regels):
    """`boekjaren`: per boekjaar de winst van Kapitaalallocatie. `uitkeringen`: dividend en inkoop van de getoonde jaren. `kapitaal`: dat zonder
    kas aan het einde van het laatste jaar. `regels`: per kasbedrag de vereiste groei bij elke eis, of de reden waarom zij openblijft."""
    bronnen = {u["jaar"]: boekjaren.get(str(u["jaar"]), {}) for u in uitkeringen}
    jaren = [{"jaar": u["jaar"], **_over(bronnen[u["jaar"]], u)} for u in uitkeringen]
    valuta = bronnen[jaren[-1]["jaar"]].get("valuta") or kapitaal.get("valuta")
    for j in jaren:
        if "over" in j and j["valuta"] != valuta:
            j["andere_valuta"] = f"Andere valuta dan {valuta}."
    gemiddeld = _gemiddeld(jaren)
    return {"valuta": valuta, "jaren": jaren, "gemiddeld": gemiddeld,
            "scenarios": [_scenario(regel, cel, jaren, gemiddeld, kapitaal, valuta) for regel in regels for cel in regel.get("cijfers") or (regel["open"],)]}


def _betaald(deel):
    """Hoeveel zeker en hoeveel hoogstens is betaald. Rust het dividend op de aanname over de beginschuld, dan kan zoveel ervan naar de
    minderheid zijn gegaan."""
    if "waarde" not in deel:
        return Decimal(0), None
    bedrag = Decimal(deel["waarde"])
    zeker = Decimal(0) if "grens" in deel else max(Decimal(0), bedrag - Decimal(deel.get("aanname", {}).get("beginschuld", 0)))
    return zeker, bedrag


def _over(bron, uitkering):
    winst, betaald = bron.get("moederwinst", {}), [_betaald(uitkering[soort]) for soort in _SOORTEN]
    if "waarde" not in winst:
        return {"reden": winst.get("reden") or "De winst voor aandeelhouders ontbreekt."}
    if any("waarde" in uitkering[soort] for soort in _SOORTEN):
        if uitkering["valuta"] != bron["valuta"]:
            return {"reden": f"De winst staat in {bron['valuta']}, dividend en inkoop in {uitkering['valuta']}."}
        if uitkering["eind"] != bron["eind"]:
            return {"reden": "De winst en de uitkering gaan niet over hetzelfde boekjaar."}
    bedrag, dividend = Decimal(winst["waarde"]), uitkering["dividend"]
    bekend = all(hoogst is not None for _, hoogst in betaald)
    return {"valuta": bron["valuta"], "over": (bedrag - sum(hoogst for _, hoogst in betaald) if bekend else None, bedrag - sum(zeker for zeker, _ in betaald)),
            **({"aanname": betaald[0][1] - betaald[0][0]} if "aanname" in dividend and "grens" not in dividend else {})}


def _vergelijkbaar(j):
    return "over" in j and "andere_valuta" not in j


def _gemiddeld(jaren):
    mee = [j for j in jaren if _vergelijkbaar(j)]
    uit = {"jaren": [j["jaar"] for j in mee], "uitgesloten": {j["jaar"]: j.get("reden") or j["andere_valuta"] for j in jaren if j not in mee}}
    if len(mee) < MINIMUM:
        return {**uit, "reden": f"Een gemiddelde vraagt minstens {MINIMUM} boekjaren met een bedrag of grens."}
    return {**uit, "over": tuple(None if any(j["over"][kant] is None for j in mee) else sum(j["over"][kant] for j in mee) / len(mee) for kant in (0, 1))}


def _gevraagd(groei, kapitaal, valuta):
    """De groei maal het kapitaal. Staat vast dat de groei niet positief is, dan is het bedrag nul, hoe groot het kapitaal ook is."""
    if reden := groei.get("reden") if "waarde" not in groei else kapitaal.get("reden"):
        return {"reden": reden}
    if kapitaal["valuta"] != valuta:
        return {"reden": f"Het kapitaal staat in {kapitaal['valuta']}, de winst in {valuta}."}
    deel, bedrag = Decimal(groei["waarde"]) / 100, Decimal(kapitaal["waarde"])
    laagst, hoogst = (None if groei.get("grens") == grens else max(Decimal(0), deel) for grens in ("hoogstens", "minstens"))
    if hoogst == 0:
        return {"bedrag": (Decimal(0), Decimal(0))}
    if bedrag <= 0:
        return {"reden": "Het kapitaal zonder kas is niet positief."}
    return {"bedrag": ((laagst or 0) * bedrag, None if hoogst is None or "grens" in kapitaal else hoogst * bedrag)}


def _oordeel(over, bedrag):
    """Genoeg of te weinig alleen als geen grens dat kan omkeren."""
    (minst, meest), (laagst, hoogst) = over, bedrag
    return GENOEG if minst is not None and hoogst is not None and minst >= hoogst else TE_WEINIG if meest < laagst else OPEN


def _scenario(regel, groei, jaren, gemiddeld, kapitaal, valuta):
    """Eén rendementseis op één kasbedrag: wat de groei vraagt, het oordeel per jaar en over het gemiddelde, en het verschil dat het draagt."""
    uit = {"regel": regel, "groei": groei, **(vraagt := _gevraagd(groei, kapitaal, valuta))}
    if "reden" in vraagt:
        return uit
    bedrag = vraagt["bedrag"]
    uit["oordelen"] = {j["jaar"]: _oordeel(j["over"], bedrag) if _vergelijkbaar(j) else OPEN for j in jaren}
    if "reden" in gemiddeld:
        return {**uit, "verschil": {"oordeel": OPEN, "reden": gemiddeld["reden"]}}
    over = gemiddeld["over"]
    if (oordeel := _oordeel(over, bedrag)) == OPEN:
        return {**uit, "verschil": {"oordeel": OPEN}}
    # Genoeg rust op het laagste wat overbleef en het hoogste wat de groei vraagt, te weinig op het omgekeerde.
    kant = 0 if oordeel == GENOEG else 1
    delen = (over[kant], -bedrag[1 - kant])
    return {**uit, "verschil": {"oordeel": oordeel, "saldo": sum(delen), "delen": delen, "grens": over[0] != over[1] or bedrag[0] != bedrag[1]}}
