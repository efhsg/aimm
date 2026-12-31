"""Volgorde van opgaven, onafhankelijk van importtijd en dossiernummer."""

from datetime import datetime


def eerder(bron, ander):
    # Bestond een ESEF-pakket al vóór afsluiting van het latere boekjaar, dan kan het verslag daarover niet eerder zijn verschenen,
    # ook niet zonder publicatiedatum. De registratiedatum blijft gescheiden van de publicatiedatum.
    if bron.verslagperiode and bron.verslagperiode <= bron.bekend_op[:10] < ander.verslagperiode:
        return True
    # Een gedateerde kopie bewijst dat het pakket toen al bestond.
    # Bij een ongedateerde kopie kan het pakket ook eerder zijn verschenen.
    if not (bron.gepubliceerd and ander.gepubliceerd) or ander.ook_ongedateerd:
        return False
    links, rechts = map(datetime.fromisoformat, (bron.gepubliceerd, ander.gepubliceerd))
    if (links.tzinfo is None) != (rechts.tzinfo is None):
        return False
    return links < rechts


def verslagmoment(publicatie):
    """Het verslagjaar van een ESEF-pakket of de publicatiedatum bij de SEC: een verslag over een later jaar is nieuwer."""
    return publicatie.verslagperiode or publicatie.gepubliceerd or ""


def laatste(versies):
    # Sorteer uitsluitend voor reproduceerbare weergave van de gedeelde bronnen.
    return sorted((p for p in versies if not any(eerder(p, q) for q in versies)),
                  key=lambda p: p.referentie)


def geldend(versies, bron):
    """(versies, reden): de versies van één ESEF-jaarverslag die niet aantoonbaar door een latere zijn vervangen, en waarom de valuta van het
    verslagjaar toch openblijft, of None. Dan vult een andere versie het jaar niet ongemerkt aan."""
    recent = laatste(versies)
    if reden := next((r for p in recent if (r := bron.valutareden(p.referentie, p.verslagperiode))), None):
        return recent, reden
    munten = sorted({m for p in recent for m in bron.valuta(p.referentie, p.verslagperiode)}) if len(recent) > 1 else []
    return recent, (f"Indieningen over hetzelfde boekjaar staan in {' en '.join(munten)}. Welke de laatste is, staat niet vast."
                    if len(munten) > 1 else None)


def actuele_opgaven(sleutels):
    """Bewaar alle contexten van elke mogelijk laatste publicatie van een post."""
    recent = laatste({pub for pub, _ in sleutels})
    return [k for k in sleutels if k[0] in recent]
