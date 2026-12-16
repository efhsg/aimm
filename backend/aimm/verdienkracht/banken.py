"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal


def _kostenratio(rij):
    if rij.get("reden"):
        return rij
    inkomsten = Decimal(rij["inkomsten"])
    if inkomsten <= 0:
        return {**rij, "reden": "Inkomsten niet positief"}
    return {**rij, "ratio": str(Decimal(rij["kosten"]) / inkomsten * 100)}


def analyseer(reeks):
    jaren = [_kostenratio(rij) for rij in reeks["jaren"]]
    for vorige, huidige in zip(jaren, jaren[1:]):
        if (huidige["jaar"] == vorige["jaar"] + 1 and "ratio" in vorige and "ratio" in huidige
                and (vorige["referentie"], vorige["valuta"]) != (huidige["referentie"], huidige["valuta"])):
            huidige["waarschuwing"] = (
                f'{vorige["jaar"]}–{huidige["jaar"]} · Verschillende publicaties of valuta. '
                "Eerdere cijfers kunnen op een andere grondslag zijn gerapporteerd. "
                "Het verschil laat geen conclusie over de efficiëntie toe.")
    return {**reeks, "jaren": jaren}
