"""De regels van één onderneming uit FinanceDatabase, zoals Ophalen ze met hun kop bewaarde."""

import csv
import json
from typing import NamedTuple

SLEUTELS = ("isin", "lei", "cik")


class Regels(NamedTuple):
    gezocht: dict     # per sleutel de waarde waarop is gezocht, of None
    rijen: list       # per regel een veld per kolom, zonder witruimte; leeg als de regel het niet vult


def regels(inhoud):
    bron = json.loads(inhoud)
    tekst = "".join([bron["kop"], *bron["regels"]])
    rijen = [{k: (v or "").strip() for k, v in rij.items() if k} for rij in csv.DictReader(tekst.splitlines(keepends=True), strict=True)]
    return Regels({k: bron["gezocht"].get(k) for k in SLEUTELS}, rijen)


def cik(nummer):
    """Een CIK zoals deze bron hem schrijft."""
    return f"{nummer:010d}"
