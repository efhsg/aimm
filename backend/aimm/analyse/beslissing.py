"""Wat de belegger bij een besluit vastlegt en wat latere boekjaren daarover zeggen.

Een besluit bevriest de cijfers van dat moment. Het verloop bewaart daarna per later boekjaar één uitkomst: de laatste uit
Verdienkracht, ook als die open is. AIMM vergelijkt alleen het cijfer met de grens; of de reden nog geldt, beoordeelt de belegger.
"""

import json
from decimal import ROUND_HALF_UP, Decimal, localcontext

from .prijsgrenzen import prijsgrenzen

KEUZES = ("kopen", "houden", "verkopen", "afwachten")
RICHTINGEN = ("minstens", "hoogstens")
# In volgorde van aandacht: bij twee toetsen geldt de eerste die voorkomt.
_AANDACHT = ("buiten", "open", "binnen", "geen")
_VOORAF = 5


def leg_vast(cijfers, toetsen):
    """De gekozen toetsen met hun grens en de laatste boekjaren zoals zij nu zijn. Het nieuwste boekjaar is het vertrekjaar."""
    return {**{k: cijfers[k] for k in ("model", "grondslag", "verslag", "waarschuwing", "opgehaald_op", "vertrekjaar")},
            "toetsen": [{**toets, "naam": cijfers["maten"][toets["maat"]]["naam"], "formule": cijfers["maten"][toets["maat"]]["formule"],
                         "uitgang": [_schoon(p) for p in cijfers["maten"][toets["maat"]]["punten"][-_VOORAF:]]} for toets in toetsen]}


def volg(besluit, verloop, cijfers):
    """Het verloop met de jaarcijfers van nu erin verwerkt. Zonder jaarcijfers, of als die achterlopen bij wat al bekend was,
    blijft het verloop zoals het was."""
    if _loopt_achter(besluit, verloop, cijfers and cijfers["vertrekjaar"]):
        return verloop
    jaren = {}
    for toets in besluit["toetsen"]:
        maat = toets["maat"]
        bekend = {p["jaar"]: p for p in (verloop or {}).get("jaren", {}).get(maat, ())}
        begin = {besluit["vertrekjaar"]: toets["uitgang"][-1]}
        for punt in _punten(besluit, maat, cijfers):
            if punt["jaar"] >= besluit["vertrekjaar"]:
                nieuw = {**punt, "opgehaald_op": cijfers["opgehaald_op"], "grondslag": cijfers["grondslag"]}
                bekend[punt["jaar"]] = _verwerk((begin | bekend).get(punt["jaar"]), nieuw, toets)
        jaren[maat] = [bekend[jaar] for jaar in sorted(bekend)]
    return {"opgehaald_op": cijfers["opgehaald_op"], "jaren": jaren}


def beoordeel(besluit, verloop, nieuwste=None):
    """Het besluit zoals het scherm het toont, met per toets de stand en over het geheel de stand die de meeste aandacht vraagt.
    `nieuwste`: het laatste boekjaar van nu, of None zonder jaarcijfers. `achter`: de jaarcijfers van nu bevatten minder dan de stand waarop dit oordeel rust."""
    toetsen = [_toets(besluit, toets, (verloop or {}).get("jaren", {}).get(toets["maat"], ())) for toets in besluit["toetsen"]]
    laatste = _laatste(besluit, verloop)
    return {**besluit, "toetsen": toetsen, "stand": min((t["stand"] for t in toetsen), key=_AANDACHT.index),
            "laatste": laatste, "bijgewerkt_met": (verloop or besluit)["opgehaald_op"], "achter": _loopt_achter(besluit, verloop, nieuwste)}


def tegenover_model(keuze, basis, invoer, uitkomst):
    """(de modelzone van een gekoppelde berekening en of het eigen besluit daarvan afwijkt, per niet te lezen gegeven de fout). Zonder
    handelingslabel valt er niets af te wijken. De bewaarde uitkomst volstaat; alleen een berekening van vóór de prijsgrenzen heeft daarvoor ook
    haar invoer en `basis`, de letterlijke tekst van de grondslag, nodig. Is de zone niet te lezen, dan blijft ook de afwijking open (None)."""
    try:
        grenzen = uitkomst.get("persoonlijk") or prijsgrenzen(invoer, json.loads(basis), uitkomst)
        # Past de horizon niet binnen de prognose, dan heeft de uitkomst geen horizon en geen zone.
        zone = grenzen["zone"] if {"zone", "horizon"} & grenzen.keys() else None
    except Exception as fout:  # noqa: BLE001 - elk gebrek geldt hier hetzelfde
        return {"zone": None, "wijkt_af": None}, {"modelzone": fout}
    return {"zone": zone, "wijkt_af": zone in ("KOPEN", "HOUDEN", "VERKOPEN") and zone != keuze.upper()}, {}


def _laatste(besluit, verloop):
    return max([besluit["vertrekjaar"], *(p["jaar"] for punten in (verloop or {}).get("jaren", {}).values() for p in punten)])


def _loopt_achter(besluit, verloop, nieuwste):
    return nieuwste is None or nieuwste < _laatste(besluit, verloop)


def _punten(besluit, maat, cijfers):
    """De punten van deze maat, of open punten als Verdienkracht het bedrijf nu met een ander model of zonder deze maat berekent."""
    if cijfers["model"] == besluit["model"] and maat in cijfers["maten"]:
        return cijfers["maten"][maat]["punten"]
    jaren = next(iter(cijfers["maten"].values()))["punten"]
    return [{"jaar": p["jaar"], "reden": "Verdienkracht berekent dit cijfer niet meer voor deze onderneming.", "beperkingen": [], "posten": []} for p in jaren]


def _verwerk(oud, nieuw, toets):
    """Het punt dat nu geldt. Wisselt de status, dan blijft wat er eerst stond erbij staan."""
    if oud is None:
        return _schoon(nieuw)
    # Het oudste jaar van het venster mist zijn voorganger. Wat alleen naast die voorganger vast te stellen is, blijft zoals het was;
    # al het andere volgt de cijfers van nu.
    if nieuw.get("oudste"):
        nieuw = {**nieuw, "overgang": oud.get("overgang", [])}
    if nieuw.get("zonder_voorganger") and _zelfde_bedrag(oud, nieuw):
        nieuw = {**{k: v for k, v in nieuw.items() if k != "reden"}, **{k: oud[k] for k in ("waarde", "reden") if k in oud}, "posten": nieuw["posten"][:1] + oud["posten"][1:]}
    schoon = _schoon(nieuw)
    eerder = list(oud.get("eerder", ()))
    if _status(oud, toets) != _status(nieuw, toets):
        eerder.append({k: oud[k] for k in ("jaar", "waarde", "reden", "opgehaald_op") if k in oud})
    return {**schoon, **({"eerder": eerder} if eerder else {})}


def _schoon(punt):
    return {k: v for k, v in punt.items() if k not in ("oudste", "zonder_voorganger")}


def _zelfde_bedrag(oud, nieuw):
    """Staat het eigen bedrag van dit jaar, de eerste post, nog zoals het in de oude uitkomst telde?"""
    def eigen(punt):
        post = punt["posten"][0] if punt["posten"] else {}
        return post.get("bedrag") and Decimal(post["bedrag"]), post.get("valuta"), punt.get("start"), punt.get("datum")
    return eigen(oud) == eigen(nieuw)


def _gelijk(een, ander):
    if "waarde" in een and "waarde" in ander:
        return Decimal(een["waarde"]) == Decimal(ander["waarde"])
    return "waarde" not in een and "waarde" not in ander


def _herzien(besluit, toen, nu):
    """Een andere waarde, of dezelfde waarde met een ander voorbehoud of op een andere grondslag."""
    return not _gelijk(nu, toen) or _voorbehouden(nu) != _voorbehouden(toen) or nu.get("grondslag", besluit["grondslag"]) != besluit["grondslag"]


def _voorbehouden(punt):
    return [*punt.get("overgang", ()), *punt.get("beperkingen", ())]


def _status(punt, toets):
    """De ongeronde waarde tegenover de grens; precies op de grens telt als binnen."""
    if "waarde" not in punt:
        return "open"
    if toets["grens"] is None or not toets["richting"]:
        return None
    waarde, grens = Decimal(punt["waarde"]), Decimal(toets["grens"])
    return "binnen" if (waarde >= grens if toets["richting"] == "minstens" else waarde <= grens) else "buiten"


def _toets(besluit, toets, verloop):
    """Eén toets met zijn uitgangsjaren, de herziening van het vertrekjaar en elk later boekjaar."""
    toen = toets["uitgang"][-1]
    nu = next((p for p in verloop if p["jaar"] == besluit["vertrekjaar"] and _herzien(besluit, toen, p)), None)
    anders = nu if nu and not _gelijk(nu, toen) else None
    later = [p for p in verloop if p["jaar"] > besluit["vertrekjaar"]]
    getoond = [_toon(p, toets) for p in later]
    stand = getoond[-1]["stand"] if getoond else "geen"
    return {**toets, "grens": toets["grens"] and _kort(toets["grens"]), "stand": stand, "op_rij": _op_rij(getoond),
            "uitgang": [_toon(p, toets, anders if p is toen else None) for p in toets["uitgang"]],
            "vertrek_nu": nu and _toon(nu, toets, toen if anders else None), "later": getoond}


def _op_rij(later):
    """Hoeveel boekjaren op rij tot en met het nieuwste buiten de grens liggen. Een open of ontbrekend jaar onderbreekt de reeks."""
    aantal = 0
    for punt in reversed(later):
        if punt["stand"] != "buiten" or punt["jaar"] != later[-1]["jaar"] - aantal:
            break
        aantal += 1
    return aantal


def _toon(punt, toets, naast=None):
    uit = {**{k: v for k, v in punt.items() if k != "overgang"}, "beperkingen": _voorbehouden(punt), "stand": _status(punt, toets)}
    if "waarde" in punt:
        uit["getoond"] = _afgerond(punt["waarde"], toets["grens"], (naast or {}).get("waarde"))
    if "eerder" in punt:
        uit["eerder"] = [_toon(p, toets) for p in punt["eerder"]]
    return uit


def _afgerond(waarde, grens, naast):
    """Alleen voor weergave: twee decimalen, of zoveel meer als nodig is om de kant van de grens en het verschil met `naast` te tonen."""
    with localcontext(prec=100):
        w, g, n = (None if t is None else Decimal(t) for t in (waarde, grens, naast))
        for decimalen in range(2, 60):
            rond, ernaast = (None if x is None else x.quantize(Decimal(1).scaleb(-decimalen), ROUND_HALF_UP) for x in (w, n))
            if rond == w or (g is None or rond.compare(g) == w.compare(g)) and (n is None or rond != ernaast):
                break
        return f"{rond if rond else abs(rond):f}"


def _kort(getal):
    """De grens zoals ingevuld, zonder nullen die niets toevoegen."""
    d = Decimal(getal).normalize()
    return f"{d if d else abs(d):f}"
