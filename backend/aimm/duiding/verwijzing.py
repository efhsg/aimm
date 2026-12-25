"""De cijferverwijzingen van één beurt: welke links de specialist krijgt en welk vastgelegd cijfer elke link aanwijst.

De specialist kiest uit de cijfers die Rapportage in het pakket herkende, dezelfde als waarnaar een vraag verwijst. Of een getal in het
antwoord ook werkelijk dat cijfer toont, controleert Rapportage bij de vastgelegde uitkomst.
"""

import json
import re
from hashlib import sha256

_VERWIJZING = re.compile(r"\]\(aimm:([0-9a-f]{4}-\d+)\)")


def kies(cijfers):
    """Per verwijzing het cijfer. Een open cijfer krijgt er geen; staat hetzelfde cijfer op meer kaarten, dan telt de eerste.
    Het kenmerk vooraan hoort bij precies deze cijfers, zodat een link uit een andere basis hier niets aanwijst."""
    gekozen = {}
    for c in cijfers:
        if re.search(r"\d", waarde := _waarde(c)):
            gekozen.setdefault((c["begrip"], c["jaar"], waarde), c)
    kenmerk = sha256(json.dumps([[c["id"], c["tekst"]] for c in gekozen.values()]).encode()).hexdigest()[:4]
    return {f"{kenmerk}-{i}": c for i, c in enumerate(gekozen.values(), 1)}


def lijst(verwijzingen):
    """De links als tekst: per kaart en begrip de jaren met hun waarde, zoals de specialist ze overneemt."""
    kaarten = {}
    for sleutel, c in verwijzingen.items():
        # Tussen haakjes hoort "berekend" bij een ander getal in dezelfde regel.
        berekend = any(deel.startswith("berekend") for deel in c["tekst"].split(" · "))
        geschat = "geschat" in c["tekst"] and "≈" not in _waarde(c)
        status = ", ".join([*["berekend"] * berekend, *["geschat"] * geschat])
        kaarten.setdefault(c["kaart"], {}).setdefault(c["begrip"], []).append(
            f"{c['jaar']} [{_waarde(c)}](aimm:{sleutel}){f" ({status})" if status else ""}".strip())
    return "\n\n".join("\n".join([f"{kaart}:", *(f"- {begrip}: {'; '.join(jaren)}" for begrip, jaren in begrippen.items())])
                       for kaart, begrippen in kaarten.items())


def aangewezen(antwoord, verwijzingen):
    """De cijfers waarnaar dit antwoord verwijst, voor zover de specialist die link kreeg."""
    return {v: verwijzingen[v] for v in dict.fromkeys(_VERWIJZING.findall(antwoord)) if v in (verwijzingen or {})}


def zonder_links(tekst):
    return re.sub(r"\[([^\[\]]*)\]\(aimm:[^\s()]*\)", r"\1", tekst)


def _waarde(cijfer):
    return cijfer["tekst"].partition(" · ")[0]
