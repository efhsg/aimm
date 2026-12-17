"""Verdienkracht volgens het opgeslagen model."""

from . import banken, ondernemingen


def verouderd(analyse):
    return analyse["jaren"] and analyse.get("kapitaal", {}).get("basis") in (None, "kapitaal")


def analyseer(reeks: dict) -> dict:
    if reeks["reden"]:
        return {**reeks, "berekend": False}
    jaren = reeks["jaren"]
    if jaren and "jaar" in jaren[-1]:
        per_jaar = {r["jaar"]: r for r in jaren}
        laatste = jaren[-1]["jaar"]
        jaren = [per_jaar.get(j, {"jaar": j, "reden": "Boekjaar ontbreekt"})
                 for j in range(max(min(per_jaar), laatste - 4), laatste + 1)]
        reeks = {**reeks, "jaren": jaren}
    if reeks["model"] == "bank":
        return banken.analyseer(reeks)
    if reeks["model"] == "onderneming":
        return ondernemingen.analyseer(reeks)
    return {**reeks, "model": None, "berekend": False, "reden": "Geen passend rekenmodel.", "jaren": []}
