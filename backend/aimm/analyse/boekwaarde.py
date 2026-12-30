"""Koers / boekwaarde en het rendement op boekwaarde van een bank of verzekeraar.

Boekwaarde en winst zijn die van de gewone aandeelhouders. Staat een van beide alleen als `hoogstens` vast, dan houdt de
uitkomst een grens over: een kleinere noemer maakt een verhouding groter, een kleinere teller maakt haar kleiner. Is van
beide alleen een bovengrens bekend, dan zegt hun verhouding niets. Rekent met onafgeronde bedragen.
"""

from decimal import Decimal

from .kerncijfers import dagtekst
from .nietzinvol import niet_zinvol
from .notatie import miljoen

_MINSTENS, _HOOGSTENS = "minstens", "hoogstens"


def verhoudingen(cijfers, beurswaarde):
    """De vier verhoudingen, elk met een waarde en zo nodig een grens, of met de reden waarom zij open blijft.

    `cijfers` komen uit Normalisatie; `beurswaarde` staat in dezelfde valuta, of is een reden."""
    winst = cijfers.get("winst") or {"reden": cijfers["reden"]}
    if "waarde" not in cijfers:
        # Zonder boekwaarde blijft het rendement op de koers te berekenen: dat vraagt alleen winst en beurswaarde.
        return {**{naam: {"reden": cijfers["reden"]} for naam in ("koers_boekwaarde", "zonder_immaterieel", "rendement")},
                "op_de_koers": _op_de_koers(winst, beurswaarde)}
    boek, immaterieel = Decimal(cijfers["waarde"]), cijfers["immaterieel"]
    tastbaar = ({"reden": immaterieel["reden"]} if "reden" in immaterieel else
                _koers_boek(beurswaarde, boek - Decimal(immaterieel["waarde"]), cijfers, "De tastbare boekwaarde"))
    return {"koers_boekwaarde": _koers_boek(beurswaarde, boek, cijfers, "De boekwaarde"),
            "zonder_immaterieel": tastbaar, "rendement": _rendement(winst, boek, cijfers),
            "op_de_koers": _op_de_koers(winst, beurswaarde)}


def _koers_boek(beurswaarde, boek, cijfers, naam):
    if boek <= 0:
        return {**_zinloos("Koers / boekwaarde", naam, boek, cijfers), "noemer": str(boek)}
    if "reden" in beurswaarde:
        return {"reden": beurswaarde["reden"], "noemer": str(boek)}
    return {**_met_grens(Decimal(beurswaarde["waarde"]) / boek, "grens" in cijfers and _MINSTENS), "noemer": str(boek)}


def _rendement(winst, boek, cijfers):
    if "waarde" not in winst:
        return {"reden": winst["reden"]}
    if boek <= 0:
        return _zinloos("Rendement op boekwaarde", "De boekwaarde", boek, cijfers)
    bedrag, onzeker = Decimal(winst["waarde"]), "grens" in cijfers
    if onzeker and "grens" in winst:
        return {"reden": "Van zowel de winst voor gewone aandeelhouders als de boekwaarde staat alleen een bovengrens vast. "
                         "Hun verhouding kan dan hoger of lager zijn."}
    grens = _HOOGSTENS if "grens" in winst else onzeker and bedrag and (_MINSTENS if bedrag > 0 else _HOOGSTENS)
    return _met_grens(bedrag / boek * 100, grens)


def _op_de_koers(winst, beurswaarde):
    if reden := winst.get("reden") or beurswaarde.get("reden"):
        return {"reden": reden}
    return _met_grens(Decimal(winst["waarde"]) / Decimal(beurswaarde["waarde"]) * 100, winst.get("grens"))


def _zinloos(verhouding, naam, boek, cijfers):
    grens = f"{cijfers['grens']} " if "grens" in cijfers else ""
    return niet_zinvol(verhouding, f"{naam} op {dagtekst(cijfers['eind'])}", f"{grens}{miljoen(boek)} miljoen {cijfers['valuta']}")


def _met_grens(waarde, grens):
    return {"waarde": str(waarde), **({"grens": grens} if grens else {})}
