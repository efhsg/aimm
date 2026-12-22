"""Wanneer het volgende jaarverslag er uiterlijk hoort te zijn, en of de jaarcijfers achterlopen."""

from datetime import datetime

from .kerncijfers import MAANDEN, afsluiting, maandnummer

# Uiterlijk zoveel maanden na de maand waarin het boekjaar eindigt.
TERMIJN = 4


def jaarverslag(analyse: dict, nu: datetime) -> dict | None:
    """De stand van de jaarcijfers op dit moment, of None zonder jaarcijfers of einde van het boekjaar.

    De stand hangt af van vandaag en hoort daarom niet in de opgeslagen uitkomst. De tijdzone van `nu`
    bepaalt ook de ophaaldatum.
    """
    jaren = analyse["jaren"]
    if not (slot := afsluiting(jaren)):
        return None
    laatste, (jaar, einde) = jaren[-1]["jaar"], slot

    def uiterlijk(boekjaar):
        return einde + 12 * (boekjaar - jaar) + TERMIJN

    # Het nieuwste boekjaar waarvan de uiterste maand voorbij is.
    boekjaar = jaar + (maandnummer(nu) - 1 - uiterlijk(jaar)) // 12
    if boekjaar <= laatste:
        stand, boekjaar = "actueel", laatste + 1
    else:
        opgehaald = datetime.fromisoformat(analyse["opgehaald_op"]).astimezone(nu.tzinfo)
        stand = "nieuw" if maandnummer(opgehaald) <= uiterlijk(boekjaar) else "ontbreekt"
    kalenderjaar, maand = divmod(uiterlijk(boekjaar), 12)
    return {"stand": stand, "boekjaar": boekjaar, "laatste": laatste, "uiterlijk": f"{MAANDEN[maand]} {kalenderjaar}",
            "uitgesloten": any(p["uitgesloten"] and p["boekjaar"] == boekjaar for p in analyse.get("grondslagbewijs", ()))}
