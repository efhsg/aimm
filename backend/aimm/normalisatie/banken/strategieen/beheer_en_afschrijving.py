"""Zonder kostentotaal: beheerskosten en afschrijvingen staan los onder het resultaat vóór belasting."""

from ... import koppeltabellen
from ..rekenrelaties import (AFSCHRIJVING, BEDRIJFSKOSTEN, BEHEER, BRUTO, INKOMSTEN, KREDIETVERLIEZEN, PERSONEEL,
                             VOOR_BELASTING, ankers_van, losse_posten, valt_onder)

_EXTRA_LASTEN = set(koppeltabellen.ifrs("banken")["extra_lasten"])


def beheer_en_afschrijving(staat, ankers):
    posten = losse_posten(staat, ankers)
    if posten is None:
        return None
    resultaat = staat[VOOR_BELASTING]
    if resultaat.get(BEHEER) != -1 or resultaat.get(AFSCHRIJVING) != -1:
        return None
    # De kosten staan los van de volledigheid van de baten. Wel is de kredietlast een eigen post
    # en salderen alleen de baten zelf nog lasten.
    if (not any(resultaat.get(t) == -1 for t in KREDIETVERLIEZEN)
            or any(w != -1 and post in staat and post not in INKOMSTEN | {BRUTO} for post, w in resultaat.items())):
        return None
    beheer = staat.get(BEHEER, {})
    if len(beheer) != 2 or beheer.get(PERSONEEL) != 1 or AFSCHRIJVING in staat:
        return None
    overig, = beheer.keys() - {PERSONEEL}
    # Alleen verankerd aan de beheerskosten: geen afschrijving, rente of kredietlast.
    if (beheer[overig] != 1 or overig in staat or (BEHEER, overig) not in ankers
            or ankers_van(overig, ankers) != {BEHEER}):
        return None
    if any(valt_onder(post, BEDRIJFSKOSTEN, ankers) for post in set(posten) - {BEHEER, PERSONEEL, overig, AFSCHRIJVING}):
        return None
    # Extra lasten mogen geen derde bedrijfskostenpost zijn.
    for post, gewicht in resultaat.items():
        if gewicht == -1 and post not in KREDIETVERLIEZEN | {BEHEER, AFSCHRIJVING}:
            if not ankers_van(post, ankers) <= _EXTRA_LASTEN or not any((t, post) in ankers for t in _EXTRA_LASTEN):
                return None
    return (BEHEER, 1), (AFSCHRIJVING, 1)
