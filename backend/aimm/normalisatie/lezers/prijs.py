"""EODHD: slotkoersen, wisselkoersen en splitsingen."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation


def _rijen(inhoud):
    rijen = json.loads(inhoud, parse_float=Decimal)
    if not isinstance(rijen, list) or not all(isinstance(r, dict) for r in rijen):
        raise ValueError("EODHD gaf een onleesbaar antwoord.")
    return rijen


def slotkoersen(inhoud):
    """Per dag de slotkoers (`close`), niet gecorrigeerd voor dividend. Een dag zonder slotkoers valt weg."""
    uit = {}
    for r in _rijen(inhoud):
        koers = r.get("close")
        if type(koers) in (int, Decimal) and koers > 0:
            uit[date.fromisoformat(r["date"]).isoformat()] = Decimal(koers)
    return uit


def splitsingen(inhoud):
    """Elke splitsing als (datum, nieuwe aandelen, oude aandelen), oudste eerst."""
    uit = []
    for r in _rijen(inhoud):
        try:
            nieuw, oud = (Decimal(deel) for deel in r["split"].split("/"))
        except (KeyError, InvalidOperation) as fout:
            raise ValueError("EODHD gaf een onleesbare splitsing.") from fout
        uit.append((date.fromisoformat(r["date"]).isoformat(), nieuw, oud))
    return sorted(uit)
