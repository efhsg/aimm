"""Groepsrendement en het afzonderlijke resultaat van verzekeringsdiensten."""

from decimal import Decimal

from .herkomst import formule
from .jaargrenzen import herzieningsgrenzen, met_jaargrenzen
from .rendement import met_maten, rendement, vermogen
from .toetscijfer import per_jaar, punt
from .vergelijking import jaarcontext


# De uitkomsten die vervallen als de reeks geen jaarcijfers geeft.
UITKOMSTEN = "groepsrendement en de marge op verzekeringsdiensten"
# Prijs zet de koers af tegen de boekwaarde.
PRIJS_OP_BOEKWAARDE = True
# Hoe het rendement heet: naam, formule en de gangbare afkorting, als die er is.
RENDEMENT = ("Groepsrendement vóór belasting", "winst vóór belasting / gemiddeld eigen vermogen × 100%", None)
# De naam op één korte regel, waar deze maat in een lijst de afwijkende is.
RENDEMENT_KORT = "Groepsrendement"


def _marge(rij, amerikaans):
    if amerikaans:
        return {"reden": "US GAAP biedt geen vergelijkbare IFRS 17-grondslag voor verzekeringsdiensten."}
    if reden := rij.get("marge_reden") or rij.get("reden"):
        return {"reden": reden}
    for veld in ("verzekeringsopbrengsten", "verzekeringsresultaat"):
        if veld in rij.get("onzeker", {}):
            return {"reden": rij["onzeker"][veld]}
    if rij.get("verzekeringsopbrengsten") is None:
        return {"reden": "Verzekeringsopbrengsten ontbreken of zijn tegenstrijdig"}
    opbrengsten = Decimal(rij["verzekeringsopbrengsten"])
    if opbrengsten <= 0:
        return {"reden": "Verzekeringsopbrengsten zijn niet positief"}
    if rij.get("verzekeringsresultaat") is None:
        return {"reden": "Verzekeringsresultaat ontbreekt of is tegenstrijdig"}
    return {"waarde": str(100 * Decimal(rij["verzekeringsresultaat"]) / opbrengsten)}


def analyseer(reeks):
    amerikaans = reeks["grondslag"] == "US GAAP"
    posten = [("voor_belasting", "Winst vóór belasting")]
    uitleg = "Groepsrendement = 100 × winst vóór belasting / ((beginstand + eindstand eigen vermogen) / 2)."
    if amerikaans:
        posten = [("voor_belasting", "Voortgezette activiteiten vóór belasting"), ("belasting", "Belasting"),
                  ("na_belasting", "Voortgezette activiteiten na belasting"), ("groepswinst", "Totale groepswinst")]
        uitleg += " Winst uit voortgezette activiteiten vóór belasting min belasting moet gelijk zijn aan de totale groepswinst."
    else:
        posten += [("verzekeringsresultaat", "Verzekeringsresultaat"),
                   ("verzekeringsopbrengsten", "Verzekeringsopbrengsten")]
        uitleg += " Marge = 100 × verzekeringsresultaat / verzekeringsopbrengsten."

    def bereken(rij, eerder):
        winst = rij.get("voor_belasting")
        fout = rij.get("rendement_reden") or rij.get("reden")
        if winst is None:
            fout = fout or "Winst vóór belasting ontbreekt of is tegenstrijdig"
        elif amerikaans and not fout:
            if rij.get("belasting") is None:
                fout = "De belasting ontbreekt of is tegenstrijdig. De aansluiting op de groepswinst is onzeker."
            else:
                netto = Decimal(winst) - Decimal(rij["belasting"])
                if not eerder:
                    rij["na_belasting"] = str(netto)
                    rij["herkomst"] = {**rij.get("herkomst", {}), "na_belasting": formule(
                        "Winst vóór belasting − belasting",
                        ("Winst vóór belasting", ["voor_belasting"]), ("Belasting", ["belasting"]))}
                if rij.get("groepswinst") is None:
                    fout = "De totale groepswinst ontbreekt of is tegenstrijdig."
                elif netto != Decimal(rij["groepswinst"]):
                    fout = ("De winst uit voortgezette activiteiten na belasting wijkt af van de totale groepswinst, "
                            "bijvoorbeeld door beëindigde activiteiten.")
        for veld in ("voor_belasting", "belasting", "groepswinst"):
            if veld in rij.get("onzeker", {}):
                fout = rij["onzeker"][veld]
                break
        cijfers, _ = rendement(rij, vermogen, "voor_belasting", fout, posten[0][1], "eigen vermogen")
        cijfers["marge"] = _marge(rij, amerikaans)
        if "waarde" in cijfers["marge"]:
            cijfers["herkomst"]["marge"] = formule(
                "100 × verzekeringsresultaat / verzekeringsopbrengsten",
                ("Verzekeringsresultaat", ["verzekeringsresultaat"]),
                ("Verzekeringsopbrengsten", ["verzekeringsopbrengsten"]))
        return cijfers

    kaart = dict(titel="Groep en verzekeringsdiensten", basis="eigen vermogen", posten=posten, uitleg=uitleg,
                 maten=[("rendement", "Groepsrendement vóór belasting", "%"),
                        ("marge", "Marge op verzekeringsdiensten", "%")],
                 toelichting=("Het groepsrendement toont de winst vóór belasting per 100 gemiddeld eigen vermogen, inclusief beleggingen en andere activiteiten. "
                              "De marge laat zien wat per 100 verzekeringsopbrengsten overblijft na dienstverlening en "
                              "herverzekering. Ook winst uit eerder gesloten contracten kan meetellen."))
    jaren = [jaarcontext(r, None, marge={"verzekeringsresultaat", "verzekeringsopbrengsten"},
                         rendement={"voor_belasting", "belasting", "groepswinst"}) for r in reeks["jaren"]]
    return met_jaargrenzen(met_maten({**reeks, "berekend": False, "jaren": jaren}, kaart, bereken,
                    {"rendement": ("begin", "eind", "voor_belasting") + (("belasting", "groepswinst") if amerikaans else ()),
                     "marge": ("verzekeringsresultaat", "verzekeringsopbrengsten")}), [veld for veld, _ in posten], _eigen_grenzen)


def _eigen_grenzen(uit, analyse, _kalender):
    uit["voor_belasting"] += herzieningsgrenzen(analyse["jaren"], "voor_belasting", "winst vóór belasting")


def jaarrendement(rij):
    """Het opgeslagen rendement van één boekjaar, met de voorbehouden van Verdienkracht."""
    return punt(rij["kapitaal"]["rendement"], rij.get("afwijkende_perioden", {}).get("rendement", rij),
                [("Winst vóór belasting", rij, ("voor_belasting",)), ("Gemiddeld eigen vermogen", rij, ("kapitaal", "gemiddeld"))])


# Geen voorbehoud van dit model noemt zijn eigen jaar.
reeksrendement = jaarrendement


def toetscijfers(analyse):
    """De jaarcijfers waaraan de belegger een verwachting kan toetsen, met de waarden en voorbehouden van Verdienkracht.
    Onder US GAAP past de marge op verzekeringsdiensten niet."""
    def marge(rij):
        cijfer = rij["kapitaal"]["marge"]
        return punt(cijfer, rij.get("afwijkende_perioden", {}).get("marge", rij),
                    [("Verzekeringsresultaat", rij, ("verzekeringsresultaat",)), ("Verzekeringsopbrengsten", rij, ("verzekeringsopbrengsten",))])

    jaren = analyse["jaren"]
    return {"rendement": per_jaar(jaren, *RENDEMENT[:2], jaarrendement),
            **({} if analyse["grondslag"] == "US GAAP" else {
                "marge": per_jaar(jaren, "Marge op verzekeringsdiensten", "verzekeringsresultaat / verzekeringsopbrengsten × 100%", marge)})}
