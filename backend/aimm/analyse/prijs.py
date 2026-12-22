"""Prijs: hoeveel keer de jaarwinst per aandeel de belegger betaalt, en de beurswaarde.

De koers hoort bij de notering, de winst per aandeel bij de onderneming en de soort aandelen. Beide uitkomsten
hebben hun eigen voorwaarden: blijft de ene open, dan blijft de andere staan. Wat vaststaat, blijft altijd zichtbaar.
Rekent met onafgeronde bedragen.
"""

from datetime import date
from decimal import Decimal

from .kerncijfers import MAANDEN

# Zoveel mag het aantal bij EODHD van zijn kwartaalcijfer afwijken. De tien reguliere Europese ondernemingen uit
# de bronproef blijven binnen 3,5%; een deel van het totaal, zoals bij Nike (19%), valt erbuiten.
MARGE = Decimal("0.05")
_ONGEDEKT = {"bank": "een bank", "verzekeraar": "een verzekeraar"}


def prijs(reeks: dict | None, gegevens: dict) -> dict:
    """De uitkomst voor één notering uit de opgeslagen jaarcijfers en de genormaliseerde gegevens bij de notering."""
    model = reeks and reeks["model"]
    if model in _ONGEDEKT:
        return {"model": model, "reden": "Koers / winst en beurswaarde zijn er alleen voor reguliere ondernemingen. "
                                         f"Dit is {_ONGEDEKT[model]}."}
    koers, eenheid = gegevens["koers"], gegevens["eenheid"]
    aandeel = (reeks or {}).get("per_aandeel") or {}
    zonder = {"reden": (reeks and reeks.get("reden")) or "Er zijn nog geen jaarcijfers met winst per aandeel."}
    winst = _winst(aandeel.get("winst") or zonder, eenheid)
    aantal = _aantal(aandeel.get("aantal"), koers, eenheid) or zonder
    return {"model": model, "reden": None, **gegevens, "winst": winst,
            "koers_winst": _koers_winst(koers, eenheid, winst, gegevens),
            "aantal": aantal, "beurswaarde": _beurswaarde(koers, eenheid, aantal, gegevens["splitsingen"])}


def _dag(iso):
    dag = date.fromisoformat(iso)
    return f"{dag.day} {MAANDEN[dag.month - 1]} {dag.year}"


def _kaal(getal):
    return f"{Decimal(getal).normalize():f}"


def _splitsing(splitsingen, vanaf, koersdatum, *, na=False):
    """Waarom de aandelenbasis tot en met de koersdatum niet gelijk of niet zeker is, of None. Met `na` telt een
    splitsing op de begindatum zelf niet mee."""
    if "reden" in splitsingen:
        return f"Niet vast te stellen of het aandeel is gesplitst. {splitsingen['reden']}"
    for s in splitsingen["lijst"]:
        if (vanaf < s["datum"] if na else vanaf <= s["datum"]) and s["datum"] <= koersdatum:
            return f"Het aandeel is gesplitst op {_dag(s['datum'])} ({_kaal(s['nieuw'])} voor {_kaal(s['oud'])})."
    if splitsingen["tot"] < koersdatum:
        return (f"De splitsingshistorie loopt tot {_dag(splitsingen['tot'])} en reikt niet tot de koersdatum. "
                "Een latere splitsing is niet uitgesloten.")
    return None


def _winst(winst, eenheid):
    """De winst per aandeel van beide jaren voor de soort van deze notering."""
    if "jaren" not in winst:
        return winst
    # Een certificaat verandert niets aan wat de onderneming per gewoon aandeel verdient.
    soort = "preferent" if eenheid["soort"] == "preferent" else "gewoon"
    jaren = [{"jaar": j["jaar"], **_bedrag(j["bedragen"], soort)} for j in winst["jaren"]]
    vorige = jaren[1] if len(jaren) > 1 else {"jaar": winst["boekjaar"] - 1, "waarde": None,
                                              "reden": "Deze publicatie meldt geen winst per aandeel over het vorige jaar."}
    return {**{k: v for k, v in winst.items() if k != "jaren"}, "jaar": jaren[0], "vorige": vorige}


def _bedrag(bedragen, soort):
    if soort in bedragen:
        return bedragen[soort]
    # Zonder uitsplitsing geldt het bedrag voor elk gewoon aandeel, niet aantoonbaar voor een preferent aandeel.
    if soort == "gewoon" and bedragen.keys() == {"alle"}:
        return bedragen["alle"]
    return {"waarde": None, "reden": "De publicatie koppelt de winst per aandeel niet aan de soort van dit aandeel."}


def _eenheid(eenheid):
    """Waarom de notering niet aantoonbaar één aandeel is, of None."""
    if eenheid["soort"] == "certificaat":
        return "Deze notering is een certificaat (ADR). Eén certificaat kan voor meer of minder dan één aandeel staan."
    if eenheid["soort"] is None:
        return f"Niet vast te stellen dat je op deze beurs één aandeel verhandelt. {eenheid['reden']}"
    return None


def _koers_winst(koers, eenheid, winst, gegevens):
    bedrag = winst.get("jaar") or {}
    reden = koers.get("reden") or _eenheid(eenheid) or winst.get("reden") or bedrag.get("reden")
    if reden:
        return {"reden": reden}
    if Decimal(bedrag["waarde"]) <= 0:
        soort = "verlies" if Decimal(bedrag["waarde"]) < 0 else "geen winst"
        return {"reden": f"Over {bedrag['jaar']} is er {soort} per aandeel. Koers / winst is dan niet zinvol.",
                "niet_zinvol": True}
    if reden := _splitsing(gegevens["splitsingen"], winst["controle_vanaf"], koers["datum"]):
        return {"reden": reden}
    wissel = Decimal(1)
    if winst["valuta"] != koers["valuta"]:
        stand = gegevens["wisselkoers"] or {"reden": "De wisselkoers op de koersdatum ontbreekt."}
        if "reden" in stand:
            return {"reden": stand["reden"]}
        wissel = Decimal(stand["waarde"])
    # Pas als laatste delen, zodat een afgeronde omrekening de uitkomst niet raakt.
    return {"waarde": str(Decimal(koers["waarde"]) * wissel / Decimal(bedrag["waarde"])),
            "winst": str(Decimal(bedrag["waarde"]) / wissel), "valuta": koers["valuta"]}


def _aantal(aantal, koers, eenheid):
    """Het aantal dat bij de koersdatum hoort, met zijn peil- of controledatum of de reden waarom het niet telt."""
    if not aantal:
        return None
    if aantal["bron"] == "SEC":
        passend = [o for o in aantal["opgaven"] if o["peildatum"] <= koers.get("datum", "9999")]
        rest = {k: v for k, v in aantal.items() if k != "opgaven"}
        if not passend:
            return {**rest, "waarde": None, "reden": "Het SEC-voorblad meldt geen totaal aantal aandelen tot en met de koersdatum."}
        return {**rest, **max(passend, key=lambda o: o["peildatum"])}
    controle, reden = aantal["controle"], None
    if aantal["waarde"] is None:
        reden = "EODHD noemt geen aantal uitstaande aandelen."
    elif aantal["isin"] != eenheid["isin"]:
        reden = "Het aantal bij EODHD hoort bij een ander effect van deze onderneming."
    elif controle is None:
        reden = "EODHD noemt geen gedateerd kwartaalcijfer om het aantal te controleren."
    else:
        verschil = abs(Decimal(aantal["waarde"]) - Decimal(controle["waarde"])) / Decimal(controle["waarde"])
        aantal = {**aantal, "verschil": str(verschil * 100)}
        if verschil > MARGE:
            reden = "Het aantal bij EODHD wijkt te sterk af van het kwartaalcijfer. Het kan een deel van het totaal zijn."
    return {**aantal, "reden": reden} if reden else aantal


def _beurswaarde(koers, eenheid, aantal, splitsingen):
    soorten = aantal.get("enige_soort")
    reden = koers.get("reden") or _eenheid(eenheid)
    if not reden and soorten and soorten["stand"] != "bewezen":
        begin = "Er is meer dan één soort aandelen." if soorten["stand"] == "meer" else "Niet bewezen dat er één soort aandelen uitstaat."
        reden = f"{begin} {soorten['reden']}"
    if not reden and eenheid["soort"] != "gewoon":
        reden = "Het aantal aandelen betreft gewone aandelen, niet de soort van deze notering."
    if reden := reden or aantal.get("reden"):
        return {"reden": reden}
    vanaf = aantal["peildatum"] if aantal["bron"] == "SEC" else aantal["controle"]["datum"]
    if reden := _splitsing(splitsingen, vanaf, koers["datum"], na=True):
        return {"reden": reden}
    return {"waarde": str(Decimal(koers["waarde"]) * Decimal(aantal["waarde"])), "valuta": koers["valuta"]}
