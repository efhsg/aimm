"""Of de koersreeks mag doorlopen over een dag waarop het aandeel op zijn beurs een nieuwe ISIN kreeg.

Dat mag alleen met twee bewijzen samen. De verwaterde winst per aandeel over gedeelde boekjaren is gelijk in het laatste verslag dat
vóór de wissel bekend was en het eerste waarvan de jaarrekening de wissel kon verwerken. En een verslag zegt uitdrukkelijk dat elk oud
aandeel van elke betrokken soort één nieuw aandeel werd. Gelijke winst alleen volstaat niet: bij een omruil met een uitkering tegen reële waarde
past IFRS de eerdere winst per aandeel niet aan (IAS 33.29), zoals bij ASML in 2012. Elke twijfel laat de reeks op de wisseldag beginnen.
"""

from datetime import date, timedelta

from . import koersreeks
from .historie import Winsten
from .lezers.identificatie import noemt

# Zo ver kan een melding van dezelfde gebeurtenis naast de eerste handelsdag liggen: een omruil in het weekend, een splitsing bij EODHD.
_OMRUIL, _SPLITSING = timedelta(days=7), timedelta(days=31)


def begin(begin, regels, isin, beurs, aandeel, splitsingen):
    """Het begin van de koersreeks, na elke bewezen wissel terug tot het begin van de eerdere notering.

    `doorloop` noemt de bewezen wissels, de nieuwste eerst, en `wissel` de eerste zonder bewijs, met in `reden` waarom als de
    verslagen er iets over zeggen. Daar begint de reeks dan."""
    if begin["soort"] != "beurs":
        return begin
    doorloop = []
    while w := koersreeks.wissel(regels, isin, beurs):
        bewijs = _weeg(w, aandeel or {}, splitsingen)
        if "reden" in bewijs:
            begin = {**begin, "wissel": {**w, **bewijs}}
            break
        doorloop.append({**w, **bewijs})
        begin = {**begin, "soort": "voorganger", "vanaf": w["vanaf"]}
        if len(w["eerder"]) > 1:
            break  # van samengevoegde soorten is niet bekend bij welke de koersen horen; hun begin is dan de grens
        isin, = w["eerder"]
    return {**begin, "doorloop": doorloop} if doorloop else begin


def _weeg(w, aandeel, splitsingen):
    if "onvolledig" in w:
        return {"reden": {"soort": "handelsdagen"}}
    dag = w["datum"]
    verslagen = sorted(filter(None, [*aandeel.get("verslagen", ()), aandeel.get("voor_esef")]), key=lambda v: v["eind"])
    # Een splitsing op de wisseldag hoort bij de omruil zelf en verklaart geen verschil; elke andere wel.
    lijst = splitsingen.get("lijst", [])
    bij = [s for s in lijst if any(_nabij(s[k], dag, _SPLITSING) for k in ("datum", "gemeld") if k in s)]
    rest = [s for s in lijst if s not in bij]

    def met(v, telt):
        versies = [w for w in v["versies"] if "jaren" in w and w.get("bekend_op") and telt(w)]
        return {**v, "versies": versies} if versies else None

    voor = next((v for verslag in reversed(verslagen) if (v := met(verslag, lambda versie: versie["bekend_op"] < dag))), None)
    if voor is None:
        return {"reden": {"soort": "geen_verslag"}}
    for verslag in verslagen:
        na = met(verslag, lambda versie: verslag["eind"] >= dag or (versie.get("goedgekeurd") or "") > dag)
        if na is None or verslag["eind"] <= voor["eind"]:
            continue
        if any(s != "alle" for v in (voor, na) for versie in v["versies"] for j in versie["jaren"] for s in j["bedragen"]):
            return {"reden": {"soort": "per_soort"}}
        winsten = Winsten([voor, na], rest)
        gedeeld = winsten.gedeeld(0, 1, "alle")
        if open_ := [(p[0], v) for p in gedeeld for v, (_, waarde) in zip((voor, na), p[1:]) if waarde is None]:
            jaar, v = max(open_, key=lambda o: o[0])
            return {"reden": {"soort": "tegenstrijdig", "jaar": jaar, "verslag": v["boekjaar"]}}
        # Twee keer nul zegt niets over de verhouding; nul naast een bedrag is een andere winst.
        if paren := [p for p in gedeeld if p[1][1] or p[2][1]]:
            break
    else:
        return {"reden": {"soort": "geen_verslag"}}

    # Het nieuwste gedeelde jaar, of het nieuwste dat afwijkt.
    afwijkend = [p for p in paren if not winsten.klein_herzien([p])]
    gelijk = winsten.klein_herzien(paren)
    jaar, (eerst, van), (later, naar) = max(paren if gelijk else afwijkend or paren, key=lambda p: p[0])
    bewijs = {"winst": {"jaar": jaar, "valuta": eerst["valuta"], "van": str(van), "naar": str(naar)},
              "voor": _verslag(voor, eerst, jaar), "na": _verslag(na, later, jaar)}
    if not gelijk:
        return {**bewijs, "reden": {"soort": "winst" if winsten.verschilt(paren) else "afronding"}}
    if "lijst" not in splitsingen or splitsingen["tot"] < dag:
        return {**bewijs, "reden": {"soort": "splitsingshistorie"}}
    if bij:
        return {**bewijs, "reden": {"soort": "splitsing", **{k: bij[-1][k] for k in ("datum", "nieuw", "oud")}}}
    omruil = _omruil([na, *verslagen], w)
    return {**bewijs, "een_op_een": omruil} if omruil else {**bewijs, "reden": {"soort": "onbevestigd"}}


def _omruil(verslagen, w):
    """De eerste uitdrukkelijke bevestiging van één op één rond de wisseldag voor precies de soorten die toen vervielen."""
    for v in verslagen:
        for versie in v["versies"]:
            for o in versie.get("een_op_een") or ():
                if _nabij(o["datum"], w["datum"], _OMRUIL) and _dekt(o["soorten"], w["namen"]):
                    return {**o, "verslag": v["boekjaar"], "referentie": versie["referentie"], "link": versie.get("link")}
    return None


def _dekt(soorten, namen):
    """Of elke soort uit de zin bij één vervallen ISIN hoort en andersom. Een letter moet in de naam bij FIRDS staan;
    zonder letter kan alleen één soort bij één ISIN horen."""
    if len(soorten) == len(namen) == 1 and len(soorten[0]) > 1:
        return True
    bij = [[s for s in soorten if any(noemt(n, s) for n in ns)] for ns in namen.values()]
    return all(len(b) == 1 for b in bij) and sorted(b[0] for b in bij) == sorted(soorten)


def _verslag(verslag, versie, jaar):
    """Het verslag zoals de kaart het noemt, met de winst per aandeel waarop de vergelijking rust."""
    feit = next(j["bedragen"]["alle"].get("feit") for j in versie["jaren"] if j["jaar"] == jaar)
    return {"boekjaar": verslag["boekjaar"], "feit": feit,
            **{k: versie[k] for k in ("soort", "referentie", "bekend_op", "bekend_soort", "goedgekeurd") if versie.get(k)}}


def _nabij(een, ander, speling):
    return abs(date.fromisoformat(een) - date.fromisoformat(ander)) <= speling
