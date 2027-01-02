"""Geconsolideerde jaarbedragen uit ESEF en SEC Companyfacts."""

import json
from decimal import Decimal

from .. import boekwaarde, grondslag, herkomst, koppeltabellen, toelichtingsbewijs
from ..gedeeld import eigen_vermogen, herzieningen, sec
from ..identificatie import opgehaald_op
from ..jaarreeks import jaarreeks
from ..lezers.xbrl import IFRS, voorvoegsel
from ..xbrl import esef, sluit_aan, zonder_pakket
from .rekenrelaties import (BRUTO, INKOMSTEN, KOSTEN, KREDIETANKERS, KREDIETVERLIEZEN, VOOR_BELASTING,
                            ankers_van, baten_met_kosten, kredietposten, onderdelen, valt_onder)
from .strategieen import beheer_en_afschrijving, gerapporteerd, lasten_met_kredietlast


_IFRS = koppeltabellen.ifrs("banken")
_POSTEN = koppeltabellen.us_gaap("banken")["posten"]


def _rij(jaar, publicatie, sleutel, posten):
    """De bedragen van één boekjaar zoals één publicatie ze rapporteert."""
    bedragen = dict.fromkeys(_POSTEN)
    gemeld = set()
    for veld, tag in _POSTEN.items():
        waarden = posten.get(tag)
        if waarden:
            gemeld.add(veld)
            if len(waarden) == 1 and None not in waarden:
                bedragen[veld] = str(next(iter(waarden)))
    delen = ("rente", "overig")
    if gemeld.issuperset(delen):
        gemeld.add("inkomsten")
        bedragen["samenstelling"] = {"inkomsten": delen}
    bedragen["gemeld"] = sorted(gemeld)
    rente, overig = bedragen["rente"], bedragen["overig"]
    inkomsten = str(Decimal(rente) + Decimal(overig)) if rente is not None and overig is not None else None
    bronposten = {naam: [tag] for naam, tag in _POSTEN.items() if bedragen[naam] is not None}
    herkomst = {}
    if inkomsten is not None:
        bronposten["inkomsten"] = bronposten["rente"] + bronposten["overig"]
        herkomst["inkomsten"] = {"strategie": "rente_plus_overige_baten",
                                 "termen": [[_POSTEN["rente"], 1], [_POSTEN["overig"], 1]],
                                 "waarden": {_POSTEN["rente"]: rente, _POSTEN["overig"]: overig}}
    return {"jaar": jaar, "publicatie": publicatie.gepubliceerd, "referentie": publicatie.referentie,
            "schaal": 1, "bronposten": bronposten, "inkomsten": inkomsten, **bedragen, "herkomst": herkomst}


_NETTORENTE = _IFRS["nettorente"]
_NETTOWINST = _IFRS["nettowinst"]
_RESULTAATPOSTEN = INKOMSTEN | {KOSTEN, _NETTORENTE, VOOR_BELASTING, _NETTOWINST}
_OVERIGE_BATEN = set(_IFRS["overige_baten"])
_RESULTATEN_BUITEN_BATEN = {*_IFRS["verkoopresultaten"], *_IFRS["waarderesultaten"], VOOR_BELASTING, _NETTOWINST}


def _buiten_baten(staat, inkomsten, post, ankers):
    """Of een positieve post naast het batentotaal dat totaal volledig laat.

    Een kredietpost en badwill zijn geen baten. Een ander eigen resultaat telt alleen als eigen post buiten de
    baten als het totaal zelf al de restpost overige baten bevat en de publicatie de post uitsluitend onder een
    verkoop- of waarderesultaat of de winst verankert. Een anker aan een batensoort maakt het totaal onvolledig.
    """
    if post == _IFRS["badwill"]:
        return True
    eigen = ankers_van(post, ankers)
    if voorvoegsel(post) == IFRS or post in staat or not eigen:
        return False
    if eigen <= KREDIETANKERS:
        return True
    restpost = any(w == 1 and valt_onder(t, _OVERIGE_BATEN, ankers) for t, w in staat[inkomsten].items())
    return restpost and eigen <= _RESULTATEN_BUITEN_BATEN and all((begrip, post) in ankers for begrip in eigen)


def _volledige_baten(staat, totaal, inkomsten, krediet, ankers):
    # Volg de baten naar het resultaat vóór belasting. Een afzonderlijke
    # batenpost naast het totaal maakt dat totaal onvolledig.
    if totaal == inkomsten:
        return True
    takken = staat.get(totaal, {})
    for tak, gewicht in takken.items():
        if gewicht != 1 or not _volledige_baten(staat, tak, inkomsten, krediet, ankers):
            continue
        # Na een resultaat vóór kredietlasten kunnen nog eigen posten
        # bij de kredietlast staan. Dat is geen uitsplitsing van de baten.
        daarnaast = {post for post, w in takken.items() if w > 0 and post != tak}
        if not daarnaast:
            return True
        if not krediet.intersection(takken) or KOSTEN not in dict(onderdelen(staat, tak)):
            return False
        return all(_buiten_baten(staat, inkomsten, post, ankers) for post in daarnaast)
    return False


def _brutobaten(staat, ankers):
    # Onder de brutobaten staan nog afzonderlijke resultaten,
    # voorzieningen en waardeverminderingen. Geen extra bedrijfsbaten.
    resultaat = staat[VOOR_BELASTING]
    baten = staat.get(BRUTO, {})
    return (resultaat.get(BRUTO) == 1
            and baten.get(_IFRS["provisiebaten"]) == 1
            and baten.get(_IFRS["provisielasten"]) == -1
            and any(resultaat.get(t) == -1 for t in KREDIETVERLIEZEN)
            and all(gewicht == -1 or (gewicht == 1 and _buiten_baten(staat, BRUTO, post, ankers))
                    for post, gewicht in resultaat.items() if post != BRUTO))


def _passende_baten(staat, ankers):
    # De rekenrelaties bewijzen de plaats van een totaal. We rekenen geen bedragen terug.
    if baten_met_kosten(staat, ankers):
        return
    resultaat = dict(onderdelen(staat, VOOR_BELASTING))
    krediet = kredietposten(resultaat, ankers)
    for tag in (INKOMSTEN | {BRUTO}) & resultaat.keys():
        delen = dict(onderdelen(staat, tag))
        if (resultaat[tag] == 1 and staat.get(tag, {}).get(_NETTORENTE) == 1
                and len(staat[tag]) > 1 and not krediet.intersection(delen)
                and (_brutobaten(staat, ankers) if tag == BRUTO else
                     _volledige_baten(staat, VOOR_BELASTING, tag, KREDIETVERLIEZEN, ankers))):
            yield tag


# Een afleiding komt pas in aanmerking als een passend kostentotaal ontbreekt.
_KOSTENSTRATEGIEEN = (gerapporteerd.gerapporteerd, lasten_met_kredietlast.lasten_met_kredietlast,
                      beheer_en_afschrijving.beheer_en_afschrijving)


def _kostentermen(staten, ankers):
    """De termen van de eerste strategie die in elke rekenstaat dezelfde opbouw van de bedrijfskosten bewijst."""
    for strategie in _KOSTENSTRATEGIEEN:
        uitkomsten = {strategie(staat, ankers) for staat in staten}
        if len(uitkomsten) == 1 and None not in uitkomsten:
            return uitkomsten.pop()
    return ()


def _esef_jaar(jaar, publicatie, sleutel, posten, staten, ankers=(), marges=None):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, inkomsten=None, kosten=None)
    rij["gemeld"] = [naam for naam, tags in (("inkomsten", INKOMSTEN | {BRUTO}),
                     ("kosten", {KOSTEN}), ("voor_belasting", {VOOR_BELASTING})) if posten.keys() & tags]
    waarden = {tag: next(iter(v)) for tag, v in posten.items() if len(v) == 1 and None not in v}
    if VOOR_BELASTING in waarden:
        rij["voor_belasting"] = str(waarden[VOOR_BELASTING])
        rij["bronposten"]["voor_belasting"] = [VOOR_BELASTING]
    if pakketreden := zonder_pakket(staten):
        # Alleen de rekenrelaties bewijzen welk totaal alle baten en welke som alle bedrijfskosten omvat.
        velden = ("inkomsten", "kosten")
        return {**rij, "gemeld": sorted({*rij["gemeld"], *velden}), "zonder_pakket": dict.fromkeys(velden, pakketreden), "reden": pakketreden}
    # Tegenstrijdige rekenstaten mogen elkaar niet aanvullen.
    staten = [staat for staat in staten if VOOR_BELASTING in staat]
    bewijzen = [set(_passende_baten(staat, ankers)) for staat in staten]
    passend = set.intersection(*bewijzen) if bewijzen else set()
    baten = passend & INKOMSTEN & posten.keys()
    if not baten and BRUTO in passend and BRUTO in waarden:
        baten = {BRUTO}
    if len(baten) == 1:
        tag, = baten
        if tag in waarden:
            rij["inkomsten"] = str(waarden[tag])
            rij["bronposten"]["inkomsten"] = [tag]
    termen = _kostentermen(staten, ankers)
    tags = [tag for tag, _ in termen]
    afgeleid = len(termen) > 1
    afronding = marges.get(sleutel, {}) if marges else {}
    # Bij een afleiding moet ook de uitsplitsing van de eerste post op de bedragen aansluiten.
    if (termen and waarden.keys() >= set(tags)
            and (not afgeleid or all(sluit_aan(s, tags[0], posten, waarden, afronding) for s in staten))):
        rij["kosten"] = str(sum((waarden[tag] * teken for tag, teken in termen[1:]), waarden[tags[0]]))
        rij["bronposten"]["kosten"] = tags
        if afgeleid:
            rij["herkomst"] = {"kosten": {"strategie": "kosten_volgens_verankering",
                                          "termen": [[tag, teken] for tag, teken in termen],
                                          "waarden": {tag: str(waarden[tag]) for tag in tags}}}
    ontbreekt = [label for veld, label in (("inkomsten", "inkomsten"), ("kosten", "bedrijfskosten"))
                 if rij[veld] is None]
    if ontbreekt:
        rij["reden"] = "Geen eenduidig onderbouwd ESEF-totaal voor " + " en ".join(ontbreekt)
    return rij


def dossiers(feiten):
    """De SEC-dossiers met bijlagen die dit model vraagt."""
    return boekwaarde.dossiers(feiten)


def _esef_reeks(kenmerken, bestanden, publicaties):
    tijd = max(b.opgehaald_op for b in bestanden.values())
    # Bij een Europese bank telt ook de toelichting op de winst per aandeel mee.
    staten, vindplaatsen, verzameling = {}, {}, boekwaarde.esef_verzameling(toelichtingsbewijs.WINST)

    def maak_jaar(jaar, publicatie, sleutel, posten):
        return _esef_jaar(jaar, publicatie, sleutel, posten, *staten[publicatie])

    try:
        jaren = jaarreeks(esef(bestanden, kenmerken.lei, publicaties, staten, vindplaatsen=vindplaatsen, **verzameling), tijd.date(), _RESULTAATPOSTEN, maak_jaar, "voor_belasting",
                          eigen_vermogen, {"vermogen"}, omzet="inkomsten")
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige ESEF-levering.") from fout
    reden = None
    if not any(r["bronposten"] or r.get("onzeker") for r in jaren):
        jaren = []
        reden = "Geen bruikbare XBRL-jaarbedragen voor deze bank."
    bron = herkomst.esef("banken", vindplaatsen, staten)
    herkomst.vul_aan(jaren, bron)
    return dict(model="bank", bron="ESEF", verslag="ESEF", jaren=jaren,
                opgehaald_op=tijd.isoformat(), reden=reden, **boekwaarde.esef(verzameling, staten, bron, bestanden, kenmerken))


def normaliseer(kenmerken, bestanden, publicaties):
    if grondslag.esef(kenmerken, bestanden):
        return _esef_reeks(kenmerken, bestanden, publicaties)
    verwacht_cik = kenmerken.cik
    bestand = bestanden.get("SEC")
    reeks = {"model": "bank", "bron": "SEC" if bestand else "Alleen identificatie",
             "opgehaald_op": (bestand.opgehaald_op if bestand else opgehaald_op(bestanden)).isoformat(), "jaren": []}
    if not verwacht_cik and "GLEIF" in bestanden:
        return {**reeks, "reden": "Geen kostenratio. Er zijn geen eenduidige XBRL-jaarcijfers voor deze bank."}
    if not verwacht_cik:
        return {**reeks, "reden": "Geen kostenratio. De SEC-identificatie (CIK) ontbreekt of is ongeldig bij EODHD."}
    if not bestand:
        return {**reeks, "reden": "Haal de SEC-jaarcijfers op voor de kostenratio."}
    try:
        feiten = grondslag.us_gaap(bestanden, verwacht_cik, publicaties)
        herzien = herzieningen(feiten, bestanden, verwacht_cik, reeks)
        jaren = jaarreeks([(None, sec(feiten, herzien))], bestand.opgehaald_op.date(),
                          set(_POSTEN.values()), _rij, "voor_belasting",
                          eigen_vermogen, {"vermogen"}, omzet="inkomsten")
    except (ValueError, KeyError, TypeError, AttributeError):
        jaren = []
    if not any(r["bronposten"] or r.get("onzeker") for r in jaren):
        return {**reeks, "reden": "Geen bruikbare US GAAP-jaarcijfers voor de kostenratio in SEC-jaarverslagen (10-K)."}
    bron = herkomst.sec("banken", bestanden, verwacht_cik)
    herkomst.vul_aan(jaren, bron)
    return {**reeks, "reden": None, "jaren": jaren, "verslag": "SEC 10-K en 8-K" if herzien else "SEC 10-K",
            **boekwaarde.sec(feiten, bestanden, verwacht_cik, bron)}
