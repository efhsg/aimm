"""Het geplaatste aantal aandelen volgens het AFM-register, als het jaarverslag zelf geen aantal in XBRL meldt.

Per melding staan alle soorten van de instelling bij elkaar. Of een melding voor de beurswaarde telt, beslist de analyse."""

from .identificatie import KOPPELING
from .lezers.afm import meldingen

BRON = "AFM"


def stand(bestanden):
    """De meldingen in deze levering, de oudste eerst, of de reden waarom zij er niet zijn."""
    bestand = bestanden.get(BRON)
    if bestand is None:
        return {"bron": BRON, "reden": "Het AFM-register antwoordde niet bij het ophalen en er is geen eerder antwoord bewaard." if KOPPELING in bestanden
                else "Deze jaarcijfers zijn opgehaald voordat AIMM het AFM-register raadpleegde. Ververs het aandeel om dat register te raadplegen."}
    uit = {"bron": BRON, "opgehaald_op": bestand.opgehaald_op.isoformat()}
    try:
        gelezen, vindplaats = meldingen(bestand.inhoud)
    except (KeyError, SyntaxError, TypeError, ValueError):
        return {**uit, "reden": "De bewaarde regels uit het AFM-register zijn onleesbaar."}
    if not gelezen:
        return {**uit, "vindplaats": vindplaats, "reden": "Het AFM-register noemt deze onderneming niet."}
    if len({m.instelling for m in gelezen}) > 1:
        return {**uit, "vindplaats": vindplaats, "reden": "Het AFM-register noemt deze effecten bij meer dan één instelling."}
    return {**uit, "vindplaats": vindplaats, "meldingen": [
        {"datum": m.datum, "soorten": [{"isin": s.isin, "waarde": None if s.geplaatst is None else f"{s.geplaatst:f}"} for s in m.soorten]}
        for m in gelezen]}
