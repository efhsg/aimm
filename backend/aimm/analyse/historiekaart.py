"""De kaart Prijs door de jaren in de vorm van `cijfer.py`: per boekjaareinde koers / winst op de winst van het jaar zelf en op die van het jaar
ervoor, met de bedragen eronder, en per grondslag de laagste, middelste en hoogste.

Rekent niets uit: de verhoudingen en redenen komen uit `prijs._historie`.
"""

from decimal import Decimal

from .cijfer import cijfer
from .herkomst import bron, formule
from .kerncijfers import dagtekst as dag
from .koerskaart import splitsstappen
from .koersverantwoording import ONBEVESTIGD, koersbron, verhouding
from .notatie import getal, jarenreeks, per_aandeel
from .vaststelling import BEREKEND, GERAPPORTEERD

_BASIS = {"zelf": "op de winst van het jaar zelf", "ervoor": "op de winst van het jaar ervoor"}
_WINST = "Verwaterde winst per aandeel"


def historiekaart(historie, koers, notering, onbevestigd):
    """`jaren`: per boekjaar `zelf`, `ervoor` en hun `invoer`. `spreiding`: per grondslag de drie waarden of waarom zij ontbreken.
    `voorbehoud`: wat voor elke uitkomst geldt."""
    if "reden" in historie:
        return {**historie, "spreiding": {k: _spreiding(k, {}, [], None, historie["reden"]) for k in _BASIS}}
    jaren, voorbehoud = historie["jaren"], [ONBEVESTIGD] if onbevestigd else None
    reeksen = {"zelf": (historie, [j["jaar"] for j in jaren if "waarde" in j]), "ervoor": (historie["voor"], [j["jaar"] for j in jaren if "waarde" in j.get("voor", {})])}
    bekend = any(tellen for _, tellen in reeksen.values())
    return {"jaren": [_jaar(j, voorbehoud) for j in jaren], "spreiding": {k: _spreiding(k, *reeks_, voorbehoud) for k, reeks_ in reeksen.items()},
            "herkomst": {"bronnen": [*([koersbron(koers, notering)] if "opgehaald_op" in koers else []), bron("jaarverslag")]}, **({"voorbehoud": voorbehoud} if voorbehoud and bekend else {})}


def _spreiding(grondslag, waarden, jaren, voorbehoud, reden=None):
    """De drie waarden op één grondslag. Zijn er te weinig jaren, dan zijn zij open met dezelfde reden."""
    basis = _BASIS[grondslag]
    bekend = "mediaan" in waarden
    if not bekend and reden is None:
        kop = basis[0].upper() + basis[1:]
        reden = (f"{kop} is koers / winst alleen te berekenen voor {jarenreeks(jaren)}, te weinig voor een laagste, middelste en hoogste waarde" if jaren
                 else f"{kop} is koers / winst voor geen van deze boekjaren te berekenen")
    return {"basis": basis, "jaren": jaren, **({} if bekend else {"reden": reden}), **{
        veld: cijfer(begrip=veld.capitalize(), voluit=f"{veld.capitalize()} waarde aan het eind van de boekjaren", periode={"jaren": jaren}, basis=basis, eenheid="keer",
                     **({"waarde": waarden[bron_], "status": BEREKEND, "voorbehoud": voorbehoud} if bekend else {"reden": reden}))
        for veld, bron_ in (("laagste", "laagste"), ("middelste", "mediaan"), ("hoogste", "hoogste"))}}


def _jaar(j, voorbehoud):
    if "eind" not in j:
        return {"jaar": j["jaar"], "invoer": {}, "zelf": cijfer(begrip=f"Koers / winst {j['jaar']}, op de winst over {j['jaar']}", basis=_BASIS["zelf"], reden=j.get("reden"))}
    slot, invoer = j.get("koers"), {}
    if slot:
        invoer["slotkoers"] = cijfer(begrip="Slotkoers", peildatum=slot["datum"], waarde=slot["waarde"], eenheid=slot["valuta"], per="aandeel")
    uit = {"jaar": j["jaar"], "eind": j["eind"], "invoer": invoer}
    for grondslag, v, winstjaar in (("zelf", j, j["jaar"]), ("ervoor", j["voor"], j["voor"]["jaar"])):
        uit[grondslag] = _verhouding(grondslag, j["jaar"], v, winstjaar, slot, invoer, voorbehoud)
    return {**uit, **({"overgang": [verhouding(s) for s in j["overgang"]]} if j.get("overgang") else {})}


def _winst(winst, jaar):
    feit = winst.get("feit")
    elders = [bron("jaarverslag", f"Vergelijkend cijfer uit het jaarverslag over {winst['verslag']}; dat over {jaar} ontbreekt.")] if feit and winst.get("verslag") != jaar else []
    bekend = winst.get("waarde") is not None
    return cijfer(begrip=_WINST, periode={"jaar": jaar}, basis="voortgezette activiteiten" if winst.get("voortgezet") else None, waarde=winst.get("waarde"),
                  eenheid=winst.get("valuta"), per="aandeel", status=GERAPPORTEERD if bekend else None, reden=winst.get("reden"),
                  herkomst={"feiten": [feit], "bronnen": elders} if feit else None)


def _verhouding(grondslag, jaar, v, winstjaar, slot, invoer, voorbehoud):
    winst, wissel, bekend = v["winst"], v.get("wisselkoers"), "waarde" in v
    delen = [("slotkoers", ["invoer", "slotkoers"]), ("winst per aandeel", ["invoer", f"winst_{grondslag}"])]
    invoer[f"winst_{grondslag}"] = c = _winst(winst, winstjaar)
    stappen = [f"slotkoers {dag(slot['datum'])}: {per_aandeel(slot['waarde'], slot['valuta'], 8)}"] if slot else []
    stappen += splitsstappen(v.get("splitsingen") or ())
    if wissel:
        invoer[f"wisselkoers_{grondslag}"] = cijfer(begrip="Wisselkoers", peildatum=slot["datum"], waarde=wissel["waarde"], eenheid=f"{wissel['naar']} per {wissel['van']}")
        delen.append(("wisselkoers", ["invoer", f"wisselkoers_{grondslag}"]))
        stappen.append(f"× wisselkoers {getal(wissel['waarde'], 8)} {wissel['naar']} per {wissel['van']}")
    if "waarde" in c:
        stappen.append(f"{'÷ ' if bekend else ''}{_WINST[0].lower()}{_WINST[1:]} {winstjaar} {per_aandeel(c['waarde'], c['eenheid'], 8)}"
                       + (f" uit {c['basis']}" if "basis" in c else ""))
    return cijfer(begrip=f"Koers / winst {jaar}, op de winst over {winstjaar}", peildatum=slot["datum"] if slot else None, periode={"jaar": winstjaar}, basis=_BASIS[grondslag],
                  waarde=v.get("waarde"), eenheid="keer", woorden=("verlies" if Decimal(winst["waarde"]) < 0 else "geen winst") if v.get("niet_zinvol") else None,
                  reden=v.get("reden"), status=BEREKEND if bekend else None, voorbehoud=voorbehoud if bekend else None,
                  herkomst={**formule("slotkoers × wisselkoers ÷ winst per aandeel" if wissel else "slotkoers ÷ winst per aandeel", *delen), "stappen": stappen})
