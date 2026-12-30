"""Koers, jaarwinst per aandeel en koers / winst op dezelfde tijdas: waar kwam de koersverandering vandaan?

Op elke koersdag telt de winst van het nieuwste boekjaar waarvan het jaarverslag die dag aantoonbaar bekend was (een `vak`).
Koers en winst staan op de aandelenbasis van de koerslijn. Verschilt de valuta, dan rekent koers / winst om met de wisselkoers
van dezelfde dag. Zo is de factor van de koers altijd die van de winst in koersvaluta maal die van koers / winst.

Wat aan een begin of einde openblijft, opent alleen wat ervan afhangt; de koersverandering zelf blijft altijd staan.
Zonder oordeel: dat koers / winst hoger is dan aan eerdere jaareinden, zegt niet dat de prijs te hoog is.
"""

from decimal import ROUND_HALF_UP, Decimal

from .kerncijfers import dagtekst, overgang_in_woorden
from .nietzinvol import niet_zinvol
from .notatie import winst_per_aandeel

# Vanaf zoveel jaareinden zegt hun laagste en hoogste koers / winst iets.
MINIMUM = 3
_WERKWOORD = {1: "steeg", 0: "bleef gelijk", -1: "daalde"}
# `bekend`: jaarcijfers van een eerdere versie noemen de dag, maar niet of het de publicatie of de registratie was.
_BEKEND = {"publicatie": "gepubliceerd op", "register": "in het register sinds", "indiening": "ingediend bij de SEC op", "bekend": "bekend op"}


def koers_en_winst(jaren, reden, punten, vensters, valuta, wisselkoersen, historie, eerder=None):
    """(verloop, per venster de drie veranderingen met de leeszin).

    `jaren`: per boekjaar de dag waarop zijn verslag bekend was (`vanaf`) en `waarde`, de winst per aandeel op de aandelenbasis van de
    lijn, of de `reden` waarom die niet telt. `vensters`: per periode begin, einde en verandering van de koers.
    `eerder`: waarom er geen ouder jaarverslag telt; het staat bij een begin zonder bekend verslag.
    In `verloop` staan de dagen met een uitkomst in `verhoudingen` en alle andere in `zonder`: per reden de dagen, met `niet_zinvol` bij verlies.
    `wisselkoersen` heeft per winstvaluta de onafgeronde koers van elke dag waarop een winst is omgerekend."""
    vakken = [{**v, **_soort(v)} for v in _vakken(jaren) if v["vanaf"] <= punten[-1][0]] if punten else []
    dagen, verhoudingen, zonder_waarde, gemist, omgerekend = {}, [], {}, [], {}
    # Vóór het eerste bekende verslag noemt de reden dat verslag, ook als het pas na de laatste koers bekend werd.
    eerste = min(jaren, key=lambda j: (j["vanaf"], -j["jaar"]), default=None)
    eerste = eerste and {**eerste, "eerder": f" {eerder}" if eerder else ""}
    volgende = 0
    for dag, koers in punten:
        while volgende < len(vakken) and vakken[volgende]["vanaf"] <= dag:
            volgende += 1
        dagen[dag] = punt = _punt(vakken[volgende - 1] if volgende else None, dag, koers, valuta, wisselkoersen)
        if "wisselkoers" in punt:
            omgerekend.setdefault(punt["valuta"], []).append([dag, punt["wisselkoers"]])
        if "koers_winst" in punt:
            verhoudingen.append([dag, punt["koers_winst"]])
            continue
        if punt.get("zonder_wisselkoers"):
            gemist.append((dag, punt["valuta"]))
        waarom = (f"De wisselkoers van {valuta} naar {punt['valuta']} op deze dag ontbreekt." if punt.get("zonder_wisselkoers")
                  else punt.get("zonder") or _open(punt, eerste, reden, "Op deze dag was"))
        zonder_waarde.setdefault((bool(punt.get("niet_zinvol")), waarom), []).append(dag)
    strook = _strook(historie)

    def venster(v):
        begin, eind = v["begin"][0], v["eind"][0]
        zonder = [g for g in gemist if begin <= g[0] <= eind]
        return {**_veranderingen(dagen[begin], dagen[eind], v, valuta, strook, eerste, reden),
                **({"zonder_wisselkoers": {"aantal": len(zonder), "eerste": zonder[0][0], "laatste": zonder[-1][0], "van": valuta,
                                           "naar": sorted({naar for _, naar in zonder})}} if zonder else {})}

    return ({"vakken": vakken, "verhoudingen": verhoudingen, "wisselkoersen": omgerekend, "strook": strook,
             "zonder": [{"niet_zinvol": zinloos, "reden": waarom, "dagen": data} for (zinloos, waarom), data in zonder_waarde.items()],
             **({} if vakken else {"reden": _onbekend("Tot en met de laatste koers was", eerste, reden)})},
            {naam: venster(v) for naam, v in vensters.items() if v["verandering"] is not None})


def _vakken(jaren):
    """Elk vak begint op de dag dat zijn jaarwinst bekend was en loopt tot een nieuwer boekjaar bekend is."""
    uit = []
    for j in sorted(jaren, key=lambda j: (j["vanaf"], j["jaar"])):
        if uit and j["jaar"] < uit[-1]["jaar"]:
            continue  # later geregistreerd dan het verslag over een nieuwer jaar
        if uit and j["vanaf"] == uit[-1]["vanaf"]:
            uit.pop()
        uit.append(j)
    return uit


def _soort(vak):
    """Of het getoonde bedrag winst, verlies of geen van beide is; ontbreekt als er geen bedrag is."""
    if (bedrag := vak.get("waarde") or vak.get("gemeld")) is None:
        return {}
    return {"soort": "winst" if Decimal(bedrag) > 0 else "verlies" if Decimal(bedrag) < 0 else "geen winst"}


def _punt(vak, dag, koers, valuta, wisselkoersen):
    """De winst die op deze dag telt, met koers / winst als beide te vergelijken zijn en anders in `zonder` waarom niet.

    `berekend`: de winst is omgerekend voor een splitsing en dus niet het gemelde bedrag."""
    if vak is None:
        return {"datum": dag}
    uit = {"datum": dag, **{k: vak[k] for k in ("jaar", "gemeld", "waarde", "valuta", "voortgezet", "reden", "splitsingen") if k in vak}}
    if "waarde" not in vak:
        return uit
    winst, wissel = Decimal(vak["waarde"]), Decimal(1)
    uit["berekend"] = bool(vak.get("splitsingen"))
    if winst <= 0:
        bedrag = winst_per_aandeel(winst, vak["valuta"]) + (" op de aandelenbasis van de koers" if uit["berekend"] else "")
        zinloos = niet_zinvol("Koers / winst", f"De winst per aandeel over {vak['jaar']}", bedrag)
        uit |= {"niet_zinvol": True, "zonder": zinloos["reden"]}
    if vak["valuta"] != valuta:
        if (dagkoers := wisselkoersen.get(vak["valuta"], {}).get(dag)) is None:
            fout = f"De wisselkoers van {valuta} naar {vak['valuta']} op {dagtekst(dag)} ontbreekt."
            return {**uit, "geen_wisselkoers": fout, **({"zonder_wisselkoers": True, "zonder": fout} if winst > 0 else {})}
        wissel = Decimal(dagkoers)
        uit["wisselkoers"] = dagkoers
    uit["in_koersvaluta"] = str(winst / wissel)
    # Pas als laatste delen, net als bij de tegel, zodat beide op dezelfde dag gelijk zijn.
    return {**uit, "koers_winst": str(Decimal(koers) * wissel / winst)} if winst > 0 else uit


def _veranderingen(begin, eind, koers, valuta, strook, eerste, reden):
    """De verandering van winst en koers / winst met de leeszin; wat niet kan, krijgt een reden."""
    uit = {"begin": begin, "eind": eind, "positie": _positie(eind, strook)}
    for p in (begin, eind):
        if open_ := _open(p, eerste, reden):
            p["zonder"] = open_
    if fout := next((p["zonder"] for p in (begin, eind) if "waarde" not in p), None) or _ander_begrip(begin, eind):
        return {**uit, **{k: {"reden": fout} for k in ("winst", "koers_winst", "leeszin")}}
    was, nu = Decimal(begin["waarde"]), Decimal(eind["waarde"])
    uit["winst"] = (
        {"reden": f"De winst over {begin['jaar']} staat in {begin['valuta']}, die over {eind['jaar']} in {eind['valuta']}."} if begin["valuta"] != eind["valuta"]
        else {"woorden": overgang_in_woorden(was, nu)} if was <= 0 or nu <= 0 else {"waarde": _procent(was, nu)})
    for p in (begin, eind):
        if "koers_winst" not in p:
            return {**uit, "koers_winst": {"reden": p["zonder"]}, "leeszin": {"reden": p["zonder"]}}
    vreemd = {p["valuta"] for p in (begin, eind)} != {valuta}
    in_koersvaluta = _procent(*(Decimal(p["in_koersvaluta"]) for p in (begin, eind)))
    uit["koers_winst"] = {"waarde": _procent(*(Decimal(p["koers_winst"]) for p in (begin, eind)))}
    if vreemd:
        uit["winst_in_koersvaluta"] = {"waarde": in_koersvaluta}
    # Einde gedeeld door begin; winst maal koers / winst geeft de koers.
    uit["factoren"] = {"koers": _factor(koers["begin"][1], koers["eind"][1]), "winst": _factor(begin["in_koersvaluta"], eind["in_koersvaluta"]),
                       "koers_winst": _factor(begin["koers_winst"], eind["koers_winst"])}
    return {**uit, "leeszin": {"tekst": _leeszin(koers["verandering"], in_koersvaluta, uit["koers_winst"]["waarde"], valuta if vreemd else None,
                                                 uit["winst"].get("waarde"), eind["valuta"])}}


def _open(punt, eerste, reden, begin=None):
    """Waarom de winst op deze dag niet telt, of None."""
    if "jaar" not in punt:
        return _onbekend(begin or f"Op {dagtekst(punt['datum'])} was", eerste, reden)
    if "waarde" in punt:
        return None
    return punt["reden"] if "gemeld" in punt else f"De winst per aandeel over {punt['jaar']} staat niet vast. {punt['reden']}"


def _onbekend(begin, eerste, reden):
    if eerste is None:
        return reden or "Er is geen jaarverslag met een aantoonbare datum."
    if eerste["bekend_soort"] == "onbekend":
        return (f"{begin} nog geen jaarverslag aantoonbaar bekend. In deze levering staat een verslag over {eerste['jaar']}, maar de dag waarop het bekend werd, "
                f"is niet vastgelegd.{eerste['eerder']}")
    return (f"{begin} nog geen jaarverslag aantoonbaar bekend. Het eerste in deze levering is dat over {eerste['jaar']}, "
            f"{_BEKEND[eerste['bekend_soort']]} {dagtekst(eerste['vanaf'])}.{eerste['eerder']}")


def _ander_begrip(begin, eind):
    if begin["voortgezet"] == eind["voortgezet"]:
        return None
    naam = {True: "alleen de voortgezette activiteiten", False: "ook beëindigde activiteiten"}
    return (f"De winst per aandeel over {begin['jaar']} omvat {naam[begin['voortgezet']]}, die over {eind['jaar']} "
            f"{naam[eind['voortgezet']]}.")


def _factor(was, nu):
    return str(Decimal(nu) / Decimal(was))


def _procent(was, nu):
    return str((nu / was - 1) * 100)


def _tiende(waarde):
    """Zoals het scherm het getal toont."""
    return Decimal(waarde).quantize(Decimal("0.1"), ROUND_HALF_UP)


def _richting(procent):
    """1, 0 of -1; wat als 0,0% in beeld staat, is gelijk gebleven."""
    getoond = _tiende(procent)
    return (getoond > 0) - (getoond < 0)


def _leeszin(koers, winst, verhouding, koersvaluta, in_verslagvaluta, verslagvaluta):
    """Waar de koersverandering vandaan kwam, met de winst in koersvaluta. `koersvaluta` alleen als de winst in een andere valuta staat;
    `in_verslagvaluta` ontbreekt als die valuta tussendoor wisselde."""
    k, w, q = map(_richting, (koers, winst, verhouding))
    if koersvaluta and in_verslagvaluta is not None and (r := _richting(in_verslagvaluta)) != w:
        return (f"{'De koers bleef gelijk. ' if not k else ''}De winst {_WERKWOORD[r]} in {verslagvaluta} maar {_WERKWOORD[w]} in {koersvaluta} "
                f"door de wisselkoers. Koers / winst {_WERKWOORD[q]}.")
    if not k:
        return ("De koers, de winst en koers / winst bleven gelijk." if w == q == 0
                else f"De koers bleef gelijk. De winst {_WERKWOORD[w]} en koers / winst {_WERKWOORD[q]}.")
    beweging, meer, hoger = (("stijging", "meer", "hogere") if k > 0 else ("daling", "minder", "lagere"))
    if w != k:
        return (f"De {beweging} kwam geheel uit een {hoger} koers / winst. De winst {_WERKWOORD[w]}." if q == k
                else f"De {beweging} was klein. De winst en koers / winst bleven afgerond gelijk.")
    winstdeel = f"{meer} winst{f' in {koersvaluta}' if koersvaluta else ''}"
    zin = (f"De {beweging} kwam uit {winstdeel} en uit een {hoger} koers / winst." if q == k
           else f"De {beweging} kwam geheel uit {winstdeel}. Koers / winst {_WERKWOORD[q]}.")
    if not koersvaluta or in_verslagvaluta is None:
        return zin
    verslag, omgerekend = (f"{abs(_tiende(p))}%".replace(".", ",") for p in (in_verslagvaluta, winst))
    return (f"{zin} De winst {_WERKWOORD[w]} {verslag} in {verslagvaluta} en {omgerekend} in {koersvaluta}"
            f"{' door de wisselkoers' if verslag != omgerekend else ''}.")


def _strook(historie):
    """De laagste en hoogste koers / winst aan de laatste boekjaareinden, uit beide reeksen van de historie samen. Elk jaareinde houdt
    zijn slotkoers met de handelsdag, die vóór het boekjaareinde kan liggen, en per winst alles waar de uitkomst uit volgt. Ook een uitkomst
    die niet zinvol is, hoort bij haar jaareinde; voor de strook en `aantal` tellen alleen jaareinden met een getal."""
    if "reden" in historie:
        return {"jaareinden": [], "aantal": 0, "reden": historie["reden"]}
    einden = [{"jaar": j["jaar"], "eind": j["eind"], "koers": j.get("koers"),
               **{naam: {k: reeks[k] for k in ("waarde", "winst", "splitsingen", "wisselkoers", "niet_zinvol", "reden") if k in reeks}
                  for naam, reeks in (("zelf", j), ("ervoor", j.get("voor", {}))) if "waarde" in reeks or "niet_zinvol" in reeks}} for j in historie["jaren"] if "eind" in j]
    einden = [e for e in einden if "zelf" in e or "ervoor" in e]
    waarden = [[Decimal(e[k]["waarde"]) for k in ("zelf", "ervoor") if "waarde" in e.get(k, ())] for e in einden]
    uit = {"jaareinden": einden, "aantal": (aantal := sum(map(bool, waarden)))}
    if aantal < MINIMUM:
        return {**uit, "reden": (f"Koers / winst is aan {aantal or 'geen'} van de laatste {len(historie['jaren'])} boekjaareinden te berekenen; "
                                 "een grijze strook vraagt er minstens drie.")}
    return {**uit, "laagste": str(min(map(min, filter(None, waarden)))), "hoogste": str(max(map(max, filter(None, waarden))))}


def _positie(eind, strook):
    """Of koers / winst nu hoger of lager is dan aan elk van de jaareinden, op de getoonde decimaal, of None."""
    if "koers_winst" not in eind or "laagste" not in strook:
        return None
    nu, laag, hoog = (_tiende(w) for w in (eind["koers_winst"], strook["laagste"], strook["hoogste"]))
    return "hoger" if nu > hoog else "lager" if nu < laag else "ertussen"
