"""Kies per verslagperiode de bevestigde jaarbedragen en bijbehorende balansstanden."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from functools import cache

from .lezers.xbrl import boekjaar, valuta as valutacode
from .publicaties import actuele_opgaven, eerder, laatste
from .xbrl import Onbeslist, jaarperiode, verslagnaam

# Leesbare namen van velden in uitleg; andere velden staan er onder hun eigen naam.
_LEESBAAR = {"voor_belasting": "voor belasting"}


def _perioden(feiten, peildatum, resultaatposten, standen, onbeslist, overige=None):
    # Houd alle posten van een publicatie en periode bijeen.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde in feiten:
        if isinstance(valuta, Onbeslist):
            onbeslist[date.fromisoformat(einde), publicatie] = valuta.reden
            continue
        if not valutacode(valuta):
            continue
        eind = date.fromisoformat(einde)
        if start and not jaarperiode(start, eind):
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
    if overige is not None:
        overige.update((k, p) for k, p in perioden.items() if k not in relevant)
    return relevant


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, resultaat, balans, vereist, *,
              omzet=None, afzonderlijke_posten=frozenset(), deelopgave=None):
    standen = {}
    relevant = {}
    overige = {}
    onbeslist = {}
    for _, feiten in leveringen:
        relevant.update(_perioden(feiten, peildatum, resultaatposten, standen, onbeslist, overige if deelopgave else None))
    if not (relevant or onbeslist):
        return []

    sluiting = max(eind for eind, *_ in (*relevant, *onbeslist))
    def verslagjaar(eind):
        return boekjaar(sluiting) - round((sluiting - eind).days / 365.25)

    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = verslagjaar(eind)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten
    zonder_valuta = defaultdict(dict)
    for (eind, publicatie), reden in onbeslist.items():
        zonder_valuta[verslagjaar(eind)][publicatie] = reden

    # Losse bedragen kunnen een kaspost herzien zonder een nieuw verslagjaar te introduceren.
    for (eind, publicatie, start, valuta), posten in overige.items():
        jaar = verslagjaar(eind)
        if jaar in per_jaar:
            deelopgave(jaar, publicatie, (start, eind.isoformat(), valuta), posten)
    # Meldt een actueel verslag het boekjaar zonder vaststaande valuta, dan vult een ouder verslag dat niet ongemerkt aan.
    open_jaren = {}
    for jaar, versies in zonder_valuta.items():
        if redenen := [versies[p] for p in laatste({*versies, *per_jaar.get(jaar, ())}) if p in versies]:
            open_jaren[jaar], per_jaar[jaar] = redenen[0], {}
    return _kies_jaren(per_jaar, open_jaren, standen, maak_jaar, balans, resultaat, vereist, omzet, afzonderlijke_posten)


def _kies_jaren(per_jaar, open_jaren, standen, maak_jaar, balans, resultaat, vereist, omzet, afzonderlijke_posten):
    namen = {p.referentie: verslagnaam(p) for p in [*(p for opties in per_jaar.values() for p in opties),
                                                     *(p for p, _, _ in standen)]}

    def leesbaar(referenties):
        # Twee verslagen met dezelfde naam blijven als aantal herkenbaar.
        aantal = Counter(namen.get(r, r) for r in set(referenties))
        lijst = sorted(naam if n == 1 else f"{n} versies van {naam}" for naam, n in aantal.items())
        return ", ".join(lijst[:-1]) + " en " + lijst[-1] if len(lijst) > 1 else "".join(lijst)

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

    def kies_stand(rij, kant, publicaties):
        datum, munt = rij[kant]["datum"], rij["valuta"]
        gemeld = {(p, valuta): lees(p, dag, valuta)[0] for p, dag, valuta in standen if dag == datum}
        opgaven = {p: s for (p, valuta), s in gemeld.items() if valuta == munt}
        volledig_gemeld = [p for p, s in opgaven.items() if volledig(s)]

        # Een onvolledige opening kan overname blokkeren, ongeacht de
        # valuta en de jaarposten die het dossier daarnaast herhaalt.
        relevant = {}
        for (p, valuta), stand in gemeld.items():
            if not stand["bronposten"] and not stand.get("onvolledig"):
                continue
            if kant == "begin" and not volledig(stand):
                if any(eerder(p, q) for q in volledig_gemeld):
                    continue
            elif p not in publicaties:
                continue
            relevant[p, valuta] = stand
        if not relevant:
            return set(publicaties)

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
        geldig = bool(actueel) and strijdig.isdisjoint(actueel) and all(
            "zonder_pakket" not in s or any(eerder(p, q) for q in actueel) for p, s in opgaven.items())
        if geldig:
            stand = opgaven[actueel[0]]
            bevestigd = [p for p in volledig_gemeld if p not in vervangen and p not in strijdig
                         and zelfde_stand(stand, opgaven[p])]
            geldig = all(p in bevestigd for p in actueel) and any(p in publicaties for p in bevestigd)
            if geldig:
                for p in volledig_gemeld:
                    if p not in bevestigd:
                        bewijs.pop((p, munt), None)

        if not geldig:
            bewijs = relevant | bewijs
        details = sorted(bewijs.values(), key=lambda s: (s["referentie"], s["valuta"]))
        if geldig:
            rij[kant] = {**stand, "opgaven": details}
            rij["bronnen"][kant] = sorted(p.referentie for p in bevestigd)
            # Een gedeeltelijke opening of afwijkende valuta blokkeert overname.
            if all(valuta == munt and volledig(s) for (_, valuta), s in relevant.items()):
                return set(publicaties).difference(p for p, _ in relevant)
        else:
            dossiers = ", ".join(f'{s["referentie"]} ({s["valuta"]})' for s in details)
            rij[kant] = dict(datum=datum, referentie=dossiers, bronposten={}, opgaven=details)
            rij["balansbeperking"] = (f"De {'begin' if kant == 'begin' else 'eind'}balans van {rij['jaar']} "
                                      f"is onzeker in {leesbaar(s['referentie'] for s in details)}.")
            if reden := next((s["balansreden"] for s in details if s.get("balansreden")), None):
                rij["balansbeperking"] += " " + reden
        return set()

    def jaarbedragen(jaar, versies):
        # Ook een afgekeurde opgave telt mee voor het gemelde begrip.
        per_veld = defaultdict(list)
        for p, r in versies.items():
            for veld in set(r["gemeld"]) | r["bronposten"].keys():
                per_veld[veld].append(p)
        if not per_veld:
            return dict(jaar=jaar, bronposten={}, reden="Geen passende jaarbedragen."), []

        actueel = {veld: actuele_opgaven(sleutels) for veld, sleutels in per_veld.items()}
        groep = {p for k, pubs in actueel.items() if k not in afzonderlijke_posten for p, _ in pubs}
        recent = laatste(groep or {p for p, _ in versies})
        refs = [p.referentie for p in recent]
        rij = dict(jaar=jaar, schaal=1, referentie=", ".join(refs), verslag=leesbaar(refs),
                   opgaven=list(versies.values()), bronnen={}, bronposten={})
        if len(recent) == 1:
            rij.update(publicatie=recent[0].gepubliceerd, bekend_op=recent[0].bekend_op)
        # Vergelijk de uitleg per actuele opgave, ook als het bedrag zelf
        # ontbreekt. De samengestelde publicatienaam is alleen voor weergave.
        def gedeelde_reden(veld, sleutels):
            redenen = {versies[k].get("onderbouwing", {}).get(veld, {}).get("reden") for k in sleutels}
            return redenen.pop() if len(redenen) == 1 else None

        def open_pakket(veld, sleutels):
            """De reden als een actuele opgave dit bedrag niet zonder haar rapportpakket kan vaststellen."""
            return next((r for k in sleutels if (r := versies[k].get("zonder_pakket", {}).get(veld))), None)

        if resultaat not in actueel:
            reden = gedeelde_reden(resultaat, (k for k in versies if k[0] in recent))
            if reden:
                rij["onzeker"] = {resultaat: reden}
        perioden = rij["perioden"] = {}
        for veld, pubs in sorted(actueel.items()):
            bron = versies[pubs[0]]
            if pakketreden := open_pakket(veld, pubs):
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = pakketreden + "."
                rij.setdefault("zonder_pakket", {})[veld] = pakketreden
                continue
            if not all(gelijk(bron, versies[p], veld) for p in pubs):
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = gedeelde_reden(veld, pubs) or (
                    f"Bedrag, periode of valuta van {_LEESBAAR.get(veld, veld)} is onzeker in "
                    f"{leesbaar(p.referentie for p, _ in pubs)}.")
                continue
            # Een herhaald onderdeel is geen nieuw totaal. Toets wel of
            # iedere actuele deelopgave het gerapporteerde totaal nog staaft.
            delen = bron.get("samenstelling", {}).get(veld, ())
            afwijkend = {p[0].referentie for k in delen for p in actueel[k]
                         if p not in pubs and not all(gelijk(versies[q], versies[p], k) for q in pubs)}
            if afwijkend:
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = (
                    f"De samenstelling van {veld} is onzeker in {leesbaar(afwijkend | {p.referentie for p, _ in pubs})}.")
                continue
            perioden[veld] = {k: bron[k] for k in ("start", "datum", "valuta")}
            rij[veld] = bron[veld]
            if veld in bron.get("onderbouwing", {}):
                rij.setdefault("onderbouwing", {})[veld] = bron["onderbouwing"][veld]
            rij["bronposten"][veld] = bron["bronposten"][veld]
            rij.setdefault("herkomst", {})[veld] = {**bron.get("herkomst", {}).get(veld, {}),
                                                     "referentie": pubs[0][0].referentie}
            # Een herhaling laat eerdere gezamenlijke bevestigingen intact.
            aantallen = Counter(pub for pub, _ in per_veld[veld])
            rij["bronnen"][veld] = sorted(pub.referentie for pub, sleutel in per_veld[veld]
                                          if aantallen[pub] == 1 and gelijk(bron, versies[pub, sleutel], veld))

        for veld in filter(None, (omzet, resultaat)):
            if rij.get(veld) is None and (niet := niet_gebruikt(veld, actueel.get(veld) or [
                    k for k in versies if k[0] in recent], versies)):
                rij.setdefault("herkomst", {})[veld] = {"niet_gebruikt": niet}
        return rij, refs

    def niet_gebruikt(veld, sleutels, versies):
        """De gemelde posten uit de actuele opgaven, elk met de publicatie en periode waaruit zij komt."""
        posten = {}
        for pub, sleutel in sleutels:
            for tag, teken, extra in versies[pub, sleutel].get("herkomst", {}).get(veld, {}).get("niet_gebruikt", ()):
                posten.setdefault((tag, extra["waarde"], sleutel),
                                  [tag, teken, {**extra, "referentie": pub.referentie, "periode": sleutel}])
        return list(posten.values())

    def kies(jaar, opties, vorige):
        versies = {(pub, sleutel): opgave(jaar, pub, sleutel, posten)
                   for pub, perioden in opties.items() for sleutel, posten in perioden.items()}
        rij, refs = jaarbedragen(jaar, versies)
        perioden = rij.get("perioden")
        if not perioden:
            # Houdt alleen het ontbrekende rapportpakket de bedragen open, dan blijft de gemelde balans bruikbaar.
            gemeld = {periode(r): {k: r[k] for k in ("start", "datum", "valuta")} for (pub, _), r in versies.items() if pub.referentie in refs}
            if "zonder_pakket" not in rij or len(gemeld) != 1:
                return rij
            rij.update(*gemeld.values())
            return kies_balans(rij, versies, vorige, {resultaat, omzet} - {None}, refs)
        baten = perioden.get(omzet)
        basis = perioden.get(resultaat) or baten or next(iter(perioden.values()))
        rij.update(basis)
        if baten and basis != baten:
            omzetrefs = rij["bronnen"][omzet]
            afzonderlijk = dict(baten, jaar=jaar, referentie=", ".join(omzetrefs), bronnen={omzet: omzetrefs})
            afzonderlijk[omzet] = rij[omzet]
            if "zonder_pakket" in rij:
                afzonderlijk["zonder_pakket"] = rij["zonder_pakket"]
            rij["batenbasis"] = kies_balans(afzonderlijk, versies, vorige, {omzet}, omzetrefs)
            return kies_balans(rij, versies, vorige, {resultaat}, refs)
        return kies_balans(rij, versies, vorige, {resultaat, omzet} - {None}, refs)

    def aansluitbewijs(vorige, jaar, datum, valuta):
        # De vergelijkende post hoeft geen teller van de huidige maat te zijn.
        if not vorige or vorige["jaar"] != jaar - 1:
            return None, []
        for slot in (vorige, vorige.get("batenbasis", {})):
            if slot.get("valuta") != valuta or slot.get("datum") != datum:
                continue
            per_post = [set(vorige["bronnen"][veld]) for veld in (omzet, resultaat)
                        if veld in vorige["perioden"] and periode(vorige["perioden"][veld]) == periode(slot)]
            if per_post:
                return slot, per_post
        return None, []

    def kies_balans(rij, versies, vorige, tellers, referenties):
        rij = kies_standen(rij, versies, vorige, tellers, referenties)
        # Een open stand of aansluiting kan op een ontbrekend rapportpakket rusten: van dit jaar of van het slot van het vorige.
        standen_ = [s for kant in ("begin", "eind") for s in rij[kant].get("opgaven", ())]
        reden = next(filter(None, [*(s.get("zonder_pakket") for s in standen_),
                                   *(r for o in versies.values() for r in o.get("zonder_pakket", {}).values()),
                                   *((vorige or {}).get("zonder_pakket", {}).values())]), None)
        for kant in ("begin", "eind"):
            # Een bekend slot van het vorige jaar opent dit jaar alleen niet doordat het pakket de aansluiting niet kan bevestigen.
            los = reden if kant == "begin" and volledig((vorige or {}).get("eind") or {}) else None
            if not volledig(rij[kant]) and (eigen := next((s["zonder_pakket"] for s in rij[kant].get("opgaven", ()) if "zonder_pakket" in s), los)):
                rij[kant] = {**rij[kant], "zonder_pakket": eigen}
        if reden and not (volledig(rij["begin"]) and volledig(rij["eind"]) and "balansbeperking" not in rij):
            rij["balansbeperking"] = f"De begin- of eindbalans van {rij['jaar']} staat niet vast. {reden}."
            rij["zonder_pakket"] = {**rij.get("zonder_pakket", {}), "balans": reden}
        if reden and "balansconflicten" in rij:
            rij["balansconflicten"] = {veld: f"{tekst} {reden}." for veld, tekst in rij["balansconflicten"].items()}
        return rij

    def kies_standen(rij, versies, vorige, tellers, referenties):
        # De referentie van de rij noemt dezelfde dossiers als `referenties`.
        jaar, refs = rij["jaar"], rij["referentie"]
        datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
        for kant, dag in (("begin", datum), ("eind", rij["datum"])):
            rij[kant] = dict(datum=dag, referentie=refs, bronposten={})
        passend = {p: r for (p, sleutel), r in versies.items() if sleutel == periode(rij)}

        # Alleen bewijs voor de teller of de aansluiting maakt een opgave
        # tot openingsbron. De controle op correcties gebruikt alle dossiers.
        bronnen = rij["bronnen"]
        slot, per_post = aansluitbewijs(vorige, jaar, datum, rij["valuta"])
        aansluiting = set().union(*per_post)
        dossiers = aansluiting.union(*(bronnen.get(k, ()) for k in tellers))
        openingsbronnen = {p for p in passend if p.referentie in dossiers or "zonder_pakket" in passend[p]}
        zonder_opening = kies_stand(rij, "begin", openingsbronnen)
        kies_stand(rij, "eind", passend)

        if rij.get("balansbeperking") or "eind" not in bronnen:
            return rij

        if "begin" not in bronnen and slot and not volledig(slot["eind"]):
            # Bewaar bij een betwist slot alleen de onderliggende opgaven en reden.
            aansluiting = set()
            if slot["eind"].get("opgaven"):
                rij["begin"]["opgaven"] = slot["eind"]["opgaven"]
                rij["begin"]["referentie"] = slot["eind"]["referentie"]
                rij["balansbeperking"] = slot["balansbeperking"]
                return rij

        def onderbouwt(pub, veld):
            if pub.referentie not in bronnen.get(veld, ()):
                return False
            if not omzet or veld == omzet:
                return True
            # Het slot kan ook na de resultaatopgave een herziene omzet bevestigen.
            opgaven = [p for p, ander in passend.items() if omzet in ander["gemeld"]]
            bevestigd = laatste([p for p in opgaven if eerder(p, pub) or p.referentie in bronnen["eind"]])

            def ongewijzigd(a, b):
                links, rechts = a.get("omzetposten", {}), b.get("omzetposten", {})
                return gelijk(a, b, omzet) or (links and links.keys() == rechts.keys() and gelijk(a, b, resultaat)
                                               and all(Decimal(v) == Decimal(rechts[t]) for t, v in links.items()))

            return all(p.referentie in bronnen["eind"]
                       or (bevestigd and all(ongewijzigd(passend[q], passend[p]) for q in bevestigd))
                       for p in laatste(opgaven) if not eerder(p, pub))

        # Bij een herzien slot zonder eigen opening moeten beide verslagen
        # de teller en de beschikbare vergelijkingscijfers van het vorige jaar
        # bevestigen. De eerdere opening moet zelf het geldige vorige slot zijn.
        samen = set()
        if zonder_opening and slot and zelfde_stand(rij["begin"], slot["eind"]):
            samen = set.intersection(*per_post)

        def bevestigt_opening(pub, veld):
            if "begin" not in bronnen:
                return pub.referentie in aansluiting
            if pub.referentie in bronnen["begin"]:
                return True
            return (pub in zonder_opening and pub.referentie in samen
                    and bool(samen.intersection(bronnen["begin"], bronnen[veld])))

        bewijs = set()
        for p in passend:
            if p.referentie not in bronnen["eind"]:
                continue
            for veld in tellers:
                if onderbouwt(p, veld) and bevestigt_opening(p, veld):
                    bewijs.add(veld)
        # Bij een ongewijzigd resultaat kan de eerdere opening ook de
        # herziene omzet dragen als die samen met resultaat en slot is gemeld.
        if resultaat in bewijs and omzet in tellers and set(bronnen.get(omzet, ())).intersection(
                bronnen[resultaat], bronnen["eind"]):
            bewijs.add(omzet)
        if bewijs and "begin" not in bronnen:
            rij["begin"] = slot["eind"]
            rij["bronnen"]["begin"] = slot["bronnen"]["eind"]
        if not bewijs and any(rij.get(k) is not None for k in tellers):
            begin = rij["begin"]
            rij["begin"] = dict(datum=begin["datum"], referentie=begin["referentie"], bronposten={},
                                opgaven=begin.get("opgaven", []))
            bronnen.pop("begin", None)
            # Een bevestigde eindbalans komt uit één dossier.
            bedragen, slot = leesbaar(referenties), leesbaar([rij["eind"]["referentie"]])
            rij["balansbeperking"] = (
                f"De beginbalans van {jaar} is niet bevestigd in {bedragen}." if bedragen == slot else
                f"De beginbalans van {jaar} is niet bevestigd: de jaarbedragen staan in {bedragen} "
                f"en de eindbalans in {slot}.")
        elif bewijs:
            for veld in sorted(tellers - bewijs):
                if rij.get(veld) is not None:
                    rij.setdefault("balansconflicten", {})[veld] = (
                        f"De balansstanden zijn niet bevestigd voor {_LEESBAAR.get(veld, veld)} "
                        f"uit {leesbaar(bronnen[veld])}.")
        return rij

    jaren = []
    for jaar, opties in sorted(per_jaar.items()):
        if jaar in open_jaren:
            jaren.append(dict(jaar=jaar, bronposten={}, valutareden=open_jaren[jaar],
                              onzeker=dict.fromkeys(filter(None, (omzet, resultaat)), open_jaren[jaar])))
            continue
        jaren.append(kies(jaar, opties, jaren[-1] if jaren else None))
    return jaren
