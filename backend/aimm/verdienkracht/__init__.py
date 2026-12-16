"""Verdienkracht volgens het opgeslagen model."""

from . import banken, ondernemingen


def analyseer(reeks: dict) -> dict:
    if reeks["reden"]:
        return reeks
    if reeks["model"] == "bank":
        return banken.analyseer(reeks)
    return ondernemingen.analyseer(reeks)
