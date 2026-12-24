"""ESEF: de onderneming bij een ISIN (GLEIF of ESMA) en haar jaarverslagen (filings.xbrl.org)."""

import json
import re
from urllib.parse import quote, urlencode

from ..brondata import Bronbestand
from aimm.ophalen.web import Antwoord, haal

_GLEIF = "https://api.gleif.org/api/v1/lei-records"
_FIRDS = "https://registers.esma.europa.eu/solr/esma_registers_firds/select"
_REGISTER = "https://filings.xbrl.org"


def onderneming(isin: str) -> Antwoord:
    """De LEI-registratie bij dit ISIN."""
    return haal(f"{_GLEIF}?{urlencode({'filter[isin]': isin})}", "GLEIF")


def effect(isin: str, **opties) -> Antwoord:
    """De regels van ESMA FIRDS bij dit ISIN: per handelsplaats de LEI en de CFI-code."""
    if not re.fullmatch("[A-Z0-9]{12}", isin):
        raise ValueError("Ongeldig ISIN.")
    return _firds(f"isin:{isin}", "isin,lei,gnr_cfi_code", **opties)


def handel(isin: str, **opties) -> Antwoord:
    """De FIRDS-regels van alle aandelen en certificaten van de onderneming bij dit ISIN: per handelsplaats de eerste
    en de laatste handelsdag, ook van een vervallen ISIN. Zonder LEI in FIRDS alleen het antwoord bij het ISIN."""
    antwoord = effect(isin, **opties)
    if antwoord.inhoud is None:
        return antwoord
    leis = sorted({r["lei"] for r in json.loads(antwoord.inhoud)["response"]["docs"]
                   if re.fullmatch("[A-Z0-9]{20}", r.get("lei") or "")})
    if not leis:
        return antwoord
    return _firds(f"lei:({' OR '.join(leis)}) AND gnr_cfi_code:(ES* OR EP* OR ED*)",
                  "isin,mic,gnr_cfi_code,mrkt_trdng_start_date,mrkt_trdng_trmination_date", **opties)


def _firds(vraag, velden, **opties):
    query = urlencode({"q": f"{vraag} AND latest_received_flag:1", "fl": velden, "rows": 5000, "wt": "json"}, quote_via=quote)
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


def jaarverslagen(lei: str) -> Antwoord:
    """De lijst van ingediende verslagen; elk item noemt zijn bestand in `json_url`."""
    filter_ = json.dumps([{"name": "entity.identifier", "op": "eq", "val": lei}])
    query = urlencode({"filter": filter_, "page[size]": "200"}, quote_via=quote)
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


def register(lei):
    """Alleen de lijst van ingediende verslagen; zij bepaalt of ESEF de publicatie levert."""
    antwoord = jaarverslagen(lei)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "ESEF-register niet bereikbaar.")
    return {"ESEF-register": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}


def _opgehaald(pad):
    antwoord = jaarverslag(pad)
    return None if antwoord.inhoud is None else Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)


def _pakket(opgave, eerdere):
    """Het bewaarde rapportpakket met de SHA-256 die het register voor dit verslag meldt, of None."""
    gelijk = (b for bestanden in eerdere for b in bestanden.values() if b.sha256 == opgave.get("sha256"))
    return next(filter(None, (b.lees() for b in gelijk)), None)


def _feitenbestand(opgave, eerdere):
    """Het bewaarde feitenbestand uit een levering waarvan het register het verslag exact zo beschrijft, of None."""
    pad = opgave["json_url"]
    for bestanden in eerdere:
        if pad in bestanden and "ESEF-register" in bestanden and (register := bestanden["ESEF-register"].lees()):
            if any(regel["attributes"] == opgave for regel in json.loads(register.inhoud)["data"]):
                if bestand := bestanden[pad].lees():
                    return bestand
    return None


def levering(lei, register, eerdere=()):
    """Lever de bestanden die dit al ontvangen register noemt één voor één, identieke pakketten eenmaal.

    Per pakket volstaan één feitenbestand en één rapportpakket. Is een bestand onbereikbaar, dan volgt dat van de
    volgende indiening van hetzelfde pakket. Normalisatie ziet aan het register wat daarna nog ontbreekt.
    Wat het register ongewijzigd noemt, komt uit `eerdere`; pas als dat voor geen indiening van het pakket lukt,
    volgt een opvraag."""
    try:
        lijst = json.loads(register)
        regels = lijst["data"]
        if lijst.get("links", {}).get("next") or lijst.get("meta", {}).get("count", len(regels)) != len(regels):
            raise ValueError("Het ESEF-register is onvolledig.")
        pakketten = {}
        for regel in regels:
            p = regel["attributes"]
            pakketten.setdefault((p["period_end"], p.get("sha256") or p.get("json_url")), []).append(p)
        ontvangen, taxonomieen = set(), {None}
        for versies in pakketten.values():
            for soort, bewaard in (("json_url", _feitenbestand), ("package_url", _pakket)):
                opgaven = {}
                for p in versies:
                    if isinstance(pad := p.get(soort), str) and pad.startswith(f"/{lei}/") and ".." not in pad:
                        opgaven.setdefault(pad, p)
                if opgaven.keys() & ontvangen:
                    continue
                gevonden = (next(((pad, b) for pad, p in opgaven.items() if (b := bewaard(p, eerdere))), None)
                            or next(((pad, b) for pad in opgaven if (b := _opgehaald(pad))), None))
                if gevonden is None:
                    break  # zonder feitenbestand is het rapportpakket niet te gebruiken
                pad, bestand = gevonden
                ontvangen.add(pad)
                yield pad, bestand
                if soort == "json_url" and (versie := _taxonomie(bestand.inhoud)) not in taxonomieen:
                    taxonomieen.add(versie)
                    labels = ifrs_labels(versie)
                    # Zonder labels blijven de cijfers bruikbaar; dan toont AIMM de naam van het begrip.
                    if labels.inhoud is not None:
                        yield f"IFRS-labels {versie}", Bronbestand(labels.opgehaald_op, labels.inhoud)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldig ESEF-register.") from fout
