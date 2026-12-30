"""Balans van voortgezette activiteiten bij afstotingen en wijzigingen in leasegrondslag."""

from collections import defaultdict
from datetime import date
from decimal import Decimal

from .. import koppeltabellen
from ..gedeeld import groepsstaat, staatkoppen
from ..lezers.xbrl import US_GAAP, samengesteld
from ..xbrl import bereik, controleer_bedragen, zonder_pakket

_US = koppeltabellen.us_gaap("ondernemingen")["voortgezet"]
_IFRS = koppeltabellen.ifrs("ondernemingen")["afstoting"]
OMZET = _US["afgestoten_omzet"]
RESULTAAT = _US["afgestoten_resultaat"]
_ACTIVA = _US["activa"]
_VLOTTEND = _US["vlottend"]
_KORT = _US["kortlopend"]
_AF_ACTIVA = _US["afgestoten_activa"]
_AF_VLOTTEND = _US["afgestoten_vlottend"]
_AF_VAST = _US["afgestoten_vast"]
_AF_KORT = _US["afgestoten_kortlopend"]
_RECHT = _US["gebruiksrecht"]
_MINIMUM = _US["minimale_leasebetalingen"]
# De SEC-lezer levert leden uit US GAAP en SRT als voorvoegsel:naam, getoetst aan de namespace.
_AFGESTOTEN_SEGMENT = _US["afgestoten_segment"]
_BEDRIJFSSEGMENTEN = _US["bedrijfssegmenten"]


def afzonderlijk(feiten, staten):
    # De winst uit beëindigde activiteiten moet buiten de voortgezette winst vallen.
    netto = _US["nettowinst"]
    door = _US["voortgezette_winst"]
    for pre, cal in staten.values():
        if not groepsstaat(pre, "resultaat") or cal.get(netto) != {door: 1, RESULTAAT: 1}:
            continue
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
        koppen = staatkoppen(pre, "resultaat")
        if {netto, door, RESULTAAT} <= bereik(takken, koppen):
            return not controleer_bedragen({netto: cal[netto]}, [netto, door, RESULTAAT], {}, feiten)
    return False


def _groepsbalans(staten):
    kop = _US["balanskop"]
    for pre, cal in staten.values():
        # De groepsbalans zelf: de standaardkop bovenaan en geen uitsplitsing per segment of entiteit.
        if kop not in pre or not groepsstaat(pre, "balans") or any(kop == k for tak in pre.values() for k, _, _ in tak):
            continue
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
        regels = bereik(takken, [kop])
        if {_ACTIVA, _VLOTTEND, _KORT, _AF_VLOTTEND, _AF_VAST, _AF_KORT} <= regels:
            yield {t: cal.get(t, {}) for t in (_ACTIVA, _VLOTTEND, _KORT)}


def splitsing(stand, posten, bewijs):
    """Bewijs op de groepsbalans wat al in beide geconsolideerde totalen zit."""
    if not {_ACTIVA, _KORT, _AF_ACTIVA, _AF_KORT, _AF_VAST, _AF_VLOTTEND} <= posten.keys():
        return
    perioden, staten = bewijs(stand["referentie"])
    feiten = perioden.get((None, stand["datum"], stand["valuta"]), {})
    balansen = list(_groepsbalans(staten))
    if len(balansen) != 1:
        return
    staat, = balansen
    for totaal, deel in ((_ACTIVA, _VLOTTEND), (_ACTIVA, _AF_VAST), (_VLOTTEND, _AF_VLOTTEND), (_KORT, _AF_KORT)):
        if staat[totaal].get(deel) != 1:
            return
    delen = [t for tak in staat.values() for t in tak]
    if len(delen) != len(set(delen)) or {_ACTIVA, _KORT, _AF_ACTIVA}.intersection(delen):
        return
    # Ook het afzonderlijk gerapporteerde totaal moet bij de twee delen passen.
    if controleer_bedragen(staat, [*staat, _AF_ACTIVA, *(t for t in delen if t not in staat)], posten, feiten):
        return
    activa, kort, vlottend, vast = (feiten[t][0] for t in (_AF_ACTIVA, _AF_KORT, _AF_VLOTTEND, _AF_VAST))
    if (activa != vlottend + vast or min(activa, kort, vlottend, vast) < 0 or activa > feiten[_ACTIVA][0] or kort > feiten[_KORT][0]
            or vlottend > feiten[_VLOTTEND][0] or vast > feiten[_ACTIVA][0] - feiten[_VLOTTEND][0]):
        return
    stand["bronposten"].update({t: str(feiten[t][0]) for t in (_AF_ACTIVA, _AF_KORT, _AF_VLOTTEND, _AF_VAST)})
    stand["afgestoten"] = {"activa": str(activa), "kortlopend": str(kort)}


def segmentbalans(stand, feiten, segmenten, posten, controle):
    """Eis per post dat de segmenten en aansluitposten het groepstotaal verklaren."""
    # Ook een losse correctie zonder jaarteller of volledige groepsbalans telt.
    toets = controle.setdefault((stand["datum"], stand["valuta"]), {})
    for tag in (_AF_ACTIVA, _AF_KORT, _AF_VAST, _AF_VLOTTEND):
        if tag in posten:
            toets.setdefault(tag, set()).update(posten[tag])
        if tag in feiten:
            toets.setdefault(tag, set()).add(feiten[tag][0])
    af = {}
    for veld, tag, totaal in (("activa", _ACTIVA, _AF_ACTIVA), ("kortlopend", _KORT, _AF_KORT)):
        delen = segmenten.get((stand["datum"], stand["valuta"], tag), {})
        sleutel = (_AFGESTOTEN_SEGMENT, "")
        if sleutel not in delen:
            continue
        bedrag = delen[sleutel]
        toets.setdefault(totaal, set()).add(bedrag)
        if veld not in stand:
            continue
        groep = Decimal(stand[veld])
        if (not any(lid == _BEDRIJFSSEGMENTEN for lid, _ in delen)
                or None in delen.values() or not 0 <= bedrag <= groep
                or feiten.get(tag, (None,))[0] != groep or sum(delen.values()) != groep
                or (totaal in feiten and feiten[totaal][0] != bedrag)):
            stand["segmentstrijd"] = True
            return
        af[veld] = str(bedrag)
    if af:
        stand["segment"] = af
    # Een onvolledige of afgekeurde splitsing op de groepsbalans nooit omzeilen.
    if len(af) == 2 and not feiten.keys() & {_AF_ACTIVA, _AF_KORT, _AF_VAST, _AF_VLOTTEND}:
        stand["afgestoten"] = af
        stand["via_segment"] = True


def _strijdig(toets, af):
    for veld, tag in (("activa", _AF_ACTIVA), ("kortlopend", _AF_KORT)):
        if veld in af and tag in toets and toets[tag] != {Decimal(af[veld])}:
            return True
    if _AF_VAST in toets or _AF_VLOTTEND in toets:
        delen = [toets.get(t, set()) for t in (_AF_VAST, _AF_VLOTTEND)]
        if any(len(d) != 1 or None in d or min(d) < 0 for d in delen):
            return True
        return sum(min(d) for d in delen) != Decimal(af["activa"])
    return False


def _segmentactiva(stand, opgaven, publicaties, toets):
    bronnen = [s for s in opgaven if s["referentie"] in publicaties and "activa" in s.get("segment", {})]
    if not bronnen or any(s.get("segmentstrijd") for s in opgaven):
        return
    bron = max(bronnen, key=lambda s: (s["publicatie"], s["referentie"]))
    if _strijdig(toets, bron["segment"]):
        return
    groep, af = Decimal(bron["activa"]), Decimal(bron["segment"]["activa"])
    if any(("activa" in s and Decimal(s["activa"]) != groep)
           or ("activa" in s.get("segment", {}) and Decimal(s["segment"]["activa"]) != af)
           for s in opgaven):
        return
    stand["segmentactiva"] = {"groep": str(groep), "afgestoten": str(af), "voortgezet": str(groep - af),
                              "referentie": bron["referentie"], "valuta": bron["valuta"],
                              "herkomst": {"voortgezet": _min_afgestoten("activa", bron["referentie"], str(af), True)}}


def _min_afgestoten(veld, referentie, bedrag, via_segment):
    """Herkomst: het groepsbedrag van de stand min het afgestoten deel uit de gebruikte publicatie."""
    tag = {"activa": _ACTIVA, "kortlopend": _KORT}[veld]
    if via_segment:
        term = [tag, -1, {"lid": _AFGESTOTEN_SEGMENT, "waarde": bedrag}]
    else:
        term = [{"activa": _AF_ACTIVA, "kortlopend": _AF_KORT}[veld], -1, {"waarde": bedrag}]
    return {"strategie": "groep_min_afgestoten_segment" if via_segment else "groep_min_afgestoten",
            "groep": veld, "referentie": referentie, "termen": [term]}


def _kwartaal(rij, feiten, peildatum):
    """Gebruik alleen het eerste kwartaal van dit boekjaar als controle op de datering."""
    start, vorig = rij["start"], rij["begin"]["datum"]
    recht, schuld = _RECHT, _US["kortlopende_leaseverplichting"]
    winst = _US["nettowinst"]
    standen = defaultdict(lambda: defaultdict(set))
    perioden = set()
    # Companyfacts noemt US GAAP-begrippen bij hun lokale naam.
    gezocht = (winst, _ACTIVA, _KORT, recht, schuld)
    for naam, inhoud in feiten.items():
        tag = samengesteld(US_GAAP, naam)
        if tag not in gezocht:
            continue
        for r in inhoud.get("units", {}).get(rij["valuta"], ()):
            if (r.get("form") not in ("10-Q", "10-Q/A") or r.get("fp") != "Q1" or not r.get("accn")
                    or not r.get("end") or not r["end"] <= (r.get("filed") or "") <= peildatum):
                continue
            bron = r["filed"], r["accn"]
            if tag == winst and r.get("start") == start and r.get("val") is not None:
                if 83 <= (date.fromisoformat(r["end"]) - date.fromisoformat(start)).days <= 97:
                    perioden.add((bron, r["end"]))
            elif not r.get("start"):
                standen[bron, r["end"]][tag].add(r.get("val"))

    # Geen kwartaalbedragen in de jaarreeks. Een nieuwe, losse correctie
    # of een bedrag op de overgangsdatum mag niet als ontbrekend worden bestempeld.
    # Een vergelijkende kwartaalwinst in het volgende boekjaar is geen
    # nieuwe balans. Vereis een balans in hetzelfde kwartaalbericht.
    perioden = {(bron, dag) for bron, dag in perioden
                if all({_ACTIVA, _KORT} <= standen[bron, d].keys() for d in (vorig, dag))}
    if not perioden:
        return
    laatste = max(bron[0] for bron, _ in perioden)
    opties = [(bron, dag) for bron, dag in perioden if bron[0] == laatste]
    if len(opties) != 1:
        return
    bron, dag = opties[0]
    oud, nieuw = standen[bron, vorig], standen[bron, dag]
    if (oud.get(_ACTIVA) != {Decimal(rij["begin"]["activa"])}
            or oud.get(_KORT) != {Decimal(rij["begin"]["kortlopend"])}
            or oud.get(recht) != {0}):
        return
    for (publicatie, datum), posten in standen.items():
        if datum == start and posten:
            return
        if publicatie[0] >= laatste and datum in (vorig, dag):
            basis = oud if datum == vorig else nieuw
            if any(basis.get(t) != waarden for t, waarden in posten.items()):
                return
    for deel, totaal in ((recht, _ACTIVA), (schuld, _KORT)):
        if any(len(nieuw[t]) != 1 or None in nieuw[t] for t in (deel, totaal)):
            return
        if not 0 < next(iter(nieuw[deel])) <= next(iter(nieuw[totaal])):
            return
    posten = {t: str(next(iter(nieuw[t]))) for t in (recht, schuld)}
    return {"datum": dag, "referentie": bron[1], "publicatie": bron[0], "bronposten": posten,
            "herkomst": {t: {"termen": [[t, 1]], "waarden": {t: v}} for t, v in posten.items()}}


def _leasebreuk(rij, bewijs, eind):
    def waarde(ref, kant, tag):
        perioden, _ = bewijs(ref)
        return perioden.get((None, rij[kant]["datum"], rij["valuta"]), {}).get(tag, (None,))[0]

    # ASC 842 laat de oude vergelijkende balans toe. Een nieuw contract
    # alleen is geen breuk. Zoek ook de verplichtingen op de oude grondslag.
    begin = rij["bronnen"]["begin"]
    posten = tuple(_US["leaseposten"])
    if any(waarde(ref, "begin", t) for ref in begin for t in posten):
        return False
    if not any((v := waarde(ref, "begin", _MINIMUM)) is not None and v > 0 for ref in begin):
        return False
    if any((v := waarde(ref, "eind", t)) is not None and v > 0 for ref in eind for t in posten):
        return True
    # Gebruiksrechten kunnen in een bredere balanspost zijn opgenomen.
    for ref in eind:
        perioden, _ = bewijs(ref)
        feiten = perioden.get((rij.get("start"), rij["eind"]["datum"], rij["valuta"]), {})
        if all((v := feiten.get(t, (None,))[0]) is not None and v > 0 for t in _US["leaselasten"]):
            return True
    return False


def toets_leases(rij, bewijs):
    bronnen = rij.get("bronnen", {})
    if "batenbasis" in rij:
        toets_leases(rij["batenbasis"], bewijs)
    if (bronnen.get("begin") and bronnen.get("eind") and not rij.get("balansbeperking")
            and _leasebreuk(rij, bewijs, bronnen["eind"])):
        rij["begin"] = {**rij["begin"], "leaseverschil": True}
        rij["balansbeperking"] = (
            "Er waren al leaseverplichtingen. De eindbalans verwerkt leases volgens de nieuwe regels. "
            "Een vergelijkbare beginbalans met gebruiksrechten en kortlopende leaseverplichtingen ontbreekt.")


def toets_afstoting(rij, opgaven, ankers):
    # IFRS 5: een nagekomen bate of last alleen bewijst geen afstoting.
    if "batenbasis" in rij:
        toets_afstoting(rij["batenbasis"], opgaven, ankers)
    bronnen = rij.get("bronnen", {})
    if rij.get("balansbeperking") or not bronnen.get("begin"):
        return
    dossiers = set(bronnen.get("resultaat", ())).union(bronnen.get("omzet", ()))
    verkoop = tuple(_IFRS["verkoop"])
    for (pub, periode), (_, staten, feiten) in opgaven.items():
        # Een opgave zonder rapportpakket bevestigt omzet noch resultaat, maar haar feiten kunnen wel een afstoting tonen.
        pakketreden = zonder_pakket(staten)
        if (pub.referentie not in dossiers and not pakketreden) or periode != (rij["start"], rij["datum"], rij["valuta"]):
            continue

        def bedrag(tag):
            return feiten.get(tag, (None,))[0]

        actief = bedrag(_IFRS["operationeel"]) and bedrag(_IFRS["financiering"])
        # Een eigen begrip, smaller dan de herrubricering van omrekeningsverschillen, is hier alleen
        # een waarschuwingssignaal naast twee standaardfeiten. Gebruik het bedrag nooit als balanscorrectie.
        herrubricering = set(_IFRS["herrubricering_omrekening"])
        eigen = {smal for breed, smal in ankers.get(pub, ()) if breed in herrubricering}
        afrekening = bedrag(_IFRS["kasmutatie"]) and (pakketreden or any(bedrag(t) for t in eigen))
        if bedrag(_IFRS["resultaat"]) and (actief or afrekening or any(map(bedrag, verkoop))):
            if pakketreden:
                rij["balansbeperking"] = ("Het verslag toont resultaten van beëindigde activiteiten. Het is onzeker welk deel van het "
                                          f"kapitaal bij de voortgezette activiteiten hoort. {pakketreden}.")
                rij["zonder_pakket"] = {**rij.get("zonder_pakket", {}), "balans": pakketreden}
                return
            rij["balansbeperking"] = (
                "Het verslag toont afzonderlijke resultaten en kasstromen of een afrekening voor beëindigde "
                "activiteiten. Het is onzeker welk deel van het kapitaal bij de voortgezette activiteiten hoort.")
            return


def pas_toe(rij, publicaties, bewijs, feiten=None, peildatum=None, controle=None):
    """Behoud de groepsbedragen. Toets iedere stand aan dezelfde jaaropgave als de teller."""
    bronnen = rij["bronnen"]
    bevestigd = {}
    for kant in ("begin", "eind"):
        stand = rij[kant]
        geldig = publicaties.intersection(bronnen.get(kant, ()))
        opgaven = [s for s in stand.get("opgaven", ()) if s["valuta"] == rij["valuta"]]
        kandidaten = [s for s in opgaven if s["referentie"] in geldig and s.get("afgestoten")]
        waarden = {(s["afgestoten"]["activa"], s["afgestoten"]["kortlopend"]) for s in kandidaten}
        rij[kant] = {**stand, "voortgezet": None}
        toets = (controle or {}).get((stand["datum"], rij["valuta"]), {})
        if not kandidaten:
            _segmentactiva(rij[kant], opgaven, publicaties, toets)
            continue
        if len(waarden) != 1 or any(s.get("segmentstrijd") for s in opgaven):
            continue
        bron = max(kandidaten, key=lambda s: (s["publicatie"], s["referentie"]))
        af = bron["afgestoten"]
        if any(s.get("via_segment") for s in kandidaten) and _strijdig(toets, af):
            continue
        if any(Decimal(v) != Decimal(af[k]) for s in opgaven for k, v in s.get("segment", {}).items()):
            continue
        via_segment = bron.get("via_segment", False)
        rij[kant]["voortgezet"] = {
            "referentie": bron["referentie"], "afgestoten": af, "via_segment": via_segment,
            **{k: str(Decimal(stand[k]) - Decimal(af[k])) for k in ("activa", "kortlopend")},
            "herkomst": {k: _min_afgestoten(k, bron["referentie"], af[k], via_segment) for k in ("activa", "kortlopend")},
        }
        bevestigd[kant] = {s["referentie"] for s in kandidaten}

    # Historische opgaven mogen bij de jaarvergelijking niet stilzwijgend
    # de integrale groepsbalans combineren met de voortgezette winst.
    for opgave in rij.get("opgaven", ()):
        if opgave["referentie"] in publicaties:
            for kant in ("begin", "eind"):
                deel = rij[kant]["voortgezet"] if opgave["referentie"] in bevestigd.get(kant, ()) else None
                opgave[kant] = {**opgave[kant], "voortgezet": deel}

    ontbreekt = [rij[k]["datum"] for k in ("begin", "eind") if k not in bevestigd and "segmentactiva" not in rij[k]]
    gedeeltelijk = [rij[k]["datum"] for k in ("begin", "eind") if "segmentactiva" in rij[k]]
    if ontbreekt or gedeeltelijk:
        redenen = []
        if ontbreekt:
            redenen.append("Voor " + " en ".join(ontbreekt) + " ontbreekt de bevestigde uitsplitsing van de balans.")
        if gedeeltelijk:
            redenen.append("Voor " + " en ".join(gedeeltelijk) + " zijn de activa van de voortgezette activiteiten "
                           "bekend. De kortlopende verplichtingen zijn niet afzonderlijk bevestigd.")
        reden = " ".join(redenen)
    elif not bevestigd["begin"] & bevestigd["eind"]:
        reden = "Geen jaarrekening bevestigt beide kapitaalstanden van de voortgezette activiteiten samen."
    elif _leasebreuk(rij, bewijs, bevestigd["begin"] & bevestigd["eind"]):
        rij["begin"]["leaseverschil"] = True
        reden = ("Er waren al leaseverplichtingen. Voor de voortgezette activiteiten ontbreekt een "
                 "vergelijkbare openingsbalans met gebruiksrechten en kortlopende leaseverplichtingen.")
        if feiten and (kwartaal := _kwartaal(rij, feiten, peildatum)):
            rij["begin"]["kwartaal"] = kwartaal
            reden += (f" Het eerste kwartaalbericht ({kwartaal['referentie']}) geeft deze bedragen voor de groep "
                      f"op {kwartaal['datum']}. Het boekjaar begon al op {rij['start']}.")
    else:
        return
    rij["balansbeperking"] = reden
