"""De winst per aandeel per boekjaar op één aandelenbasis, alleen uit de jaarverslagen.

Een later verslag noemt eerdere jaren opnieuw, op zijn eigen aandelenbasis. De bedragen over alle gedeelde jaren bewijzen samen of
de basis gelijk bleef of dat een splitsing die het latere verslag zelf meldt haar veranderde (`Winsten.bewezen`). Sluiten zij een
andere verklaring niet uit, dan blijft de basis tussen beide verslagen onzeker en staat de reden in `breuken`.

`Winsten` beslist ook welk bedrag bij een boekjaar hoort, net als voor Prijs. Alleen waar het eigen verslag geen bruikbaar bedrag
geeft, telt hier dat uit een later verslag. De reeks is onafhankelijk van koersen en notering.
"""

from decimal import Decimal, InvalidOperation

from .historie import Winsten


def boekjaren(verslagen, splitsingsfeiten=lambda referentie: ()):
    """Elk boekjaar dat de verslagen noemen, oudste eerst. Per soort het gemelde bedrag, `waarde` op de aandelenbasis van het laatste
    verslag, de toegepaste splitsingen en de onverklaarde overgangen tot dat verslag. `splitsingsfeiten(referentie)` geeft de feiten
    over een splitsing in één indiening."""
    splitsingen, onbeslist = _splitsingen(verslagen, splitsingsfeiten)
    winsten = Winsten(verslagen, splitsingen)
    uit = []
    for jaar in sorted({v["boekjaar"] for v in verslagen} | {j["jaar"] for v in verslagen for w in v["versies"] for j in w.get("jaren", ())}):
        bron = winsten.bruikbaar(jaar, "gewoon")
        _, bedragen, reden = winsten.uit(bron, jaar)
        uit.append({"jaar": jaar, **({"reden": reden} if reden else {}), "bedragen": {
            soort: _op_laatste_basis(b, winsten, bron, soort, onbeslist) for soort, b in bedragen.items()}})
    return uit


def _gat(na, tot):
    """Zonder gedeeld jaar bewijst niets dat de aandelenbasis gelijk bleef. Na het laatste verslag valt er niets te vergelijken."""
    return tot and {"soort": "gat", "na": na, "tot": tot}


def _op_laatste_basis(bedrag, winsten, i, soort, onbeslist):
    uit = {k: bedrag[k] for k in ("reden", "valuta", "voortgezet", "verslag", "feit") if k in bedrag}
    if bedrag["waarde"] is None:
        return {**uit, "waarde": None}
    breuken = []
    while i < len(winsten.verslagen):
        volgende, reden = winsten.stap(i, soort, _gat)
        reden = reden or onbeslist.get((i, soort))
        breuken += [reden] if reden else []
        i = volgende
    if bedrag["basis"] is None:
        return {**uit, "waarde": None, "reden": "Niet vast te stellen of dit bedrag een splitsing al bevat."}
    splitsingen, waarde = winsten.splitsingen[bedrag["basis"]:], Decimal(bedrag["waarde"])
    for s in splitsingen:
        waarde = waarde * Decimal(s["oud"]) / Decimal(s["nieuw"])
    return {**uit, "gemeld": bedrag["waarde"], "waarde": str(waarde), "splitsingen": splitsingen, "breuken": breuken}


def _splitsingen(verslagen, splitsingsfeiten):
    """(splitsingen, onbeslist). Per verslag de gemelde splitsing die de cijfers over gedeelde jaren bewijzen. `datum` is het einde van
    dat boekjaar: de bedragen in dit verslag bevatten haar, die in eerdere verslagen niet. `onbeslist` noemt per (verslag, soort) de
    gemelde verhouding die de bedragen niet bevestigen en niet uitsluiten, zoals wanneer beide op 0,01 zijn afgerond."""
    winsten, per_verslag, onbeslist, gemeld = Winsten(verslagen, []), {}, {}, {}
    for i, versies in enumerate(winsten.versies):
        for soort in {s for v in versies for j in v["jaren"] for s in j["bedragen"]}:
            n, reden = winsten.stap(i, soort, _gat)
            if n == len(verslagen) or not (paren := winsten.paren(i, n, soort)):
                continue
            if n not in gemeld:
                gemeld[n] = {v: feit for versie in verslagen[n]["versies"] for feit in splitsingsfeiten(versie["referentie"])
                             for v in _verhoudingen(feit["waarde"])}
            factoren = {nieuw / oud: (nieuw, oud) for nieuw, oud in gemeld[n]}
            bewezen = [f for f in (1, *factoren) if winsten.bewezen(paren, f, (1, *factoren))]
            if len(bewezen) == 1 and bewezen != [1]:
                nieuw, oud = factoren[bewezen[0]]
                per_verslag[n] = {"datum": verslagen[n]["eind"], "nieuw": str(nieuw), "oud": str(oud), "verslag": verslagen[n]["boekjaar"],
                                  "feit": gemeld[n][nieuw, oud]}
            elif bewezen != [1] and not reden:
                onbeslist[i, soort] = {"soort": "onbeslist", "verslag": verslagen[n]["boekjaar"], "verhoudingen": sorted({
                    f["waarde"] for f in gemeld[n].values()})}
    return [per_verslag[n] for n in sorted(per_verslag)], onbeslist


def _verhoudingen(waarde):
    """(nieuwe, oude aandelen) die een gemelde verhouding kan betekenen: bij een samenvoeging staat zij soms omgekeerd."""
    try:
        getal = Decimal(waarde)
    except InvalidOperation:
        return []
    return [(getal, Decimal(1)), (Decimal(1), getal)] if getal.is_finite() and getal > 0 and getal != 1 else []
