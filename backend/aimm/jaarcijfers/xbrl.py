"""Geconsolideerde feiten en publicatiekeuze per boekjaar."""

import json
import posixpath
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import cache
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from .publicaties import eerder, laatste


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
    # Het pakket onderbouwt afleidingen. Directe feiten blijven zelfstandig bruikbaar.
    beschikbaar = [r for r in versies if r.get("json_url") in bestanden]
    bron = max(beschikbaar, key=lambda r: r.get("package_url") in bestanden, default=None)
    if bron is None:
        raise ValueError(f"Noodzakelijk ESEF-verslag voor {einde_verslag} ontbreekt.")
    pad = bron["json_url"]
    verslag = json.loads(bestanden[pad].inhoud, parse_float=Decimal)
    # Hetzelfde pakket kan in meerdere landen zijn ingediend.
    gedateerd = [r for r in versies if r.get("published")]
    p = min(gedateerd or versies, key=lambda r: datetime.fromisoformat(r.get("published") or r["date_added"]))
    namen = verslag["documentInfo"]["namespaces"]
    datum = p.get("published") or None
    # Een later geïmporteerd oud verslag blijft een ouder verslag.
    bekend = datetime.fromisoformat(datum or p["date_added"])
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum)
    if not pad.startswith(f"/{lei}/"):
        raise ValueError("Het verslag hoort bij een andere onderneming.")
    pakket = bestanden.get(bron.get("package_url")) if onderbouwing is not None else None
    try:
        staten, ankers = berekeningen(pakket, namen) if pakket else ([], set())
    except ValueError:
        staten, ankers = [], set()
    marges = defaultdict(dict)
    if onderbouwing is not None:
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
        muntprefix, _, valuta = d["unit"].partition(":")
        eenheid = namen.get(muntprefix)
        if eenheid != "http://www.xbrl.org/2003/iso4217" and not (eenheid is None and muntprefix == "iso4217"):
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
        if onderbouwing is not None:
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


def eigen_vermogen(stand, posten, ifrs):
    if ifrs:
        totaal = "ifrs-full:Equity"
        aandeelhouders = "ifrs-full:EquityAttributableToOwnersOfParent"
        activa, verplichtingen = "ifrs-full:Assets", "ifrs-full:Liabilities"
        passiva = "ifrs-full:EquityAndLiabilities"
        minderheid = "ifrs-full:NoncontrollingInterests"
    else:
        totaal = "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
        aandeelhouders = "us-gaap:StockholdersEquity"
        activa, verplichtingen = "us-gaap:Assets", "us-gaap:Liabilities"
        passiva = "us-gaap:LiabilitiesAndStockholdersEquity"
        minderheid = "us-gaap:MinorityInterest"

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if len(waarden) != 1 or None in waarden:
            return
        bedragen[tag] = next(iter(waarden))

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    stand["bronposten"].update({tag: str(v) for tag, v in bedragen.items()})
    if totaal not in posten:
        # Voorwaarden van de afleiding, geen gerapporteerde bronposten.
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, resultaat, balans, vereist, *, omzet=None):
    standen = {}
    relevant = {}
    for _, feiten in leveringen:
        relevant.update(_perioden(feiten, peildatum, resultaatposten, standen))
    if not relevant:
        return []

    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    sluiting = max(eind for eind, *_ in relevant)
    eindjaar = sluiting.year - int(sluiting.month == 1 and sluiting.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = eindjaar - round((sluiting - eind).days / 365.25)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    return _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet)


def _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet):
    @cache
    def lees(pub, datum, valuta):
        posten = standen.get((pub, datum, valuta), {})
        stand = dict(datum=datum, referentie=pub.referentie, publicatie=pub.gepubliceerd, bekend_op=pub.bekend_op, bronposten={})
        voorwaarden = balans(stand, posten, bool(pub.verslagperiode)) or {}
        return stand, voorwaarden

    def opgave(jaar, pub):
        rij = maak_jaar(jaar, pub, per_jaar[jaar][pub])
        rij["bekend_op"] = pub.bekend_op
        if rij.get("start"):
            datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
            rij["begin"], _ = lees(pub, datum, rij["valuta"])
            rij["eind"], _ = lees(pub, rij["datum"], rij["valuta"])
        return rij

    def periode(rij):
        return rij.get("start"), rij.get("datum"), rij.get("valuta")

    def gelijk(oud, nieuw, veld):
        return (oud.get(veld) is not None and nieuw.get(veld) is not None
                and periode(oud) == periode(nieuw)
                and Decimal(oud[veld]) == Decimal(nieuw[veld]))

    def volledig(stand):
        return vereist <= stand.keys()

    def zelfde_stand(a, b):
        return volledig(a) and volledig(b) and all(Decimal(a[k]) == Decimal(b[k]) for k in vereist)

    def correcties(bron, datum, valuta):
        # Toets ook losse posten vanaf de werkelijke bron van deze stand.
        stand, voorwaarden = lees(bron, datum, valuta)
        verwacht = stand["bronposten"] | voorwaarden
        for (pub, dag, munt), posten in standen.items():
            if dag != datum or munt != valuta or pub == bron or eerder(pub, bron):
                continue
            ander, _ = lees(pub, dag, munt)
            if (volledig(ander) and not zelfde_stand(stand, ander)
                    or any(posten[t] != {Decimal(verwacht[t])} for t in verwacht.keys() & posten.keys())):
                yield pub.referentie

    def jaarbedragen(jaar, versies):
        recent = laatste(versies)
        rijen = [versies[p] for p in recent]
        refs = ", ".join(p.referentie for p in recent)
        rij = {**rijen[0], "referentie": refs, "bronposten": {}, "bronnen": {}}
        rij["opgaven"] = list(versies.values())
        rij["publicaties"] = [p.referentie for p in recent]
        if len(recent) > 1:
            rij.pop("bekend_op")
            if len({p.gepubliceerd for p in recent}) > 1:
                rij["publicatie"] = None
        if len({periode(r) for r in rijen}) > 1:
            return dict(jaar=jaar, referentie=refs, bronposten={}, opgaven=rij["opgaven"],
                        reden=f"Periode of valuta is onzeker in {refs}.")
        if not rij.get("start"):
            return rij

        onzeker = []
        velden = set().union(*(r["bronposten"] for r in rijen))
        for veld in sorted(velden):
            if all(gelijk(rij, r, veld) for r in rijen):
                rij["bronposten"][veld] = rijen[0]["bronposten"][veld]
                rij["bronnen"][veld] = rij["publicaties"]
            else:
                rij[veld] = None
                onzeker.append(veld)
        if onzeker:
            rij["onzeker"] = {k: f"Geen eenduidige opgave voor {k.replace('_', ' ')} in {refs}." for k in onzeker}

        # Een herhaling van alleen de omzet bevestigt het eerdere resultaat niet.
        # Bewaar het wel bij een ongewijzigde omzet en een eenduidige eerdere opgave.
        if omzet and rij.get(omzet) is not None and all(r.get("resultaat_ontbreekt") for r in rijen):
            bronnen = laatste([p for p, r in versies.items() if not r.get("resultaat_ontbreekt")])
            if bronnen:
                oud = versies[bronnen[0]]
                if (all(gelijk(oud, versies[p], resultaat) for p in bronnen)
                        and all(gelijk(oud, r, omzet) for p, r in versies.items()
                                if any(not eerder(p, b) for b in bronnen))):
                    rij[resultaat] = oud[resultaat]
                    rij["bronposten"][resultaat] = oud["bronposten"][resultaat]
                    rij["bronnen"][resultaat] = [p.referentie for p in bronnen]
                    rij.pop("reden", None)

        rij.pop("resultaat_ontbreekt", None)
        return rij

    def kies(jaar, opties, vorige):
        versies = {p: opgave(jaar, p) for p in opties}
        rij = jaarbedragen(jaar, versies)
        if not rij.get("start"):
            return rij
        refs = rij["referentie"]
        passend = {p: r for p, r in versies.items() if periode(r) == periode(rij)}

        # Houd een stand bijeen. Een onvolledige nieuwe opening mag nooit
        # worden aangevuld met losse posten uit een oudere opgave.
        bronnen = rij["bronnen"]
        for kant in ("begin", "eind"):
            kandidaten = [p for p, r in passend.items() if r[kant]["bronposten"] or r[kant].get("onvolledig")]
            if not kandidaten:
                continue
            actueel = laatste(kandidaten)
            stand = versies[actueel[0]][kant]
            afwijkingen = {p: set(correcties(p, stand["datum"], rij["valuta"])) for p in kandidaten
                           if volledig(versies[p][kant])}
            fouten = set()
            for p in actueel:
                ander = versies[p][kant]
                if not zelfde_stand(stand, ander):
                    fouten.add(p.referentie)
                else:
                    fouten.update(afwijkingen[p])
            if fouten:
                dossiers = ", ".join(sorted(fouten | {p.referentie for p in actueel}))
                rij[kant] = dict(datum=stand["datum"], referentie=dossiers, bronposten={})
                rij["balansbeperking"] = f"De {kant}stand van {jaar} is onzeker in {dossiers}."
            else:
                rij[kant] = stand
                bronnen[kant] = [p.referentie for p, fouten in afwijkingen.items()
                                 if not fouten and zelfde_stand(stand, versies[p][kant])]

        if rij.get("balansbeperking") or "eind" not in bronnen:
            return rij

        def onderbouwt(pub, r, veld):
            if not gelijk(r, rij, veld):
                return False
            herziene_omzet = False
            for p, ander in versies.items():
                if eerder(p, pub):
                    continue
                if not gelijk(r, ander, veld):
                    if not (omzet and veld == resultaat and ander.get("resultaat_ontbreekt")
                            and gelijk(r, ander, omzet)):
                        return False
                if omzet and not gelijk(r, ander, omzet) and (
                        r.get(omzet) is not None or ander.get(omzet) is not None):
                    herziene_omzet = True
            return not herziene_omzet or set(rij["publicaties"]) <= set(bronnen["eind"])

        # Een volledige jaaropgave verbindt teller, opening en slot. Alleen
        # bij een ontbrekende opening kan het aansluitende vorige slot dienen.
        bewijs = set()
        for p, r in passend.items():
            if p.referentie not in bronnen["eind"]:
                continue
            if "begin" in bronnen:
                if p.referentie not in bronnen["begin"]:
                    continue
            elif (not vorige or not vorige.get("eind") or not volledig(vorige["eind"])
                  or vorige["eind"]["datum"] != rij["begin"]["datum"]
                  or vorige["valuta"] != rij["valuta"]
                  or p.referentie not in vorige["publicaties"]
                  or vorige["jaar"] != jaar - 1):
                continue
            for veld in (resultaat, omzet):
                if veld and onderbouwt(p, r, veld):
                    bewijs.add(veld)
        if bewijs and "begin" not in bronnen:
            rij["begin"] = vorige["eind"]
            rij["bronnen"]["begin"] = vorige["bronnen"]["eind"]
        if not bewijs and (rij.get(resultaat) is not None or rij.get(omzet) is not None):
            begin = rij["begin"]
            rij["begin"] = dict(datum=begin["datum"], referentie=begin["referentie"], bronposten={})
            bronnen.pop("begin", None)
            rij["balansbeperking"] = (
                f"Geen bevestigde opening van {jaar} bij de jaarbedragen in {refs} "
                f"en het slot in {rij['eind']['referentie']}.")
        elif resultaat not in bewijs and rij.get(resultaat) is not None:
            rij["rendementsbeperking"] = (
                f"De balansstanden zijn alleen bevestigd voor de omzet, niet voor het resultaat in {refs}.")
        return rij

    jaren = []
    for jaar, opties in sorted(per_jaar.items()):
        jaren.append(kies(jaar, opties, jaren[-1] if jaren else None))
    return jaren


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
