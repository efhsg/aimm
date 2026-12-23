"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal

from .herkomst import formule, met
from .rendement import met_rendement, vermogen
from .vergelijking import jaarcontext, markeer_breuken, procent


# De uitkomsten die vervallen als de reeks geen jaarcijfers geeft.
UITKOMSTEN = "kostenratio en rendement op eigen vermogen"
# Prijs zet de koers af tegen de boekwaarde.
PRIJS_OP_BOEKWAARDE = True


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
    return met_rendement(
        analyse, vermogen, basis="eigen vermogen", resultaat="voor_belasting", teller="Resultaat vóór belasting",
        baten="inkomsten", inkomsten="Totale inkomsten", marge="Resultaat vóór belasting per 100 inkomsten",
        marge_eenheid="", toelichting="Weinig eigen vermogen kan het rendement én het risico verhogen.",
    )
