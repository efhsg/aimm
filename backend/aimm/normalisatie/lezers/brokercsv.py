"""Wat de lezers van brokeroverzichten delen: de rijen met hun vindplaats, een datum, een valuta en de velden van een bronregel."""

import csv
import re
from datetime import date
from hashlib import sha256
from io import StringIO


class Onleesbaar(ValueError):
    """Een waarde die niet eenduidig te lezen is. De tekst is de uitleg voor de belegger."""


class Onbekend(ValueError):
    """Dit bestand is geen overzicht van deze broker. Een andere ValueError van een lezer gaat over een bestand dat hij wel herkent."""


def rijen(tekst, scheiding):
    """Elke rij met haar eerste en laatste regelnummer. csv.Error als de tekst geen CSV is."""
    lezer = csv.reader(StringIO(tekst, newline=""), strict=True, delimiter=scheiding)
    uit, begin = [], 1
    for rij in lezer:
        uit.append((begin, lezer.line_num, [cel.strip() for cel in rij]))
        begin = lezer.line_num + 1
    return uit


def koppen(rij):
    return [" ".join(cel.lower().split()) for cel in rij]


def datum(cel, wat="De datum"):
    try:
        dag, maand, jaar = re.fullmatch(r"(\d\d)-(\d\d)-(\d{4})", cel).groups()
        return date(int(jaar), int(maand), int(dag)).isoformat()
    except (AttributeError, ValueError):
        raise Onleesbaar(f"{wat} “{cel}” is niet te lezen." if cel else f"{wat} ontbreekt.") from None


def valuta(cel):
    if not re.fullmatch(r"[A-Z]{3}", cel):
        raise Onleesbaar(f"De valuta “{cel}” is niet te lezen." if cel else "De valuta ontbreekt.")
    return cel


def bronregel(overzicht, van, tot, betekenis, identiteit, **velden):
    """Een bronregel met alles wat nog niet is gelezen leeg. Het kenmerk volgt uit de bronvelden in `identiteit`. `boekingsdag`: de dag waarop de
    broker de regel in een exportperiode zet, als die van `datum` kan afwijken."""
    return {"overzicht": overzicht, "van": van, "tot": tot, "datum": None, "boekingsdag": None, "tijd": None, "valutadatum": None, "product": None, "isin": None, "beurs": None, "uitvoeringsplaats": None,
            "order": None, "omschrijving": None, "label": None, "betekenis": betekenis, "aantal": None, "koers": None, "valuta": None, "bedrag": None, "kosten": [], "gebrek": None,
            "kenmerk": sha256("\x1f".join([overzicht, *(" ".join(waarde.split()) for waarde in identiteit)]).encode()).hexdigest(), **velden}
