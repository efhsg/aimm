"""Waardoor de groepswinst van het bedrijfsresultaat verschilt: de winstbelasting en wat daarnaast overblijft.

Elk bedrag is een bijdrage aan de winst: een belastinglast telt negatief, een bate positief. Het saldo van rente, deelnemingen en
overige posten is een berekend verschil. Het blijft open als geen publicatie de drie andere bedragen samen bevestigt, zodat een
herziening niet als overige post telt.
"""

from decimal import Decimal

from .groei import gemiste_jaren, groepswinstpunt, onvergelijkbaar, open_bedrag, resultaatpunt, vergelijk
from .herkomst import formule

_SALDO = formule("Groepswinst + winstbelasting volgens het verslag − bedrijfsresultaat", ("Groepswinst", ["kas", "groepswinst"]),
                 ("Winstbelasting", ["winstbelasting", "bedrag"]), ("Bedrijfsresultaat", ["resultaat"]))
_POSTEN = ("resultaat", "saldo", "belasting", "groepswinst")


def winstbrug(jaren, groei, onbereikbaar):
    """Leg per jaar de vier bedragen vast en vergelijk per periode begin- en eindjaar van de groei."""
    if groei is None:
        return None
    gemist = gemiste_jaren(onbereikbaar)
    per_jaar = {rij["jaar"]: _jaar(rij, gemist) for rij in jaren}
    for rij in jaren:
        punten = per_jaar[rij["jaar"]]
        saldo = {"reden": punten["saldo"]["reden"], "feiten": []} if "reden" in punten["saldo"] else dict(_SALDO)
        # De afronding dient alleen de vergelijking.
        rij["winstbrug"] = {**{veld: {k: v for k, v in punt.items() if k != "afronding"} for veld, punt in punten.items()},
                            "herkomst": {"saldo": saldo}}
    return {"perioden": {n: _periode(periode, per_jaar) for n, periode in groei["perioden"].items()}}


def _jaar(rij, gemist):
    punten = {"resultaat": resultaatpunt(rij, gemist), "belasting": _belasting(rij, gemist), "groepswinst": groepswinstpunt(rij, gemist)}
    return {**punten, "saldo": _saldo(rij, punten)}


def _belasting(rij, gemist):
    belasting = rij.get("winstbelasting", {})
    if "bedrag" not in belasting:
        return open_bedrag(rij, gemist, belasting.get("reden"))
    return {"bedrag": str(0 - Decimal(belasting["bedrag"])), **{k: belasting[k] for k in ("valuta", "start", "datum")},
            "status": "gerapporteerd"}


def _saldo(rij, punten):
    if redenen := dict.fromkeys(p["reden"] for p in punten.values() if "reden" in p):
        return {"reden": " ".join(redenen)}
    if len({(p["valuta"], p["start"], p["datum"]) for p in punten.values()}) > 1:
        return {"reden": "Bedrijfsresultaat, winstbelasting en groepswinst betreffen niet dezelfde periode en valuta."}
    bronnen = (rij.get("bronnen", {}).get("resultaat"), rij["winstbelasting"]["bronnen"], rij["kas"].get("winst_bevestigd"))
    if not set.intersection(*(set(b or ()) for b in bronnen)):
        return {"reden": "Geen publicatie bevestigt bedrijfsresultaat, winstbelasting en groepswinst samen."}
    resultaat, belasting, winst = (Decimal(punten[k]["bedrag"]) for k in ("resultaat", "belasting", "groepswinst"))
    afgeleid = any(p["status"] == "afgeleid" for p in punten.values())
    return {"bedrag": str(winst - belasting - resultaat), "valuta": punten["resultaat"]["valuta"], "status": "berekend",
            **({"afgeleid": True} if afgeleid else {})}


def _periode(groei, per_jaar):
    van, tot = groei.get("van"), groei.get("tot")
    uit = {k: groei[k] for k in ("van", "tot") if k in groei}
    if van is None or van == tot:
        return {**uit, "reden": groei["reden"]}
    begin, eind = per_jaar[van], per_jaar[tot]
    # De lengte van de boekjaren en de vaststelling van het bedrijfsresultaat blijven een voorbehoud, ook als de vergelijking openblijft.
    uit.update({k: v for k, v in vergelijk(van, begin["resultaat"], tot, eind["resultaat"], "resultaat").items()
                if k in ("lengte", "vaststelling")})
    if redenen := {jaar: p["saldo"]["reden"] for jaar, p in ((van, begin), (tot, eind)) if "reden" in p["saldo"]}:
        return {**uit, "reden": f"Het saldo van {' en '.join(map(str, redenen))} staat niet vast."}
    if reden := onvergelijkbaar(van, begin["groepswinst"], eind["groepswinst"]):
        return {**uit, "reden": f"Groepswinst {tot}: {reden[0].lower()}{reden[1:]}"}
    verandering = {k: Decimal(eind[k]["bedrag"]) - Decimal(begin[k]["bedrag"]) for k in _POSTEN}
    verschil = verandering["groepswinst"] - verandering["resultaat"]
    # Alleen wat in de richting van het verschil werkt, kan de oorzaak zijn.
    mee = {k: abs(verandering[k]) for k in ("saldo", "belasting") if verandering[k] * verschil > 0}
    return {**uit, "verandering": {k: str(v) for k, v in verandering.items()}, "verschil": str(verschil),
            "oorzaken": [k for k, v in mee.items() if v == max(mee.values())], "enige": len(mee) == 1}
