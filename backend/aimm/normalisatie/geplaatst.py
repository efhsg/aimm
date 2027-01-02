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
        gelezen, isins, vindplaats = meldingen(bestand.inhoud)
    except (KeyError, SyntaxError, TypeError, ValueError):
        return {**uit, "reden": "De bewaarde regels uit het AFM-register zijn onleesbaar."}
    genoemd = [m for m in gelezen if isins & {s.isin for s in m.soorten}]
    if not genoemd:
        return {**uit, "vindplaats": vindplaats, "reden": "Het AFM-register noemt deze onderneming niet."}
    if not all(_zelfde_instelling(m, ander) for m in genoemd for ander in genoemd):
        return {**uit, "vindplaats": vindplaats, "reden": "Het AFM-register noemt deze effecten bij meer dan één instelling."}
    return {**uit, "vindplaats": vindplaats, "meldingen": [
        {"datum": datum, "soorten": [{"isin": s.isin, "waarde": None if s.geplaatst is None else f"{s.geplaatst:f}"} for s in soorten]}
        for datum, soorten in dict.fromkeys((m.datum, m.soorten) for m in gelezen if any(_zelfde_instelling(m, g) for g in genoemd))]}


def _zelfde_instelling(een, ander):
    """Het KvK-nummer beslist, ook na een naamswijziging. Noemt een van beide er geen, zoals vaak bij buitenlandse instellingen, dan beslist de naam."""
    return een.kvk == ander.kvk if een.kvk and ander.kvk else een.naam == ander.naam
