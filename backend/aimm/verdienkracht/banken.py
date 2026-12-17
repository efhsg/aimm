"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal

from .rendement import met_rendement
from .vergelijking import markeer_breuken, procent


def _kostenratio(rij):
    ontbreekt = [naam for veld, naam in (("inkomsten", "totale inkomsten"), ("kosten", "bedrijfskosten"))
                 if rij.get(veld) is None]
    if ontbreekt:
        return {**rij, "reden": rij.get("reden") or "Ontbrekend of tegenstrijdig: " + ", ".join(ontbreekt)}
    inkomsten = Decimal(rij["inkomsten"])
    if inkomsten <= 0:
        return {**rij, "reden": "Inkomsten niet positief"}
    return {**rij, "ratio": str(Decimal(rij["kosten"]) / inkomsten * 100)}


def analyseer(reeks):
    jaren = [_kostenratio(rij) for rij in reeks["jaren"]]
    markeer_breuken(jaren, _kostenratio, [("ratio", "kostenratio", procent)])
    analyse = {**reeks, "jaren": jaren, "berekend": any("ratio" in rij for rij in jaren),
            "vraag": "Hoeveel kost de bedrijfsvoering per 100 aan inkomsten?",
            "maat": "Kostenratio", "eenheid": "%",
            "uitleg": "Kostenratio = bedrijfskosten / totale inkomsten × 100%",
            "duiding": ("Een lagere kostenratio betekent minder bedrijfskosten per 100 aan inkomsten. "
                        "Wat resteert is nog geen winst.")}
    return met_rendement(
        analyse, _vermogen, basis="eigen vermogen", resultaat="voor_belasting", teller="Resultaat vóór belasting",
        baten="inkomsten", inkomsten="Totale inkomsten", marge="Resultaat vóór belasting per 100 inkomsten",
        marge_eenheid="", toelichting="Weinig eigen vermogen kan het rendement én het risico verhogen.",
    )


def _vermogen(stand):
    if stand.get("vermogen") is None:
        return None, "geen vergelijkbaar eigen vermogen"
    return Decimal(stand["vermogen"]), None
