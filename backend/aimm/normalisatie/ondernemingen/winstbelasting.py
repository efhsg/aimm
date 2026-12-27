"""De winstbelasting over de voortgezette activiteiten van de hele groep: alleen de standaardpost, eenmaal per boekjaar.

Het teken is dat van de bron: een last is positief, een bate negatief.
"""

from .. import koppeltabellen
from .kasposten import alle_posten, eenduidige_winst

# Per grondslag; True is IFRS.
_BELASTING = {True: koppeltabellen.ifrs("gedeeld")["winstbelasting"], False: koppeltabellen.us_gaap("gedeeld")["belasting"]}


def vul_aan(jaren, kas):
    """Leg per jaar het bedrag uit de actuele opgave vast en welke publicaties het bevestigen, of waarom het openblijft."""
    for rij in jaren:
        rij["winstbelasting"] = _belasting(kas[rij["jaar"]])


def _belasting(opties):
    opgaven, begrip = {}, None
    for (pub, sleutel), (posten, _, feiten) in opties.items():
        tag = _BELASTING[bool(pub.verslagperiode)]
        if waarden := alle_posten(pub, posten, feiten).get(tag):
            opgaven[pub, sleutel], begrip = waarden, tag
    keuze, reden = eenduidige_winst(begrip, opgaven, "winstbelasting")
    if reden:
        return {"reden": reden}
    pub, (start, datum, valuta) = keuze.actueel[0]
    return {"bedrag": str(next(iter(keuze.waarden))), "begrip": begrip, "start": start, "datum": datum, "valuta": valuta,
            "referentie": pub.referentie, "publicatie": pub.gepubliceerd, "bekend_op": pub.bekend_op, "bronnen": keuze.bevestigd}
