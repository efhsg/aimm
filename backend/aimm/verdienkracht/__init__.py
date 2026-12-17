"""Verdienkracht volgens het opgeslagen model."""

from . import banken, ondernemingen, verzekeraars


MAX_BOEKJAREN = 10


def verouderd(analyse):
    return analyse["jaren"] and (
        analyse.get("kapitaal", {}).get("basis") in (None, "kapitaal")
        or (analyse.get("model") == "onderneming" and "publicatiekeuze" not in analyse)
    )


def herberekenen(analyse):
    """Een oude jaarlimiet of gezamenlijke waarschuwing kan uit de opgeslagen reeks worden bijgewerkt."""
    return (analyse.get("max_boekjaren") != MAX_BOEKJAREN
            or any("breuk" in rij.get("kapitaal", {}) for rij in analyse["jaren"]))


def analyseer(reeks: dict) -> dict:
    reeks = {**reeks, "max_boekjaren": MAX_BOEKJAREN}
    if reeks["reden"]:
        return {**reeks, "berekend": False}
    jaren = reeks["jaren"]
    if jaren and "jaar" in jaren[-1]:
        per_jaar = {r["jaar"]: r for r in jaren}
        laatste = jaren[-1]["jaar"]
        jaren = [per_jaar.get(j, {"jaar": j, "reden": "Boekjaar ontbreekt"})
                 for j in range(max(min(per_jaar), laatste + 1 - MAX_BOEKJAREN), laatste + 1)]
        reeks["jaren"] = jaren
    if reeks["model"] == "verzekeraar":
        return verzekeraars.analyseer(reeks)
    if reeks["model"] == "bank":
        return banken.analyseer(reeks)
    if reeks["model"] == "onderneming":
        return ondernemingen.analyseer(reeks)
    return {**reeks, "model": None, "berekend": False, "reden": "Geen passend rekenmodel.", "jaren": []}
