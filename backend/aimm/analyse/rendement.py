"""Rechtstreekse deling en de twee afzonderlijke factoren van het rendement."""

from decimal import Decimal

from .herkomst import formule
from .ontbrekend import ontbrekend_boekjaar, waarom_open
from .vergelijking import breuken, procent


def _getal(waarde, _valuta):
    return f"{Decimal(waarde):.2f}".replace(".", ",")


def _deling(teller, noemer, fout):
    if fout:
        return {"reden": fout}
    return {"waarde": str(100 * Decimal(teller) / Decimal(noemer))}


def vermogen(stand):
    if stand.get("vermogen") is None:
        return None, "geen vergelijkbaar eigen vermogen"
    return Decimal(stand["vermogen"]), None


vermogen.herkomst = ("Eigen vermogen", ("Eigen vermogen", "vermogen"))


def _standen(rij, stand, bron=(), doel=("kapitaal",)):
    """Begin-, eind- en gemiddelde stand. `bron`: de plaats van de balans, `doel`: die van de uitkomst."""
    uitkomst, herkomst = {}, {}
    fouten = []
    tekst, *invoer = stand.herkomst
    deel = getattr(stand, "deel", None)
    for kant in ("begin", "eind"):
        waarde, reden = stand(rij.get(kant, {}))
        if reden:
            fouten.append(f"{kant.capitalize()}stand: {reden}")
            herkomst[kant] = {"reden": reden}
        else:
            uitkomst[kant] = str(waarde)
            # Een afgeleide balans, zoals die van voortgezette activiteiten, draagt haar eigen herkomst.
            plaats = (*bron, kant, deel) if deel and deel in rij.get(kant, {}) else (*bron, kant)
            herkomst[kant] = formule(tekst, *((naam, (*plaats, veld)) for naam, veld in invoer))
    if fouten or rij.get("balansbeperking"):
        herkomst["gemiddeld"] = {"reden": rij.get("balansbeperking") or ". ".join(fouten)}
    else:
        gemiddelde = (Decimal(uitkomst["begin"]) + Decimal(uitkomst["eind"])) / 2
        uitkomst["gemiddeld"] = str(gemiddelde)
        herkomst["gemiddeld"] = formule("(beginstand + eindstand) / 2",
                                        ("Beginstand", (*doel, "begin")), ("Eindstand", (*doel, "eind")))
        if gemiddelde <= 0:
            fouten.append("Gemiddelde is niet positief")
    uitkomst["herkomst"] = herkomst
    return uitkomst, rij.get("balansbeperking") or ". ".join(fouten)


def _gedeeld(teller, noemer):
    """100 × teller / noemer, met per invoer (naam, pad)."""
    return formule(f"100 × {teller[0].lower()} / {noemer[0].lower()}", teller, noemer)


def rendement(rij, stand, veld, geen_resultaat, teller="Resultaat", basis="kapitaal"):
    uitkomst, geen_basis = _standen(rij, stand)
    gemiddeld = uitkomst.get("gemiddeld")
    conflict = rij.get("balansconflicten", {}).get(veld)
    uitkomst["rendement"] = _deling(rij.get(veld), gemiddeld, geen_resultaat or conflict or geen_basis)
    if "waarde" in uitkomst["rendement"]:
        uitkomst["herkomst"]["rendement"] = _gedeeld(
            (teller, (veld,)), (f"Gemiddeld {basis}", ("kapitaal", "gemiddeld")))
    return uitkomst, geen_basis


def _bereken(rij, kaart, stand, bestaande_marge):
    resultaat = rij.get(kaart["resultaat"])
    baten = rij.get(kaart["baten"])
    # Een open invoer krijgt een korte verwijzing; de technische reden staat in de herkomst van het bedrag.
    # Ontbreekt het hele boekjaar, dan geldt die reden voor elke maat.
    geen_jaar = ontbrekend_boekjaar(rij)
    geen_resultaat = None if resultaat is not None else geen_jaar or waarom_open(rij, kaart["resultaat"], kaart["teller"])
    uitkomst, geen_basis = rendement(rij, stand, kaart["resultaat"], geen_resultaat, kaart["teller"], kaart["basis"])
    geen_baten = None
    if baten is None:
        geen_baten = geen_jaar or waarom_open(rij, kaart["baten"], kaart["inkomsten"])
    elif Decimal(baten) <= 0:
        geen_baten = "Niet positief: " + kaart["inkomsten"].lower()
    omloop = rij.get("omloopbasis", rij)
    standen, gemiddeld = uitkomst, ("kapitaal", "gemiddeld")
    if "omloopbasis" in rij:
        standen, geen_basis = _standen(omloop, stand, ("omloopbasis",), ("kapitaal", "omloopbasis"))
        uitkomst["omloopbasis"] = standen
        gemiddeld = ("kapitaal", "omloopbasis", "gemiddeld")
    basis = standen.get("gemiddeld")
    herkomst = uitkomst["herkomst"]
    teller, inkomsten = (kaart["teller"], (kaart["resultaat"],)), (kaart["inkomsten"], (kaart["baten"],))
    if bestaande_marge:
        uitkomst["marge"] = {"waarde": rij["marge"]} if "marge" in rij else {"reden": rij["reden"]}
        if "marge" in rij.get("herkomst", {}):
            herkomst["marge"] = rij["herkomst"]["marge"]
    else:
        uitkomst["marge"] = _deling(resultaat, baten, rij.get("marge_reden") or geen_baten or geen_resultaat)
        if "waarde" in uitkomst["marge"]:
            herkomst["marge"] = _gedeeld(teller, inkomsten)
    conflict = omloop.get("balansconflicten", {}).get(kaart["baten"])
    uitkomst["omloop"] = _deling(baten, basis, geen_baten or conflict or geen_basis)
    if "waarde" in uitkomst["omloop"]:
        herkomst["omloop"] = _gedeeld(inkomsten, (f"Gemiddeld {kaart['basis']}", gemiddeld))
    return uitkomst


def met_rendement(analyse, stand, naam, *, bestaande_marge=False, **kaart):
    kaart["maten"] = [
        ("rendement", naam, "%"),
        ("marge", kaart["marge"], kaart["marge_eenheid"]),
        ("omloop", kaart["inkomsten"] + " per 100 " + kaart["basis"], ""),
    ]
    posten = {"rendement": (kaart["resultaat"], "begin", "eind"),
              "omloop": (kaart["baten"], "begin", "eind"),
              "marge": (kaart["resultaat"], kaart["baten"])}
    return met_maten(analyse, kaart, lambda rij, eerder: _bereken(rij, kaart, stand, bestaande_marge and not eerder), posten)


def met_maten(analyse, kaart, bereken, posten):
    analyse["kapitaal"] = kaart
    maten = [(veld, naam.lower(), procent if eenheid == "%" else _getal)
             for veld, naam, eenheid in kaart["maten"]]

    def waarden(cijfers):
        return {veld: cijfers[veld].get("waarde") for veld, _, _ in maten}

    def eerdere_waarden(opgave):
        return waarden(bereken(opgave, True))

    vergelijking = []
    for rij in analyse["jaren"]:
        cijfers = bereken(rij, False)
        # Een open maat toont haar reden ook in de herkomst.
        for veld, _, _ in maten:
            if "reden" in cijfers[veld]:
                cijfers.setdefault("herkomst", {}).setdefault(veld, {"reden": cijfers[veld]["reden"]})
        rij["kapitaal"] = cijfers
        vergelijking.append({**rij, **waarden(cijfers)})
        if any("waarde" in cijfers[veld] for veld, _, _ in kaart["maten"]):
            analyse["berekend"] = True
    for rij, veld, breuk in breuken(vergelijking, eerdere_waarden, maten, posten):
        rij["kapitaal"][veld]["breuk"] = breuk
    return analyse
