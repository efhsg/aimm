"""Geconsolideerde feiten en publicatiekeuze per boekjaar."""

import json
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile


class Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None


def esef(bestanden, lei, onderbouwing=None):
    bestand = bestanden["ESEF-register"]
    register = json.loads(bestand.inhoud)
    for item in register["data"]:
        p = item["attributes"]
        pad = p.get("json_url")
        if pad not in bestanden:
            continue
        verslag = json.loads(bestanden[pad].inhoud)
        namen = verslag["documentInfo"]["namespaces"]
        datum = p.get("published")
        # Een later geïmporteerd oud verslag blijft een ouder verslag.
        bekend = datetime.fromisoformat(datum or p["date_added"])
        einde_verslag = date.fromisoformat(p["period_end"])
        if not p["fxo_id"] or not einde_verslag <= bekend.date() <= bestand.opgehaald_op.date():
            raise ValueError("Ongeldige ESEF-publicatiegegevens.")
        publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum[:10] if datum else None)
        if not pad.startswith(f"/{lei}/"):
            raise ValueError("Het verslag hoort bij een andere onderneming.")
        if onderbouwing is not None:
            pakket = p.get("package_url")
            onderbouwing[publicatie] = berekeningen(bestanden[pakket]) if pakket else []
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
            yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]
        if not eigen_feiten:
            raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")


def jaarreeks(feiten, peildatum, resultaatposten, maak_jaar):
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
    if not relevant:
        return []

    # Tel boekjaren vanaf één anker. Ook rond de jaarwisseling zijn 52 en
    # 53 weken één stap, en twee jaar afstand laat een leeg jaar ertussen.
    laatste = max(eind for eind, *_ in relevant)
    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    eindjaar = laatste.year - int(laatste.month == 1 and laatste.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = eindjaar - round((laatste - eind).days / 365.25)
        if publicatie.verslagperiode and jaar < eindjaar - 4:
            continue
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    jaren = []
    for jaar, verslagen in sorted(per_jaar.items()):
        gedateerd = all(p.gepubliceerd for p in verslagen)

        def volgorde(p):
            return ("" if gedateerd else p.verslagperiode, p.bekend_op)

        nieuwste = max(verslagen, key=lambda p: (volgorde(p), p.referentie))
        if nieuwste.verslagperiode and sum(volgorde(p) == volgorde(nieuwste) for p in verslagen) > 1:
            raise ValueError("Nieuwste ESEF-publicatie is niet eenduidig.")
        jaren.append(maak_jaar(jaar, nieuwste, verslagen[nieuwste]))
    return jaren


def berekeningen(pakket):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden."""
    x = "{http://www.w3.org/1999/xlink}"
    staten = []
    try:
        with ZipFile(BytesIO(pakket.inhoud)) as zipbestand:
            for info in zipbestand.infolist():
                if not info.filename.lower().endswith(".xml"):
                    continue
                if info.file_size > 32 * 1024 * 1024:
                    raise ValueError("Te grote ESEF-linkbase.")
                xml = zipbestand.read(info)
                if b"calculationLink" not in xml:
                    continue
                for link in ElementTree.fromstring(xml).iter("{http://www.xbrl.org/2003/linkbase}calculationLink"):
                    namen = {}
                    for loc in link.findall("{*}loc"):
                        schema, _, tag = loc.attrib[x + "href"].partition("#")
                        if re.match(r"https?://xbrl.ifrs.org/taxonomy/", schema):
                            tag = tag.replace("ifrs-full_", "ifrs-full:", 1)
                        namen[loc.attrib[x + "label"]] = tag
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
    return staten
