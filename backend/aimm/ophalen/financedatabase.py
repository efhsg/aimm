"""FinanceDatabase: de openbare lijst met sector, bedrijfsgroep en industrie per notering (MIT-licentie).

De bron levert alleen haar hele bestand. Terug komen de kop en de regels van één onderneming, ongewijzigd, met de vindplaats en waarop is gezocht."""

import bz2
import csv
import json
from dataclasses import replace
from io import BytesIO

from .web import Antwoord, haal

VINDPLAATS = "https://github.com/JerBouma/FinanceDatabase/raw/main/compression/equities.bz2"
_SLEUTELS = ("isin", "lei", "cik")
_KOLOMMEN = {*_SLEUTELS, "sector", "industry_group", "industry"}
# Een bedrijfsomschrijving kan langer zijn dan de standaardgrens van csv.
csv.field_size_limit(10 ** 7)


def regels(gezocht: dict[str, str]) -> Antwoord:
    """`gezocht` noemt per kolom (`isin`, `lei`, `cik`) de waarde; een regel hoort erbij als één ervan gelijk is."""
    antwoord = haal(VINDPLAATS, "FinanceDatabase", accept="*/*")
    if antwoord.inhoud is None:
        return antwoord
    try:
        kop, gevonden = _zoek(antwoord.inhoud, gezocht)
    except (EOFError, OSError, ValueError, csv.Error):
        return replace(antwoord, inhoud=None, fout="FinanceDatabase gaf een onleesbaar bestand")
    return replace(antwoord, inhoud=json.dumps({"vindplaats": VINDPLAATS, "gezocht": gezocht, "kop": kop, "regels": gevonden}, ensure_ascii=False).encode())


def _zoek(inhoud, gezocht):
    gelezen = []

    def tekstregels(bestand):
        for regel in bestand:
            gelezen.append(regel)
            yield regel

    def ruw():
        """De tekst van de laatste rij; een veld kan zelf regeleinden bevatten."""
        tekst = "".join(gelezen)
        gelezen.clear()
        return tekst

    with bz2.open(BytesIO(inhoud), "rt", encoding="utf-8", newline="") as bestand:
        rijen = csv.reader(tekstregels(bestand))
        kolommen = next(rijen, [])
        if not _KOLOMMEN <= set(kolommen):
            raise ValueError("FinanceDatabase mist een kolom.")
        kop, gevonden = ruw(), []
        plaatsen = [(kolommen.index(k), gezocht[k]) for k in _SLEUTELS if gezocht.get(k)]
        for rij in rijen:
            tekst = ruw()
            if len(rij) == len(kolommen) and any(rij[i] == waarde for i, waarde in plaatsen):
                gevonden.append(tekst)
    return kop, gevonden
