"""Welk deel van het eigen vermogen en de winst aan gewone aandeelhouders toekomt, gelijk voor elke bron.

Elk bedrag wordt op eigen bewijs beoordeeld: ontbreekt of verspringt het ene, dan blijft het andere staan.

Van het gemelde eigen vermogen van de aandeelhouders gaat alleen af wat er aantoonbaar in zit én aantoonbaar een ander
instrument is dan een gewoon aandeel. Dat blijkt alleen uit een standaardbegrip dat zelf de stand op de balansdatum meldt: een
post in de rekenrelaties van het totaal, of een kolom die de strategie als bewezen aftrek levert. Een naam, een gelijk bedrag of
een mutatie zoals een uitgifte bewijst niet wat er op de balansdatum in een post zit. De boekwaarde staat vast als daarna alleen
standaardbegrippen overblijven die aan gewone aandeelhouders toekomen. Anders heeft zij de grens `hoogstens`.

De strategieën in `strategieen/` importeren deze module, nooit elkaar of de aanroeper.
"""

from datetime import date
from decimal import Decimal
from typing import NamedTuple

from ..lezers.xbrl import boekjaar

HOOGSTENS = "hoogstens"
NIET_BEWEZEN = "Niet bewezen dat het hele bedrag aan gewone aandeelhouders toekomt. "


class Verslag(NamedTuple):
    """De feiten zonder uitsplitsing en de rekenstaten van één publicatie."""
    eind: str
    valuta: str
    bekend_op: str
    gemeld: object   # (begrip, over een jaar) -> of het verslag het begrip meldt
    bedrag: object   # (begrip, over een jaar) -> bedrag, of None als het ontbreekt of zichzelf tegenspreekt
    marge: object    # begrip -> afrondingsmarge van de balansstand
    staten: list
    feit: object     # (begrip, bedrag, over een jaar) -> feit met vindplaats
    naam: object     # begrip -> naam voor de belegger


class Aftrek(NamedTuple):
    """Een instrument binnen het eigen vermogen dat geen gewoon aandeel is."""
    bedrag: Decimal
    feit: object
    preferent: bool
    bewijs: str
    opname: str


def ontleed(verslag, wortel, tabel, een_soort, instrumenten, preferent, kolommen):
    """(aftrek, reden) volgens de rekenstaat met de meeste duidelijkheid. Zonder reden komt het restant vast aan gewone
    aandeelhouders toe. `instrumenten`: de standaardbegrippen voor andere instrumenten. `kolommen`: de bewezen aftrek uit het
    verloop van het eigen vermogen. Beide kunnen hetzelfde instrument melden; daarom telt één van de twee, de volledigste."""
    pogingen = [_staat(verslag, wortel, staat, tabel, een_soort, instrumenten, preferent, kolommen)
                for staat in verslag.staten if staat.get(wortel)]
    return min(pogingen, key=lambda p: (bool(p[1]), -_som(p[0])),
               default=(kolommen, NIET_BEWEZEN + "Een uitsplitsing van dit totaal in rekenrelaties ontbreekt."))


def _som(aftrek):
    return sum((a.bedrag for a in aftrek), Decimal(0))


def _staat(verslag, wortel, staat, tabel, een_soort, instrumenten, preferent, kolommen):
    gewoon, algemeen = {*tabel["gewoon_kapitaal"], *tabel["reserves"]}, set(tabel["algemeen_kapitaal"])
    gemeld, onbekend, kapitaal, open_, gezien = [], {}, [], [], {wortel}

    def loop(totaal, gewicht):
        som, ruimte = Decimal(0), verslag.marge(totaal)
        for deel, factor in staat[totaal].items():
            bedrag = verslag.bedrag(deel)
            if bedrag is None or deel in gezien:
                open_.append(deel)
                continue
            gezien.add(deel)
            som, ruimte = som + factor * bedrag, ruimte + abs(factor) * verslag.marge(deel)
            if deel in gewoon or not bedrag:
                continue
            if deel in algemeen:
                kapitaal.append(deel)
            elif deel in instrumenten and gewicht * factor == 1 and bedrag > 0:
                gemeld.append(Aftrek(bedrag, verslag.feit(deel, bedrag), preferent,
                                     "Het standaardbegrip wijst een ander instrument dan een gewoon aandeel aan.",
                                     f"{deel} telt volgens de rekenrelaties van het verslag mee in {totaal}."))
            elif staat.get(deel):
                loop(deel, gewicht * factor)
            else:
                onbekend[deel] = gewicht * factor * bedrag
        if abs(verslag.bedrag(totaal) - som) > ruimte:
            open_.append(totaal)

    loop(wortel, Decimal(1))
    aftrek = max(gemeld, kolommen, key=_som)
    # De bewezen instrumenten zitten in het totaal en niet in de gewone onderdelen, dus in de rest. Is de rest precies even
    # groot, dan blijft er niets onbekends over.
    verklaard = all(w > 0 for w in onbekend.values()) and _som(gemeld) + sum(onbekend.values()) == _som(aftrek)
    if open_:
        reden = f"De onderdelen sluiten niet aantoonbaar aan bij {_opsomming(verslag, open_)}."
    elif not verklaard and not onbekend:
        reden = "De opbouw van het totaal laat niet zien waar de afgetrokken instrumenten in zitten."
    elif not verklaard:
        reden = f"De XBRL-relaties zeggen niet welk soort vermogen dit is: {_opsomming(verslag, onbekend)}."
    elif kapitaal and not een_soort:
        reden = f"Dit onderdeel kan ook van andere dan gewone aandelen zijn: {_opsomming(verslag, kapitaal)}."
    else:
        return aftrek, None
    return aftrek, NIET_BEWEZEN + reden


def _opsomming(verslag, begrippen):
    namen = list(dict.fromkeys(f"“{verslag.naam(b) or b}”" for b in begrippen))
    return " en ".join(filter(None, (", ".join(namen[:-1]), namen[-1])))


def _immaterieel(verslag, tabel):
    """Goodwill en andere immateriële activa samen, of de reden waarom dat bedrag ontbreekt."""
    for begrippen in ([tabel["immaterieel_totaal"]], tabel["immaterieel_delen"]):
        if all(verslag.gemeld(b) for b in begrippen):
            bedragen = [verslag.bedrag(b) for b in begrippen]
            if None in bedragen:
                return {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor goodwill en andere immateriële activa."}
            return {"waarde": str(sum(bedragen)), "feiten": [verslag.feit(b, w) for b, w in zip(begrippen, bedragen)]}
    return {"reden": "Het jaarverslag meldt goodwill en andere immateriële activa niet beide als XBRL-bedrag."}


def _winst(verslag, tabel, moeder, teller=None, toelichting=None):
    """De winst voor gewone aandeelhouders. Zonder rechtstreeks bedrag, gemelde vergoeding op andere instrumenten of bewezen
    teller is de winst van de moedermaatschappij een bovengrens: dat een vergoeding ontbreekt, bewijst niet dat zij over het
    jaar nul was. `teller`: bij een bank het `Winstbewijs` uit de toelichtingen."""
    begrip = next((b for b in (tabel["winst_gewoon"], moeder) if verslag.gemeld(b, True)), None)
    if begrip is None:
        return {"reden": "Het jaarverslag meldt de winst van de aandeelhouders niet als één XBRL-bedrag over het boekjaar."}
    waarde = verslag.bedrag(begrip, True)
    if waarde is None:
        return {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor de winst van de aandeelhouders."}
    feiten = [verslag.feit(begrip, waarde, True)]
    if begrip == tabel["winst_gewoon"]:
        return {"waarde": str(waarde), "feiten": feiten}
    if teller and not teller.reden:
        return {"waarde": f"{teller.waarde:f}", "feiten": feiten, "toelichting": toelichting}
    for vergoeding in tabel.get("vergoeding", ()):
        if (af := verslag.bedrag(vergoeding, True)) is not None:
            return {"waarde": str(waarde - af), "feiten": [*feiten, {**verslag.feit(vergoeding, af, True), "teken": -1}]}
    return {"waarde": str(waarde), "feiten": feiten, "grens": HOOGSTENS, "grens_reden": (
        "Het verslag meldt de winst van de aandeelhouders van de moedermaatschappij. De vergoeding daaruit op andere "
        "eigenvermogensinstrumenten staat niet vast." + (f" {teller.reden}" if teller else ""))}


def uitkomst(verslag, tabel, moeder, vermogen, *winstbewijs):
    """`vermogen`: (totaal, feit, aftrek, reden van de grens), of de reden waarom het totaal openblijft."""
    uit = {"boekjaar": boekjaar(date.fromisoformat(verslag.eind)), "eind": verslag.eind, "valuta": verslag.valuta,
           "bekend_op": verslag.bekend_op, "immaterieel": _immaterieel(verslag, tabel), "winst": _winst(verslag, tabel, moeder, *winstbewijs)}
    if isinstance(vermogen, str):
        return {**uit, "reden": vermogen}
    totaal, feit, aftrek, reden, *minderheid = vermogen
    return {**uit, "eigen_vermogen": {"waarde": str(totaal), "feit": feit, **({"minderheid": minderheid[0]} if minderheid else {})},
            "waarde": str(totaal - _som(aftrek)),
            "aftrek": [{"waarde": str(a.bedrag), "feit": a.feit, "preferent": a.preferent, "bewijs": a.bewijs, "opname": a.opname}
                       for a in aftrek],
            **({"grens": HOOGSTENS, "grens_reden": reden} if reden else {})}


def openstaand(eind, reden):
    return {"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind, "reden": reden, "winst": {"reden": reden}}
