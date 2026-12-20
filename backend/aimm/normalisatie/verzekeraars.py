"""Rechtstreeks gerapporteerde groepsresultaten en verzekeringsdiensten."""

import json

from . import herkomst, koppeltabellen
from .gedeeld import eigen_vermogen, herzieningen, sec
from .identificatie import sec_bron
from .jaarreeks import jaarreeks
from .xbrl import esef


_IFRS_GROEP = koppeltabellen.ifrs("verzekeraars")["groep"]
_DIENSTEN = koppeltabellen.ifrs("verzekeraars")["diensten"]
_US_GAAP = koppeltabellen.us_gaap("verzekeraars")["groep"]


def normaliseer(kenmerken, bestanden):
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks = dict(model="verzekeraar", jaren=[], opgehaald_op=tijd.isoformat(), bron="EODHD (alleen identificatie)",
                 reden="Geen geconsolideerde XBRL-jaarcijfers voor deze verzekeraar.")
    vindplaatsen = {}
    if kenmerken.lei and "ESEF-register" in bestanden:
        groep, diensten = _IFRS_GROEP, _DIENSTEN
        leveringen = esef(bestanden, kenmerken.lei, vindplaatsen=vindplaatsen)
        reeks.update(bron="ESEF", grondslag="IFRS", verslag="ESEF")
    elif "SEC" in bestanden:
        groep, diensten = _US_GAAP, {}
        feiten = sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})
        herzien = herzieningen(feiten, bestanden, kenmerken.cik, reeks)
        leveringen = [(None, sec(feiten, herzien))]
        reeks.update(bron="SEC", grondslag="US GAAP", verslag="SEC 10-K en 8-K" if herzien else "SEC 10-K")
    else:
        return reeks

    def maak_jaar(jaar, publicatie, sleutel, posten):
        rij = dict(jaar=jaar, referentie=publicatie.referentie, publicatie=publicatie.gepubliceerd,
                   schaal=1, bronposten={}, gemeld=[])
        for veld, tag in (groep | diensten).items():
            if tag in posten:
                rij["gemeld"].append(veld)
                if len(posten[tag]) == 1 and None not in posten[tag]:
                    rij[veld] = str(next(iter(posten[tag])))
                    rij["bronposten"][veld] = [tag]
        return rij

    try:
        jaren = jaarreeks(leveringen, tijd.date(), set(groep.values()) | set(diensten.values()),
                          maak_jaar, "voor_belasting", eigen_vermogen, {"vermogen"}, afzonderlijke_posten=set(diensten))
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return reeks
    bron = (herkomst.sec("verzekeraars", bestanden, kenmerken.cik) if reeks["bron"] == "SEC"
            else herkomst.esef("verzekeraars", vindplaatsen))
    return {**reeks, "jaren": herkomst.vul_aan(jaren, bron), "reden": None}
