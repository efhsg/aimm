"""De begrippen en rekenrelaties van een Europese bank die het bankmodel en zijn kostenstrategieën delen."""

from .. import koppeltabellen

_IFRS = koppeltabellen.ifrs("banken")
INKOMSTEN = set(_IFRS["inkomsten"])
KOSTEN = _IFRS["kosten"]
KREDIETVERLIEZEN = set(_IFRS["kredietverliezen"])
KREDIETANKERS = KREDIETVERLIEZEN | {_IFRS["kredietverlies_leningen"]}
VOOR_BELASTING = _IFRS["voor_belasting"]
BRUTO = _IFRS["brutobaten"]
BEHEER = _IFRS["beheerskosten"]
AFSCHRIJVING = _IFRS["afschrijvingen"]
PERSONEEL = _IFRS["personeelskosten"]
AFSCHRIJVINGEN = set(_IFRS["afschrijvingsposten"])
BEDRIJFSKOSTEN = {KOSTEN, BEHEER, PERSONEEL, _IFRS["algemene_kosten"]} | AFSCHRIJVINGEN


def onderdelen(staat, totaal, pad=()):
    if totaal in pad:
        raise ValueError("Cirkel in de ESEF-rekenrelaties.")
    for deel, gewicht in staat.get(totaal, {}).items():
        yield deel, gewicht
        for post, factor in onderdelen(staat, deel, (*pad, totaal)):
            yield post, gewicht * factor


def ankers_van(post, ankers):
    # Een eigen begrip kan zowel breder als smaller zijn dan een standaardpost.
    return {b for a, b in ankers if a == post} | {a for a, b in ankers if b == post}


def valt_onder(post, begrippen, ankers):
    """Het standaardbegrip zelf of een post die eraan is verankerd."""
    return post in begrippen or bool(ankers_van(post, ankers) & begrippen)


def baten_met_kosten(staat, ankers):
    """Of een batentotaal al bedrijfskosten aftrekt. Dan zijn de inkomsten en de kosten allebei onvolledig."""
    totalen = (INKOMSTEN | {BRUTO}) & {post for post, _ in onderdelen(staat, VOOR_BELASTING)}
    return any(valt_onder(post, BEDRIJFSKOSTEN, ankers) for totaal in totalen for post, _ in onderdelen(staat, totaal))


def kredietposten(posten, ankers):
    """De posten die een standaardbegrip of de verankering als kredietlast aanwijst."""
    return {post for post in posten if valt_onder(post, KREDIETANKERS, ankers)}


def losse_posten(staat, ankers):
    """Alle posten onder het resultaat vóór belasting, of None als een afleiding de kosten dubbel of te laag kan tellen."""
    if baten_met_kosten(staat, ankers):
        return None
    posten = [post for post, _ in onderdelen(staat, VOOR_BELASTING)]
    return posten if len(set(posten)) == len(posten) else None  # anders overlappende takken
