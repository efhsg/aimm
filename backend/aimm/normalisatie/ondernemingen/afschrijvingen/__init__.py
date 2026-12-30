"""De afschrijvingen op dezelfde activasoorten als de bruto kasinvesteringen.

Hier staan de publieke aanroep en de keuze per grondslag. Welk bewijs telt, beslist de strategie van die grondslag in
`strategieen/`. Wat voor elke grondslag gelijk is, staat in `bewijs`.
"""

from ...xbrl import zonder_pakket
from .bewijs import Open, Opgave
from .strategieen import ifrs, us_gaap

TOELICHTINGEN = ifrs.TOELICHTINGEN


def vergelijkbaar(jaren, opties, toelichtingen, feiten, zonder_financiele_leases=()):
    """Vul elke kasopgave aan met de vergelijkbare afschrijvingen, een bovengrens daarvan of de reden.
    `feiten`: per ESEF-publicatie de feiten zonder uitsplitsing, met elke herhaling.
    `zonder_financiele_leases`: de boekjaren waarvoor `leasetoelichting` dat vaststelt."""
    gelezen = {}

    def lees(lezer, publicatie, begrippen):
        # Lees een tekstblok alleen als een jaar het nodig heeft, en dan één keer.
        for begrip in begrippen:
            if (lezer, publicatie, begrip) not in gelezen:
                gelezen[lezer, publicatie, begrip] = [
                    (blok, deel) for blok, taal, html in toelichtingen[begrip].get(publicatie, ())
                    for deel in lezer(html, taal)]
            for blok, deel in gelezen[lezer, publicatie, begrip]:
                yield begrip, blok, deel

    for rij in jaren:
        kas = rij.get("kas") or {}
        if "bedragen" not in kas:
            continue
        bevestigd = kas.pop("aankoop_bevestigd", ())
        sleutel = kas["start"], kas["datum"], kas["valuta"]
        gemeld = {pub: gegevens for (pub, s), gegevens in opties[rij["jaar"]].items() if s == sleutel}
        # De grondslag van de publicaties bepaalt de strategie.
        strategie = ifrs.ifrs if any(pub.verslagperiode for pub in gemeld) else us_gaap.us_gaap
        try:
            # De aankoop die een publicatie bevestigt, rust op haar rapportpakket; zonder pakket is onbekend of zij meetelt.
            if pakketreden := next((r for _, staten, _ in gemeld.values() if (r := zonder_pakket(staten))), None):
                raise Open(pakketreden)
            strategie(Opgave(kas, gemeld, bevestigd, feiten, lees, rij["jaar"] in zonder_financiele_leases))
        except Open as fout:
            kas["ontbreekt"]["vervanging"] = fout.reden
            kas["herkomst"]["vervanging"] = {"bekend": fout.bekend}
