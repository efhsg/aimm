"""Geconsolideerde feiten en publicatiekeuze per boekjaar."""

import json
import posixpath
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from .publicaties import uit_publicaties


class Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None


def esef(bestanden, lei, onderbouwing=None):
    bestand = bestanden["ESEF-register"]
    register = json.loads(bestand.inhoud)
    groepen = defaultdict(list)
    for item in register["data"]:
        p = item["attributes"]
        einde = date.fromisoformat(p["period_end"])
        groepen[einde, p.get("sha256") or p.get("json_url")].append(p)
    for (einde, _), versies in sorted(groepen.items(), key=lambda paar: paar[0][0], reverse=True):
        yield einde, _feiten(versies, bestanden, lei, einde, bestand.opgehaald_op.date(), onderbouwing)


def _feiten(versies, bestanden, lei, einde_verslag, peildatum, onderbouwing):
    def beschikbaar(r):
        return r.get("json_url") in bestanden and (
            onderbouwing is None or not r.get("package_url") or r["package_url"] in bestanden)

    bron = next((r for r in versies if beschikbaar(r)), None)
    if bron is None:
        raise ValueError(f"Noodzakelijk ESEF-verslag voor {einde_verslag} ontbreekt.")
    pad = bron["json_url"]
    verslag = json.loads(bestanden[pad].inhoud)
    # Hetzelfde pakket kan in meerdere landen zijn ingediend.
    p = max(versies, key=lambda r: (bool(r.get("published")), r.get("published") or r["date_added"]))
    namen = verslag["documentInfo"]["namespaces"]
    datum = p.get("published")
    # Een later geïmporteerd oud verslag blijft een ouder verslag.
    bekend = datetime.fromisoformat(datum or p["date_added"])
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum[:10] if datum else None)
    if not pad.startswith(f"/{lei}/"):
        raise ValueError("Het verslag hoort bij een andere onderneming.")
    if onderbouwing is not None:
        pakket = bron.get("package_url")
        staten, ankers = berekeningen(bestanden[pakket], namen) if pakket else ([], set())
        marges = defaultdict(dict)
        onderbouwing[publicatie] = staten, ankers, marges
    eigen_feiten = False
    for feit in verslag["facts"].values():
        d = feit["dimensions"]
        if d.get("entity", "").split(":")[-1] != lei:
            continue
        eigen_feiten = True
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if set(d) != {"entity", "period", "concept", "unit"} or "/" not in d["period"]:
            continue
        if not d["unit"].startswith("iso4217:"):
            continue
        start, grens = d["period"].split("/")
        if not start.endswith("T00:00:00") or not grens.endswith("T00:00:00"):
            continue
        einde = date.fromisoformat(grens[:10]) - timedelta(days=1)
        if einde > einde_verslag:
            continue
        prefix, naam = d["concept"].split(":", 1)
        if re.fullmatch(r"https?://xbrl.ifrs.org/taxonomy/[^/]+/ifrs-full", namen[prefix]):
            tag = "ifrs-full:" + naam
        elif prefix in ("ifrs-full", "us-gaap"):
            continue
        else:
            tag = d["concept"]
        valuta = d["unit"].removeprefix("iso4217:")
        if onderbouwing is not None:
            periode = marges[start[:10], einde.isoformat(), valuta]
            decimalen = feit.get("decimals")
            marge = Decimal("0.5").scaleb(-decimalen) if type(decimalen) is int else 0
            periode[tag] = min(marge, periode.get(tag, marge))
        yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]
    if not eigen_feiten:
        raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")


def _perioden(feiten, peildatum, resultaatposten):
    # Houd alle posten van een publicatie en periode bijeen.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde in feiten:
        if not re.fullmatch("[A-Z]{3}", valuta):
            continue
        eind = date.fromisoformat(einde)
        if (eind - date.fromisoformat(start)).days not in (363, 364, 365, 370):
            continue
        if not eind <= date.fromisoformat(publicatie.bekend_op[:10]) <= peildatum:
            continue
        posten = perioden.setdefault((eind, publicatie, start, valuta), defaultdict(set))
        try:
            getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
        except InvalidOperation:
            getal = None
        posten[tag].add(getal if getal is not None and getal.is_finite() else None)

    # Een losse toelichting is geen nieuwe geconsolideerde resultatenrekening.
    relevant = {k: p for k, p in perioden.items() if p.keys() & resultaatposten}
    # Ook zonder herkenbaar standaardtotaal telt het eigen boekjaar van
    # een ESEF-publicatie mee. Een toelichting mag geen valuta toevoegen.
    gedekt = {(eind, pub) for eind, pub, *_ in relevant}
    for sleutel, posten in perioden.items():
        eind, pub, *_ = sleutel
        if pub.verslagperiode == eind.isoformat() and (eind, pub) not in gedekt:
            relevant[sleutel] = posten
    return relevant


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar):
    # ESEF-verslagen komen van nieuw naar oud. Alleen een gerapporteerde
    # jaarperiode kan de grens bepalen, ook voor onleesbare oudere bestanden.
    laatste = None
    relevant = {}

    def afstand(eind):
        return round((laatste - eind).days / 365.25)

    def buiten_reeks(eind):
        return afstand(eind) > 4

    for verslagdatum, feiten in leveringen:
        if laatste and verslagdatum and buiten_reeks(verslagdatum):
            break
        perioden = _perioden(feiten, peildatum, resultaatposten)
        if perioden:
            relevant.update(perioden)
            laatste = max(eind for eind, *_ in relevant)
    if not relevant:
        return []

    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    eindjaar = laatste.year - int(laatste.month == 1 and laatste.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        if publicatie.verslagperiode and buiten_reeks(eind):
            continue
        jaar = eindjaar - afstand(eind)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    return uit_publicaties(per_jaar, _nieuwste, maak_jaar)


def _nieuwste(verslagen):
    # Alle gedateerde herzieningen blijven onderling vergelijkbaar.
    # Gebruik importdatums alleen voor een nieuwere verslagperiode.
    periode = max(p.verslagperiode for p in verslagen)
    kandidaten = [p for p in verslagen if p.gepubliceerd]
    if not any(p.verslagperiode == periode for p in kandidaten):
        kandidaten.extend(p for p in verslagen if p.verslagperiode == periode)
    nieuwste = max(kandidaten, key=lambda p: (p.bekend_op, p.referentie))
    if nieuwste.verslagperiode and sum(p.bekend_op == nieuwste.bekend_op for p in kandidaten) > 1:
        raise ValueError("Nieuwste ESEF-publicatie is niet eenduidig.")
    return nieuwste


def _eigen_begrippen(zipbestand, namen):
    # De locator verwijst naar een XML-id. Alleen het schema bepaalt de
    # begripsnaam en namespace, het JSON-verslag kiest zijn eigen prefix.
    begrippen = {}
    for info in zipbestand.infolist():
        if not info.filename.lower().endswith(".xsd"):
            continue
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError("Te groot ESEF-schema.")
        schema = ElementTree.fromstring(zipbestand.read(info))
        prefixes = [p for p, uri in namen.items() if uri == schema.get("targetNamespace")]
        if len(prefixes) != 1 or prefixes[0] in ("ifrs-full", "us-gaap"):
            continue
        for element in schema.findall("{http://www.w3.org/2001/XMLSchema}element"):
            if element.get("id") and element.get("name"):
                begrippen[info.filename, element.get("id")] = prefixes[0] + ":" + element.get("name")
    return begrippen


def berekeningen(pakket, namespaces):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden."""
    x = "{http://www.w3.org/1999/xlink}"
    breder_smaller = "http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower"
    staten = []
    ankers = set()
    try:
        with ZipFile(BytesIO(pakket.inhoud)) as zipbestand:
            begrippen = _eigen_begrippen(zipbestand, namespaces)
            for info in zipbestand.infolist():
                if not info.filename.lower().endswith(".xml"):
                    continue
                if info.file_size > 32 * 1024 * 1024:
                    raise ValueError("Te grote ESEF-linkbase.")
                xml = zipbestand.read(info)
                if b"calculationLink" not in xml and b"wider-narrower" not in xml:
                    continue
                for link in ElementTree.fromstring(xml).iter():
                    if link.tag not in ("{http://www.xbrl.org/2003/linkbase}calculationLink",
                                        "{http://www.xbrl.org/2003/linkbase}definitionLink"):
                        continue
                    namen = {}
                    for loc in link.findall("{*}loc"):
                        schema, _, tag = loc.attrib[x + "href"].partition("#")
                        if re.match(r"https?://xbrl.ifrs.org/taxonomy/", schema):
                            tag = tag.replace("ifrs-full_", "ifrs-full:", 1)
                        else:
                            pad = posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema))
                            tag = begrippen.get((pad, tag), f"#{pad}#{tag}")
                        namen[loc.attrib[x + "label"]] = tag
                    if link.tag.endswith("definitionLink"):
                        for arc in link.findall("{*}definitionArc"):
                            if arc.get("use") == "prohibited" or arc.get(x + "arcrole") != breder_smaller:
                                continue
                            paar = namen[arc.attrib[x + "from"]], namen[arc.attrib[x + "to"]]
                            if not any(tag.startswith("#") for tag in paar):
                                ankers.add(paar)
                        continue
                    staat = defaultdict(dict)
                    for arc in link.findall("{*}calculationArc"):
                        if arc.get("use") == "prohibited":
                            continue
                        totaal = namen[arc.attrib[x + "from"]]
                        deel = namen[arc.attrib[x + "to"]]
                        gewicht = Decimal(arc.attrib["weight"])
                        if deel in staat[totaal] and staat[totaal][deel] != gewicht:
                            raise ValueError("Tegenstrijdige ESEF-rekenrelaties.")
                        staat[totaal][deel] = gewicht
                    staten.append(dict(staat))
    except (BadZipFile, ElementTree.ParseError, InvalidOperation, KeyError) as fout:
        raise ValueError("Onleesbare ESEF-rekenrelaties.") from fout
    return staten, ankers
