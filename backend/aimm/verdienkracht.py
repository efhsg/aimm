"""Operationele marge uit de lokale jaarreeks."""

from decimal import Decimal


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
    return {**rij, "marge": str(marge)}


def analyseer(reeks: dict) -> dict:
    if reeks["reden"]:
        return reeks
    return {"reden": None, "jaren": [_marge(rij) for rij in reeks["jaren"]]}
