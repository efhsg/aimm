"""Wat een bedrag aan kas na leases en rente begrenst, in de zinnen die elke kaart van Prijs leest.

Leest de `kasmaat` van Verdienkracht en beslist er niets bij: zij noemt welke betaling ontbreekt, wat onzeker is, hoeveel ontvangsten niet
zijn in te delen en hoe het bedrag is vastgesteld.
"""

from decimal import Decimal

from .notatie import jarenreeks, klein, miljoen, opsomming
from .vaststelling import GESCHAT


def vastgesteld(maat):
    """Hoe AIMM de kas samenstelde en of zij een schatting is, als velden van een `cijfer`."""
    merken = maat.get("markeringen", ())
    return {"opbouw": " · ".join(m for m in merken if m != GESCHAT) or None, "geschat": GESCHAT if GESCHAT in merken else None}


def kasbedrag(kas):
    """De kas in een zin, met haar grens en schattingsteken."""
    delen = [kas.get("grens"), "≈" if vastgesteld(kas.get("kasmaat") or {})["geschat"] else None, miljoen(kas["waarde"]), "miljoen", kas["valuta"]]
    return " ".join(d for d in delen if d)


def betalingen(maat, aantal=1):
    """Welke betaling nog niet van de kas af is; met jaren als dat niet voor alle `aantal` jaren geldt."""
    def naam(post):
        jaren = maat.get("voor_jaren", {}).get(post)
        return f"{post} ({jarenreeks(jaren)})" if jaren and len(jaren) < aantal else post
    return [f"vóór {opsomming(map(naam, maat['voor']))}"] if maat.get("voor") else []


def onzeker(maat):
    return [klein(tekst) for tekst in maat.get("onzeker", ())]


def ontvangsten(maat, valuta):
    """Het bedrag aan ontvangsten dat niet is in te delen, of None."""
    return f"{miljoen(maat['ontvangsten'])} miljoen {valuta}" if Decimal(maat.get("ontvangsten") or 0) > 0 else None


def voorbehouden(maat, valuta, aantal=1):
    """Elk voorbehoud bij de kas over dit aantal jaren."""
    los = ontvangsten(maat, valuta)
    return [*betalingen(maat, aantal), *onzeker(maat), *([f"{los} aan ontvangsten niet in te delen"] if los else [])]
