"""Voor welke jaarcijfers de vergelijking tussen boekjaren begrensd is, voor welke jaren en waarom.

Een grens is een eigenschap van het bedrag met zijn eigen begin- en einddatum. Hetzelfde bedrag over hetzelfde boekjaar draagt haar daarom op
elke kaart en bij elke schermperiode. Alleen wat van het gekozen beginjaar afhangt, geldt per periode.

`bedragen` geeft per plaats van het cijfer in de jaarrij, zoals `kapitaal.marge`, een lijst met `jaren` en `tekst`; `perioden` geeft hetzelfde
per periode. Rapportage zet die bij het cijfer en beslist zelf niets. Een cijfer zonder grens staat er niet in.
"""

from collections import defaultdict

from .kerncijfers import PERIODEN
from .vergelijking import herzien_verloop, sluit_niet_aan, weken


def met_jaargrenzen(analyse, bedragen, eigen=None, per_periode=None):
    """`bedragen`: de velden van dit model die over een heel boekjaar gaan. `eigen(uit, analyse, kalender)` vult de grenzen aan die alleen
    dit model kent, `per_periode(analyse, n)` die van het beginjaar afhangen."""
    jaren = analyse["jaren"]
    if not jaren or not all("jaar" in rij for rij in jaren):
        return analyse
    uit, kalender = defaultdict(list), Kalender(jaren)
    for veld in bedragen:
        uit[veld] += kalender.grenzen({r["jaar"]: r.get("perioden", {}).get(veld, r) for r in jaren if r.get(veld) is not None})
    for veld, _, _ in analyse["kapitaal"]["maten"]:
        uit[f"kapitaal.{veld}"] += maatgrenzen(jaren, lambda r, veld=veld: r["kapitaal"][veld])
    if eigen:
        eigen(uit, analyse, kalender)
    perioden = {str(n): _gevuld(per_periode(analyse, str(n))) for n in PERIODEN} if per_periode else {}
    return {**analyse, "jaargrenzen": {"bedragen": _gevuld(uit), "perioden": perioden}}


def _gevuld(grenzen):
    return {pad: lijst for pad, lijst in grenzen.items() if lijst}


def tekst_bij(grenzen, pad, jaar):
    """Wat voor het bedrag op deze plaats in dit jaar geldt, als lijst zinnen."""
    return [g["tekst"] for g in grenzen.get(pad, ()) if jaar in g["jaren"]]


def bij_bedrag(grenzen, pad, jaar):
    """Het `voorbehoud` van een bedrag dat het zelf draagt, zoals in `cijfer.py`; leeg zonder grens."""
    return {"voorbehoud": zinnen} if (zinnen := tekst_bij(grenzen, pad, jaar)) else {}


class Kalender:
    """De boekjaren van de onderneming. Elk bedrag wordt daartegen afgezet, zodat een bedrag dat in een ander jaar ontbreekt geen andere
    uitleg krijgt."""

    def __init__(self, jaren):
        self.perioden = {r["jaar"]: r for r in jaren if r.get("start")}

    def grenzen(self, perioden):
        """Bedragen over een boekjaar zijn beperkt vergelijkbaar als dat jaar langer of korter is dan gangbaar, of niet aansluit op een
        jaar ernaast. `perioden`: per jaar met een bedrag de `start` en `datum` van dat bedrag."""
        alle = dict(sorted({**self.perioden, **perioden}.items()))
        breuken = ({"jaren": [jaar, jaar + 1], "tekst": reden} for jaar, periode in alle.items()
                   if jaar + 1 in alle and (reden := sluit_niet_aan(periode, alle[jaar + 1])))
        return [{**g, "jaren": geraakt} for g in (*_lengte(alle), *breuken) if (geraakt := [j for j in g["jaren"] if j in perioden])]


def afwijkend(per):
    """De jaren per waarde, zonder die van de gangbare waarde, en welke dat is. Zonder gangbare waarde wijkt geen jaar af van de andere; dan
    gelden zij alle. `per`: per waarde de jaren."""
    if len(per) < 2:
        return {}, None
    *zeldzaam, gewoon = sorted(per, key=lambda waarde: len(per[waarde]))
    if len(per[zeldzaam[-1]]) == len(per[gewoon]):
        return {w: per[w] for w in (*zeldzaam, gewoon)}, None
    return {w: per[w] for w in zeldzaam}, gewoon


def _lengte(perioden):
    per = defaultdict(list)
    for jaar, periode in perioden.items():
        if lengte := weken(periode):
            per[lengte].append(jaar)
    genoemd, gewoon = afwijkend(per)
    # Elk jaar noemt alleen zichzelf: welke andere jaren lang of kort zijn, verschilt per reeks en verandert dit bedrag niet.
    rest = f"een gangbaar boekjaar {gewoon}" if gewoon else "niet elk boekjaar is even lang"
    return [{"jaren": [jaar], "tekst": f"Beperkt vergelijkbaar: {jaar} telt {lengte} weken, {rest}. De bedragen zijn niet omgerekend."}
            for lengte, jaren in genoemd.items() for jaar in jaren]


def maatgrenzen(reeks, maat):
    """De breuken en voorbehouden die de uitkomst bij een maat vastlegt."""
    return [*breukgrenzen([breuk for r in reeks[1:] if (breuk := maat(r).get("breuk"))]),
            *per_tekst({r["jaar"]: maat(r).get("voorbehoud") for r in reeks})]


def herzieningsgrenzen(jaren, veld, naam):
    """Waar een herziening het verloop van dit jaarbedrag bepaalt, of waarom dat niet is vast te stellen."""
    return breukgrenzen(herzien_verloop(jaren, veld, naam))


def breukgrenzen(breuken):
    return [{"jaren": [b["van"], b["tot"]], "tekst": f"Beperkt vergelijkbaar, {b['van']}–{b['tot']}: {b['uitleg']}"} for b in breuken]


def per_tekst(teksten, schrijf=lambda jaren, tekst: tekst):
    """Eén grens per verschillende tekst, met alle jaren waarvoor zij geldt."""
    per = defaultdict(list)
    for jaar, tekst in teksten.items():
        if tekst:
            per[tekst].append(jaar)
    return [{"jaren": jaren, "tekst": schrijf(jaren, tekst)} for tekst, jaren in per.items()]
