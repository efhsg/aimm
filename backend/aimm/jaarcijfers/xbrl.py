"""Geconsolideerde feiten en publicatiekeuze per boekjaar."""

import json
import posixpath
import re
from collections import Counter, defaultdict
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
    ook_ongedateerd: bool = False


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
    # Houd beschikbaarheid los van de gedateerde indieningen van hetzelfde pakket.
    bekend = min((datetime.fromisoformat(r.get("published") or r["date_added"]) for r in versies),
                 key=lambda tijd: tijd.date())
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum, len(gedateerd) < len(versies))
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
        schema, _, nummer = d.get("entity", "").partition(":")
        if nummer != lei or namen.get(schema) != "http://standards.iso.org/iso/17442":
            continue
        eigen_feiten = True
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if set(d) != {"entity", "period", "concept", "unit"}:
            continue
        muntprefix, _, valuta = d["unit"].partition(":")
        eenheid = namen.get(muntprefix)
        if eenheid != "http://www.xbrl.org/2003/iso4217":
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


def postcontext(opties, begrippen, balansperioden=()):
    """Isoleer per begrip de perioden en valuta binnen één publicatie."""
    contexten = {veld: [k for k, posten in opties.items() if not posten.keys().isdisjoint(tags)]
                 for veld, tags in begrippen.items()}
    gemeld = {veld for veld, sleutels in contexten.items() if sleutels}
    uniek = {veld: sleutels[0] for veld, sleutels in contexten.items() if len(sleutels) == 1}
    perioden = Counter(uniek.values())
    if len(perioden) > 1:
        # Net als tussen publicaties moet een afwijkende losse post
        # onafhankelijk onderbouwde posten in hun eigen context laten.
        perioden = {k for k, aantal in perioden.items() if k in balansperioden or aantal > 1}
    if len(perioden) != 1:
        return None, gemeld, set()
    sleutel, = perioden
    return sleutel, gemeld, {veld for veld, k in uniek.items() if k == sleutel}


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

    # Ook zonder sluitende afleiding is een gemelde balans geen lege opening.
    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if waarden:
            stand["bronposten"][tag] = ", ".join(sorted("onbekend" if v is None else str(v) for v in waarden))
        if len(waarden) == 1 and None not in waarden:
            bedragen[tag] = next(iter(waarden))
    if len(bedragen) != len(tags):
        return

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    if totaal not in posten:
        # Voorwaarden van de afleiding, geen gerapporteerde bronposten.
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, resultaat, balans, vereist, *, omzet=None, margevelden=frozenset()):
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

    return _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, margevelden)


def _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, margevelden):
    @cache
    def lees(pub, datum, valuta):
        posten = standen.get((pub, datum, valuta), {})
        stand = dict(datum=datum, referentie=pub.referentie, publicatie=pub.gepubliceerd, bekend_op=pub.bekend_op, bronposten={})
        voorwaarden = balans(stand, posten, bool(pub.verslagperiode)) or {}
        return stand, voorwaarden

    def opgave(jaar, pub):
        opties = per_jaar[jaar][pub]
        balansperioden = set()
        if len(opties) > 1:
            for start, einde, munt in opties:
                begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
                if volledig(lees(pub, begin, munt)[0]) and volledig(lees(pub, einde, munt)[0]):
                    balansperioden.add((start, einde, munt))
        rij = maak_jaar(jaar, pub, opties, balansperioden)
        rij["bekend_op"] = pub.bekend_op
        if rij.get("start"):
            datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
            rij["begin"], _ = lees(pub, datum, rij["valuta"])
            rij["eind"], _ = lees(pub, rij["datum"], rij["valuta"])
        return rij

    def periode(rij, veld=None):
        if veld in margevelden:
            rij = rij.get("afwijkende_perioden", {}).get("marge", rij)
        return rij.get("start"), rij.get("datum"), rij.get("valuta")

    def gelijk(oud, nieuw, veld):
        return (oud.get(veld) is not None and nieuw.get(veld) is not None
                and periode(oud, veld) == periode(nieuw, veld)
                and Decimal(oud[veld]) == Decimal(nieuw[veld]))

    def volledig(stand):
        return vereist <= stand.keys()

    def zelfde_stand(a, b):
        return volledig(a) and volledig(b) and all(Decimal(a[k]) == Decimal(b[k]) for k in vereist)

    def kies_stand(rij, kant, passend):
        datum, munt = rij[kant]["datum"], rij["valuta"]
        opgaven = {p: lees(p, dag, valuta)[0] for p, dag, valuta in standen
                   if dag == datum and valuta == munt}
        volledig_gemeld = [p for p, s in opgaven.items() if volledig(s)]
        actueel = laatste(volledig_gemeld)
        eigen = [p for p in volledig_gemeld if p in passend]
        # Zonder eigen opening blijft alleen de aansluitingsproef met het vorige slot over.
        if not any(s["bronposten"] or s.get("onvolledig") for p, s in opgaven.items() if p in passend):
            return

        bewijs = {}
        geldig = bool(actueel and eigen)
        if not eigen:
            bewijs.update({p: s for p, s in opgaven.items() if p in passend and s["bronposten"]})
        for p in actueel:
            stand, voorwaarden = lees(p, datum, munt)
            verwacht = stand["bronposten"] | voorwaarden
            bewijs[p] = stand
            for q, ander in opgaven.items():
                if q == p or eerder(q, p):
                    continue
                posten = standen[q, datum, munt]
                afwijkend = {t: ", ".join(sorted(str(v) for v in posten[t]))
                             for t in verwacht.keys() & posten.keys() if posten[t] != {Decimal(verwacht[t])}}
                if afwijkend or volledig(ander) and not zelfde_stand(stand, ander):
                    geldig = False
                    bewijs[q] = {**ander, "bronposten": ander["bronposten"] | afwijkend}

        if actueel:
            stand = opgaven[actueel[0]]
            bevestigd = [p for p in volledig_gemeld if zelfde_stand(stand, opgaven[p])]
            geldig = geldig and any(p in passend for p in bevestigd)
            for p in (bevestigd if geldig else laatste(eigen)):
                bewijs[p] = opgaven[p]
        else:
            bewijs = {p: s for p, s in opgaven.items() if s["bronposten"] or s.get("onvolledig")}

        details = [bewijs[p] for p in sorted(bewijs, key=lambda p: p.referentie)]
        if geldig:
            rij[kant] = {**stand, "opgaven": details}
            rij["bronnen"][kant] = sorted(p.referentie for p in bevestigd)
        else:
            dossiers = ", ".join(s["referentie"] for s in details)
            rij[kant] = dict(datum=datum, referentie=dossiers, bronposten={}, opgaven=details)
            rij["balansbeperking"] = f"De {kant}stand van {rij['jaar']} is onzeker in {dossiers}."

    def jaarbedragen(jaar, versies):
        # Ook een afgekeurde opgave telt mee voor het gemelde begrip.
        per_veld = defaultdict(list)
        for p, r in versies.items():
            for veld in set(r["gemeld"]) | r["bronposten"].keys():
                per_veld[veld].append(p)
        if not per_veld:
            return dict(jaar=jaar, bronposten={}, reden="Geen passende jaarbedragen.")

        actueel = {k: laatste(pubs) for k, pubs in per_veld.items()}
        groep = {p for k, pubs in actueel.items() if k not in margevelden for p in pubs}
        recent = laatste(groep or versies)
        refs = [p.referentie for p in recent]
        rij = dict(jaar=jaar, schaal=1, referentie=", ".join(refs),
                   opgaven=list(versies.values()), bronnen={}, bronposten={})
        if len(recent) == 1:
            rij.update(publicatie=recent[0].gepubliceerd, bekend_op=recent[0].bekend_op)
        # De groepsbalans en de verzekeringsdiensten hebben elk hun eigen context.
        def context(velden):
            opties = set()
            for veld in velden:
                perioden = {periode(versies[p], veld) for p in actueel[veld]}
                if len(perioden) == 1 and next(iter(perioden))[0]:
                    opties.update(perioden)
            if len(opties) > 1:
                # Een losse afwijkende post bepaalt niet de periode van de
                # andere bedragen die samen in één opgave zijn onderbouwd.
                bevestigd = set()
                for r in versies.values():
                    samen = velden & r["bronposten"].keys()
                    for k in samen:
                        if not all(gelijk(r, versies[p], k) for p in actueel[k]):
                            continue
                        if len(samen) > 1 or (k not in margevelden and volledig(r["begin"]) and volledig(r["eind"])):
                            bevestigd.add(periode(r, k))
                opties &= bevestigd
            if len(opties) == 1:
                start, einde, valuta = next(iter(opties))
                return dict(start=start, datum=einde, valuta=valuta)

        basis = context(actueel.keys() - margevelden)
        diensten = context(actueel.keys() & margevelden)
        rij.update(basis or diensten or {})
        if basis and diensten and basis != diensten:
            rij["afwijkende_perioden"] = {"marge": diensten}

        for veld in sorted(actueel):
            pubs = actueel[veld]
            bron = versies[pubs[0]]
            passend = diensten if veld in margevelden else basis
            if (not passend or periode(bron, veld) != periode(passend)
                    or not all(gelijk(bron, versies[p], veld) for p in pubs)):
                rij[veld] = None
                dossiers = ", ".join(p.referentie for p in pubs)
                rij.setdefault("onzeker", {})[veld] = (
                    f"Bedrag, periode of valuta van {veld.replace('_', ' ')} is onzeker in {dossiers}.")
                continue
            # Een herhaald onderdeel is geen nieuw totaal. Toets wel of
            # iedere actuele deelopgave het gerapporteerde totaal nog staaft.
            delen = bron.get("samenstelling", {}).get(veld, ())
            afwijkend = {p.referentie for k in delen for p in actueel[k]
                         if p not in pubs and not all(gelijk(versies[q], versies[p], k) for q in pubs)}
            if afwijkend:
                dossiers = ", ".join(sorted(afwijkend | {p.referentie for p in pubs}))
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = (
                    f"De samenstelling van {veld} is onzeker in {dossiers}.")
                continue
            rij[veld] = bron[veld]
            rij["bronposten"][veld] = bron["bronposten"][veld]
            # Een herhaling laat eerdere gezamenlijke bevestigingen intact.
            rij["bronnen"][veld] = sorted(
                p.referentie for p in per_veld[veld] if gelijk(bron, versies[p], veld))
        if rij.get("start"):
            datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
            for kant, dag in (("begin", datum), ("eind", rij["datum"])):
                rij[kant] = dict(datum=dag, referentie=rij["referentie"], bronposten={})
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
            kies_stand(rij, kant, passend)

        if rij.get("balansbeperking") or "eind" not in bronnen:
            return rij

        def onderbouwt(pub, r, veld):
            if pub.referentie not in bronnen.get(veld, ()):
                return False
            if not omzet or veld == omzet:
                return True
            opgaven = [p for p, ander in passend.items() if omzet in ander["gemeld"] and not eerder(p, pub)]
            return all(gelijk(r, passend[p], omzet) or p.referentie in bronnen["eind"]
                       for p in laatste(opgaven))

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
                  or not any(p.referentie in vorige["bronnen"].get(k, ()) for k in (omzet, resultaat))
                  or vorige["jaar"] != jaar - 1):
                continue
            for veld in (resultaat, omzet):
                if veld and onderbouwt(p, r, veld):
                    bewijs.add(veld)
        # Bij een ongewijzigd resultaat kan de eerdere opening ook de
        # herziene omzet dragen als die samen met resultaat en slot is gemeld.
        if resultaat in bewijs and omzet and set(bronnen.get(omzet, ())).intersection(
                bronnen[resultaat], bronnen["eind"]):
            bewijs.add(omzet)
        if bewijs and "begin" not in bronnen:
            rij["begin"] = vorige["eind"]
            rij["bronnen"]["begin"] = vorige["bronnen"]["eind"]
        if not bewijs and (rij.get(resultaat) is not None or rij.get(omzet) is not None):
            begin = rij["begin"]
            rij["begin"] = dict(datum=begin["datum"], referentie=begin["referentie"], bronposten={},
                                opgaven=begin.get("opgaven", []))
            bronnen.pop("begin", None)
            rij["balansbeperking"] = (
                f"Geen bevestigde opening van {jaar} bij de jaarbedragen in {refs} "
                f"en het slot in {rij['eind']['referentie']}.")
        elif bewijs:
            for veld, beperking in ((resultaat, "rendementsbeperking"), (omzet, "omloopbeperking")):
                if veld and veld not in bewijs and rij.get(veld) is not None:
                    dossiers = ", ".join(bronnen[veld])
                    rij[beperking] = (
                        f"De balansstanden zijn niet bevestigd voor {veld.replace('_', ' ')} uit {dossiers}.")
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
