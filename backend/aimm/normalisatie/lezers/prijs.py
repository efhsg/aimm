"""EODHD: slotkoersen, wisselkoersen, splitsingen en dividenden."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from types import MappingProxyType


def _rijen(inhoud):
    rijen = json.loads(inhoud, parse_float=Decimal)
    if not isinstance(rijen, list) or not all(isinstance(r, dict) for r in rijen):
        raise ValueError("EODHD gaf een onleesbaar antwoord.")
    return rijen


@lru_cache(maxsize=4)
def dagkoersen(inhoud):
    """Per dag, oudste eerst, de slotkoers (`close`), niet gecorrigeerd voor dividend, en de voor splitsingen en dividend
    gecorrigeerde koers van EODHD (`adjusted_close`) of None. Een dag zonder slotkoers valt weg."""
    def getal(waarde):
        return Decimal(waarde) if type(waarde) in (int, Decimal) and waarde > 0 else None

    return MappingProxyType(dict(sorted((date.fromisoformat(r["date"]).isoformat(), (koers, getal(r.get("adjusted_close"))))
                       for r in _rijen(inhoud) if (koers := getal(r.get("close"))) is not None)))


def slotkoersen(inhoud):
    """Per dag alleen de slotkoers."""
    return {datum: koers for datum, (koers, _) in dagkoersen(inhoud).items()}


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


def dividenden(inhoud):
    """Elk dividend per aandeel als (ex-datum, bedrag op de huidige aandelenbasis, bedrag van destijds of None, valuta), oudste eerst."""
    uit = []
    for r in _rijen(inhoud):
        bedrag, destijds, valuta = r.get("value"), r.get("unadjustedValue"), r.get("currency")
        if type(bedrag) not in (int, Decimal) or bedrag < 0 or not (valuta and isinstance(valuta, str)):
            raise ValueError("EODHD gaf een onleesbaar dividend.")
        uit.append((date.fromisoformat(r["date"]).isoformat(), Decimal(bedrag),
                    Decimal(destijds) if type(destijds) in (int, Decimal) else None, valuta))
    return sorted(uit, key=lambda d: d[0])
