"""Rechtstreeks gerapporteerd totaal van de bedrijfskosten, zonder kredietlast."""

from ... import koppeltabellen
from ...lezers.xbrl import IFRS, voorvoegsel
from ..rekenrelaties import (AFSCHRIJVINGEN, KOSTEN, KREDIETVERLIEZEN, PERSONEEL, VOOR_BELASTING,
                             baten_met_kosten, kredietposten, onderdelen, valt_onder)

_GEEN_BEDRIJFSKOSTEN = set(koppeltabellen.ifrs("banken")["financiering_en_belasting"])


def gerapporteerd(staat, ankers):
    if baten_met_kosten(staat, ankers):
        return None
    resultaat = dict(onderdelen(staat, VOOR_BELASTING))
    # Alleen een standaardbegrip of de verankering wijst een kredietlast aan.
    apart = any(resultaat.get(t) == -1 for t in KREDIETVERLIEZEN)
    kosten = dict(onderdelen(staat, KOSTEN))
    # Bij eigen kostenbegrippen moet de staat kredietverliezen apart plaatsen.
    # De kosten bevatten afschrijvingen en geen rente of winstbelasting, volgens
    # standaardbegrip of verankering.
    if (resultaat.get(KOSTEN) == -1 and kosten.get(PERSONEEL) == 1
            and any(w == 1 and valt_onder(t, AFSCHRIJVINGEN, ankers) for t, w in kosten.items())
            and (apart or all(voorvoegsel(t) == IFRS for t in kosten))
            and not kredietposten(resultaat, ankers).intersection(kosten)
            and not any(valt_onder(t, _GEEN_BEDRIJFSKOSTEN, ankers) for t in kosten)):
        return ((KOSTEN, 1),)
    return None
