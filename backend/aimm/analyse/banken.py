"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal

from .herkomst import formule, met
from .jaargrenzen import herzieningsgrenzen, maatgrenzen, met_jaargrenzen
from .rendement import met_rendement, vermogen
from .toetscijfer import per_jaar, punt
from .vergelijking import jaarcontext, markeer_breuken, procent


# De uitkomsten die vervallen als de reeks geen jaarcijfers geeft.
UITKOMSTEN = "kostenratio en rendement op eigen vermogen"
# Prijs zet de koers af tegen de boekwaarde.
PRIJS_OP_BOEKWAARDE = True
# Hoe het rendement heet: naam, formule en de gangbare afkorting, als die er is.
RENDEMENT = ("Rendement op eigen vermogen vóór belasting", "resultaat vóór belasting / gemiddeld eigen vermogen × 100%", None)
# De naam op één korte regel, waar deze maat in een lijst de afwijkende is.
RENDEMENT_KORT = "Rendement op eigen vermogen"


def _kostenratio(rij):
    if rij.get("ratio_reden"):
        return {**rij, "reden": rij["ratio_reden"]}
    ontbreekt = [naam for veld, naam in (("inkomsten", "totale inkomsten"), ("kosten", "bedrijfskosten"))
                 if rij.get(veld) is None]
    if ontbreekt:
        redenen = [rij["onzeker"][k] for k in ("inkomsten", "kosten") if k in rij.get("onzeker", {})]
        if redenen:
            return {**rij, "reden": " ".join(redenen)}
        return {**rij, "reden": rij.get("reden") or "Ontbrekend of tegenstrijdig: " + ", ".join(ontbreekt)}
    inkomsten = Decimal(rij["inkomsten"])
    if inkomsten <= 0:
        return {**rij, "reden": "Inkomsten niet positief"}
    rij = met(rij, ratio=formule("Bedrijfskosten / totale inkomsten × 100%",
                                 ("Bedrijfskosten", ["kosten"]), ("Totale inkomsten", ["inkomsten"])))
    return {**rij, "ratio": str(Decimal(rij["kosten"]) / inkomsten * 100)}


def analyseer(reeks):
    jaren = [_kostenratio(jaarcontext(rij, "inkomsten", ratio={"inkomsten", "kosten"},
                                     marge={"voor_belasting", "inkomsten"})) for rij in reeks["jaren"]]
    markeer_breuken(jaren, _kostenratio, [("ratio", "kostenratio", procent)], {"ratio": ("inkomsten", "kosten")})
    analyse = {**reeks, "jaren": jaren, "berekend": any("ratio" in rij for rij in jaren),
            "vraag": "Hoeveel kost de bedrijfsvoering per 100 aan inkomsten?",
            "maat": "Kostenratio", "eenheid": "%",
            "uitleg": "Kostenratio = bedrijfskosten / totale inkomsten × 100%",
            "duiding": ("Een lagere kostenratio betekent minder bedrijfskosten per 100 aan inkomsten. "
                        "Wat resteert is nog geen winst.")}
    return met_jaargrenzen(met_rendement(
        analyse, vermogen, RENDEMENT[0], basis="eigen vermogen", resultaat="voor_belasting", teller="Resultaat vóór belasting",
        baten="inkomsten", inkomsten="Totale inkomsten", marge="Resultaat vóór belasting per 100 inkomsten",
        marge_eenheid="", toelichting="Weinig eigen vermogen kan het rendement én het risico verhogen.",
    ), ("rente", "overig", "inkomsten", "kosten", "voor_belasting"), _eigen_grenzen)


def _eigen_grenzen(uit, analyse, _kalender):
    uit["ratio"] += maatgrenzen(analyse["jaren"], lambda rij: rij)
    uit["voor_belasting"] += herzieningsgrenzen(analyse["jaren"], "voor_belasting", "resultaat vóór belasting")


def jaarrendement(rij):
    """Het opgeslagen rendement van één boekjaar, met de voorbehouden van Verdienkracht."""
    return punt(rij["kapitaal"]["rendement"], rij,
                [("Resultaat vóór belasting", rij, ("voor_belasting",)), ("Gemiddeld eigen vermogen", rij, ("kapitaal", "gemiddeld"))])


# Geen voorbehoud van dit model noemt zijn eigen jaar.
reeksrendement = jaarrendement


def toetscijfers(analyse):
    """De jaarcijfers waaraan de belegger een verwachting kan toetsen, met de waarden en voorbehouden van Verdienkracht."""
    def kostenratio(rij):
        cijfer = {**({"waarde": rij["ratio"]} if "ratio" in rij else {"reden": rij.get("reden")}), "breuk": rij.get("breuk"), "voorbehoud": rij.get("voorbehoud")}
        return punt(cijfer, rij.get("afwijkende_perioden", {}).get("ratio", rij),
                    [("Bedrijfskosten", rij, ("kosten",)), ("Totale inkomsten", rij, ("inkomsten",))])

    jaren = analyse["jaren"]
    return {"rendement": per_jaar(jaren, *RENDEMENT[:2], jaarrendement),
            "kostenratio": per_jaar(jaren, "Kostenratio", "bedrijfskosten / totale inkomsten × 100%", kostenratio)}
