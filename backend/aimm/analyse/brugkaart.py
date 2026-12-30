"""De kaart Brug van winst naar kas in de vorm van `cijfer.py`: per periode de conclusie, de totalen en per jaar elke post met de naam van de publicatie.

Rekent niets uit: de bedragen, de volgorde en welke jaren tellen, komen uit `kasbrug.py`.
"""

from decimal import Decimal

from .cijfer import cijfer, reeks
from .herkomst import formule, saldo
from .jaargrenzen import tekst_bij
from .notatie import groot, jarenreeks, klein
from .vaststelling import BEREKEND, VOLGENS_AIMM, uit_herkomst

# Hoe de post zelf is vastgesteld; een standaardbegrip van het verslag heeft geen status nodig.
_SOORTEN = {"eigen": "eigen post", "afgeleid": VOLGENS_AIMM}
_KANTEN = {"meer": "Som van de plussen", "minder": "Som van de minnen"}


def brugkaart(analyse):
    """Per periode: `jaren`, `eenheid`, `totalen`, `conclusie` en `uitgesloten` (waarom een jaar niet meetelt). Met een uitsplitsing `posten` per
    sleutel, `volgorde` (die van het verslag), `grafiek` (de grootste posten en de rest) en `per_jaar`; anders `niet_uitgesplitst` met de reden per jaar."""
    namen, grenzen, rijen = dict(analyse["winstkwaliteit"]["regels"]), analyse["jaargrenzen"], {r["jaar"]: r for r in analyse["jaren"]}
    return {"perioden": {n: _periode(brug, rijen, namen, (grenzen["bedragen"], grenzen["perioden"].get(n, {}))) for n, brug in analyse["kasbrug"]["perioden"].items()}}


def _periode(brug, rijen, namen, grenzen):
    jaren, eenheid = brug["jaren"], brug["valuta"]
    periode, naam = {"jaren": jaren}, f"{namen['operationeel']} − {klein(namen['groepswinst'])}"
    verschil = Decimal(brug["totalen"]["verschil"])
    opbouw = saldo(naam, *((namen[v], ["totalen", v], teken) for v, teken in (("operationeel", 1), ("groepswinst", -1))))
    richting = "Minder {} dan {}" if verschil < 0 else "Meer {} dan {}" if verschil > 0 else "Evenveel {} als {}"
    uit = {
        "jaren": jaren, "eenheid": eenheid,
        "totalen": {**{veld: cijfer(begrip=namen[veld], periode=periode, waarde=brug["totalen"][veld], eenheid=eenheid, status=BEREKEND,
                                    herkomst=formule(f"Som over {jarenreeks(jaren)}")) for veld in ("groepswinst", "operationeel")},
                    "verschil": cijfer(begrip=naam, periode=periode, waarde=brug["totalen"]["verschil"], eenheid=eenheid, status=BEREKEND,
                                       herkomst=opbouw)},
        "conclusie": cijfer(begrip="Conclusie", periode=periode, woorden=richting.format(klein(namen["operationeel"]), klein(namen["groepswinst"])),
                            voorbehoud=[f"vóór investeringen, leases en rente, voor zover die niet in de {klein(namen['operationeel'])} zitten"], herkomst=opbouw),
        "bedragen": {veld: {str(j): _jaarbedrag(rijen[j], veld, eenheid, grenzen) for j in jaren} for veld in ("groepswinst", "operationeel")}}
    if "posten" not in brug:
        return {**uit, "niet_uitgesplitst": {"woorden": "Niet uitgesplitst", "redenen": brug["redenen"]}}
    gemeld = {_sleutel(p): p for p in brug["posten"]}
    getoond = {_sleutel(r): r for r in brug["regels"]}
    # Wat de grafiek samenneemt, is geen post van het verslag.
    rest = [p["naam"] for sleutel, p in gemeld.items() if sleutel not in getoond]
    return {**uit, "uitgesloten": brug["redenen"], "volgorde": list(gemeld), "grafiek": list(getoond),
            "posten": {sleutel: _post(p, [rijen[j] for j in jaren], periode, eenheid, grenzen, rest) for sleutel, p in {**gemeld, **getoond}.items()},
            "per_jaar": {jaar: {"verschil": cijfer(begrip=naam, periode={"jaar": int(jaar)}, waarde=per["verschil"], eenheid=eenheid, status=BEREKEND, herkomst={"pad": ["kas", "verschil"]}),
                                **{kant: cijfer(begrip=tekst, periode={"jaar": int(jaar)}, waarde=per[kant], eenheid=eenheid, status=BEREKEND,
                                                herkomst=formule("som van de posten " + ("groter" if kant == "meer" else "kleiner") + " dan nul")) for kant, tekst in _KANTEN.items()}}
                         for jaar, per in brug["per_jaar"].items()}}


def _sleutel(post):
    return post.get("begrip", post["soort"]) if post["soort"] != "afgeleid" else "afgeleid:" + post["begrip"]


def _jaarbedrag(rij, veld, eenheid, grenzen):
    return cijfer(periode={"jaar": rij["jaar"]}, waarde=rij["kas"]["bedragen"][veld], eenheid=eenheid, status=uit_herkomst(rij["kas"]["herkomst"].get(veld)),
                  vergelijking=_vergelijking(grenzen, veld, rij["jaar"]), herkomst={"pad": ["kas", veld]})


def _vergelijking(grenzen, veld, jaar):
    return list(dict.fromkeys(z for g in grenzen for z in tekst_bij(g, f"kas.{veld}", jaar))) or None


def _post(post, rijen, periode, eenheid, grenzen, rest):
    """Eén post met haar totaal en haar bedrag per jaar. `rest`: de posten achter de regel die de grafiek samenneemt."""
    soort = post["soort"]
    per_jaar = {}
    for rij in rijen:
        jaar, brug = str(rij["jaar"]), rij["kas"]["brug"]
        deelt = {"periode": {"jaar": rij["jaar"]}, "eenheid": eenheid}
        if soort == "overig":
            if jaar in post["bedragen"]:
                per_jaar[jaar] = cijfer(**deelt, waarde=post["bedragen"][jaar], status=BEREKEND)
            continue
        deelt["vergelijking"] = _vergelijking(grenzen, "brug", rij["jaar"])
        if jaar in post["bedragen"]:
            sleutel = "afgeleid" if soort == "afgeleid" else post["begrip"]
            per_jaar[jaar] = cijfer(**deelt, waarde=post["bedragen"][jaar], status=uit_herkomst(brug.get("herkomst", {}).get(sleutel)), herkomst={"pad": ["kas", "brug", sleutel]})
        else:
            reden = ("De brug begint dit jaar niet bij deze winst" if soort == "afgeleid" else
                     f"{groot(_verslag(rij['kas']))} noemt deze post voor dit jaar niet afzonderlijk in de brug") + ". De brug sluit zonder deze post."
            per_jaar[jaar] = cijfer(**deelt, reden=reden, herkomst={"feiten": []})
    return {"soort": soort, "reeks": reeks(begrip=post["naam"], eenheid=eenheid, status=_SOORTEN.get(soort)),
            "totaal": cijfer(periode=periode, waarde=post["totaal"], eenheid=eenheid, status=BEREKEND,
                             herkomst=formule("som van " + "; ".join(rest) if soort == "overig" else f"Som over {jarenreeks(periode['jaren'])}")), "jaren": per_jaar}


def _verslag(kas):
    """Het verslag waaruit de brug van dit jaar komt. Dat kan een ander zijn dan dat van de overige kascijfers; dan volstaat zijn referentie."""
    brug, laatste = kas["brug"]["referentie"], kas["referentie"].split(", ")[-1]
    # Hetzelfde ESEF-verslag kan in meer landen zijn ingediend; de referentie noemt het land na de verslagperiode.
    zelfde = brug.partition("-ESEF-")[0] == laatste.partition("-ESEF-")[0]
    return kas["verslag"] if kas.get("verslag") and zelfde else f"het verslag {brug}"
