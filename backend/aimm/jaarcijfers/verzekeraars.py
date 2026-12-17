"""Rechtstreeks gerapporteerde groepsresultaten en verzekeringsdiensten."""

import json

from .identificatie import sec_bron
from .xbrl import eigen_vermogen, esef, jaarreeks, sec


_IFRS = {
    "voor_belasting": "ifrs-full:ProfitLossBeforeTax",
    "verzekeringsresultaat": "ifrs-full:InsuranceServiceResult",
    "verzekeringsopbrengsten": "ifrs-full:InsuranceRevenue",
}
_US_GAAP = {
    "voor_belasting": "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
    "belasting": "us-gaap:IncomeTaxExpenseBenefit",
    "groepswinst": "us-gaap:ProfitLoss",
}


def normaliseer(kenmerken, bestanden):
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks = dict(model="verzekeraar", jaren=[], opgehaald_op=tijd.isoformat(), bron="EODHD (alleen identificatie)",
                 reden="Geen geconsolideerde XBRL-jaarcijfers voor deze verzekeraar.")
    if kenmerken.lei and "ESEF-register" in bestanden:
        posten = _IFRS
        leveringen = esef(bestanden, kenmerken.lei)
        reeks.update(bron="ESEF", grondslag="IFRS", verslag="ESEF")
    elif "SEC" in bestanden:
        posten = _US_GAAP
        feiten = sec_bron(bestanden["SEC"], kenmerken.cik)["facts"]
        leveringen = [(None, sec(feiten.get("us-gaap", {})))]
        reeks.update(bron="SEC", grondslag="US GAAP", verslag="SEC 10-K")
    else:
        return reeks

    def maak_jaar(jaar, publicatie, opties):
        rij = dict(jaar=jaar, referentie=publicatie.referentie, publicatie=publicatie.gepubliceerd,
                   schaal=1, bronposten={})
        if len(opties) != 1:
            return {**rij, "reden": "Periode of valuta is niet eenduidig"}
        (start, einde, valuta), waarden = next(iter(opties.items()))
        rij.update(start=start, datum=einde, valuta=valuta)
        for veld, tag in posten.items():
            bedragen = waarden.get(tag, ())
            if len(bedragen) == 1 and None not in bedragen:
                rij[veld] = str(next(iter(bedragen)))
                rij["bronposten"][veld] = [tag]
        return rij

    try:
        jaren = jaarreeks(leveringen, tijd.date(), set(posten.values()), maak_jaar, "voor_belasting",
                          eigen_vermogen, {"vermogen"})
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    return {**reeks, "jaren": jaren, "reden": None} if jaren else reeks
