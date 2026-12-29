"""De verwijzingen van één beurt: welke links de specialist krijgt en welk vastgelegd cijfer of welke passage elke link aanwijst.

De specialist kiest uit de cijfers die Rapportage in het pakket herkende, dezelfde als waarnaar een vraag verwijst. Of een getal in het
antwoord ook werkelijk dat cijfer toont, controleert Rapportage bij de vastgelegde uitkomst.
"""

import json
import re
from hashlib import sha256

_VERWIJZING = re.compile(r"\]\(aimm:([0-9a-f]{4}-t?\d+)\)")


def kies(cijfers):
    """Per verwijzing het cijfer. Een open cijfer krijgt er geen; staat hetzelfde cijfer op meer kaarten, dan telt de eerste.
    Het kenmerk vooraan hoort bij precies deze cijfers, zodat een link uit een andere basis hier niets aanwijst."""
    gekozen = {}
    for c in cijfers:
        if re.search(r"\d", "".join(waarden := _waarden(c))):
            gekozen.setdefault((c["begrip"], c["jaar"], *waarden), c)
    kenmerk = sha256(json.dumps([[c["id"], c["tekst"]] for c in gekozen.values()]).encode()).hexdigest()[:4]
    return {f"{kenmerk}-{i}": c for i, c in enumerate(gekozen.values(), 1)}


def lijst(verwijzingen):
    """De links als tekst: per kaart en begrip de jaren met hun waarde, zoals de specialist ze overneemt."""
    kaarten = {}
    for sleutel, c in verwijzingen.items():
        # Tussen haakjes hoort "berekend" bij een ander getal in dezelfde regel.
        berekend = any(deel.startswith("berekend") for deel in c["tekst"].split(" · "))
        geschat = "geschat" in c["tekst"] and "≈" not in "".join(_waarden(c))
        status = ", ".join([*["berekend"] * berekend, *["geschat"] * geschat])
        kaarten.setdefault(c["kaart"], {}).setdefault(c["begrip"], []).append(
            f"{c['jaar']} {' en '.join(f'[{w}](aimm:{sleutel})' for w in _waarden(c))}{f" ({status})" if status else ""}".strip())
    return "\n\n".join("\n".join([f"{kaart}:", *(f"- {begrip}: {'; '.join(jaren)}" for begrip, jaren in begrippen.items())])
                       for kaart, begrippen in kaarten.items())


def passages(verslag):
    """Per verwijzing de passage met het verslag waar zij uit komt. De `t` onderscheidt tekst van een cijfer."""
    bron = {veld: verslag.get(veld) for veld in ("naam", "jaar", "referentie", "publicatie")}
    kenmerk = sha256(json.dumps([bron, [p["tekst"] for p in verslag["passages"]]]).encode()).hexdigest()[:4]
    return {f"{kenmerk}-t{p['nummer']}": {**bron, **p} for p in verslag["passages"]}


def passagelijst(verwijzingen):
    """De passages als citaat onder hun link. Elke regel draagt een citaatteken, zodat tekst uit het verslag nooit als opdracht begint."""
    return "\n\n".join(f"[{p['naam']}, {re.sub(r'[\[\]]', '', p['plaats'])}](aimm:{sleutel}) · {p['onderwerp']} · {_regel(' › '.join(p['koppen']))}\n"
                       + "\n".join(f"> {regel}" for regel in p["tekst"].splitlines()) for sleutel, p in verwijzingen.items())


def _regel(tekst):
    return " ".join(tekst.split())


def aangewezen(antwoord, verwijzingen):
    """De cijfers en de passages waarnaar dit antwoord verwijst, voor zover de specialist die link kreeg."""
    uit = {"verwijzingen": {}, "passages": {}}
    for sleutel in _VERWIJZING.findall(antwoord):
        if sleutel in (verwijzingen or {}):
            uit["passages" if "-t" in sleutel else "verwijzingen"][sleutel] = verwijzingen[sleutel]
    return uit


def zonder_links(tekst):
    return re.sub(r"\[([^\[\]]*)\]\(aimm:[^\s()]*\)", r"\1", tekst)


def _waarden(cijfer):
    """De waarde van een cijfer, of elke waarde als er meer onder één naam staan."""
    return cijfer.get("waarden") or [cijfer["tekst"].partition(" · ")[0]]
