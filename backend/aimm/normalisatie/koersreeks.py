"""De slotkoersen van één notering op de basis van de laatste koers: hetzelfde effect en hetzelfde aandeel.

Alleen aantoonbaar vergelijkbare koersen blijven over. Waar de reeks korter wordt, staat de reden erbij.
"""

from collections import Counter
from datetime import date, timedelta
from math import log

from ..noteringen import HANDELSPLAATSEN

# Een handelsplaats die een ISIN vervangt, begint binnen deze termijn met de opvolger.
_OPVOLGING = timedelta(days=7)
# Een langere onderbreking, of een sprong die geen splitsing verklaart, kan een ander effect of een andere eenheid zijn.
_ONDERBREKING = timedelta(days=60)
_SPRONG = log(5)
# Een dividend verandert de verhouding met de gecorrigeerde koers zelden zoveel; zonder gemelde splitsing is dat onzeker.
_CORRECTIE = log(1.2)
# Zo ver kan de koersreeks naast de gemelde datum van een splitsing op de nieuwe basis overgaan.
_VERSCHUIVING = timedelta(days=31)
# EODHD levert gecorrigeerde koersen met vier decimalen.
_AFRONDING = 0.0001


def begin(regels, isin, beurs):
    """Wanneer de handel onder dit ISIN op deze beurs begon, of wat daarover vaststaat.

    `beurs`: de eerste handelsdag op de beurs zelf. `wisseling`: andere handelsplaatsen vervingen op één dag een eerder
    ISIN van dezelfde soort door dit ISIN. Dat bewijst de eerste dag op deze beurs niet; daarom telt pas de dag erna.
    `vervangen`: de beurs noemt alleen een ander ISIN. `onbevestigd`: geen datum en geen aanwijzing voor een wisseling.
    """
    regels = [r for r in regels if r.start]
    eigen = {r.mic: r for r in regels if r.isin == isin}
    plaatsen = HANDELSPLAATSEN.get(beurs, ())
    if direct := [eigen[mic] for mic in plaatsen if mic in eigen]:
        eerste = min(direct, key=lambda r: r.start)
        return {"soort": "beurs", "vanaf": eerste.start.isoformat(), "mic": eerste.mic}

    soorten = {r.soort for r in eigen.values()}
    ander = [r for r in regels if r.isin != isin and r.soort in soorten]
    wissels = [(eigen[r.mic].start, r) for r in ander if r.eind and r.mic in eigen
               and timedelta(0) <= eigen[r.mic].start - r.eind <= _OPVOLGING]
    if wissels:
        aantallen = Counter(dag for dag, _ in {(dag, r.mic) for dag, r in wissels})
        dag, aantal = max(aantallen.items(), key=lambda paar: (paar[1], paar[0]))
        # Handelde dit ISIN al op meer plaatsen, dan bestond het naast het andere en verving het dat niet.
        if aantal > sum(r.start < dag for r in eigen.values()):
            return {"soort": "wisseling", "vanaf": (dag + timedelta(days=1)).isoformat(), "datum": dag.isoformat(),
                    "handelsplaatsen": aantal, "eerder": sorted({r.isin for d, r in wissels if d == dag})}
    if oud := sorted({r.isin for r in ander if r.mic in plaatsen}):
        return {"soort": "vervangen", "eerder": oud}
    return {"soort": "onbevestigd"}


def wissel(regels, isin, beurs):
    """De dag waarop dit ISIN op de beurs zelf een of meer eerdere ISIN's van dezelfde soort opvolgde, of None. `laatste` is hun laatste
    handelsdag, `vanaf` de eerste dag waarop zij daar alle aantoonbaar handelden en `namen` hoe FIRDS ze daar noemt.

    `elders` noemt ISIN's die rond die dag alleen op andere handelsplaatsen eindigden. Dat zegt niets over hun handel op deze beurs,
    maar laat zien welke regels ontbreken. Mist van een ISIN een begindag, een einddag of elke regel, dan noemt `onvolledig` het en
    ontbreekt `vanaf`: de reeks kan dan niet doorlopen."""
    hier = [r for r in regels if r.mic in HANDELSPLAATSEN.get(beurs, ())]
    eigen = [r for r in hier if r.isin == isin]
    if not (starts := [r.start for r in eigen if r.start]):
        return None
    start, soorten, eerder = min(starts), {r.soort for r in eigen}, {}
    for r in hier:
        if r.isin != isin and r.soort in soorten and (r.start is None or r.start < start):
            eerder.setdefault(r.isin, []).append(r)
    # Wat ruim voor de wisseldag eindigde, hoort bij een eerdere wissel. Wat er aantoonbaar overheen liep, is niet opgevolgd.
    rond = {i: rs for i, rs in eerder.items() if any(r.eind is None or start - r.eind <= _OPVOLGING for r in rs)}
    opgevolgd = {i: rs for i, rs in rond.items() if all(r.eind and r.eind < start for r in rs)}
    elders = {r.isin for r in regels if r.soort in soorten and r.eind and abs(start - r.eind) <= _OPVOLGING} - {r.isin for r in hier}
    if not opgevolgd and not elders:
        return None
    onvolledig = elders | {i for i, rs in rond.items() if not any(r.start for r in rs) or any(r.eind is None for r in rs)}
    if len(starts) < len(eigen):
        onvolledig.add(isin)
    oud = sorted({*opgevolgd, *onvolledig} - {isin})
    uit = {"datum": start.isoformat(), "eerder": oud, "namen": {i: sorted({r.naam for r in rond.get(i, ()) if r.naam}) for i in oud}}
    if onvolledig:
        return {**uit, "onvolledig": sorted(onvolledig), "elders": sorted(elders)}
    return {**uit, "laatste": max(r.eind for rs in opgevolgd.values() for r in rs).isoformat(),
            "vanaf": max(min(r.start for r in rs if r.start) for rs in opgevolgd.values()).isoformat()}


def verdwenen(vorige, regels, beurs):
    """De ISIN's met een regel op deze beurs die er nu niet meer staat. FIRDS houdt ook vervallen effecten, dus dan is het antwoord onvolledig."""
    def plaatsen(rs):
        return {(r.isin, r.mic) for r in rs if r.mic in HANDELSPLAATSEN.get(beurs, ())}

    return sorted({isin for isin, _ in plaatsen(vorige) - plaatsen(regels)})


def na_vervanging(begin, vervanging):
    """Het begin als alleen het jaarverslag een vervanging van aandelen meldt. Die datum is geen eerste handelsdag: een beurs
    kan enkele dagen later overgaan. Daarom telt pas een koers van na de termijn waarbinnen handelsplaatsen opvolgen."""
    vanaf = date.fromisoformat(vervanging["datum"]) + _OPVOLGING + timedelta(days=1)
    return {**begin, "soort": "verslag", "vanaf": vanaf.isoformat(), **vervanging}


def overgangen(dagen, lijst, exdagen):
    """De splitsingen met als `datum` de eerste koersdag op de nieuwe basis; wijkt de melding daarvan af, dan staat die in `gemeld`.

    Alleen een splitsing die op de gemelde datum niet in koers en correctie te zien is, kan verschuiven. Het bewijs is een
    sprong in EODHD's eigen correctie die tot op de afronding de factor is, op een dag zonder dividend.
    Of ook de koers daarbij past, beslist `verwerkt` daarna zoals bij elke splitsing. Eén overgang onderbouwt één omrekening:
    passen meer sprongen bij een melding of meer meldingen bij een koersdag, dan is de splitsing `meerduidig`. Daarom telt ook
    de zichtbare overgang van een andere melding met dezelfde factor als passend, zelfs op een dag met dividend."""
    paren = list(zip(dagen, list(dagen)[1:]))

    def koersdag(datum):
        return next((na for voor, na in paren if voor < datum <= na), None)

    def plaats(s):
        gemeld, factor = date.fromisoformat(s["datum"]), _factor(s)
        gedeeld = {koersdag(a["datum"]) for a in lijst if a is not s and _factor(a) == factor and verwerkt(dagen, a) is False}
        van, tot = ((gemeld + n * _VERSCHUIVING).isoformat() for n in (-1, 1))
        passend = [na for voor, na in paren if van <= na <= tot and (na in gedeeld or (
            _past(dagen[voor], dagen[na], factor) and not any(voor < ex <= na for ex in exdagen)))]
        bij = koersdag(s["datum"])
        if not passend or bij in passend or bij and verwerkt(dagen, s) is False:
            return s
        return {**s, "datum": passend[-1], "gemeld": s["datum"], **({"meerduidig": True} if len(passend) > 1 else {})}

    uit = sorted(map(plaats, lijst), key=lambda s: s["datum"])
    aantal = Counter(koersdag(s["datum"]) for s in uit)
    return [{**s, "meerduidig": True} if (dag := koersdag(s["datum"])) and aantal[dag] > 1 else s for s in uit]


def _factor(splitsing):
    return log(float(splitsing["nieuw"]) / float(splitsing["oud"]))


def _past(voor, na, factor):
    sprong = _correctiesprong(voor, na)
    return sprong is not None and abs(sprong - factor) <= 1e-5 + _AFRONDING * float(1 / voor[1] + 1 / na[1])


def vergelijkbaar(dagen, deler, begin, splitsingen):
    """De punten op de basis van de laatste koers, met de splitsingen en waarom de reeks later begint dan geleverd.

    `dagen`: per dag de geleverde slotkoers en de door EODHD gecorrigeerde koers."""
    if not dagen:
        return {"punten": [], "splitsingen": [], "grenzen": []}
    data = list(dagen)
    laatste = data[-1]
    grenzen = []

    def begrens(vanaf, soort, **extra):
        nonlocal data
        if data[0] < vanaf:
            data = [d for d in data if d >= vanaf] or [laatste]
            grenzen.append({"vanaf": data[0], "soort": soort, **extra})

    if begin["soort"] != "onbevestigd":
        begrens(begin.get("vanaf", laatste), begin["soort"])
    lijst = splitsingen.get("lijst", [])
    if vanaf := _onderbroken(dagen, data, {s["datum"] for s in lijst}):
        begrens(vanaf, "onderbreking")
    # Buiten de opgevraagde periode van de splitsingen telt alleen wat EODHD's eigen correctie en de koers zelf uitsluiten.
    dekking = splitsingen.get("vanaf"), splitsingen.get("tot")
    if vanaf := _ongedekt(dagen, data, *dekking):
        begrens(vanaf, "splitsingshistorie", van=dekking[0], tot=dekking[1])

    toegepast = []
    for s in sorted(lijst, key=lambda s: s["datum"], reverse=True):
        voor, na = (max((d for d in data if d < s["datum"]), default=None),
                    min((d for d in data if d >= s["datum"]), default=None))
        if voor is None or na is None:
            continue
        al = verwerkt(dagen, s)
        if al is None:
            begrens(na, "splitsing", **s)
            break
        toegepast.append({**s, "verwerkt": al, "voor": {"datum": voor, "geleverd": str(dagen[voor][0])},
                          "na": {"datum": na, "geleverd": str(dagen[na][0])}})

    nog = [s for s in toegepast if not s["verwerkt"]]

    def koers(dag):
        waarde = dagen[dag][0] / deler
        for s in nog:
            if dag < s["datum"]:
                waarde = waarde * type(waarde)(s["oud"]) / type(waarde)(s["nieuw"])
        return str(waarde)

    punten = [[d, koers(d)] for d in data]
    per_dag = dict(punten)
    for s in toegepast:
        for kant in (s["voor"], s["na"]):
            kant["vergelijkbaar"] = per_dag[kant["datum"]]
    return {"punten": punten, "splitsingen": toegepast[::-1], "grenzen": grenzen}


def _verhouding(voor, na):
    return log(voor / na)


def _correctie(dag):
    """De koers gedeeld door de gecorrigeerde koers: verandert alleen door een splitsing of dividend."""
    return dag[0] / dag[1] if dag[1] else None


def verwerkt(dagen, splitsing):
    """Of alle geleverde koersen van vóór deze splitsing haar al bevatten; None als dat onzeker is."""
    voor, na = (max((d for d in dagen if d < splitsing["datum"]), default=None),
                min((d for d in dagen if d >= splitsing["datum"]), default=None))
    if voor is None or na is None:
        return False  # de reeks reikt nog niet tot over de splitsing
    if splitsing.get("meerduidig"):
        return None
    return _verwerkt(dagen[voor], dagen[na], float(splitsing["nieuw"]) / float(splitsing["oud"]))


def _verwerkt(voor, na, factor):
    """Of de geleverde koersen een splitsing al bevatten; None als koers en correctie dat niet allebei uitwijzen."""
    sprongen = [_verhouding(voor[0], na[0])]
    if (sprong := _correctiesprong(voor, na)) is not None:
        sprongen.append(sprong)
    delen = [sprong / log(factor) for sprong in sprongen]
    if all(2 / 3 <= deel <= 4 / 3 for deel in delen):
        return False
    return True if all(abs(deel) <= 1 / 3 for deel in delen) else None


def _onderbroken(dagen, data, splitsdagen):
    """De eerste dag na de laatste onderbreking of onverklaarde sprong, of None."""
    for voor, na in zip(data[-2::-1], data[:0:-1]):
        gesplitst = any(voor < s <= na for s in splitsdagen)
        if (date.fromisoformat(na) - date.fromisoformat(voor) > _ONDERBREKING
                or not gesplitst and (abs(_verhouding(dagen[voor][0], dagen[na][0])) > _SPRONG
                                      or abs(_correctiesprong(dagen[voor], dagen[na]) or 0) > _CORRECTIE)):
            return na


def _correctiesprong(voor, na):
    """Hoeveel de verhouding met de gecorrigeerde koers verandert, of None zonder die koers."""
    return _verhouding(_correctie(voor), _correctie(na)) if voor[1] and na[1] else None


def _ongedekt(dagen, data, van, tot):
    """De eerste dag na de laatste mogelijke splitsing die de opgehaalde historie niet dekt, of None."""
    for voor, na in zip(data[-2::-1], data[:0:-1]):
        if van and van <= voor and na <= tot:
            continue
        sprong = _correctiesprong(dagen[voor], dagen[na])
        if (sprong is None or abs(sprong) > 0.005
                or abs(_verhouding(dagen[voor][0], dagen[na][0])) > log(1.25)):
            return na
