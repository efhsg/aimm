"""Geconsolideerde jaarbedragen uit SEC Companyfacts."""

import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal

_POSTEN = {
    "InterestIncomeExpenseNet": "rente",
    "NoninterestIncome": "overig",
    "NoninterestExpense": "kosten",
}


def _cik(waarde):
    tekst = str(waarde).strip()
    return int(tekst) if re.fullmatch(r"[0-9]{1,10}", tekst) else None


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
        jaren.append({"jaar": jaar, "publicatie": laatste[0], "accn": laatste[1], **bedragen})
    return jaren


def normaliseer(algemeen, peildatum, sec):
    cik = _cik(algemeen.get("CIK"))
    if not cik:
        return {"sec_cik": None, "reden": "Geen kostenratio. De SEC-identificatie (CIK) ontbreekt of is ongeldig bij EODHD.", "jaren": []}
    if sec is None:
        return {"sec_cik": cik, "reden": "Haal de SEC-jaarcijfers op voor de kostenratio.", "jaren": []}
    try:
        bron = json.loads(sec, parse_float=Decimal)
        if _cik(bron.get("cik")) != cik:
            return {"reden": "SEC-identificatie komt niet overeen met EODHD.", "jaren": []}
        jaren = _jaren(bron["facts"]["us-gaap"], peildatum)
    except (ValueError, KeyError, TypeError, AttributeError):
        jaren = []
    if not any(r.get(k) is not None for r in jaren for k in _POSTEN.values()):
        return {"reden": "Geen bruikbare US GAAP-jaarcijfers voor de kostenratio in SEC-jaarverslagen (10-K).", "jaren": []}
    return {"reden": None, "jaren": jaren}
