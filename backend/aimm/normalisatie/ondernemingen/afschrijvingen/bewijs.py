"""Gedeeld bewijs voor de vergelijkbare afschrijvingen, gelijk voor elke grondslag.

De strategieën in `strategieen/` importeren deze module, nooit elkaar of de aanroeper.
"""

from typing import NamedTuple

from ...publicaties import laatste
from ..kasposten import vaste_aankoop


class Opgave(NamedTuple):
    """Wat elke strategie ontvangt. Zij vult `kas` aan of geeft `Open` met de reden."""
    kas: dict
    gemeld: dict        # per publicatie (posten, staten, bedragen) over de periode en valuta van `kas`
    bevestigd: object   # de referenties van de publicaties die zelf dezelfde aankoop melden
    feiten: dict        # per ESEF-publicatie de feiten zonder uitsplitsing, met elke herhaling
    lees: object        # (lezer, publicatie, begrippen) -> (begrip, blok, deel) uit de toegestane toelichtingen
    zonder_financiele_leases: bool   # vastgesteld door `leasetoelichting`, alleen onder US GAAP


class Open(Exception):
    """Het bedrag blijft open. `bekend` zijn de termen die wel vaststaan."""

    def __init__(self, reden, bekend=()):
        super().__init__(reden)
        self.reden, self.bekend = reden, list(bekend)


def enkel(posten, tag):
    waarden = posten.get(tag, ())
    return next(iter(waarden)) if len(waarden) == 1 and None not in waarden else None


def bekende_totalen(posten_per_publicatie, tags):
    """Gerapporteerde totalen die niet meetellen, uit de laatste publicatie die er een noemt."""
    for pub in laatste([p for p, posten in posten_per_publicatie.items()
                        if any(enkel(posten, t) is not None for t in tags)])[:1]:
        posten = posten_per_publicatie[pub]
        tag = next(t for t in tags if enkel(posten, t) is not None)
        return [[tag, 0, {"referentie": pub.referentie, "waarde": str(enkel(posten, tag))}]]
    return []


def toets_aankoop(kas, bekend):
    if vaste_aankoop(kas) is None:
        raise Open("De bruto kasinvesteringen staan niet volledig vast. Daardoor is onbekend op welke activa de "
                   "afschrijvingen moeten slaan", bekend)
    if kas["basis"] != "Hele groep":
        raise Open("De aankopen betreffen alleen voortgezette activiteiten. Voor de afschrijvingen is dat niet "
                   "bevestigd", bekend)
