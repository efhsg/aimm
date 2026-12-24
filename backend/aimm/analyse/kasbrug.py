"""Waardoor de operationele kasstroom van de groepswinst verschilt: de posten van het verslag, opgeteld en gerangschikt.

Normalisatie levert per jaar de posten. Hier volgen het verschil met een andere winst waarmee het verslag begint, de som
over de jaren met een brug en de volgorde. AIMM deelt de posten niet in en geeft geen oordeel.
"""

from decimal import Decimal

from .herkomst import formule, met

_GROOTSTE = 5


def kasbrug(jaren, kwaliteit):
    """De brug per periode, over de jaren waarin winst en operationele kasstroom vergelijkbaar zijn."""
    if kwaliteit is None:
        return None
    for rij in jaren:
        if winst := rij["kas"].get("brug", {}).get("andere_winst"):
            naam = _winstnaam(winst)
            rij["kas"]["brug"] = met(rij["kas"]["brug"], afgeleid=formule(
                f"{naam[0].upper()}{naam[1:]} − groepswinst",
                (naam[0].upper() + naam[1:], ["kas", "brug", winst["begrip"]]), ("Groepswinst", ["kas", "groepswinst"])))
    perioden = {n: _periode(jaren[-int(n):], stand["operationeel"]) for n, stand in kwaliteit["perioden"].items()}
    return {"perioden": {n: periode for n, periode in perioden.items() if periode}}


def _winstnaam(winst):
    return winst["naam"] or winst["begrip"].partition(":")[2]


def _periode(reeks, vergelijking):
    """Zonder jaar met een brug tellen de vergeleken jaren en blijft het verschil één bedrag. Zonder vergeleken jaar niets."""
    vergeleken = [r for r in reeks if r["jaar"] in vergelijking["jaren"]]
    if not vergeleken:
        return None
    met_brug = [r for r in vergeleken if "posten" in r["kas"].get("brug", {})]
    redenen = {str(r["jaar"]): r["kas"].get("brug", {}).get("reden", "Geen uitsplitsing vastgelegd.")
               for r in vergeleken if r not in met_brug}
    tellend = met_brug or vergeleken
    winst, kas = (sum(Decimal(r["kas"]["bedragen"][veld]) for r in tellend) for veld in ("groepswinst", "operationeel"))
    uitkomst = {"jaren": [r["jaar"] for r in tellend], "valuta": vergelijking["valuta"],
                "totalen": {"groepswinst": str(winst), "operationeel": str(kas), "verschil": str(kas - winst)},
                # Voor een jaar buiten de vergelijking noemt de kaart van winst naar kas de reden al.
                "redenen": {**vergelijking["uitgesloten"], **redenen} if met_brug else redenen}
    if winst > 0 and kas >= 0:
        uitkomst["verhouding"] = str(kas / winst * 100)
    if met_brug:
        posten = _posten(met_brug)
        regels = _regels(posten)
        uitkomst.update(posten=[_als_tekst(p) for p in posten], regels=[_als_tekst(r) for r in regels],
                        per_jaar={str(r["jaar"]): _jaar(r, regels) for r in met_brug})
    return uitkomst


def _posten(met_brug):
    """Elke post met haar bedrag per jaar, in de volgorde en met de naam van het nieuwste verslag dat haar noemt."""
    afgeleid, gemeld = {}, {}
    for rij in reversed(met_brug):
        jaar, brug = str(rij["jaar"]), rij["kas"]["brug"]
        if winst := brug.get("andere_winst"):
            regel = afgeleid.setdefault(winst["begrip"], {"soort": "afgeleid", "begrip": winst["begrip"],
                                                          "naam": f"Verschil met {_winstnaam(winst)}", "bedragen": {}})
            regel["bedragen"][jaar] = Decimal(winst["bedrag"]) - Decimal(rij["kas"]["bedragen"]["groepswinst"])
        for post in brug["posten"]:
            regel = gemeld.setdefault(post["begrip"], {"soort": "eigen" if post["eigen"] else "standaard",
                                                       "begrip": post["begrip"], "naam": post["naam"], "bedragen": {}})
            regel["bedragen"][jaar] = Decimal(post["bedrag"])
    return [*afgeleid.values(), *gemeld.values()]


def _som(post):
    return sum(post["bedragen"].values())


def _regels(posten):
    """Eerst het afgeleide verschil, dan de grootste posten en de rest als één regel."""
    gemeld = sorted((p for p in posten if p["soort"] != "afgeleid"), key=lambda p: -abs(_som(p)))
    regels = [p for p in posten if p["soort"] == "afgeleid"] + gemeld[:_GROOTSTE]
    if rest := gemeld[_GROOTSTE:]:
        jaren = {jaar for p in rest for jaar in p["bedragen"]}
        regels.append({"soort": "overig", "aantal": len(rest), "naam": f"Overige posten ({len(rest)})",
                       "bedragen": {j: sum(p["bedragen"].get(j, 0) for p in rest) for j in sorted(jaren)}})
    return regels


def _jaar(rij, regels):
    bedragen = [r["bedragen"].get(str(rij["jaar"]), Decimal(0)) for r in regels]
    return {"meer": str(sum(b for b in bedragen if b > 0)), "minder": str(sum(b for b in bedragen if b < 0)),
            "verschil": rij["kas"]["bedragen"]["verschil"]}


def _als_tekst(post):
    return {**post, "totaal": str(_som(post)), "bedragen": {j: str(b) for j, b in post["bedragen"].items()}}
