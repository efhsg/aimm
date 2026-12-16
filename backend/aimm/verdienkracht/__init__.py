"""Verdienkracht volgens het opgeslagen model."""

from . import banken, ondernemingen


def analyseer(reeks: dict) -> dict:
    if reeks["reden"]:
        return reeks
    if reeks["model"] == "bank":
        return banken.analyseer(reeks)
    if reeks["model"] == "onderneming":
        return ondernemingen.analyseer(reeks)
    return {**reeks, "model": None, "reden": "Geen passend rekenmodel.", "jaren": []}
