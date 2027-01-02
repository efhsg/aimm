"""Controleer dat Opslag de jaarcijfers en analyse-uitkomst van elke levering als JSON kan bewaren: de vaste lijst
en daarnaast bij elk ISIN in het register de levering die Normalisatie kiest, als die niet in de lijst staat. Opslag
koppelt daarbij een ISIN aan een onderneming zoals bij hergebruik.

Draait in het api-image van de werkmap, zonder netwerk en zonder database, met de gedeelde broncache
alleen-lezen gekoppeld (zie opslagcontrole.sh). Opslag leest en controleert de lijst en elke levering;
Normalisatie en Analyse verwerken haar met de code van de werkmap. Opslag bewaart beide uitkomsten als jsonb
via `json.dumps` zonder omzetting van andere waarden; PostgreSQL weigert daarbij ook NaN, oneindig en het
nulkarakter in tekst. Deze
controle gebruikt dezelfde strenge omzetting. Een veranderd bedrag telt niet: dat beoordelen review en bronproef.

Daarnaast meldt zij per onderneming welk deel van de kernbedragen over de laatste vijf boekjaren beschikbaar is en
het nieuwste boekjaar waarin een kernbedrag open is terwijl een post wel is gemeld. Dat is informatie: het maakt de
controle niet rood. Zij ziet alleen posten die Normalisatie via de koppeltabellen herkent.

    opslagcontrole.py <cache> <lijst> <sha256>

Status 0 alleen als elke levering is gelezen, verwerkt en omgezet en geen ISIN tegenstrijdig is gekoppeld.
Anders noemt de uitvoer per levering de notering, de fout en het pad naar de waarde, en per tegenstrijdig ISIN de
sleutels.
"""

import json
import math
import multiprocessing
import os
import socket
import sys
import time
from multiprocessing.connection import wait

from aimm import analyse, normalisatie
from aimm.brondata import IDENTIFICATIE
from aimm.opslag import Broncache, kenmerk

PER_PROCES = 1024 ** 3  # geheugen dat één levering hooguit vraagt
KERN = {"omzet": "omzet", "resultaat": "bedrijfsresultaat", "investeringen": "investeringen", "leases": "leases"}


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


def _dekking(reeks):
    """Per kernbedrag de volledige bedragen en grenzen over de laatste vijf boekjaren, en waar het bij open bedragen
    aan ligt; None zonder jaarcijfers van een onderneming."""
    if reeks["model"] != "onderneming" or not reeks["jaren"]:
        return None
    jaren = sorted(reeks["jaren"], key=lambda rij: rij["jaar"])[-5:]
    telling, gemeld, onherkend = {}, {}, None
    for veld in KERN:
        volledig = grens = 0
        for rij in jaren:
            deel = rij if veld in ("omzet", "resultaat") else rij.get("kas") or {}
            if (deel if deel is rij else deel.get("bedragen", {})).get(veld) is not None:
                volledig += 1
            elif veld in deel.get("grenzen", {}):
                grens += 1
            elif posten := deel.get("herkomst", {}).get(veld, {}).get("niet_gebruikt"):
                gemeld[veld] = rij["jaar"], sorted({feit["begrip"] for feit in posten})
            elif veld == "omzet" and (rij.get("resultaat") is not None or "resultaat" in rij.get("herkomst", {})
                                      or "groepswinst" in (rij.get("kas") or {}).get("bedragen", {})):
                onherkend = rij["jaar"]
        telling[veld] = volledig, grens, len(jaren)
    return telling, gemeld, onherkend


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
    return None, time.monotonic() - begin, {**reeks, "jaren": bool(reeks["jaren"]), "dekking": _dekking(reeks)}


def _delen():
    """Hoeveel leveringen tegelijk passen. De container kent haar eigen grens; `os.cpu_count` toont de hele computer."""
    try:
        with open("/sys/fs/cgroup/memory.max") as bestand:
            ruimte = int(bestand.read())
    except (OSError, ValueError):  # geen grens bekend
        ruimte = 4 * PER_PROCES
    return max(1, min(ruimte // PER_PROCES, os.cpu_count() or 1))


class Verwerking:
    """Verwerk elke levering in een eigen proces, met zoveel tegelijk als in het geheugen van de container past. Breekt de computer een proces af, bijvoorbeeld bij
    te weinig geheugen, dan volgt één nieuwe poging nadat de andere leveringen zijn gestart; daarna is de levering rood."""

    def __init__(self, cache, items):
        self._cache, self._items, self._wachtrij = cache, items, list(items)
        self._lopend, self._klaar, self._afgebroken = {}, {}, set()
        self._delen = _delen()
        # Fork: het script komt via stdin en is in een nieuw proces niet opnieuw te laden.
        self._fork = multiprocessing.get_context("fork")

    def uitkomst(self, sleutel):
        while sleutel not in self._klaar:
            while self._wachtrij and len(self._lopend) < self._delen:
                self._start(self._wachtrij.pop(0))
            for lezer in wait(self._lopend):
                self._rond_af(lezer)
        return self._klaar[sleutel]

    def _start(self, sleutel):
        lezer, schrijver = self._fork.Pipe(duplex=False)
        proces = self._fork.Process(target=lambda: schrijver.send(controleer(self._cache, self._items[sleutel])), daemon=True)
        proces.start()
        schrijver.close()  # alleen het proces houdt haar nog open: valt het weg, dan eindigt de lezer
        self._lopend[lezer] = sleutel, proces

    def _rond_af(self, lezer):
        sleutel, proces = self._lopend.pop(lezer)
        try:
            self._klaar[sleutel] = lezer.recv()
        except (EOFError, OSError):
            proces.join()
            if sleutel in self._afgebroken:
                self._klaar[sleutel] = f"verwerken: het proces is twee keer afgebroken (code {proces.exitcode})", 0, None
            else:
                print(f"  {self._items[sleutel]['code']}: het proces is afgebroken (code {proces.exitcode}); nieuwe poging volgt", flush=True)
                self._afgebroken.add(sleutel)
                self._wachtrij.append(sleutel)
        lezer.close()
        proces.join()


def _naam(cache, item):
    """De naam van de onderneming volgens de levering, zodat de uitvoer zonder codes leesbaar is."""
    try:
        namen = {**item, "bestanden": [b for b in item["bestanden"] if b["bron"] in IDENTIFICATIE]}
        return normalisatie.notering(cache.levering(namen).bestanden, item["code"])[0]
    except (OSError, ValueError):
        return item["onderneming"]


def _toon(item, vindplaats, fout, duur, naam=None):
    notering = f"{f'{naam} · ' if naam else ''}{item['code']} ({item['isin']}, {item['onderneming']}, {vindplaats})"
    print(f"  {'fout' if fout else 'goed'}  {notering}, {duur:.0f} s{f': {fout}' if fout else ''}", flush=True)


def _deel(volledig, grens, jaren):
    return f"{volledig} van {jaren}" + (f" en {grens} als grens" if grens else "")


def _toon_dekking(reeks):
    if not reeks["dekking"]:
        return
    telling, gemeld, onherkend = reeks["dekking"]
    print("        " + " · ".join(f"{KERN[veld]} {_deel(*aantal)}" for veld, aantal in telling.items()))
    for veld, (jaar, posten) in gemeld.items():
        print(f"        {KERN[veld]} open in {jaar}, wel gemeld: {', '.join(posten)}")
    if onherkend:
        print(f"        omzet open in {onherkend} zonder herkende post, terwijl er een winststaat is")


def _toon_totaal(uitkomsten):
    """Informatie over alle getoonde ondernemingen samen; dit bepaalt de uitslag niet."""
    dekkingen = [reeks["dekking"][0] for _, reeks in uitkomsten if reeks["dekking"]]
    print(f"\nBeschikbare kernbedragen in de laatste vijf boekjaren van {len(dekkingen)} ondernemingen (informatie):")
    for veld, naam in KERN.items():
        print(f"  {naam}: {_deel(*(sum(d[veld][i] for d in dekkingen) for i in range(3)))}")
    zonder = [f"{naam}: {reeks['reden']}" for naam, reeks in uitkomsten if not reeks["jaren"]]
    print(f"Zonder jaarcijfers: {len(zonder) or 'geen'}")
    for regel in zonder:
        print(f"  {regel}")


def main(cache, lijst, verwacht):
    begin = time.monotonic()
    _zonder_netwerk()
    try:
        broncache = Broncache(cache, voorlopig=normalisatie.voorlopig)
        leveringen = broncache.selectie(lijst, verwacht)
        geregistreerd, strijdig = broncache.registerkeuze()
    except Exception as fout:  # noqa: BLE001 - zonder lijst is er niets gecontroleerd
        print(f"Resultaat: rood, de lijst {lijst} of het register is niet leesbaar: {fout}")
        return 1
    print(f"Lijst {lijst}, SHA-256 {verwacht}: {len(leveringen)} leveringen", flush=True)
    vast = {kenmerk(item) for item in leveringen}
    # Eén geregistreerde levering is vanzelf de gekozen levering; staat zij in de lijst, dan is zij al getoetst.
    kandidaten = {onderneming: vermeldingen for onderneming, vermeldingen in geregistreerd.items()
                  if len(vermeldingen) > 1 or kenmerk(vermeldingen[0].item) not in vast}
    # De grootste leveringen eerst, zodat de delen gelijk eindigen. Elk deel leest één levering tegelijk.
    items = {kenmerk(i): i for i in leveringen + [v.item for vermeldingen in kandidaten.values() for v in vermeldingen]}
    volgorde = sorted(items, key=lambda k: -len(items[k]["bestanden"]))
    fouten, getoond = 0, []
    verwerking = Verwerking(cache, {k: items[k] for k in volgorde})
    for item in leveringen:
        fout, duur, reeks = verwerking.uitkomst(kenmerk(item))
        fouten += fout is not None
        _toon(item, f"{lijst} #{item['id']}", fout, duur)
        if reeks:
            getoond.append((item["code"], reeks))
            _toon_dekking(reeks)
    uit_register = 0
    print(f"Register: {len(geregistreerd)} ondernemingen; daarnaast getoetst:", flush=True)
    for vermeldingen in kandidaten.values():
        uitkomsten = {i: verwerking.uitkomst(kenmerk(v.item)) for i, v in enumerate(vermeldingen)}
        if mislukt := [i for i, (fout, _, _) in uitkomsten.items() if fout]:
            getoetst = mislukt  # zonder elke uitkomst staat de keuze niet vast
        else:
            keuze = normalisatie.gegevensbasis({i: reeks for i, (_, _, reeks) in uitkomsten.items()})
            getoetst = [] if kenmerk(vermeldingen[keuze].item) in vast else [keuze]
        for i in getoetst:
            fout, duur, reeks = uitkomsten[i]
            item = vermeldingen[i].item
            fouten += fout is not None
            uit_register += 1
            _toon(item, vermeldingen[i].kenmerk, fout, duur, _naam(broncache, item))
            if reeks:
                getoond.append((item["code"], reeks))
                _toon_dekking(reeks)
    if not uit_register:
        print("  geen")
    for reden in strijdig:
        print(f"  fout  tegenstrijdige koppeling, geen levering gekozen: {reden}", flush=True)
    _toon_totaal(getoond)
    totaal = len(leveringen) + uit_register
    print(f"\nResultaat: {'rood' if fouten or strijdig else 'groen'}, {totaal - fouten} van {totaal} leveringen "
          f"verwerkt en als geldige JSON voor Opslag omgezet ({len(leveringen)} uit {lijst}, {uit_register} uit het register)"
          + (f"; {len(strijdig)} ISIN's tegenstrijdig gekoppeld" if strijdig else ""))
    print(f"Duur: {time.monotonic() - begin:.0f} s")
    return 1 if fouten or strijdig else 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    sys.exit(main(*sys.argv[1:]))
