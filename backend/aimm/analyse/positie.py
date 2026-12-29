"""Hoe groot een belang mag zijn als het tegenzit: het verlies op het gekozen stresspad tegenover twee eigen grenzen.

Volgt docs/theorie/ondernemingen/rekenkader.md, A.10. Rekent met de ontvangsten, de verkoop en de toets per pad van `prijsgrenzen` en
verandert die niet; gewichten tellen hier niet mee. Rekent in breuken, zodat een belang precies op een grens ook precies gelijk is.
"""

import json
from decimal import Decimal
from fractions import Fraction

from .prijsgrenzen import grondslag, van_berekening, verkoopkeuze
from .waardering import ONDERBOUWING, PADEN, _d, _json, _plaats

NORMEN = {"budget": Decimal(4), "concentratie": Decimal(10)}
_NAMEN = {"budget": "Je verliesbudget", "concentratie": "Je concentratiegrens", "belang": "Je huidige belang"}
_LEEG = {"pad": None, "keuzes": {}, "budget": None, "concentratie": None, "belang": None, "normmotivering": ""}


def met_keuzes(basis, invoer, uitkomst):
    """De uitkomst met de prijsgrenzen en de positiegrootte erbij als zij die nog niet heeft; wat eerder is bewaard, blijft staan.
    `basis` is de letterlijke tekst van de grondslag."""
    grenzen = van_berekening(basis, invoer, uitkomst)
    return {**uitkomst, "persoonlijk": grenzen, "positie": uitkomst.get("positie") or positie(invoer, json.loads(basis), uitkomst, grenzen)}


def positie(invoer, basis, uitkomst, grenzen):
    """`grenzen`: wat `prijsgrenzen` bij deze invoer gaf, ook als die eerder is bewaard."""
    persoonlijk = invoer.get("persoonlijk") or {}
    p = _LEEG | (persoonlijk.get("positie") or {})
    pad, rijen = p["pad"], grenzen.get("paden")
    ingevuld = {naam: _d(p[naam]) for naam in _NAMEN}
    fout = {naam: f"{_NAMEN[naam]} ligt tussen 0% en 100%." for naam, w in ingevuld.items() if w is not None and not 0 <= w <= 100}
    # Een ongeldige norm valt niet stil terug op de standaard: wat ervan afhangt, blijft open.
    budget, concentratie = (None if naam in fout else Fraction(norm if ingevuld[naam] is None else ingevuld[naam]) for naam, norm in NORMEN.items())
    belang = None if "belang" in fout or ingevuld["belang"] is None else Fraction(ingevuld["belang"])
    normen = {"budget": budget, "concentratie": concentratie, "standaard": dict(NORMEN), "wijkt_af": any(ingevuld[naam] not in (None, norm) for naam, norm in NORMEN.items())}
    momenten = {naam: _moment(grenzen, rij) | {"versie": grenzen["versies"][naam], "grondslag": grondslag(invoer, basis, uitkomst, naam)} for naam, rij in (rijen or {}).items()}
    uit = {"pad": pad, "normen": normen, "fout": fout, "belang": belang, "momenten": momenten, "normmotivering": p["normmotivering"].strip(),
           "boven_concentratie": belang - concentratie if None not in (belang, concentratie) and belang > concentratie else None}
    if not pad or not rijen:
        reden = grenzen["redenen"][0]["tekst"] if not rijen else "Kies zelf welk van je vier scenario’s je als stresspad gebruikt."
        return _uit({**uit, "stand": "open", "redenen": [reden]})

    rij, keuze, koers = rijen[pad], p["keuzes"].get(pad) or {"motivering": "", "bij": None}, _d(uitkomst["koers"].get("waarde"))
    veranderd = _veranderd(keuze["bij"], momenten[pad])
    voorbehouden = [*rij["voorbehouden"]]
    if not keuze["motivering"].strip():
        voorbehouden.append("Je hebt nog niet onderbouwd waarom dit een passende stress is.")
    if veranderd or not keuze["bij"]:
        voorbehouden.append("Je stresskeuze hoort bij een eerdere berekening." if veranderd else "Je stresskeuze is nog niet vastgelegd bij deze berekening.")
    mist = [*rij["mist"], *([uitkomst["koers"]["reden"]] if koers is None else [])]
    dicht = rij["blokkades"]
    if dicht:
        voorbehouden += [t for t in mist if t not in dicht]
    stand = "geblokkeerd" if dicht else "open" if mist else "voorwaardelijk" if voorbehouden else "bruikbaar"
    uit |= {"stand": stand, "redenen": dicht or mist, "voorbehouden": voorbehouden, "veranderd": veranderd, "te_bevestigen": bool(veranderd or not keuze["bij"]),
            "onderbouwing": _onderbouwing(invoer, persoonlijk, pad, grenzen),
            "horizon": grenzen["horizon"], "ontvangsten": rij["ontvangsten"], "verkoop": rij["verkoop"], "wijze": rij["wijze"], "koers": koers}
    if rij["mist"]:
        return _uit(uit)
    totaal = sum(map(Fraction, (_d(w) for w in (*rij["ontvangsten"], rij["verkoop"]))))
    uit["totaal"] = totaal
    if koers is None:
        return _uit(uit)
    verlies = max(Fraction(0), Fraction(koers) - totaal)
    deel = verlies / Fraction(koers)
    uit |= {"verlies": verlies, "verliesdeel": deel * 100}
    if belang is not None:
        uit["portefeuilleverlies"] = belang * deel
        uit["boven_budget"] = None if budget is None else belang * deel - budget
    if dicht:
        return _uit(uit)
    uit |= _limiet(budget, concentratie, deel)
    if normen["wijkt_af"]:
        uit["standaardmaximum"] = _limiet(*map(Fraction, NORMEN.values()), deel)["maximum"]
    if belang is not None and uit["maximum"] is not None:
        uit |= {"ruimte": uit["maximum"] - belang, "plaats": _plaats(belang, uit["maximum"])}
    return _uit(uit)


def _limiet(budget, concentratie, deel):
    """A.10: de kleinste van beide grenzen. Zonder verlies begrenst alleen de concentratie, ook bij een budget van nul."""
    verliesgrens = budget / deel if deel and budget is not None else None
    uit = {"verliesgrens": verliesgrens}
    if concentratie is None or deel and budget is None:
        return {**uit, "maximum": None, "bindend": []}
    grenzen = {"concentratie": concentratie, **({"budget": verliesgrens} if deel else {})}
    maximum = min(grenzen.values())
    return {**uit, "maximum": maximum, "bindend": [naam for naam, w in grenzen.items() if w == maximum]}


def _moment(grenzen, rij):
    """Waarop een stresskeuze rust. De toetskoers en de normen horen daar niet bij."""
    ontvangsten = rij["ontvangsten"]
    return {"horizon": grenzen["horizon"], "wijze": rij["wijze"], "verkoop": rij["verkoop"], "uitkeringen": sum(map(_d, ontvangsten)) if ontvangsten else None}


def _veranderd(toen, nu):
    """Wat er sinds de stresskeuze veranderde, met de oude en de nieuwe grondslag. Bij het pad staat elke gewijzigde aanname apart."""
    if not toen:
        return []
    gelijk = {"horizon": toen["horizon"] == nu["horizon"], "pad": toen["versie"] == nu["versie"],
              "verkoop": toen["wijze"] == nu["wijze"] and _d(toen["verkoop"]) == _d(nu["verkoop"])}
    aannames = [{"veld": veld, "toen": toen["grondslag"].get(veld, []), "nu": waarden} for veld, waarden in nu["grondslag"].items() if toen["grondslag"].get(veld) != waarden]
    return [{"wat": wat, "toen": toen, "nu": nu, **({"aannames": aannames} if wat == "pad" else {})} for wat, zelfde in gelijk.items() if not zelfde]


def _onderbouwing(invoer, persoonlijk, pad, grenzen):
    """De onderbouwing waar de stresskeuze naar verwijst: die van het pad en van zijn verkoop, met wat ontbreekt of verouderd is."""
    sleutel, verkoop = verkoopkeuze(persoonlijk, pad)
    return {"pad_mist": [naam for veld, naam in ONDERBOUWING.items() if not invoer["onderbouwing"][pad][veld].strip()],
            "verkoop_sleutel": sleutel, "verkoop": verkoop.get("motivering", "").strip(),
            "verkoop_verouderd": any(h["deel"] == "verkoop" and h["sleutel"] == sleutel for h in grenzen["herzien"])}


def _uit(waarde):
    """Breuken worden pas hier decimalen."""
    if isinstance(waarde, Fraction):
        return _json(Decimal(waarde.numerator) / Decimal(waarde.denominator))
    if isinstance(waarde, dict):
        return {k: _uit(v) for k, v in waarde.items()}
    return [_uit(v) for v in waarde] if isinstance(waarde, list) else _json(waarde)
