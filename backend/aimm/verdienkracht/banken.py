"""Bedrijfskosten per 100 aan inkomsten."""

from decimal import Decimal


def _kostenratio(rij):
    uitkomst = dict(rij)
    ontbreekt = [naam for veld, naam in (("rente", "netto rentebaten"), ("overig", "overige baten"),
                                         ("kosten", "bedrijfskosten")) if rij[veld] is None]
    if rij["rente"] is not None and rij["overig"] is not None:
        inkomsten = Decimal(rij["rente"]) + Decimal(rij["overig"])
        uitkomst["inkomsten"] = str(inkomsten)
    if rij.get("reden"):
        return uitkomst
    if ontbreekt:
        uitkomst["reden"] = "Ontbrekend of tegenstrijdig: " + ", ".join(ontbreekt)
    elif inkomsten <= 0:
        uitkomst["reden"] = "Inkomsten niet positief"
    else:
        uitkomst["ratio"] = str(Decimal(rij["kosten"]) / inkomsten * 100)
    return uitkomst


def analyseer(reeks):
    jaren = [_kostenratio(rij) for rij in reeks["jaren"]]
    for vorige, huidige in zip(jaren, jaren[1:]):
        if (huidige["jaar"] == vorige["jaar"] + 1 and "ratio" in vorige and "ratio" in huidige
                and (vorige["accn"], vorige["valuta"]) != (huidige["accn"], huidige["valuta"])):
            huidige["waarschuwing"] = (
                f'{vorige["jaar"]}–{huidige["jaar"]} · Verschillende SEC-publicaties of valuta. '
                "Eerdere cijfers kunnen op een andere grondslag zijn gerapporteerd. "
                "Het verschil laat geen conclusie over de efficiëntie toe.")
    return {"model": "bank", "reden": None, "jaren": jaren}
