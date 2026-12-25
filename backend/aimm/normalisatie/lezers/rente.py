"""Eurostat en het Amerikaanse ministerie van Financiën: de rente op tienjaars staatsleningen per dag."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree

_DATA = "{http://schemas.microsoft.com/ado/2007/08/dataservices}"
_EIGENSCHAPPEN = "{http://schemas.microsoft.com/ado/2007/08/dataservices/metadata}properties"


def _eurostat(inhoud):
    # JSON-stat nummert de waarden over alle dimensies. Alleen de dagen mogen verschillen, anders wijst een nummer geen dag aan.
    data = json.loads(inhoud, parse_float=Decimal)
    dagen = data["dimension"]["time"]["category"]["index"]
    if any(n != 1 for naam, n in zip(data["id"], data["size"], strict=True) if naam != "time"):
        return {}
    return {dag: data["value"][str(i)] for dag, i in dagen.items() if data["value"].get(str(i)) is not None}


def _treasury(inhoud):
    return {dag[:10]: waarde for rij in ElementTree.fromstring(inhoud).iter(_EIGENSCHAPPEN)
            if (dag := rij.findtext(f"{_DATA}NEW_DATE")) and (waarde := rij.findtext(f"{_DATA}BC_10YEAR"))}


_LEZERS = {"EUR": _eurostat, "USD": _treasury}


def laatste(inhoud, valuta):
    """(dag, percentage) van de nieuwste dag met een rente."""
    try:
        dag, waarde = max(_LEZERS[valuta](inhoud).items())
        return date.fromisoformat(dag).isoformat(), Decimal(waarde)
    except (AttributeError, ElementTree.ParseError, InvalidOperation, KeyError, TypeError, ValueError) as fout:
        raise ValueError(f"De bron noemt geen leesbare rente op tienjaars staatsleningen in {valuta}.") from fout
