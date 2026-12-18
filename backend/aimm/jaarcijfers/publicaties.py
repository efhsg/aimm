"""Volgorde van opgaven, onafhankelijk van importtijd en dossiernummer."""

from datetime import datetime


def eerder(bron, ander):
    if not bron.gepubliceerd or not ander.gepubliceerd:
        return False
    links, rechts = map(datetime.fromisoformat, (bron.bekend_op, ander.bekend_op))
    if (links.tzinfo is None) != (rechts.tzinfo is None):
        return False
    return links < rechts


def laatste(versies):
    # Sorteer uitsluitend voor reproduceerbare weergave van de gedeelde bronnen.
    return sorted((p for p in versies if not any(eerder(p, q) for q in versies)),
                  key=lambda p: p.referentie)
