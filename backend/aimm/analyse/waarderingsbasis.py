"""De grondslag van een waardering: de vastgelegde koers en jaarcijfers waarmee de belegger begint, met hun herkomst.

Een momentopname uit de opgeslagen uitkomsten van Prijs en Verdienkracht. Rekent alleen
het winstdeel van anderen uit; `start` geeft dezelfde
bedragen in de eenheid van de invoer: miljoenen, en percentages in procenten.
"""

from decimal import Decimal

from ..boekjaren import PRIJSJAREN
from .prijs import kenmerk_van, past_bij
from .weerbaarheidscijfers import balansregels

_POSTEN = ("omzet", "resultaat", "marge")
_KASPOSTEN = ("investeringen", "afschrijvingen", "leases", "groepswinst")


def waarderingsbasis(prijs, verdienkracht):
    """De grondslag, of de reden waarom deze notering geen waardering krijgt."""
    if not past_bij(prijs) or not verdienkracht:
        return {"reden": "Er is nog geen opgeslagen prijs met jaarcijfers om van uit te gaan."}
    if prijs["model"] != "onderneming":
        return {"reden": "Deze berekening past alleen bij gewone ondernemingen, niet bij een bank of verzekeraar."}
    jaren = [_jaar(rij, verdienkracht) for rij in verdienkracht["jaren"][-PRIJSJAREN:]]
    laatste = jaren[-1] if jaren else {}
    if laatste.get("valuta") is None:
        return {"reden": verdienkracht.get("reden") or "Het laatste boekjaar heeft geen bruikbare cijfers."}
    koers, valuta = prijs["koers"], laatste["valuta"]
    dag = _koersdag(prijs, valuta)
    aantal, beurswaarde = prijs["aantal"], prijs["beurswaarde"]
    aandelen = aantal.get("waarde") if "waarde" in beurswaarde else None
    kas = laatste["weerbaarheid"].get("kas", {})
    balansen = [{"jaar": j["jaar"], **j["weerbaarheid"]} for j in jaren if "totaal" in j["weerbaarheid"]]
    return {"notering": prijs["notering"], "koersvaluta": koers.get("valuta") or prijs["notering"]["valuta"], "rekenvaluta": valuta,
            "koers": dag, "ongeschikt": _ongeschikt(prijs["eenheid"]), "rente": (prijs.get("vereiste_groei") or {}).get("rente"),
            "aandelen": {"waarde": aandelen, "bron": aantal.get("bron"), "peildatum": aantal.get("peildatum"),
                         "controle": aantal.get("controle"), "opgehaald_op": aantal.get("opgehaald_op"), "feit": aantal.get("feit")} if aandelen
            else {"reden": beurswaarde.get("reden") or aantal.get("reden")},
            "jaren": jaren, "balansregels": balansregels(balansen, ("totaal",)),
            "jaarcijfers": verdienkracht["opgehaald_op"], "publicatiekeuze": verdienkracht.get("publicatiekeuze"),
            "start": {"koers": dag.get("waarde"), "koersdatum": dag.get("datum"), "wisselkoers": dag.get("wisselkoers"),
                      "wisseldatum": dag["datum"] if dag.get("wisselkoers") else None, "aandelen": _miljoen(aandelen),
                      "omzet": _miljoen(laatste.get("omzet")),
                      # Een kasmaximum is geen startkas.
                      "kas": None if kas.get("grens") else _miljoen(kas.get("waarde"))}}


def grondslagkenmerk(basis):
    """Het `jaarcijferkenmerk` van de jaarcijfers waarop deze grondslag rust."""
    return kenmerk_van(basis["jaarcijfers"], basis.get("publicatiekeuze"))


def _koersdag(prijs, valuta):
    """De koers met de wisselkoers van dezelfde dag. Ontbreekt die van de laatste dag, dan geldt de rekendag van het kasrendement."""
    koers, wissel, kas = prijs["koers"], prijs["wisselkoers"] or {}, prijs["kasrendement"]
    if koers.get("waarde") is None:
        return {"reden": koers.get("reden")}
    uit = {"waarde": koers["waarde"], "datum": koers["datum"], "opgehaald_op": koers["opgehaald_op"]}
    if koers["valuta"] == valuta:
        return uit
    if wissel.get("naar") == valuta and wissel.get("waarde") is not None:
        return {**uit, "wisselkoers": wissel["waarde"]}
    if kas.get("wisselkoers") and kas.get("valuta") == valuta:
        return {**uit, "waarde": kas["koers"], "datum": kas["datum"], "wisselkoers": kas["wisselkoers"]}
    return {**uit, "wisselreden": f"De wisselkoers van {koers['valuta']} naar {valuta} op de koersdatum ontbreekt."}


def _ongeschikt(eenheid):
    if eenheid["soort"] == "gewoon":
        return None
    return {"certificaat": "Deze notering is een certificaat (ADR). Eén certificaat kan voor meer of minder dan één aandeel staan.",
            "preferent": "Deze notering is een preferent aandeel. De berekening geldt per gewoon aandeel."}.get(
        eenheid["soort"], "Niet vast te stellen dat deze notering één gewoon aandeel is.")


def _miljoen(waarde):
    return None if waarde is None else format((Decimal(waarde) / 10**6).normalize(), "f")


def _jaar(rij, verdienkracht):
    """Eén boekjaar in de vorm van Verdienkracht, zodat Rapportage dezelfde herkomst toont, met rente, kas en schuld van Weerbaarheid."""
    kas = rij.get("kas") or {}
    weerbaar = next((j for j in (verdienkracht.get("weerbaarheid") or {}).get("jaren", ()) if j["jaar"] == rij["jaar"]), {})
    houders = (verdienkracht.get("kapitaalallocatie") or {}).get("boekjaren", {}).get(str(rij["jaar"]), {})
    groep, moeder = (kas.get("bedragen") or {}).get("groepswinst"), (houders.get("moederwinst") or {}).get("waarde")
    winstvaluta = (kas.get("winstbron") or {}).get("valuta") or kas.get("valuta")
    return {**{k: rij[k] for k in ("jaar", "start", "datum", "valuta", "reden", "voorbehoud", *_POSTEN) if rij.get(k) is not None},
            "herkomst": {k: v for k, v in (rij.get("herkomst") or {}).items() if k in _POSTEN},
            "kas": {**{k: kas[k] for k in ("valuta", "namen", "verwerkt") if k in kas},
                    **{veld: {k: v for k, v in (kas.get(veld) or {}).items() if k in _KASPOSTEN}
                       for veld in ("bedragen", "grenzen", "markeringen", "ontbreekt", "uitleg", "herkomst")}},
            "weerbaarheid": {k: weerbaar[k] for k in ("eind", "valuta", "rente", "kas", "totaal", "dekking", "verslag", "per_onderdeel") if k in weerbaar},
            "leasebetekenis": _leasebetekenis(kas),
            "winst_anderen": None if groep is None or moeder is None or winstvaluta != houders.get("valuta") else str(Decimal(groep) - Decimal(moeder))}


def _leasebetekenis(kas):
    """Wat het leasebedrag voor de aanname over aflossing betekent: de rente op leases staat al in de rentelast."""
    if "leases" in (kas.get("verwerkt") or ()):
        return "Zit al in de operationele kasstroom."
    if (kas.get("bedragen") or {}).get("leases") is None:
        return None
    if "geschat" in (kas.get("markeringen") or {}).get("leases", ()):
        return "Geschatte aflossing: de rente op leases is er al af."
    return "Zoals gemeld. Er kan rente op leases in zitten; tel die niet mee in de aflossing."
