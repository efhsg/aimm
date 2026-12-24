"""De winst per aandeel per boekjaar op één aandelenbasis, alleen uit de jaarverslagen.

Een later verslag noemt eerdere jaren opnieuw, op zijn eigen aandelenbasis. Hetzelfde bedrag over een gedeeld jaar bewijst dat de
basis gelijk bleef. Wijkt het bedrag af, dan telt alleen de verhouding van een splitsing die dat latere verslag zelf meldt en die
het verschil verklaart. Anders blijft de basis tussen beide verslagen onzeker en staat de reden in `breuken`.

Welk bedrag bij een boekjaar hoort, beslist `Winsten`, net als voor Prijs. Zo rusten beide op dezelfde bedragen, en is deze reeks
onafhankelijk van koersen en notering.
"""

from decimal import Decimal, InvalidOperation

from .historie import Winsten, sluit_aan


def boekjaren(verslagen, splitsingsfeiten=lambda referentie: ()):
    """Elk boekjaar dat de verslagen noemen, oudste eerst. Per soort het gemelde bedrag, `waarde` op de aandelenbasis van het laatste
    verslag, de toegepaste splitsingen en de onverklaarde overgangen tot dat verslag. `splitsingsfeiten(referentie)` geeft de feiten
    over een splitsing in één indiening."""
    winsten = Winsten(verslagen, _splitsingen(verslagen, splitsingsfeiten))
    uit = []
    for jaar in sorted({v["boekjaar"] for v in verslagen} | {j["jaar"] for v in verslagen for w in v["versies"] for j in w.get("jaren", ())}):
        _, bedragen, reden = winsten.jaar(jaar)
        bron = winsten.bron(jaar)
        uit.append({"jaar": jaar, **({"reden": reden} if reden else {}), "bedragen": {
            soort: _op_laatste_basis(b, winsten, bron, soort) for soort, b in bedragen.items()}})
    return uit


def _gat(na, tot):
    """Zonder gedeeld jaar bewijst niets dat de aandelenbasis gelijk bleef. Na het laatste verslag valt er niets te vergelijken."""
    return tot and {"soort": "gat", "na": na, "tot": tot}


def _op_laatste_basis(bedrag, winsten, i, soort):
    uit = {k: bedrag[k] for k in ("reden", "valuta", "voortgezet", "verslag", "feit") if k in bedrag}
    if bedrag["waarde"] is None:
        return {**uit, "waarde": None}
    breuken = []
    while i < len(winsten.verslagen):
        i, reden = winsten.stap(i, soort, _gat)
        breuken += [reden] if reden else []
    if bedrag["basis"] is None:
        return {**uit, "waarde": None, "reden": "Niet vast te stellen of dit bedrag een splitsing al bevat."}
    splitsingen, waarde = winsten.splitsingen[bedrag["basis"]:], Decimal(bedrag["waarde"])
    for s in splitsingen:
        waarde = waarde * Decimal(s["oud"]) / Decimal(s["nieuw"])
    return {**uit, "gemeld": bedrag["waarde"], "waarde": str(waarde), "splitsingen": splitsingen, "breuken": breuken}


def _splitsingen(verslagen, splitsingsfeiten):
    """Per verslag dat de cijfers over gedeelde jaren omrekent de splitsing die dat verklaart. `datum` is het einde van dat boekjaar:
    de bedragen in dit verslag bevatten haar, die in eerdere verslagen niet."""
    winsten, per_verslag = Winsten(verslagen, []), {}
    for i, versies in enumerate(winsten.versies):
        for soort in {s for v in versies for j in v["jaren"] for s in j["bedragen"]}:
            n, reden = winsten.stap(i, soort, _gat)
            if not reden or reden["soort"] != "vergelijking" or n in per_verslag:
                continue
            paren = [(x, y) for _, (_, x), (_, y) in winsten.paren(i, n, soort)]
            passend = {}
            for feit in (f for v in verslagen[n]["versies"] for f in splitsingsfeiten(v["referentie"])):
                for nieuw, oud in _verhoudingen(feit["waarde"]):
                    if any(sluit_aan(x, y, nieuw / oud) for x, y in paren):
                        passend.setdefault((nieuw, oud), feit)
            if len(passend) == 1:
                (nieuw, oud), feit = passend.popitem()
                per_verslag[n] = {"datum": verslagen[n]["eind"], "nieuw": str(nieuw), "oud": str(oud), "verslag": verslagen[n]["boekjaar"],
                                  "feit": feit}
    return [per_verslag[n] for n in sorted(per_verslag)]


def _verhoudingen(waarde):
    """(nieuwe, oude aandelen) die een gemelde verhouding kan betekenen: bij een samenvoeging staat zij soms omgekeerd."""
    try:
        getal = Decimal(waarde)
    except InvalidOperation:
        return []
    return [(getal, Decimal(1)), (Decimal(1), getal)] if getal.is_finite() and getal > 0 and getal != 1 else []
