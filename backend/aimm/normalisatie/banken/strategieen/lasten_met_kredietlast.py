"""Het lastentotaal bevat de kredietlast als eigen post: totaal min die post."""

from ..rekenrelaties import (INKOMSTEN, KOSTEN, KREDIETANKERS, KREDIETVERLIEZEN, PERSONEEL, VOOR_BELASTING,
                             ankers_van, losse_posten)


def lasten_met_kredietlast(staat, ankers):
    if losse_posten(staat, ankers) is None:
        return None
    if not any(staat[VOOR_BELASTING] == {t: 1, KOSTEN: -1} for t in INKOMSTEN):
        return None
    # Alleen personeel, overige bedrijfskosten en één kredietlast.
    lasten = staat.get(KOSTEN, {})
    if len(lasten) != 3 or lasten.get(PERSONEEL) != 1 or set(lasten.values()) != {1}:
        return None
    eigen = lasten.keys() - {PERSONEEL}
    if any(post in staat or (KOSTEN, post) not in ankers for post in eigen):
        return None
    krediet = [post for post in eigen if any((post, t) in ankers for t in KREDIETVERLIEZEN)]
    if len(krediet) != 1:
        return None
    overig, = eigen - set(krediet)
    # De verankering bepaalt de indeling: de kredietlast alleen aan kredietverliezen
    # en de bedrijfskosten, de overige post alleen aan de bedrijfskosten.
    if ankers_van(krediet[0], ankers) <= KREDIETANKERS | {KOSTEN} and ankers_van(overig, ankers) == {KOSTEN}:
        return (KOSTEN, 1), (krediet[0], -1)
    return None
