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


def _jaren(feiten, peildatum):
    publicaties = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    # Nettowinst markeert ook een jaar waarin alle drie posten ontbreken.
    for tag in (*_POSTEN, "NetIncomeLoss"):
        for valuta, regels in feiten.get(tag, {}).get("units", {}).items():
            if not re.fullmatch("[A-Z]{3}", valuta):
                continue
            for regel in regels:
                if jaar := _jaar(regel, peildatum):
                    sleutel = (regel["filed"], regel["accn"], regel["start"], regel["end"], valuta)
                    posten = publicaties[jaar][sleutel]
                    if tag in _POSTEN:
                        waarde = regel.get("val")
                        posten[_POSTEN[tag]].add(waarde if type(waarde) in (int, Decimal) else None)

    jaren = []
    for jaar, kandidaten in sorted(publicaties.items()):
        laatste = max(k[:2] for k in kandidaten)
        opties = [k for k in kandidaten if k[:2] == laatste]
        rij = {"jaar": jaar, "publicatie": laatste[0], "accn": laatste[1]}
        if len(opties) != 1:
            rij["reden"] = "Periode of valuta is niet eenduidig"
        else:
            sleutel, = opties
            rij.update(start=sleutel[2], datum=sleutel[3], valuta=sleutel[4])
            for naam in _POSTEN.values():
                waarden = kandidaten[sleutel][naam]
                rij[naam] = str(next(iter(waarden))) if len(waarden) == 1 and None not in waarden else None
        jaren.append(rij)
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
