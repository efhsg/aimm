"""Operationele marge en kostenverdeling uit de lokale jaarreeks."""

from decimal import Decimal


def _verdeling(rij):
    """Kosten per 100 omzet; None als de delen niet in één staaf passen."""
    if rij["kostprijs"] is None or rij["brutowinst"] is None:
        return None
    omzet, kostprijs, brutowinst, resultaat = (
        Decimal(rij[veld]) for veld in ("omzet", "kostprijs", "brutowinst", "resultaat"))
    verschil = omzet - kostprijs - brutowinst
    if abs(verschil) < omzet / 1000:  # afronding in de bron
        verschil = Decimal(0)
    delen = {"kostprijs": kostprijs, "overig": brutowinst - resultaat, "verschil": verschil}
    if min(delen.values()) < 0:
        return None
    return {naam: str(deel / omzet * 100) for naam, deel in delen.items()}


def _marge(rij):
    if rij.get("reden"):
        return rij
    redenen = []
    if not rij["valuta"]:
        redenen.append("Rapportagevaluta ontbreekt")
    if rij["omzet"] is None:
        redenen.append("Omzet ontbreekt")
    elif Decimal(rij["omzet"]) <= 0:
        redenen.append("Omzet niet positief")
    if rij["resultaat"] is None:
        redenen.append("Bedrijfsresultaat ontbreekt")
    if redenen:
        return {**rij, "reden": ". ".join(redenen)}
    marge = Decimal(rij["resultaat"]) / Decimal(rij["omzet"]) * 100
    return {**rij, "marge": str(marge), "kostenpercentage": str(100 - marge), "verdeling": _verdeling(rij)}


def analyseer(reeks: dict) -> dict:
    jaren = [_marge(rij) for rij in reeks["jaren"]]
    valuta = jaren[-1].get("valuta") if jaren else None
    return {**reeks, "jaren": jaren, "berekend": any("marge" in rij for rij in jaren),
            "vraag": f"Waar blijft elke 100 {valuta} omzet?" if valuta else "Waar blijft de omzet?",
            "maat": "Operationele marge", "eenheid": "%",
            "uitleg": "Marge = bedrijfsresultaat / omzet · Overige kosten = brutowinst − bedrijfsresultaat"}
