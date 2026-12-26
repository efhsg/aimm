"""Wat de belegger bij een besluit vastlegt en wat latere boekjaren daarover zeggen.

Een besluit bevriest de cijfers van dat moment. Het verloop bewaart daarna per later boekjaar één uitkomst: de laatste uit
Verdienkracht, ook als die open is. AIMM vergelijkt alleen het cijfer met de grens; of de reden nog geldt, beoordeelt de belegger.
"""

from decimal import ROUND_HALF_UP, Decimal, localcontext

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
    if _loopt_achter(besluit, verloop, cijfers):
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


def beoordeel(besluit, verloop, cijfers=None):
    """Het besluit zoals het scherm het toont, met per toets de stand en over het geheel de stand die de meeste aandacht vraagt.
    `achter`: de jaarcijfers van nu bevatten minder dan de stand waarop dit oordeel rust."""
    toetsen = [_toets(besluit, toets, (verloop or {}).get("jaren", {}).get(toets["maat"], ())) for toets in besluit["toetsen"]]
    laatste = _laatste(besluit, verloop)
    return {**besluit, "toetsen": toetsen, "stand": min((t["stand"] for t in toetsen), key=_AANDACHT.index),
            "laatste": laatste, "bijgewerkt_met": (verloop or besluit)["opgehaald_op"], "achter": _loopt_achter(besluit, verloop, cijfers)}


def tegenover_model(keuze, uitkomst):
    """De modelzone van een gekoppelde berekening, en of het eigen besluit daarvan afwijkt. Zonder handelingslabel valt er niets af te wijken."""
    zone = (uitkomst.get("persoonlijk") or {}).get("zone")
    return {"zone": zone, "wijkt_af": zone in ("KOPEN", "HOUDEN", "VERKOPEN") and zone != keuze.upper()}


def _laatste(besluit, verloop):
    return max([besluit["vertrekjaar"], *(p["jaar"] for punten in (verloop or {}).get("jaren", {}).values() for p in punten)])


def _loopt_achter(besluit, verloop, cijfers):
    return not cijfers or cijfers["vertrekjaar"] < _laatste(besluit, verloop)


def _punten(besluit, maat, cijfers):
    """De punten van deze maat, of open punten als Verdienkracht het bedrijf nu met een ander model of zonder deze maat berekent."""
    if cijfers["model"] == besluit["model"] and maat in cijfers["maten"]:
        return cijfers["maten"][maat]["punten"]
    jaren = next(iter(cijfers["maten"].values()))["punten"]
    return [{"jaar": p["jaar"], "reden": "Verdienkracht berekent dit cijfer niet meer voor deze onderneming.", "beperkingen": [], "posten": []} for p in jaren]


def _verwerk(oud, nieuw, toets):
    """Het punt dat nu geldt. Wisselt de status, dan blijft wat er eerst stond erbij staan."""
    schoon = _schoon(nieuw)
    if oud is None:
        return schoon
    # Het oudste jaar van het venster mist zijn voorganger. Wat daardoor wegvalt, is geen herziening.
    if nieuw.get("zonder_voorganger") or nieuw.get("oudste") and _gelijk(oud, nieuw):
        return oud
    eerder = list(oud.get("eerder", ()))
    if _status(oud, toets) != _status(nieuw, toets):
        eerder.append({k: oud[k] for k in ("jaar", "waarde", "reden", "opgehaald_op") if k in oud})
    return {**schoon, **({"eerder": eerder} if eerder else {})}


def _schoon(punt):
    return {k: v for k, v in punt.items() if k not in ("oudste", "zonder_voorganger")}


def _gelijk(een, ander):
    if "waarde" in een and "waarde" in ander:
        return Decimal(een["waarde"]) == Decimal(ander["waarde"])
    return "waarde" not in een and "waarde" not in ander


def _herzien(besluit, toen, nu):
    """Een andere waarde, of dezelfde waarde met een ander voorbehoud of op een andere grondslag."""
    return not _gelijk(nu, toen) or nu.get("beperkingen", []) != toen.get("beperkingen", []) or nu.get("grondslag", besluit["grondslag"]) != besluit["grondslag"]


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
    uit = {**punt, "stand": _status(punt, toets)}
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
