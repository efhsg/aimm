"""Hoeveel de kas per aandeel blijvend moet groeien om de koers te verklaren, naast de eigen groei van de winst.

Uit beurswaarde = kas × (1 + g) / (r − g) volgt g = (r − y) / (1 + y), met y de kas gedeeld door de beurswaarde. De kas, haar
voorbehouden en de beurswaarde zijn die van het kasrendement. Blijvende groei ligt niet boven de rente op tienjaars staatsleningen.
Rekent met onafgeronde bedragen en kiest geen rendementseis.
"""

from decimal import Decimal

from .vaststelling import rust_op_schatting

EISEN = (7, 8, 9, 10)
# De eis in het rekenvoorbeeld van het deel zonder groei.
VOORBEELD = 8
_OMGEKEERD = {"hoogstens": "minstens", "minstens": "hoogstens"}


def vereiste_groei(kasrendement, rente, koers_winst, winstjaar, eigen):
    """`kasrendement`: dat van de tegel. `rente`: die in de valuta van de kas, of de reden waarom zij ontbreekt.
    `eigen`: de groei van de winst over de laatste boekjaren."""
    uit = {"eisen": list(EISEN), "rente": rente, "eigen": eigen, "zonder_groei": _zonder_groei(koers_winst, winstjaar)}
    if "reden" in kasrendement:
        return {**uit, "reden": kasrendement["reden"]}
    beurswaarde = Decimal(kasrendement["beurswaarde"]) * Decimal(kasrendement["wisselkoers"] or 1)
    grens = Decimal(rente["waarde"]) / 100 if rente and "waarde" in rente else None
    return {**uit, "beurswaarde": str(beurswaarde), "regels": {
        "jaar": _regel({**kasrendement, "jaren": [kasrendement["jaar"]]}, beurswaarde, grens),
        "gemiddeld": _regel(kasrendement["gemiddeld"], beurswaarde, grens)}}


def _groei(kas, beurswaarde, eis):
    rendement = kas / beurswaarde
    return (Decimal(eis) / 100 - rendement) / (1 + rendement)


def _regel(kas, beurswaarde, rente):
    """De vereiste groei op één kasbedrag: per rendementseis het percentage en wat vaststaat tegenover de rente."""
    if "bedrag" not in kas:
        return {"reden": kas["reden"]}
    uit, bedrag = {"jaren": kas["jaren"]}, Decimal(kas["bedrag"])
    if bedrag <= 0:
        return {**uit, "reden": "Zonder positieve kas is geen vereiste groei te berekenen."}
    maat = kas["kasmaat"]
    grens = _OMGEKEERD.get(maat.get("grens"))
    # Ontvangsten buiten de kas verlagen de vereiste groei, over dezelfde jaren als de kas. None: hun omvang is onbekend.
    extra = None if maat["onzeker"] or "ontvangsten" not in maat else Decimal(maat["ontvangsten"]) / len(kas["jaren"])
    cellen = []
    for eis in EISEN:
        groei = _groei(bedrag, beurswaarde, eis)
        laagst = _groei(bedrag + extra, beurswaarde, eis) if extra is not None else None
        toets = _toets(groei, laagst, rente, grens, bool(maat["voor"]))
        cellen.append({"eis": eis, "waarde": str(groei * 100), **({"met_ontvangsten": str(laagst * 100)} if extra else {}),
                       **({"toets": toets} if toets else {})})
    return {**uit, **({"grens": grens} if grens else {}), **({"geschat": True} if rust_op_schatting(kas) else {}), **({"ontvangsten_per_jaar": str(extra)} if extra else {}), "cellen": cellen}


def _toets(groei, laagst, rente, grens, voor_betaling):
    """`meer`: de vereiste groei ligt aantoonbaar boven de rente. `onzeker`: met mogelijke ontvangsten kan dat wegvallen.
    `niet_uitgesloten`: wat ontbreekt, kan haar er alsnog boven brengen of er is alleen een bovengrens. None: geen van deze."""
    if rente is None:
        return None
    if groei > rente:
        if grens == "hoogstens":
            return "niet_uitgesloten"
        return "meer" if laagst is not None and laagst > rente else "onzeker"
    return "niet_uitgesloten" if grens == "minstens" or voor_betaling else None


def _zonder_groei(koers_winst, winstjaar):
    """Welk deel van de koers de winst verklaart als zij gelijk blijft, bij de rendementseis van het rekenvoorbeeld."""
    uit = {"eis": VOORBEELD, "jaar": winstjaar}
    if "waarde" not in koers_winst:
        return {**uit, "reden": koers_winst["reden"]}
    return {**uit, "waarde": str(10000 / (Decimal(koers_winst["waarde"]) * VOORBEELD)), "datum": koers_winst["datum"]}
