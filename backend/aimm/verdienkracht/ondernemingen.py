"""Operationele marge en kostenverdeling uit de lokale jaarreeks."""

from decimal import Decimal

from .vergelijking import markeer_breuken, procent


def _verdeling(rij):
    """Kosten per 100 omzet; None als de delen niet in één staaf passen."""
    if rij.get("kostprijs") is None or rij.get("brutowinst") is None:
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


def _miljoenen(valuta):
    def toon(bedrag):
        miljoen = Decimal(bedrag) / 10**6
        getal = f"{miljoen:,.{1 if abs(miljoen) < 100 else 0}f}"
        return getal.translate(str.maketrans(",.", ".,")) + f" miljoen {valuta}"
    return toon


def analyseer(reeks: dict) -> dict:
    jaren = reeks["jaren"]
    if jaren and "jaar" in jaren[-1]:
        per_jaar = {r["jaar"]: r for r in jaren}
        laatste = jaren[-1]["jaar"]
        jaren = [per_jaar.get(j, {"jaar": j, "reden": "Boekjaar ontbreekt"})
                 for j in range(max(min(per_jaar), laatste - 4), laatste + 1)]
    if not any(r.get("omzet") is not None or r.get("resultaat") is not None for r in jaren):
        return {**reeks, "jaren": [], "berekend": False,
                "reden": "Geen bruikbare omzet of bedrijfsresultaat in de laatste vijf boekjaren."}
    jaren = [_marge(rij) for rij in jaren]
    valuta = jaren[-1].get("valuta") if jaren else None
    markeer_breuken(jaren, _marge, [("marge", "operationele marge", procent), ("omzet", "omzet", _miljoenen(valuta))])
    return {**reeks, "jaren": jaren, "berekend": any("marge" in rij for rij in jaren),
            "vraag": f"Waar blijft elke 100 {valuta} omzet?" if valuta else "Waar blijft de omzet?",
            "maat": "Operationele marge", "eenheid": "%",
            "uitleg": "Operationele marge = bedrijfsresultaat / netto-omzet × 100%"}
