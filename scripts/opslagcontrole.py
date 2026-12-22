"""Controleer dat Opslag de jaarcijfers en analyse-uitkomst van elke levering van een lijst als JSON kan bewaren.

Draait in het api-image van de werkmap, zonder netwerk en zonder database, met de gedeelde broncache
alleen-lezen gekoppeld (zie opslagcontrole.sh). Opslag leest en controleert de lijst en elke levering;
Normalisatie en Analyse verwerken haar met de code van de werkmap. Opslag bewaart beide uitkomsten als jsonb
via `json.dumps` zonder omzetting van andere waarden; PostgreSQL weigert daarbij ook NaN, oneindig en het
nulkarakter in tekst. Deze
controle gebruikt dezelfde strenge omzetting. Een veranderd bedrag telt niet: dat beoordelen review en bronproef.

    opslagcontrole.py <cache> <lijst> <sha256>

Status 0 alleen als elke levering is gelezen, verwerkt en omgezet. Anders noemt de uitvoer per levering de
notering, de fout en het pad naar de waarde.
"""

import json
import math
import multiprocessing
import os
import socket
import sys
import time

from aimm import analyse, normalisatie
from aimm.opslag import Broncache

DELEN = 7


def _zonder_netwerk():
    def weiger(*_):
        raise OSError("De opslagcontrole maakt geen netwerkverbinding.")
    socket.socket.connect = socket.socket.connect_ex = weiger


def _pad(waarde, pad=()):
    """Het pad naar de eerste waarde die Opslag niet als jsonb kan bewaren, met haar type; None als alles klopt.

    PostgreSQL weigert in jsonb ook het nulkarakter, dat `json.dumps` wel omzet."""
    if isinstance(waarde, str):
        return (pad, "tekst met nulkarakter") if "\x00" in waarde else None
    if waarde is None or isinstance(waarde, (bool, int)):
        return None
    if isinstance(waarde, float):
        return None if math.isfinite(waarde) else (pad, f"float {waarde}")
    if isinstance(waarde, dict):
        for sleutel, inhoud in waarde.items():
            if not isinstance(sleutel, str) or "\x00" in sleutel:
                soort = "met nulkarakter" if isinstance(sleutel, str) else f"van type {type(sleutel).__name__}"
                return (*pad, repr(sleutel)), f"sleutel {soort}"
            if gevonden := _pad(inhoud, (*pad, sleutel)):
                return gevonden
        return None
    if isinstance(waarde, (list, tuple)):
        for i, inhoud in enumerate(waarde):
            if gevonden := _pad(inhoud, (*pad[:-1], f"{pad[-1] if pad else ''}[{i}]")):
                return gevonden
        return None
    return pad, f"{type(waarde).__name__} {waarde!r}"


class GeenJson(ValueError):
    """Opslag kan deze uitkomst niet als JSON bewaren."""


def _als_json(onderdeel, waarde):
    try:
        json.dumps(waarde, allow_nan=False)
        fout = _pad(waarde)
    except (TypeError, ValueError) as reden:
        fout = _pad(waarde) or ((), repr(reden))
    if fout:
        pad, soort = fout
        raise GeenJson(f"{onderdeel} > {' > '.join(pad)}: {soort}")


def controleer(cache, item):
    """Lees, normaliseer, analyseer en zet één levering om; de foutmelding of None."""
    _zonder_netwerk()
    begin = time.monotonic()
    try:
        levering = Broncache(cache).levering(item)
    except Exception as fout:  # noqa: BLE001 - elke leesfout maakt de levering rood
        return f"lezen: {fout!r}", time.monotonic() - begin
    try:
        reeks = normalisatie.normaliseer(levering)
        _als_json("jaarcijfers", reeks)
        uitkomst = analyse.analyseer(reeks)
        _als_json("analyse", uitkomst)
    except GeenJson as fout:
        return f"geen geldige JSON voor Opslag bij {fout}", time.monotonic() - begin
    except Exception as fout:  # noqa: BLE001 - een verwerkingsfout maakt de levering rood
        return f"verwerken: {fout!r}", time.monotonic() - begin
    return None, time.monotonic() - begin


def main(cache, lijst, verwacht):
    begin = time.monotonic()
    _zonder_netwerk()
    try:
        leveringen = Broncache(cache).selectie(lijst, verwacht)
    except Exception as fout:  # noqa: BLE001 - zonder lijst is er niets gecontroleerd
        print(f"Resultaat: rood, de lijst {lijst} is niet leesbaar: {fout}")
        return 1
    print(f"Lijst {lijst}, SHA-256 {verwacht}: {len(leveringen)} leveringen", flush=True)
    # De grootste leveringen eerst, zodat de delen gelijk eindigen. Elk deel leest één levering tegelijk.
    volgorde = sorted(leveringen, key=lambda i: -len(i["bestanden"]))
    fouten = 0
    # Fork: het script komt via stdin en is in een nieuw proces niet opnieuw te laden.
    with multiprocessing.get_context("fork").Pool(min(DELEN, os.cpu_count() or 1), maxtasksperchild=1) as delen:
        taken = {str(item["id"]): delen.apply_async(controleer, (cache, item)) for item in volgorde}
        for item in leveringen:
            fout, duur = taken[str(item["id"])].get()
            fouten += fout is not None
            notering = f"{item['code']} ({item['isin']}, {item['onderneming']}, {lijst} #{item['id']})"
            print(f"  {'fout' if fout else 'goed'}  {notering}, {duur:.0f} s{f': {fout}' if fout else ''}",
                  flush=True)
    goed = len(leveringen) - fouten
    print(f"\nResultaat: {'groen' if not fouten else 'rood'}, {goed} van {len(leveringen)} leveringen "
          f"verwerkt en als geldige JSON voor Opslag omgezet")
    print(f"Duur: {time.monotonic() - begin:.0f} s")
    return 1 if fouten else 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    sys.exit(main(*sys.argv[1:]))
