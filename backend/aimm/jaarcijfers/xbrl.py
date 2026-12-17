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


def esef(bestanden, lei, onderbouwing, *, pakket_nodig=True):
    bestand = bestanden["ESEF-register"]
    register = json.loads(bestand.inhoud)
    groepen = defaultdict(list)
    for item in register["data"]:
        p = item["attributes"]
        einde = date.fromisoformat(p["period_end"])
        groepen[einde, p.get("sha256") or p.get("json_url")].append(p)
    for (einde, _), versies in sorted(groepen.items(), key=lambda paar: paar[0][0], reverse=True):
        yield einde, _feiten(versies, bestanden, lei, einde, bestand.opgehaald_op.date(), onderbouwing, pakket_nodig)


def _feiten(versies, bestanden, lei, einde_verslag, peildatum, onderbouwing, pakket_nodig):
    def beschikbaar(r):
        return r.get("json_url") in bestanden and (
            not pakket_nodig or not r.get("package_url") or r["package_url"] in bestanden)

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
    pakket = bestanden.get(bron.get("package_url"))
    try:
        staten, ankers = berekeningen(pakket, namen) if pakket else ([], set())
    except ValueError:
        if pakket_nodig:
            raise
        staten, ankers = [], set()
    marges = defaultdict(dict)
    onderbouwing[publicatie] = staten, ankers, marges
    eigen_feiten = False
    for feit in verslag["facts"].values():
        d = feit["dimensions"]
        if d.get("entity", "").split(":")[-1] != lei:
            continue
        eigen_feiten = True
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if set(d) != {"entity", "period", "concept", "unit"}:
            continue
        if not d["unit"].startswith("iso4217:"):
            continue
        start, _, grens = d["period"].rpartition("/")
        if (start and not start.endswith("T00:00:00")) or not grens.endswith("T00:00:00"):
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
        periode = marges[start[:10], einde.isoformat(), valuta]
        decimalen = feit.get("decimals")
        marge = Decimal("0.5").scaleb(-decimalen) if type(decimalen) is int else 0
        periode[tag] = min(marge, periode.get(tag, marge))
        yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]
    if not eigen_feiten:
        raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")


def sec(feiten):
    for tag, feit in feiten.items():
        for valuta, regels in feit.get("units", {}).items():
            for r in regels:
                if r.get("form") not in ("10-K", "10-K/A") or not r.get("accn"):
                    continue
                if not r.get("filed") or not r.get("end"):
                    continue
                publicatie = Publicatie("", r["filed"], r["accn"], r["filed"])
                yield publicatie, r.get("start"), r["end"], valuta, "us-gaap:" + tag, r.get("val")


def _perioden(feiten, peildatum, resultaatposten, standen):
    # Houd alle posten van een publicatie en periode bijeen.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde in feiten:
        if not re.fullmatch("[A-Z]{3}", valuta):
            continue
        eind = date.fromisoformat(einde)
        if start and (eind - date.fromisoformat(start)).days not in (363, 364, 365, 370):
            continue
        if not eind <= date.fromisoformat(publicatie.bekend_op[:10]) <= peildatum:
            continue
        if start:
            posten = perioden.setdefault((eind, publicatie, start, valuta), defaultdict(set))
        else:
            posten = standen.setdefault((publicatie, einde, valuta), defaultdict(set))
        try:
            getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
        except InvalidOperation:
            getal = None
        posten[tag].add(getal if getal is not None and getal.is_finite() else None)

    # Een losse toelichting is geen nieuwe geconsolideerde resultatenrekening.
    relevant = {k: p for k, p in perioden.items() if resultaatposten is None or p.keys() & resultaatposten}
    # Ook zonder herkenbaar standaardtotaal telt het eigen boekjaar van
    # een ESEF-publicatie mee. Een toelichting mag geen valuta toevoegen.
    gedekt = {(eind, pub) for eind, pub, *_ in relevant}
    for sleutel, posten in perioden.items():
        eind, pub, *_ = sleutel
        if pub.verslagperiode == eind.isoformat() and (eind, pub) not in gedekt:
            relevant[sleutel] = posten
    return relevant


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, balans=None):
    # ESEF-verslagen komen van nieuw naar oud. Alleen een gerapporteerde
    # jaarperiode kan de grens bepalen, ook voor onleesbare oudere bestanden.
    standen = {}
    laatste = None
    relevant = {}

    def afstand(eind):
        return round((laatste - eind).days / 365.25)

    def buiten_reeks(eind):
        return afstand(eind) > 4

    for verslagdatum, feiten in leveringen:
        if laatste and verslagdatum and buiten_reeks(verslagdatum):
            break
        perioden = _perioden(feiten, peildatum, resultaatposten, standen)
        if perioden:
            relevant.update(perioden)
            laatste = max(eind for eind, *_ in relevant)
    if not relevant:
        return []

    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    eindjaar = laatste.year - int(laatste.month == 1 and laatste.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        if afstand(eind) > 5:
            continue
        jaar = eindjaar - afstand(eind)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    keuzes = {jaar: _nieuwste(opties) for jaar, opties in per_jaar.items()}
    jaren = uit_publicaties(per_jaar, keuzes, maak_jaar)
    _balansen(jaren, keuzes, per_jaar, standen, balans)
    return [rij for rij in jaren if rij["jaar"] >= eindjaar - 4]


def _balansen(jaren, keuzes, per_jaar, standen, aanvullen):
    # De levering is al beperkt tot één LEI/CIK en één grondslag.
    cache = {}

    def lees(pub, datum, valuta):
        sleutel = pub, datum, valuta
        if sleutel not in cache:
            posten = standen.get(sleutel, {})
            tag = ("ifrs-full:Equity" if pub.verslagperiode else
                   "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest")
            waarden = posten.get(tag, set())
            stand = dict(datum=datum, referentie=pub.referentie, publicatie=pub.gepubliceerd, bronposten={})
            if len(waarden) == 1 and None not in waarden:
                stand["vermogen"] = str(next(iter(waarden)))
                stand["bronposten"][tag] = stand["vermogen"]
            if aanvullen:
                aanvullen(stand, posten, pub, valuta)
            cache[sleutel] = stand
        return cache[sleutel]

    def vergelijkbaar(vorige, vorige_pub, rij, pub, opties):
        if vorige_pub not in opties or vorige["valuta"] != rij["valuta"]:
            return False
        vereist = {"vermogen", "schuld", "kas"} if aanvullen else {"vermogen"}
        oud = vorige["eind"]
        if not vereist <= oud.keys():
            return False
        # Ook een gedeeltelijke of tegenstrijdige nieuwere balans sluit terugval uit.
        for p, datum, munt in standen:
            if datum == vorige["datum"] and p.bekend_op >= vorige_pub.bekend_op:
                stand = lees(p, datum, munt)
                if munt != rij["valuta"] or not vereist <= stand.keys():
                    return False
                if any(Decimal(stand[k]) != Decimal(oud[k]) for k in vereist):
                    return False
        # Een herziene eindstand in het vergelijkingsjaar maakt ook de
        # oude opening onzeker, zelfs bij een ongewijzigd jaarresultaat.
        eerder = lees(vorige_pub, rij["datum"], rij["valuta"])
        for veld in vereist & eerder.keys() & rij["eind"].keys():
            if Decimal(eerder[veld]) != Decimal(rij["eind"][veld]):
                return False
        sleutel = rij["start"], rij["datum"], rij["valuta"]
        toen = opties[vorige_pub].get(sleutel, {})
        nu = opties[pub][sleutel]
        overlap = toen.keys() & nu.keys()
        return overlap and all(toen[k] == nu[k] and None not in toen[k] for k in overlap)

    vorige = vorige_pub = None
    for rij in jaren:
        if not rij.get("start"):
            vorige = None
            continue
        opties = per_jaar[rij["jaar"]]
        pub = keuzes[rij["jaar"]]
        valuta = rij["valuta"]
        datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
        rij["eind"] = lees(pub, rij["datum"], valuta)
        begin = lees(pub, datum, valuta)
        # Alleen een geheel ontbrekende opening kan terugvallen op het vorige jaar.
        if (vorige and vorige["datum"] == datum and not begin["bronposten"]
                and vergelijkbaar(vorige, vorige_pub, rij, pub, opties)):
            begin = vorige["eind"]
        rij["begin"] = begin
        vorige, vorige_pub = rij, pub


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


def sluit_aan(staat, totaal, posten, waarden, marges):
    # Toets een gerapporteerde uitsplitsing binnen de afronding per XBRL-feit.
    delen = staat[totaal]
    if any(t in posten and t not in waarden for t in delen):
        return False
    if not delen.keys() <= waarden.keys():
        return True
    verschil = waarden[totaal] - sum(waarden[t] * w for t, w in delen.items())
    marge = marges.get(totaal, 0) + sum(marges.get(t, 0) * abs(w) for t, w in delen.items())
    return abs(verschil) <= marge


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
