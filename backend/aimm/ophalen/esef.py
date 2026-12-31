"""ESEF: de onderneming bij een ISIN (GLEIF of ESMA) en haar jaarverslagen (filings.xbrl.org)."""

import fcntl
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from queue import SimpleQueue
from threading import Event, Lock
from urllib.parse import quote, urlencode

from ..brondata import Bronbestand
from aimm.ophalen.web import Antwoord, haal

_GLEIF = "https://api.gleif.org/api/v1/lei-records"
_FIRDS = "https://registers.esma.europa.eu/solr/esma_registers_firds/select"
_REGISTER = "https://filings.xbrl.org"
# Het register weigert soms verbindingen. Deze grens geldt voor alle lopende ophaalbeurten samen, ook in andere processen en containers.
_GELIJKTIJDIG = 3


@contextmanager
def _beurt(sloten):
    """Wacht op een van de eerste drie `sloten`, paden die elk ophaalproces deelt. Een slot vervalt vanzelf met zijn proces."""
    if len(sloten) < _GELIJKTIJDIG:
        raise ValueError("Zonder gedeelde sloten vraagt AIMM niets op bij het ESEF-register.")
    fds = [os.open(pad, os.O_RDONLY) for pad in sloten[:_GELIJKTIJDIG]]
    try:
        while not any(_bezet(fd) for fd in fds):
            time.sleep(0.02)
        yield
    finally:
        for fd in fds:
            os.close(fd)
        time.sleep(0.05)  # langer dan het wachten hierboven, zodat ook een ander proces aan de beurt komt


def _bezet(fd):
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def onderneming(isin: str) -> Antwoord:
    """De LEI-registratie bij dit ISIN."""
    return haal(f"{_GLEIF}?{urlencode({'filter[isin]': isin})}", "GLEIF")


def effect(isin: str, **opties) -> Antwoord:
    """De regels van ESMA FIRDS bij dit ISIN: per handelsplaats de LEI en de CFI-code."""
    if not re.fullmatch("[A-Z0-9]{12}", isin):
        raise ValueError("Ongeldig ISIN.")
    return _firds(f"isin:{isin}", "isin,lei,gnr_cfi_code", **opties)


def handel(isin: str, **opties) -> Antwoord:
    """De FIRDS-regels van alle aandelen en certificaten met dezelfde LEI als dit ISIN: per handelsplaats de eerste
    en de laatste handelsdag, ook van een vervallen ISIN. FIRDS kan die LEI ook bij een effect van een andere onderneming
    vermelden. Zonder LEI in FIRDS alleen het antwoord bij het ISIN."""
    antwoord = effect(isin, **opties)
    if antwoord.inhoud is None:
        return antwoord
    leis = sorted({r["lei"] for r in json.loads(antwoord.inhoud)["response"]["docs"]
                   if re.fullmatch("[A-Z0-9]{20}", r.get("lei") or "")})
    if not leis:
        return antwoord
    return _firds(_aandelen(leis), "isin,mic,gnr_full_name,gnr_cfi_code,mrkt_trdng_start_date,mrkt_trdng_trmination_date", **opties)


def isins(leis: set[str], **opties) -> Antwoord:
    """Alle ISIN's van aandelen en certificaten met deze LEI's in FIRDS, elk eenmaal, als telling van Solr."""
    return _firds(_aandelen(sorted(leis)), "isin", {"rows": 0, "facet": "true", "facet.field": "isin", "facet.limit": -1, "facet.mincount": 1}, **opties)


def _aandelen(leis):
    return f"lei:({' OR '.join(leis)}) AND gnr_cfi_code:(ES* OR EP* OR ED*)"


def _firds(vraag, velden, vorm={}, **opties):
    query = urlencode({"q": f"{vraag} AND latest_received_flag:1", "fl": velden, "rows": 5000, "wt": "json", **vorm}, quote_via=quote)
    return haal(f"{_FIRDS}?{query}", "ESMA FIRDS", **opties)


def identificatie(isin):
    antwoord = onderneming(isin)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "GLEIF kon geen gegevens leveren.")
    bestanden = {"GLEIF": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}
    # Niet alle nationale ISIN-registers leveren de koppeling aan GLEIF.
    if json.loads(antwoord.inhoud).get("data") == [] and re.fullmatch("[A-Z0-9]{12}", isin):
        firds = effect(isin)
        if firds.inhoud is None:
            raise ValueError(firds.fout or "FIRDS kon geen gegevens leveren.")
        bestanden["FIRDS"] = Bronbestand(firds.opgehaald_op, firds.inhoud)
    return bestanden


def jaarverslagen(lei: str, sloten) -> Antwoord:
    """De lijst van ingediende verslagen; elk item noemt zijn bestand in `json_url`."""
    filter_ = json.dumps([{"name": "entity.identifier", "op": "eq", "val": lei}])
    query = urlencode({"filter": filter_, "page[size]": "200"}, quote_via=quote)
    with _beurt(sloten):
        return haal(f"{_REGISTER}/api/filings?{query}", "ESEF-register")


def jaarverslag(json_url: str) -> Antwoord:
    """Feitenbestand of bijbehorend rapportpakket."""
    if not json_url.startswith("/"):
        raise ValueError("verwacht een pad binnen het ESEF-register")
    return haal(f"{_REGISTER}{json_url}", "ESEF-register")


def _taxonomie(feitenbestand):
    """De versie van de IFRS-taxonomie waarnaar het verslag verwijst, of None."""
    try:
        namespaces = json.loads(feitenbestand)["documentInfo"]["namespaces"].values()
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return next((m[1] for n in namespaces
                 if (m := re.fullmatch(r"https?://xbrl\.ifrs\.org/taxonomy/(\d{4}-\d\d-\d\d)/ifrs-full", str(n)))), None)


def ifrs_labels(versie: str) -> Antwoord:
    """De Engelse standaardlabels van deze versie van de IFRS-taxonomie."""
    return haal(f"https://xbrl.ifrs.org/taxonomy/{versie}/full_ifrs/labels/lab_full_ifrs-en_{versie}.xml", "IFRS-taxonomie")


def _labelnaam(versie):
    return f"IFRS-labels {versie}"


def register(lei, sloten):
    """Alleen de lijst van ingediende verslagen; zij bepaalt of ESEF de publicatie levert."""
    antwoord = jaarverslagen(lei, sloten)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "ESEF-register niet bereikbaar.")
    return {"ESEF-register": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}


def _opgaven(register):
    return [regel["attributes"] for regel in json.loads(register)["data"]]


def ongewijzigd(register, eerdere, beschreven):
    """Per bestand dat dit register ongewijzigd noemt de verwijzingen uit `eerdere`, de nieuwste eerst, en alle
    labelbestanden: die gelden alleen als de site van de taxonomie niet levert.

    Een rapportpakket telt met de SHA-256 die het register nu meldt. Een feitenbestand heeft geen eigen hash: het telt
    als het register van zijn eigen levering (`beschreven`, per SHA-256) het verslag exact zo beschrijft."""
    uit = {}
    try:
        toen = {digest: _opgaven(inhoud) for digest, inhoud in beschreven.items()}
        for p in _opgaven(register):
            for bestanden in eerdere:
                if p.get("json_url") in bestanden and p in toen.get(bestanden["ESEF-register"]["sha256"], ()):
                    uit.setdefault(p["json_url"], []).append(bestanden[p["json_url"]])
                if p.get("package_url"):
                    uit.setdefault(p["package_url"], []).extend(
                        b for b in bestanden.values() if b["sha256"] == p.get("sha256"))
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
    for bestanden in eerdere:
        for naam in bestanden:
            if naam.startswith(_labelnaam("")):
                uit.setdefault(naam, []).append(bestanden[naam])
    return uit


def levering(lei, register, bewaard, sloten):
    """Lever elk bestand dat dit al ontvangen register noemt zodra het binnen is, identieke pakketten eenmaal. Enkele pakketten tegelijk.

    Per pakket volstaan één feitenbestand en één rapportpakket. Is een bestand onbereikbaar, dan volgt dat van de
    volgende indiening van hetzelfde pakket. Normalisatie ziet aan het register wat daarna nog ontbreekt.
    `bewaard` bevat wat het register ongewijzigd noemt. Pas als daarin geen indiening van het pakket staat, volgt
    een opvraag. Een labelbestand wordt altijd opgevraagd; dat uit `bewaard` geldt als de taxonomie niet levert.
    Stopt de afnemer, dan begint er geen nieuwe opvraag meer."""
    klaar, gestopt = SimpleQueue(), Event()
    taxonomieen, slot = {None}, Lock()

    def haal_labels(versie):
        with slot:
            if versie in taxonomieen:
                return
            taxonomieen.add(versie)
        labels = ifrs_labels(versie)
        bestand = bewaard.get(_labelnaam(versie)) if labels.inhoud is None else Bronbestand(labels.opgehaald_op, labels.inhoud)
        # Zonder labels blijven de cijfers bruikbaar; dan toont AIMM het begrip in woorden.
        if bestand is not None:
            klaar.put((_labelnaam(versie), bestand))

    def opgehaald(pad):
        with _beurt(sloten):
            if gestopt.is_set():
                return None
            antwoord = jaarverslag(pad)
        return None if antwoord.inhoud is None else Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)

    def haal_pakket(versies):
        try:
            for soort in ("json_url", "package_url"):
                paden = [pad for pad in dict.fromkeys(p.get(soort) for p in versies)
                         if isinstance(pad, str) and pad.startswith(f"/{lei}/") and ".." not in pad]
                gevonden = next(((pad, b) for zoek in (bewaard.get, opgehaald) for pad in paden
                                 if (b := zoek(pad))), None)
                if gevonden is None:
                    return  # zonder feitenbestand is het rapportpakket niet te gebruiken
                klaar.put(gevonden)
                if soort == "json_url":
                    haal_labels(_taxonomie(gevonden[1].inhoud))
        finally:
            klaar.put(None)

    uitvoerder = ThreadPoolExecutor(_GELIJKTIJDIG)
    try:
        lijst = json.loads(register)
        regels = lijst["data"]
        if lijst.get("links", {}).get("next") or lijst.get("meta", {}).get("count", len(regels)) != len(regels):
            raise ValueError("Het ESEF-register is onvolledig.")
        pakketten = {}
        for regel in regels:
            p = regel["attributes"]
            pakketten.setdefault((p["period_end"], p.get("sha256") or p.get("json_url")), []).append(p)
        taken = [uitvoerder.submit(haal_pakket, versies) for versies in pakketten.values()]
        ontvangen = set()
        for _ in taken:
            for pad, bestand in iter(klaar.get, None):
                if pad not in ontvangen:
                    ontvangen.add(pad)
                    yield pad, bestand
        for taak in taken:
            taak.result()
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
    finally:
        gestopt.set()
        uitvoerder.shutdown(wait=False, cancel_futures=True)
