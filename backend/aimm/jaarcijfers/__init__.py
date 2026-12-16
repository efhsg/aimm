"""Modelkeuze en normalisatie van de bronleveringen voor één notering."""

import json
from datetime import date
from decimal import Decimal

from . import banken, ondernemingen
from .ondernemingen import GeenBoekjaar as GeenBoekjaar


def normaliseer(inhoud: bytes, peildatum: date, sec: bytes | None = None) -> dict:
    bron = json.loads(inhoud, parse_float=Decimal)
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")

    algemeen = bron.get("General")
    groep = algemeen.get("GicGroup") if isinstance(algemeen, dict) else None
    groep = groep.strip() if isinstance(groep, str) else ""
    if groep == "Banks":
        return {"model": "bank", **banken.normaliseer(algemeen, peildatum, sec)}
    if groep == "Insurance":
        return {"model": None, "reden": "Het model geldt niet voor verzekeraars.", "jaren": []}
    reden = None if groep else "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."
    return {"model": "onderneming" if groep else None,
            **ondernemingen.normaliseer(bron, peildatum, reden)}
