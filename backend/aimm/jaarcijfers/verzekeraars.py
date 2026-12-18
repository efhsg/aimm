"""Rechtstreeks gerapporteerde groepsresultaten en verzekeringsdiensten."""

import json

from .identificatie import sec_bron
from .xbrl import eigen_vermogen, esef, jaarreeks, sec


_IFRS_GROEP = {"voor_belasting": "ifrs-full:ProfitLossBeforeTax"}
_DIENSTEN = {
    "verzekeringsresultaat": "ifrs-full:InsuranceServiceResult",
    "verzekeringsopbrengsten": "ifrs-full:InsuranceRevenue",
}
_US_GAAP = {
    "voor_belasting": "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
    "belasting": "us-gaap:IncomeTaxExpenseBenefit",
    "groepswinst": "us-gaap:ProfitLoss",
}


def _lees(rij, opties, posten, maat):
    tags = set(posten.values())
    kandidaten = [k for k, waarden in opties.items() if tags.intersection(waarden)]
    if not kandidaten:
        return
    if len(kandidaten) > 1:
        verschillen = []
        if len({k[:2] for k in kandidaten}) > 1:
            verschillen.append("periode")
        if len({k[2] for k in kandidaten}) > 1:
            verschillen.append("valuta")
        rij[maat + "_reden"] = "Geen eenduidige " + " en ".join(verschillen) + " voor de " + (
            "verzekeringsdiensten" if maat == "marge" else "groepswinst")
        return

    sleutel, = kandidaten
    for veld, tag in posten.items():
        bedragen = opties[sleutel].get(tag, ())
        if len(bedragen) == 1 and None not in bedragen:
            rij[veld] = str(next(iter(bedragen)))
            rij["bronposten"][veld] = [tag]
    start, einde, valuta = sleutel
    return dict(start=start, datum=einde, valuta=valuta)


def normaliseer(kenmerken, bestanden):
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks = dict(model="verzekeraar", jaren=[], opgehaald_op=tijd.isoformat(), bron="EODHD (alleen identificatie)",
                 reden="Geen geconsolideerde XBRL-jaarcijfers voor deze verzekeraar.")
    if kenmerken.lei and "ESEF-register" in bestanden:
        groep, diensten = _IFRS_GROEP, _DIENSTEN
        leveringen = esef(bestanden, kenmerken.lei)
        reeks.update(bron="ESEF", grondslag="IFRS", verslag="ESEF")
    elif "SEC" in bestanden:
        groep, diensten = _US_GAAP, {}
        feiten = sec_bron(bestanden["SEC"], kenmerken.cik)["facts"]
        leveringen = [(None, sec(feiten.get("us-gaap", {})))]
        reeks.update(bron="SEC", grondslag="US GAAP", verslag="SEC 10-K")
    else:
        return reeks

    def maak_jaar(jaar, publicatie, opties):
        rij = dict(jaar=jaar, referentie=publicatie.referentie, publicatie=publicatie.gepubliceerd,
                   schaal=1, bronposten={})
        tags = set().union(*opties.values())
        rij["gemeld"] = [veld for veld, tag in (groep | diensten).items() if tag in tags]
        balansperiode = _lees(rij, opties, groep, "rendement")
        dienstperiode = _lees(rij, opties, diensten, "marge")
        # De balansstanden horen altijd bij de periode en valuta van de groepswinst.
        rij.update(balansperiode or dienstperiode or {})
        if balansperiode and dienstperiode and balansperiode != dienstperiode:
            rij["afwijkende_perioden"] = {"marge": dienstperiode}
        return rij

    try:
        jaren = jaarreeks(leveringen, tijd.date(), set(groep.values()) | set(diensten.values()),
                          maak_jaar, "voor_belasting", eigen_vermogen, {"vermogen"}, margevelden=set(diensten))
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    return {**reeks, "jaren": jaren, "reden": None} if jaren else reeks
