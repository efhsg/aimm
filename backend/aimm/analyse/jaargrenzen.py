"""Voor welke jaarcijfers de vergelijking tussen boekjaren begrensd is, voor welke jaren en waarom.

Per periode en per plaats van het cijfer in de jaarrij, zoals `kapitaal.marge`: een lijst met `jaren` en `tekst`. Rapportage zet die
bij het cijfer, op elke kaart die het toont, en beslist zelf niets. Een cijfer zonder grens staat er niet in.
"""

from collections import defaultdict

from .kerncijfers import PERIODEN
from .vergelijking import jaren_tekst, sluit_niet_aan, weken


def met_jaargrenzen(analyse, bedragen, eigen=None):
    """`bedragen`: de velden van dit model die over een heel boekjaar gaan. `eigen(uit, analyse, reeks, n)` vult de grenzen aan die
    alleen dit model kent."""
    jaren = analyse["jaren"]
    if jaren and all("jaar" in rij for rij in jaren):
        analyse["jaargrenzen"] = {str(n): _periode(analyse, jaren[-n:], str(n), bedragen, eigen) for n in PERIODEN}
    return analyse


def _periode(analyse, reeks, n, bedragen, eigen):
    uit = defaultdict(list)
    for veld in bedragen:
        uit[veld] += boekjaargrenzen({r["jaar"]: r.get("perioden", {}).get(veld, r) for r in reeks if r.get(veld) is not None})
    for veld, _, _ in analyse["kapitaal"]["maten"]:
        uit[f"kapitaal.{veld}"] += maatgrenzen(reeks, lambda r, veld=veld: r["kapitaal"][veld])
    if eigen:
        eigen(uit, analyse, reeks, n)
    return {pad: grenzen for pad, grenzen in uit.items() if grenzen}


def boekjaargrenzen(perioden):
    """Bedragen over een boekjaar zijn beperkt vergelijkbaar als dat jaar langer of korter is dan de andere, of niet aansluit op
    het volgende. `perioden`: per jaar met een bedrag de `start` en `datum` van dat bedrag."""
    return [*_lengte(perioden), *({"jaren": [jaar, jaar + 1], "tekst": reden} for jaar, periode in perioden.items()
                                  if jaar + 1 in perioden and (reden := sluit_niet_aan(periode, perioden[jaar + 1])))]


def _lengte(perioden):
    per = defaultdict(list)
    for jaar, periode in perioden.items():
        if lengte := weken(periode):
            per[lengte].append(jaar)
    if len(per) < 2:
        return []
    *afwijkend, gewoon = sorted(per, key=lambda lengte: len(per[lengte]))
    # Zonder gangbare lengte wijkt geen jaar af van de andere; dan geldt de grens voor alle.
    gedeeld = len(per[afwijkend[-1]]) == len(per[gewoon])
    genoemd = [*afwijkend, gewoon] if gedeeld else afwijkend
    delen = [f"{jaren_tekst(per[lengte])} {'tellen' if len(per[lengte]) > 1 else 'telt'} {lengte} weken" for lengte in genoemd]
    return [{"jaren": sorted(jaar for lengte in genoemd for jaar in per[lengte]),
             "tekst": f"Beperkt vergelijkbaar: {', '.join([*delen, *([] if gedeeld else [f'de andere boekjaren {gewoon}'])])}. "
                      "De bedragen zijn niet omgerekend."}]


def maatgrenzen(reeks, maat):
    """De breuken en voorbehouden die de uitkomst bij een maat vastlegt. Het eerste jaar heeft in deze periode geen voorganger."""
    return [*breukgrenzen([breuk for r in reeks[1:] if (breuk := maat(r).get("breuk"))]),
            *per_tekst({r["jaar"]: maat(r).get("voorbehoud") for r in reeks})]


def breukgrenzen(breuken):
    return [{"jaren": [b["van"], b["tot"]], "tekst": f"Beperkt vergelijkbaar, {b['van']}–{b['tot']}: {b['uitleg']}"} for b in breuken]


def per_tekst(teksten, schrijf=lambda jaren, tekst: tekst):
    """Eén grens per verschillende tekst, met alle jaren waarvoor zij geldt."""
    per = defaultdict(list)
    for jaar, tekst in teksten.items():
        if tekst:
            per[tekst].append(jaar)
    return [{"jaren": jaren, "tekst": schrijf(jaren, tekst)} for tekst, jaren in per.items()]
