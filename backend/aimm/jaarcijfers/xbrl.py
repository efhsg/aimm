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
        # Ook een sluitende afleiding doet een uitspraak over het groepstotaal.
        stand["afgeleid"] = {totaal: stand["vermogen"]}
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, resultaat, balans, vereist, *,
              omzet=None, aparte_maat=(None, frozenset())):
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

    return _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, aparte_maat)


def _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, aparte_maat):
    maat, maatvelden = aparte_maat

    @cache
    def lees(pub, datum, valuta):
        posten = standen.get((pub, datum, valuta), {})
        stand = dict(datum=datum, valuta=valuta, referentie=pub.referentie, publicatie=pub.gepubliceerd,
                     bekend_op=pub.bekend_op, bronposten={})
        voorwaarden = balans(stand, posten, bool(pub.verslagperiode)) or {}
        return stand, voorwaarden

    def opgave(jaar, pub, sleutel, posten):
        start, einde, munt = sleutel
        rij = maak_jaar(jaar, pub, sleutel, posten)
        rij.update(start=start, datum=einde, valuta=munt, bekend_op=pub.bekend_op)
        begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
        rij["begin"], _ = lees(pub, begin, munt)
        rij["eind"], _ = lees(pub, einde, munt)
        return rij

    def periode(rij):
        return rij["start"], rij["datum"], rij["valuta"]

    def gelijk(oud, nieuw, veld):
        return (oud.get(veld) is not None and nieuw.get(veld) is not None
                and periode(oud) == periode(nieuw)
                and Decimal(oud[veld]) == Decimal(nieuw[veld]))

    def volledig(stand):
        return vereist <= stand.keys()

    def zelfde_stand(a, b):
        return volledig(a) and volledig(b) and all(Decimal(a[k]) == Decimal(b[k]) for k in vereist)

    def kies_stand(rij, kant, passend):
        datum, munt = rij[kant]["datum"], rij["valuta"]
        # Een stand in een andere valuta is geen ontbrekende opening.
        gemeld = {(p, valuta): lees(p, dag, valuta)[0] for p, dag, valuta in standen if dag == datum}
        eigen = {(p, valuta): s for (p, valuta), s in gemeld.items()
                 if p in passend and (s["bronposten"] or s.get("onvolledig"))}
        if not eigen:
            return

        opgaven = {p: s for (p, valuta), s in gemeld.items() if valuta == munt}
        volledig_gemeld = [p for p, s in opgaven.items() if volledig(s)]
        # Toets elke bronpost aan de nog mogelijke laatste opgaven. Houd
        # afgeleide totalen daarbij gescheiden van gerapporteerde posten.
        posten_per_bron = {p: standen[p, datum, munt] | {
            tag: {Decimal(v)} for tag, v in s.get("afgeleid", {}).items()
        } for p, s in opgaven.items()}

        @cache
        def laatste_per_post(tag):
            return laatste([p for p, posten in posten_per_bron.items() if tag in posten])

        bewijs = {}
        vervangen = set()
        strijdig = set()
        for p in volledig_gemeld:
            stand, voorwaarden = lees(p, datum, munt)
            bewijs.setdefault((p, munt), stand)
            # Losse posten kunnen een volledige stand bevestigen of tegenspreken.
            # Alleen opvolging van dezelfde post vervangt een losse correctie.
            for tag, waarde in (stand["bronposten"] | voorwaarden).items():
                recent = [q for q in laatste_per_post(tag) if not eerder(q, p)]
                if recent and all(eerder(p, q) and Decimal(waarde) not in posten_per_bron[q][tag]
                                  for q in recent):
                    vervangen.add(p)
                for q in recent:
                    waarden = posten_per_bron[q][tag]
                    if waarden != {Decimal(waarde)}:
                        strijdig.add(p)
                    ander = bewijs.setdefault((q, munt), opgaven[q])
                    if tag not in ander["bronposten"] and tag not in ander.get("afgeleid", {}):
                        posten = ander["bronposten"] | {tag: ", ".join(sorted(map(str, waarden)))}
                        bewijs[q, munt] = {**ander, "bronposten": posten}

        # Een vervangen post sluit alleen de stand uit die erop berust.
        actueel = laatste([p for p in volledig_gemeld if p not in vervangen])
        geldig = bool(actueel) and strijdig.isdisjoint(actueel)
        if geldig:
            stand = opgaven[actueel[0]]
            bevestigd = [p for p in volledig_gemeld if p not in vervangen and zelfde_stand(stand, opgaven[p])]
            geldig = all(p in bevestigd for p in actueel) and any(p in passend for p in bevestigd)
            if geldig:
                for p in volledig_gemeld:
                    if p not in bevestigd:
                        bewijs.pop((p, munt), None)

        if not geldig:
            bewijs = eigen | bewijs
        details = sorted(bewijs.values(), key=lambda s: (s["referentie"], s["valuta"]))
        if geldig:
            rij[kant] = {**stand, "opgaven": details}
            rij["bronnen"][kant] = sorted(p.referentie for p in bevestigd)
        else:
            dossiers = ", ".join(f'{s["referentie"]} ({s["valuta"]})' for s in details)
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

        # Alle contexten van een mogelijke laatste publicatie tellen mee.
        actueel = {}
        for veld, sleutels in per_veld.items():
            recent = laatste({pub for pub, _ in sleutels})
            actueel[veld] = [k for k in sleutels if k[0] in recent]
        groep = {p for k, pubs in actueel.items() if k not in maatvelden or omzet in maatvelden for p, _ in pubs}
        recent = laatste(groep or {p for p, _ in versies})
        refs = [p.referentie for p in recent]
        rij = dict(jaar=jaar, schaal=1, referentie=", ".join(refs),
                   opgaven=list(versies.values()), bronnen={}, bronposten={})
        if len(recent) == 1:
            rij.update(publicatie=recent[0].gepubliceerd, bekend_op=recent[0].bekend_op)
        # Een maat zonder balans kan een eigen periode en valuta hebben.
        def context(velden):
            opties = set()
            for veld in velden:
                perioden = {periode(versies[p]) for p in actueel[veld]}
                if len(perioden) == 1:
                    opties.update(perioden)
            if len(opties) > 1:
                # Een losse afwijkende post bepaalt niet de periode van de
                # andere bedragen die samen in één opgave zijn onderbouwd.
                bevestigd = set()
                for r in versies.values():
                    samen = velden & r["bronposten"].keys()
                    # De onderdelen van één totaal zijn geen onafhankelijke jaarbedragen.
                    samen.difference_update(*r.get("samenstelling", {}).values())
                    for k in samen:
                        if not all(gelijk(r, versies[p], k) for p in actueel[k]):
                            continue
                        if len(samen) > 1 or (k in (omzet, resultaat) and volledig(r["begin"]) and volledig(r["eind"])):
                            bevestigd.add(periode(r))
                opties &= bevestigd
            if len(opties) == 1:
                start, einde, valuta = next(iter(opties))
                return dict(start=start, datum=einde, valuta=valuta)

        # Selecteer de context van elke teller afzonderlijk. Dezelfde
        # balanscontrole volgt ook als alleen het slot is gerapporteerd.
        basis = context(actueel.keys() - maatvelden - {omzet})
        apart = context(actueel.keys() & maatvelden)
        baten = context(actueel.keys() & {omzet})
        if omzet in maatvelden:
            if baten and any(periode(r) == periode(baten) and volledig(r["eind"])
                             for r in versies.values()):
                apart = baten
            else:
                baten = apart
        basis = basis or baten
        rij.update(basis or apart or {})
        if basis and apart and basis != apart:
            rij["afwijkende_perioden"] = {maat: apart}
        if basis and baten and basis != baten:
            rij.setdefault("afwijkende_perioden", {}).update({"omloop": baten, omzet: baten})

        for veld in sorted(actueel):
            pubs = actueel[veld]
            bron = versies[pubs[0]]
            passend = baten if veld == omzet else apart if veld in maatvelden else basis
            if (not passend or periode(bron) != periode(passend)
                    or not all(gelijk(bron, versies[p], veld) for p in pubs)):
                rij[veld] = None
                dossiers = ", ".join(sorted({p.referentie for p, _ in pubs}))
                rij.setdefault("onzeker", {})[veld] = (
                    f"Bedrag, periode of valuta van {veld.replace('_', ' ')} is onzeker in {dossiers}.")
                continue
            # Een herhaald onderdeel is geen nieuw totaal. Toets wel of
            # iedere actuele deelopgave het gerapporteerde totaal nog staaft.
            delen = bron.get("samenstelling", {}).get(veld, ())
            afwijkend = {p[0].referentie for k in delen for p in actueel[k]
                         if p not in pubs and not all(gelijk(versies[q], versies[p], k) for q in pubs)}
            if afwijkend:
                dossiers = ", ".join(sorted(afwijkend | {p.referentie for p, _ in pubs}))
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = (
                    f"De samenstelling van {veld} is onzeker in {dossiers}.")
                continue
            rij[veld] = bron[veld]
            rij["bronposten"][veld] = bron["bronposten"][veld]
            # Een herhaling laat eerdere gezamenlijke bevestigingen intact.
            aantallen = Counter(pub for pub, _ in per_veld[veld])
            rij["bronnen"][veld] = sorted(pub.referentie for pub, sleutel in per_veld[veld]
                                          if aantallen[pub] == 1 and gelijk(bron, versies[pub, sleutel], veld))
        return rij

    def kies(jaar, opties, vorige):
        versies = {(pub, sleutel): opgave(jaar, pub, sleutel, posten)
                   for pub, perioden in opties.items() for sleutel, posten in perioden.items()}
        rij = jaarbedragen(jaar, versies)
        if not rij.get("start"):
            return rij
        apart = rij.get("afwijkende_perioden", {}).get("omloop")
        if apart:
            refs = rij["bronnen"].get(omzet, [])
            omloop = dict(apart, jaar=jaar, referentie=", ".join(refs) or rij["referentie"],
                          bronnen={omzet: refs})
            omloop[omzet] = rij.get(omzet)
            rij["omloopbasis"] = kies_balans(omloop, versies, vorige, omzet)
            if rij.get(omzet) is not None and rij.get(resultaat) is not None:
                rij["margebeperking"] = (
                    f"De jaarbedragen verschillen in periode of valuta "
                    f"({rij['valuta']} in {', '.join(rij['bronnen'][resultaat])}, "
                    f"{apart['valuta']} in {', '.join(refs)}).")
        return kies_balans(rij, versies, vorige, None if apart else omzet)

    def kies_balans(rij, versies, vorige, omzet):
        jaar, refs = rij["jaar"], rij["referentie"]
        datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
        for kant, dag in (("begin", datum), ("eind", rij["datum"])):
            rij[kant] = dict(datum=dag, referentie=refs, bronposten={})
        if (vorige and vorige.get("omloopbasis", {}).get("valuta") == rij["valuta"]
                and vorige["omloopbasis"]["datum"] == datum):
            vorige = vorige["omloopbasis"]
        aansluiting = (resultaat,) if vorige and "omloopbasis" in vorige else (omzet, resultaat)
        passend = {p: r for (p, sleutel), r in versies.items() if sleutel == periode(rij)}

        # Houd een stand bijeen. Een onvolledige nieuwe opening mag nooit
        # worden aangevuld met losse posten uit een oudere opgave.
        bronnen = rij["bronnen"]
        for kant in ("begin", "eind"):
            kies_stand(rij, kant, passend)

        if rij.get("balansbeperking") or "eind" not in bronnen:
            return rij

        def onderbouwt(pub, veld):
            if pub.referentie not in bronnen.get(veld, ()):
                return False
            if not omzet or veld == omzet:
                return True
            # Het slot kan ook na de resultaatopgave een herziene omzet bevestigen.
            opgaven = [p for p, ander in passend.items() if omzet in ander["gemeld"]]
            bevestigd = laatste([p for p in opgaven if eerder(p, pub) or p.referentie in bronnen["eind"]])
            return all(p.referentie in bronnen["eind"]
                       or (bevestigd and all(gelijk(passend[q], passend[p], omzet) for q in bevestigd))
                       for p in laatste(opgaven) if not eerder(p, pub))

        # Een volledige jaaropgave verbindt teller, opening en slot. Alleen
        # bij een ontbrekende opening kan het aansluitende vorige slot dienen.
        bewijs = set()
        for p in passend:
            if p.referentie not in bronnen["eind"]:
                continue
            if "begin" in bronnen:
                if p.referentie not in bronnen["begin"]:
                    continue
            elif (not vorige or not vorige.get("eind") or not volledig(vorige["eind"])
                  or vorige["eind"]["datum"] != rij["begin"]["datum"]
                  or vorige["valuta"] != rij["valuta"]
                  or not any(p.referentie in vorige["bronnen"].get(k, ()) for k in aansluiting)
                  or vorige["jaar"] != jaar - 1):
                continue
            for veld in (resultaat, omzet):
                if veld and onderbouwt(p, veld):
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
