"""Normalisatie van de EODHD-jaarregels."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation


class GeenBoekjaar(ValueError):
    pass


def _tekst(waarde):
    return waarde.strip() if isinstance(waarde, str) else ""


def _bedrag(waarde):
    try:
        bedrag = Decimal(str(waarde))
    except InvalidOperation:
        return None
    return str(bedrag) if bedrag.is_finite() else None


def normaliseer(inhoud: bytes, peildatum: date) -> dict:
    bron = json.loads(inhoud, parse_float=Decimal)
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")

    algemeen = bron.get("General")
    groep = _tekst(algemeen.get("GicGroup")) if isinstance(algemeen, dict) else ""
    reden = None
    if groep in ("Banks", "Insurance"):
        return {"reden": "Het model geldt niet voor banken en verzekeraars.", "jaren": []}
    if not groep:
        reden = "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."

    regels = bron
    for veld in ("Financials", "Income_Statement", "yearly"):
        regels = regels.get(veld) if isinstance(regels, dict) else None
    jaren = {}
    for regel in regels.values() if isinstance(regels, dict) else ():
        if not isinstance(regel, dict):
            continue
        datum = _tekst(regel.get("date"))
        try:
            einde = date.fromisoformat(datum)
        except ValueError:
            continue
        if datum != einde.isoformat() or einde > peildatum:
            continue
        jaar = einde.year
        if jaar in jaren:
            jaren[jaar] = {"jaar": jaar, "reden": "Dubbel boekjaar"}
            continue
        jaren[jaar] = {
            "jaar": jaar, "datum": datum, "valuta": _tekst(regel.get("currency_symbol")),
            "omzet": _bedrag(regel.get("totalRevenue")),
            "resultaat": _bedrag(regel.get("operatingIncome")),
            "kostprijs": _bedrag(regel.get("costOfRevenue")),
            "brutowinst": _bedrag(regel.get("grossProfit")),
        }

    if not any("datum" in rij for rij in jaren.values()):
        raise GeenBoekjaar("Geen eenduidig gedateerd boekjaar." + (f" {reden}" if reden else ""))
    return {"reden": reden, "jaren": [jaren[j] for j in sorted(jaren)]}
