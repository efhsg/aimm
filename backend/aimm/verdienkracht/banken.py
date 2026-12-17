"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal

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
    return {**reeks, "jaren": jaren, "berekend": any("ratio" in rij for rij in jaren),
            "vraag": "Hoeveel kost de bedrijfsvoering per 100 aan inkomsten?",
            "maat": "Kostenratio", "eenheid": "%",
            "uitleg": "Kostenratio = bedrijfskosten / totale inkomsten × 100%",
            "duiding": ("Een lagere kostenratio betekent minder bedrijfskosten per 100 aan inkomsten. "
                        "Wat resteert is nog geen winst.")}
