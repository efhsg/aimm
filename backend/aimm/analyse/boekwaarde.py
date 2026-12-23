"""Koers / boekwaarde en het rendement op boekwaarde van een bank of verzekeraar.

Boekwaarde en winst zijn die van de gewone aandeelhouders. Staat een van beide alleen als `hoogstens` vast, dan houdt de
uitkomst een grens over: een kleinere noemer maakt een verhouding groter, een kleinere teller maakt haar kleiner. Is van
beide alleen een bovengrens bekend, dan zegt hun verhouding niets. Rekent met onafgeronde bedragen.
"""

from decimal import Decimal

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
    onzeker = "grens" in cijfers
    tastbaar = ({"reden": immaterieel["reden"]} if "reden" in immaterieel else
                _koers_boek(beurswaarde, boek - Decimal(immaterieel["waarde"]), onzeker, "De tastbare boekwaarde"))
    return {"koers_boekwaarde": _koers_boek(beurswaarde, boek, onzeker, "De boekwaarde"),
            "zonder_immaterieel": tastbaar, "rendement": _rendement(winst, boek, onzeker),
            "op_de_koers": _op_de_koers(winst, beurswaarde)}


def _koers_boek(beurswaarde, boek, onzeker, naam):
    if boek <= 0:
        return _niet_zinvol(naam, boek)
    if "reden" in beurswaarde:
        return {"reden": beurswaarde["reden"], "noemer": str(boek)}
    return {**_met_grens(Decimal(beurswaarde["waarde"]) / boek, onzeker and _MINSTENS), "noemer": str(boek)}


def _rendement(winst, boek, onzeker):
    if "waarde" not in winst:
        return {"reden": winst["reden"]}
    if boek <= 0:
        return _niet_zinvol("De boekwaarde", boek)
    bedrag = Decimal(winst["waarde"])
    if onzeker and "grens" in winst:
        return {"reden": "Van zowel de winst voor gewone aandeelhouders als de boekwaarde staat alleen een bovengrens vast. "
                         "Hun verhouding kan dan hoger of lager zijn."}
    grens = _HOOGSTENS if "grens" in winst else onzeker and bedrag and (_MINSTENS if bedrag > 0 else _HOOGSTENS)
    return _met_grens(bedrag / boek * 100, grens)


def _op_de_koers(winst, beurswaarde):
    if reden := winst.get("reden") or beurswaarde.get("reden"):
        return {"reden": reden}
    return _met_grens(Decimal(winst["waarde"]) / Decimal(beurswaarde["waarde"]) * 100, winst.get("grens"))


def _niet_zinvol(naam, bedrag):
    return {"niet_zinvol": True, "noemer": str(bedrag), "reden": f"{naam} is {'negatief' if bedrag < 0 else 'nul'}."}


def _met_grens(waarde, grens):
    return {"waarde": str(waarde), **({"grens": grens} if grens else {})}
