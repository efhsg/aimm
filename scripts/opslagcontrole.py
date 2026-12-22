"""Controleer dat Opslag de jaarcijfers en analyse-uitkomst van elke levering als JSON kan bewaren: de vaste lijst
en daarnaast van elke onderneming in het register de levering die Normalisatie kiest, als die niet in de lijst staat.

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
from aimm.opslag import Broncache, kenmerk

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
    """Lees, normaliseer, analyseer en zet één levering om; de foutmelding of None, de duur en wat de keuze weegt."""
    _zonder_netwerk()
    begin = time.monotonic()
    try:
        levering = Broncache(cache).levering(item)
    except Exception as fout:  # noqa: BLE001 - elke leesfout maakt de levering rood
        return f"lezen: {fout!r}", time.monotonic() - begin, None
    try:
        reeks = normalisatie.normaliseer(levering)
        _als_json("jaarcijfers", reeks)
        uitkomst = analyse.analyseer(reeks)
        _als_json("analyse", uitkomst)
    except GeenJson as fout:
        return f"geen geldige JSON voor Opslag bij {fout}", time.monotonic() - begin, None
    except Exception as fout:  # noqa: BLE001 - een verwerkingsfout maakt de levering rood
        return f"verwerken: {fout!r}", time.monotonic() - begin, None
    return None, time.monotonic() - begin, {**reeks, "jaren": bool(reeks["jaren"])}


def _naam(cache, item):
    """De naam van de onderneming volgens de levering, zodat de uitvoer zonder codes leesbaar is."""
    try:
        eodhd = {**item, "bestanden": [b for b in item["bestanden"] if b["bron"] == "EODHD"]}
        return normalisatie.notering(cache.levering(eodhd).bestanden)[0]
    except (OSError, ValueError):
        return item["onderneming"]


def _toon(item, vindplaats, fout, duur, naam=None):
    notering = f"{f'{naam} · ' if naam else ''}{item['code']} ({item['isin']}, {item['onderneming']}, {vindplaats})"
    print(f"  {'fout' if fout else 'goed'}  {notering}, {duur:.0f} s{f': {fout}' if fout else ''}", flush=True)


def main(cache, lijst, verwacht):
    begin = time.monotonic()
    _zonder_netwerk()
    try:
        broncache = Broncache(cache)
        leveringen = broncache.selectie(lijst, verwacht)
        geregistreerd = broncache.geregistreerd()
    except Exception as fout:  # noqa: BLE001 - zonder lijst is er niets gecontroleerd
        print(f"Resultaat: rood, de lijst {lijst} of het register is niet leesbaar: {fout}")
        return 1
    print(f"Lijst {lijst}, SHA-256 {verwacht}: {len(leveringen)} leveringen", flush=True)
    vast = {kenmerk(item) for item in leveringen}
    # Eén geregistreerde levering is vanzelf de gekozen levering; staat zij in de lijst, dan is zij al getoetst.
    kandidaten = {onderneming: [v.item for v in vermeldingen] for onderneming, vermeldingen in geregistreerd.items()
                  if len(vermeldingen) > 1 or kenmerk(vermeldingen[0].item) not in vast}
    # De grootste leveringen eerst, zodat de delen gelijk eindigen. Elk deel leest één levering tegelijk.
    volgorde = sorted(leveringen + [item for items in kandidaten.values() for item in items], key=lambda i: -len(i["bestanden"]))
    fouten = 0
    # Fork: het script komt via stdin en is in een nieuw proces niet opnieuw te laden.
    with multiprocessing.get_context("fork").Pool(min(DELEN, os.cpu_count() or 1), maxtasksperchild=1) as delen:
        taken = {str(item["id"]): delen.apply_async(controleer, (cache, item)) for item in volgorde}
        for item in leveringen:
            fout, duur, _ = taken[str(item["id"])].get()
            fouten += fout is not None
            _toon(item, f"{lijst} #{item['id']}", fout, duur)
        uit_register = 0
        print(f"Register: {len(geregistreerd)} ondernemingen; daarnaast getoetst:", flush=True)
        for items in kandidaten.values():
            uitkomsten = {i: taken[str(item["id"])].get() for i, item in enumerate(items)}
            if mislukt := [i for i, (fout, _, _) in uitkomsten.items() if fout]:
                getoetst = mislukt  # zonder elke uitkomst staat de keuze niet vast
            else:
                keuze = normalisatie.gegevensbasis({i: reeks for i, (_, _, reeks) in uitkomsten.items()})
                getoetst = [] if kenmerk(items[keuze]) in vast else [keuze]
            for i in getoetst:
                fout, duur, _ = uitkomsten[i]
                fouten += fout is not None
                uit_register += 1
                _toon(items[i], f"register #{items[i]['id']}", fout, duur, _naam(broncache, items[i]))
        if not uit_register:
            print("  geen")
    totaal = len(leveringen) + uit_register
    print(f"\nResultaat: {'groen' if not fouten else 'rood'}, {totaal - fouten} van {totaal} leveringen "
          f"verwerkt en als geldige JSON voor Opslag omgezet ({len(leveringen)} uit {lijst}, {uit_register} uit het register)")
    print(f"Duur: {time.monotonic() - begin:.0f} s")
    return 1 if fouten else 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    sys.exit(main(*sys.argv[1:]))
