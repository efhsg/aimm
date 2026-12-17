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
    # Het pakket onderbouwt afleidingen. Directe feiten blijven zelfstandig bruikbaar.
    beschikbaar = [r for r in versies if r.get("json_url") in bestanden]
    bron = max(beschikbaar, key=lambda r: r.get("package_url") in bestanden, default=None)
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
        if onderbouwing is not None:
            periode = marges[start[:10], einde.isoformat(), valuta]
            decimalen = feit.get("decimals")
            marge = Decimal("0.5").scaleb(-decimalen) if type(decimalen) is int else 0
            periode[tag] = min(marge, periode.get(tag, marge))
        yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"], None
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
                verslagjaar = r.get("fy") if r.get("fp") == "FY" else None
                yield publicatie, r.get("start"), r["end"], valuta, "us-gaap:" + tag, r.get("val"), verslagjaar


def _perioden(feiten, peildatum, resultaatposten, standen, verslagjaren):
    # Houd alle posten van een publicatie en periode bijeen.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde, verslagjaar in feiten:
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
            if not publicatie.verslagperiode:
                fy = verslagjaar if type(verslagjaar) is int else None
                verslagjaren[publicatie, einde, valuta, tag].add(fy)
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
    verslagjaren = defaultdict(set)
    relevant = {}
    for _, feiten in leveringen:
        relevant.update(_perioden(feiten, peildatum, resultaatposten, standen, verslagjaren))
    if not relevant:
        return []

    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    laatste = max(eind for eind, *_ in relevant)
    eindjaar = laatste.year - int(laatste.month == 1 and laatste.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = eindjaar - round((laatste - eind).days / 365.25)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    return _kies_jaren(per_jaar, standen, verslagjaren, maak_jaar, balans, resultaat, vereist, omzet)


def _kies_jaren(per_jaar, standen, verslagjaren, maak_jaar, balans, resultaat, vereist, omzet):
    @cache
    def lees(pub, datum, valuta):
        posten = standen.get((pub, datum, valuta), {})
        stand = dict(datum=datum, referentie=pub.referentie, publicatie=pub.gepubliceerd, bronposten={})
        voorwaarden = balans(stand, posten, bool(pub.verslagperiode)) or {}
        return stand, voorwaarden

    @cache
    def opgave(jaar, pub):
        rij = maak_jaar(jaar, pub, per_jaar[jaar][pub])
        if rij.get("start"):
            datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
            rij["begin"], _ = lees(pub, datum, rij["valuta"])
            rij["eind"], _ = lees(pub, rij["datum"], rij["valuta"])
        return rij

    def gelijk(oud, nieuw, veld):
        return (oud.get(veld) is not None and nieuw.get(veld) is not None
                and all(oud[k] == nieuw[k] for k in ("start", "datum", "valuta"))
                and Decimal(oud[veld]) == Decimal(nieuw[veld]))

    def bevestigd(oud, bron, nieuw, pub):
        for kant in ("begin", "eind"):
            stand = oud[kant]
            if any(Decimal(stand[k]) != Decimal(nieuw[kant][k]) for k in vereist & nieuw[kant].keys()):
                return False
            posten = standen.get((pub, stand["datum"], oud["valuta"]), {})
            _, voorwaarden = lees(bron, stand["datum"], oud["valuta"])
            verwacht = stand["bronposten"] | voorwaarden
            if any(posten[tag] != {Decimal(verwacht[tag])} for tag in posten.keys() & verwacht.keys()):
                return False
        return True

    def losse_correctie(rij, bron, opties):
        # Dezelfde datum kan het slot van het ene of de opening van het andere jaar zijn.
        for (pub, datum, munt), posten in standen.items():
            if pub in opties or munt != rij["valuta"]:
                continue
            if pub.gepubliceerd and bron.gepubliceerd:
                if pub.bekend_op < bron.bekend_op:
                    continue
            elif pub.verslagperiode < bron.verslagperiode:
                continue
            for kant in ("begin", "eind"):
                stand = rij[kant]
                if datum != stand["datum"]:
                    continue
                verwacht = stand["bronposten"]
                afwijkend = [t for t in posten.keys() & verwacht.keys() if posten[t] != {Decimal(verwacht[t])}]
                if not afwijkend:
                    continue
                jaar = rij["jaar"]
                buurjaar = jaar - 1 if kant == "begin" else jaar + 1
                perioden = per_jaar.get(buurjaar, {}).get(pub, {})
                if kant == "begin":
                    buur = pub.verslagperiode == datum or any(
                        eind == datum and valuta == munt for _, eind, valuta in perioden)
                else:
                    startdatum = (date.fromisoformat(datum) + timedelta(days=1)).isoformat()
                    buur = any(start == startdatum and valuta == munt for start, _, valuta in perioden)
                eigen_jaar = pub.verslagperiode == rij["datum"]
                fy = {j for t in afwijkend for j in verslagjaren.get((pub, datum, munt, t), ())}
                if rij["start"] == f"{jaar}-01-01" and rij["datum"] == f"{jaar}-12-31" and fy - {None}:
                    eigen_jaar = fy == {jaar}
                    buur = fy == {buurjaar}
                if not eigen_jaar:
                    if buur:
                        continue
                    grens = "De opening" if kant == "begin" else "Het slot"
                    return f"{grens} van {jaar} is onzeker door een afwijkende stand in {pub.referentie}."
                return f"De {kant}stand van {jaar} is herzien in {pub.referentie}."
        return None

    def controles(pub, verslagen):
        # Ook naast een gedateerde versie kan een ongedateerde versie nieuwer zijn.
        index = verslagen.index(pub)
        return verslagen[:index] + [
            p for p in verslagen[index + 1:]
            if not p.gepubliceerd and p.verslagperiode == pub.verslagperiode
        ]

    def laatste_opgaven(jaar, verslagen):
        eerste = verslagen[0]
        return [opgave(jaar, p) for p in [eerste, *controles(eerste, verslagen)]]

    def onderbouwing(rij, pub, verslagen):
        later = [(p, opgave(rij["jaar"], p)) for p in controles(pub, verslagen)]

        def ongewijzigd(veld):
            return rij.get(veld) is not None and all(gelijk(rij, r, veld) for _, r in later)

        resultaat_gelijk = ongewijzigd(resultaat)
        omzet_gelijk = omzet is not None and ongewijzigd(omzet)
        if not (resultaat_gelijk or omzet_gelijk):
            return False, False
        if not all(bevestigd(rij, pub, r, p) for p, r in later):
            return False, False

        # Bij herziene omzet moet elke opgave die de nieuwste kan zijn het slot
        # bevestigen. Alleen een geheel ontbrekende opening mag worden overgenomen.
        if omzet and not omzet_gelijk and (
                rij.get(omzet) is not None or any(r.get(omzet) is not None for _, r in later)):
            for versie in laatste_opgaven(rij["jaar"], verslagen):
                if not vereist <= versie["eind"].keys():
                    return False, False
                if versie["begin"]["bronposten"] and not vereist <= versie["begin"].keys():
                    return False, False
        return resultaat_gelijk, omzet_gelijk

    def kies(jaar, opties):
        verslagen = _nieuwste_eerst(opties, alle_versies=omzet is not None)
        laatste = verslagen[0]
        eerste, *versies = laatste_opgaven(jaar, verslagen)
        nieuwste = eerste.copy()
        if omzet and versies:
            # Beoordeel jaarbedragen los van de beschikbaarheid van een volledige balans.
            nieuwste["bronposten"] = nieuwste["bronposten"].copy()
            onzeker = []
            for veld, naam in ((omzet, "netto-omzet"), (resultaat, "bedrijfsresultaat")):
                if all(r.get(veld) is None for r in [nieuwste, *versies]):
                    continue
                if any(not gelijk(nieuwste, r, veld) for r in versies):
                    nieuwste[veld] = None
                    nieuwste["bronposten"].pop(veld, None)
                    onzeker.append(naam)
            if onzeker:
                nieuwste["reden"] = ("De volgorde van de versies is onbekend. "
                                     "Geen eenduidig bedrag voor " + " en ".join(onzeker) + ".")
        for pub in verslagen:
            rij = opgave(jaar, pub)
            if rij.get(resultaat) is None and rij.get(omzet) is None:
                break
            if not vereist <= rij["begin"].keys() & rij["eind"].keys():
                continue
            zelfde_resultaat, zelfde_omzet = onderbouwing(rij, pub, verslagen)
            if not (zelfde_resultaat or zelfde_omzet):
                # De teruggegeven jaaropgave kan zelf de afgewezen balans bevatten.
                if versies and pub.verslagperiode == laatste.verslagperiode:
                    nieuwste["balansbeperking"] = (
                        f"De balans voor {jaar} is onzeker doordat de volgorde van de versies onbekend is.")
                break
            if omzet and (reden := losse_correctie(rij, pub, opties)):
                nieuwste["balansbeperking"] = reden
                break
            # Een herzien jaarbedrag vereist bevestiging van het slot.
            if zelfde_resultaat and (zelfde_omzet or rij.get(omzet) is None) and (
                    rij.get("afwijkende_perioden") == nieuwste.get("afwijkende_perioden")
                    and rij["bronposten"].keys() == nieuwste["bronposten"].keys()
                    and all(Decimal(rij[k]) == Decimal(nieuwste[k]) for k in rij["bronposten"])):
                if not omzet:
                    return pub, rij.copy()
                # De nieuwste bevestiging blijft de bron van de jaarbedragen.
                nieuwste.update(begin=rij["begin"], eind=rij["eind"])
                break
            if zelfde_resultaat and vereist <= nieuwste["eind"].keys() and not nieuwste["begin"]["bronposten"]:
                nieuwste["begin"] = rij["begin"]
            elif zelfde_omzet:
                nieuwste.update(begin=rij["begin"], eind=rij["eind"])
                if nieuwste.get(resultaat) is not None:
                    nieuwste["rendementsbeperking"] = (
                        "De balansstanden zijn alleen bevestigd voor de omzet, niet voor het bedrijfsresultaat.")
            break
        return laatste, nieuwste

    keuzes = {jaar: kies(jaar, opties) for jaar, opties in per_jaar.items()}
    jaren = uit_publicaties(per_jaar, keuzes, opgave)

    def neem_opening_over(vorige, vorige_pub, rij, eerder):
        if rij.get("balansbeperking") or vorige.get("balansbeperking"):
            return
        if vorige["datum"] != rij["begin"]["datum"] or rij["begin"]["bronposten"]:
            return
        if vorige["valuta"] != rij["valuta"] or not (
                gelijk(eerder, rij, resultaat) or (omzet and gelijk(eerder, rij, omzet))):
            return
        oud = vorige["eind"]
        if not vereist <= oud.keys() & eerder["eind"].keys() & rij["eind"].keys():
            return
        if any(Decimal(eerder["eind"][k]) != Decimal(rij["eind"][k]) for k in vereist):
            return
        # Ook een gedeeltelijke of tegenstrijdige nieuwere balans sluit terugval uit.
        for p, datum, munt in standen:
            if datum == vorige["datum"] and p.bekend_op >= vorige_pub.bekend_op:
                stand, _ = lees(p, datum, munt)
                if munt != rij["valuta"] or not vereist <= stand.keys():
                    return
                if any(Decimal(stand[k]) != Decimal(oud[k]) for k in vereist):
                    return

        if omzet:
            opties = per_jaar[rij["jaar"]]
            verslagen = _nieuwste_eerst(opties, alle_versies=True)
            if vorige_pub not in verslagen:
                return
            kandidaat = {**eerder, "begin": oud}
            resultaat_gelijk, omzet_gelijk = onderbouwing(kandidaat, vorige_pub, verslagen)
            if not (resultaat_gelijk or omzet_gelijk):
                return
            if reden := losse_correctie(kandidaat, vorige_pub, opties):
                rij["balansbeperking"] = reden
                return
            if rij.get(resultaat) is not None and not resultaat_gelijk:
                rij["rendementsbeperking"] = "De beginstand is alleen bevestigd voor de omzet."
        rij["begin"] = oud

    for vorige, rij in zip(jaren, jaren[1:]):
        eerder = rij.get("eerdere_opgave")
        if vorige.get("start") and rij.get("start") and eerder and eerder.get("start"):
            vorige_pub, _ = keuzes[vorige["jaar"]]
            neem_opening_over(vorige, vorige_pub, rij, eerder)
    return jaren


def _nieuwste_eerst(verslagen, *, alle_versies=False):
    # Alle gedateerde herzieningen blijven onderling vergelijkbaar.
    # Gebruik importdatums alleen voor een nieuwere verslagperiode.
    periode = max(p.verslagperiode for p in verslagen)
    kandidaten = [p for p in verslagen if p.gepubliceerd]
    if not any(p.verslagperiode == periode for p in kandidaten):
        kandidaten.extend(p for p in verslagen if p.verslagperiode == periode)
    kandidaten.sort(key=lambda p: (p.bekend_op, p.referentie), reverse=True)
    nieuwste = kandidaten[0]
    if nieuwste.verslagperiode and any(
            p.bekend_op == nieuwste.bekend_op and
            (not alle_versies or p.gepubliceerd or nieuwste.gepubliceerd)
            for p in kandidaten[1:]):
        raise ValueError("Nieuwste ESEF-publicatie is niet eenduidig.")
    # Houd ongedateerde versies bij de nieuwste gedateerde opgave van hun periode.
    overige = defaultdict(list)
    for pub in verslagen:
        if not pub.gepubliceerd and pub not in kandidaten:
            overige[pub.verslagperiode].append(pub)
    volgorde = []
    for pub in kandidaten:
        volgorde.append(pub)
        versies = overige.pop(pub.verslagperiode, ())
        if alle_versies:
            volgorde.extend(versies)
    # Oudere verslagen zonder publicatiedatum komen achter de latere vergelijkingscijfers.
    for periode in sorted(overige, reverse=True):
        volgorde.extend(sorted(overige[periode], key=lambda p: p.bekend_op, reverse=True))
    return volgorde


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
