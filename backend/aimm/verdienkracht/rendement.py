"""Rechtstreekse deling en de twee afzonderlijke factoren van het rendement."""

from decimal import Decimal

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


def _standen(rij, stand):
    uitkomst = {}
    fouten = []
    for kant in ("begin", "eind"):
        waarde, reden = stand(rij.get(kant, {}))
        if reden:
            fouten.append(f"{kant.capitalize()}stand: {reden}")
        else:
            uitkomst[kant] = str(waarde)
    if not fouten and not rij.get("balansbeperking"):
        gemiddelde = (Decimal(uitkomst["begin"]) + Decimal(uitkomst["eind"])) / 2
        uitkomst["gemiddeld"] = str(gemiddelde)
        if gemiddelde <= 0:
            fouten.append("Gemiddelde is niet positief")

    return uitkomst, rij.get("balansbeperking") or ". ".join(fouten)


def rendement(rij, stand, veld, geen_resultaat):
    uitkomst, geen_basis = _standen(rij, stand)
    basis = uitkomst.get("gemiddeld")
    conflict = rij.get("balansconflicten", {}).get(veld)
    uitkomst["rendement"] = _deling(rij.get(veld), basis, geen_resultaat or conflict or geen_basis)
    return uitkomst, geen_basis


def _bereken(rij, kaart, stand, bestaande_marge):
    resultaat = rij.get(kaart["resultaat"])
    baten = rij.get(kaart["baten"])
    geen_resultaat = None if resultaat is not None else kaart["teller"] + " ontbreekt of is tegenstrijdig"
    onzeker = rij.get("onzeker", {})
    geen_resultaat = onzeker.get(kaart["resultaat"], geen_resultaat)
    uitkomst, geen_basis = rendement(rij, stand, kaart["resultaat"], geen_resultaat)
    geen_baten = None
    if baten is None:
        geen_baten = onzeker.get(kaart["baten"], "Ontbrekend of onzeker: " + kaart["inkomsten"].lower())
    elif Decimal(baten) <= 0:
        geen_baten = "Niet positief: " + kaart["inkomsten"].lower()
    omloop = rij.get("omloopbasis", rij)
    standen = uitkomst
    if "omloopbasis" in rij:
        standen, geen_basis = _standen(omloop, stand)
        uitkomst["omloopbasis"] = standen
    basis = standen.get("gemiddeld")
    if bestaande_marge:
        uitkomst["marge"] = {"waarde": rij["marge"]} if "marge" in rij else {"reden": rij["reden"]}
    else:
        uitkomst["marge"] = _deling(resultaat, baten, rij.get("marge_reden") or geen_baten or geen_resultaat)
    conflict = omloop.get("balansconflicten", {}).get(kaart["baten"])
    uitkomst["omloop"] = _deling(baten, basis, geen_baten or conflict or geen_basis)
    return uitkomst


def met_rendement(analyse, stand, *, bestaande_marge=False, **kaart):
    kaart["maten"] = [
        ("rendement", "Rendement op " + kaart["basis"], "%"),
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
        rij["kapitaal"] = cijfers
        vergelijking.append({**rij, **waarden(cijfers)})
        if any("waarde" in cijfers[veld] for veld, _, _ in kaart["maten"]):
            analyse["berekend"] = True
    for rij, veld, breuk in breuken(vergelijking, eerdere_waarden, maten, posten):
        rij["kapitaal"][veld]["breuk"] = breuk
    return analyse
