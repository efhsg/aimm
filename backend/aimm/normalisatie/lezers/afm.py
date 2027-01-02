"""De vermeldingen uit het AFM-register geplaatst kapitaal, zoals Ophalen ze bewaarde."""

import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import NamedTuple
from xml.etree import ElementTree


class Soort(NamedTuple):
    isin: str | None            # leeg of geen ISIN komt voor
    geplaatst: Decimal | None   # None als het aantal ontbreekt of geen getal is


class Melding(NamedTuple):
    naam: str
    kvk: str                    # leeg als het register geen nummer noemt
    datum: str
    soorten: tuple              # elke soort telt, ook als twee ervan hetzelfde aantal melden


def meldingen(inhoud):
    """(elke melding eenmaal, de gezochte ISIN's, de vindplaats). Het register vermeldt een melding per soort opnieuw, telkens met al haar soorten."""
    bron = json.loads(inhoud)
    uit = {_melding(ElementTree.fromstring(tekst)) for tekst in bron["vermeldingen"]}
    return sorted(uit, key=lambda m: m.datum), set(bron["gezocht"]), bron["vindplaats"]


def _melding(vermelding):
    # Maand, dag en jaar; het tijdstip is altijd middernacht.
    dag = datetime.strptime(vermelding.findtext("datumontstaanmelding", "").split(" ")[0], "%m/%d/%Y").date()
    return Melding(*((vermelding.findtext(veld) or "").strip() for veld in ("statutairenaam", "kvk")), dag.isoformat(),
                   tuple(sorted((Soort((m.findtext("ISIN") or "").strip() or None, _aantal(m.findtext("AantalGeplaatst")))
                                 for m in vermelding.iterfind(".//NieuweMeldingen/Melding")), key=str)))


def _aantal(tekst):
    try:
        getal = Decimal(tekst or "")
    except InvalidOperation:
        return None
    return getal if getal.is_finite() and getal >= 0 else None
