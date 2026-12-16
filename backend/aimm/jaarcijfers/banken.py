"""Geconsolideerde jaarbedragen uit SEC Companyfacts."""

import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal

from ..brondata import cik

_POSTEN = {
    "InterestIncomeExpenseNet": "rente",
    "NoninterestIncome": "overig",
    "NoninterestExpense": "kosten",
}


def _jaar(regel, peildatum):
    if not isinstance(regel, dict) or regel.get("form") != "10-K":
        return
    try:
        start, einde, publicatie = (date.fromisoformat(regel[k]) for k in ("start", "end", "filed"))
    except (KeyError, ValueError, TypeError):
        return
    # Ook boekjaren van 52 of 53 weken.
    if (einde - start).days in (363, 364, 365, 370) and einde <= publicatie <= peildatum:
        if isinstance(regel.get("accn"), str) and regel["accn"]:
            return einde.year


def _jaarbedragen(opties):
    # Alleen gevraagde posten bepalen welke periode en valuta bij elkaar horen.
    aantal = max(map(len, opties.values()))
    passend = [sleutel for sleutel, posten in opties.items() if len(posten) == aantal]
    rij = dict.fromkeys(_POSTEN.values())
    if len(passend) != 1:
        return {**rij, "reden": "Periode of valuta is niet eenduidig"}

    sleutel, = passend
    start, einde, valuta = sleutel
    rij.update(start=start, datum=einde, valuta=valuta)
    posten = opties[sleutel]
    for naam, waarden in posten.items():
        if len(waarden) == 1 and None not in waarden:
            rij[naam] = str(next(iter(waarden)))

    afwijkend = [k for k, andere in opties.items() if andere.keys() - posten.keys()]
    if afwijkend:
        verschillen = []
        if any(k[:2] != sleutel[:2] for k in afwijkend):
            verschillen.append("periode")
        if any(k[2] != valuta for k in afwijkend):
            verschillen.append("valuta")
        rij["reden"] = "Afwijkende " + " en ".join(verschillen) + " bij de ontbrekende post"
    return rij


def _jaren(feiten, peildatum):
    publicaties = defaultdict(dict)
    # Elke US GAAP-jaarregel kan aantonen dat een 10-K het boekjaar rapporteert.
    for tag, feit in feiten.items():
        for eenheid, regels in feit.get("units", {}).items():
            valuta = eenheid if re.fullmatch("[A-Z]{3}", eenheid) else None
            for regel in regels:
                if jaar := _jaar(regel, peildatum):
                    publicatie = (regel["filed"], regel["accn"])
                    opties = publicaties[jaar].setdefault(publicatie, {})
                    sleutel = (regel["start"], regel["end"], valuta)
                    posten = opties.setdefault(sleutel, defaultdict(set))
                    if tag in _POSTEN and valuta:
                        waarde = regel.get("val")
                        posten[_POSTEN[tag]].add(waarde if type(waarde) in (int, Decimal) else None)

    jaren = []
    for jaar, kandidaten in sorted(publicaties.items()):
        laatste = max(kandidaten)
        bedragen = _jaarbedragen(kandidaten[laatste])
        rente, overig = bedragen["rente"], bedragen["overig"]
        inkomsten = str(Decimal(rente) + Decimal(overig)) if rente is not None and overig is not None else None
        ontbreekt = [naam for veld, naam in (("rente", "netto rentebaten"), ("overig", "overige baten"),
                                             ("kosten", "bedrijfskosten")) if bedragen[veld] is None]
        if ontbreekt and not bedragen.get("reden"):
            bedragen["reden"] = "Ontbrekend of tegenstrijdig: " + ", ".join(ontbreekt)
        jaren.append({"jaar": jaar, "publicatie": laatste[0], "referentie": laatste[1],
                      "inkomsten": inkomsten, **bedragen})
    return jaren


def normaliseer(verwacht_cik, bestanden):
    sec = bestanden.get("SEC")
    reeks = {"model": "bank", "bron": "SEC" if sec else "EODHD",
             "opgehaald_op": (sec or bestanden["EODHD"]).opgehaald_op.isoformat(), "jaren": []}
    if not verwacht_cik:
        return {**reeks, "reden": "Geen kostenratio. De SEC-identificatie (CIK) ontbreekt of is ongeldig bij EODHD."}
    if not sec:
        return {**reeks, "reden": "Haal de SEC-jaarcijfers op voor de kostenratio."}
    try:
        bron = json.loads(sec.inhoud, parse_float=Decimal)
        if cik(bron.get("cik")) != verwacht_cik:
            return {**reeks, "reden": "SEC-identificatie komt niet overeen met EODHD."}
        jaren = _jaren(bron["facts"]["us-gaap"], sec.opgehaald_op.date())
    except (ValueError, KeyError, TypeError, AttributeError):
        jaren = []
    if not any(r.get(k) is not None for r in jaren for k in _POSTEN.values()):
        return {**reeks, "reden": "Geen bruikbare US GAAP-jaarcijfers voor de kostenratio in SEC-jaarverslagen (10-K)."}
    return {**reeks, "reden": None, "jaren": jaren, "grondslag": "10-K · US GAAP", "verslag": "SEC 10-K"}
