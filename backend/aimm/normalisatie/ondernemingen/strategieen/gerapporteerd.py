"""Rechtstreeks gerapporteerd bedrijfsresultaat in de groepsrekening."""

from ...xbrl import sluit_aan
from ..groepsstaat import _bedrag
from ..resultatenrekening import NietVanToepassing, Onzeker, Vastgesteld


def gerapporteerd(invoer):
    staten = {r.naam: (r.pre, r.cal) for r in invoer.rollen if not r.regels.isdisjoint(invoer.tags)}
    if not staten:
        return NietVanToepassing()
    posten, feiten, tags = invoer.posten, invoer.feiten, invoer.tags
    if not set(tags) <= feiten.keys():
        return Onzeker("Een passend XBRL-groepsfeit ontbreekt.")

    bedragen = {t: _bedrag(posten, [t]) for t in posten}
    for t, (v, _) in feiten.items():
        bedragen[t] = v if t not in bedragen or bedragen[t] == v else None
    waarde = bedragen[tags[0]]
    if waarde is None or any(bedragen[t] != waarde for t in tags):
        return Onzeker("Het gerapporteerde bedrijfsresultaat is tegenstrijdig of ongeldig.")

    waarden = {t: v for t, v in bedragen.items() if v is not None}
    marges = {t: m for t, (_, m) in feiten.items() if m is not None}
    for _, staat in staten.values():
        for totaal, delen in staat.items():
            if totaal not in tags and delen.keys().isdisjoint(tags):
                continue
            if totaal not in bedragen:
                continue
            if totaal not in waarden or not sluit_aan(staat, totaal, bedragen, waarden, marges):
                return Onzeker(f"Het bedrijfsresultaat wijkt af van de rekenstaat voor {totaal}.")
    return Vastgesteld(waarde, {"status": "gerapporteerd", "rol": sorted(staten)[0],
                                "posten": {t: str(waarde) for t in tags}})
