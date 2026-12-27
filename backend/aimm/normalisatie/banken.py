"""Geconsolideerde jaarbedragen uit ESEF en SEC Companyfacts."""

import json
from decimal import Decimal

from . import boekwaarde, grondslag, herkomst, koppeltabellen, toelichtingsbewijs
from .gedeeld import eigen_vermogen, herzieningen, sec
from .jaarreeks import jaarreeks
from .lezers.xbrl import IFRS, voorvoegsel
from .xbrl import esef, sluit_aan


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


_INKOMSTEN = set(_IFRS["inkomsten"])
_KOSTEN = _IFRS["kosten"]
_KREDIETVERLIEZEN = set(_IFRS["kredietverliezen"])
_KREDIETANKERS = _KREDIETVERLIEZEN | {_IFRS["kredietverlies_leningen"]}
_NETTORENTE = _IFRS["nettorente"]
_VOOR_BELASTING = _IFRS["voor_belasting"]
_NETTOWINST = _IFRS["nettowinst"]
_RESULTAATPOSTEN = _INKOMSTEN | {_KOSTEN, _NETTORENTE, _VOOR_BELASTING, _NETTOWINST}


def _onderdelen(staat, totaal, pad=()):
    if totaal in pad:
        raise ValueError("Cirkel in de ESEF-rekenrelaties.")
    for deel, gewicht in staat.get(totaal, {}).items():
        yield deel, gewicht
        for post, factor in _onderdelen(staat, deel, (*pad, totaal)):
            yield post, gewicht * factor


def _buiten_baten(staat, inkomsten, post, ankers):
    """Of een positieve post naast het batentotaal dat totaal volledig laat.

    Een kredietpost en badwill zijn geen baten. Een ander eigen resultaat telt alleen als eigen post buiten de
    baten als het totaal zelf al de restpost overige baten bevat en de publicatie de post uitsluitend onder een
    verkoop- of waarderesultaat of de winst verankert. Een anker aan een batensoort maakt het totaal onvolledig.
    """
    if post == _IFRS["badwill"]:
        return True
    eigen = _ankers_van(post, ankers)
    if voorvoegsel(post) == IFRS or post in staat or not eigen:
        return False
    if eigen <= _KREDIETANKERS:
        return True
    restpost = any(w == 1 and _is(t, _OVERIGE_BATEN, ankers) for t, w in staat[inkomsten].items())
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
        if not krediet.intersection(takken) or _KOSTEN not in dict(_onderdelen(staat, tak)):
            return False
        return all(_buiten_baten(staat, inkomsten, post, ankers) for post in daarnaast)
    return False


_BRUTO = _IFRS["brutobaten"]
_BEHEER = _IFRS["beheerskosten"]
_AFSCHRIJVING = _IFRS["afschrijvingen"]
_PERSONEEL = _IFRS["personeelskosten"]
_AFSCHRIJVINGEN = set(_IFRS["afschrijvingsposten"])
_GEEN_BEDRIJFSKOSTEN = set(_IFRS["financiering_en_belasting"])
_BEDRIJFSKOSTEN = {_KOSTEN, _BEHEER, _PERSONEEL, _IFRS["algemene_kosten"]} | _AFSCHRIJVINGEN
_OVERIGE_BATEN = set(_IFRS["overige_baten"])
_RESULTATEN_BUITEN_BATEN = {*_IFRS["verkoopresultaten"], *_IFRS["waarderesultaten"], _VOOR_BELASTING, _NETTOWINST}


def _brutobaten(staat, ankers):
    # Onder de brutobaten staan nog afzonderlijke resultaten,
    # voorzieningen en waardeverminderingen. Geen extra bedrijfsbaten.
    resultaat = staat[_VOOR_BELASTING]
    baten = staat.get(_BRUTO, {})
    return (resultaat.get(_BRUTO) == 1
            and baten.get(_IFRS["provisiebaten"]) == 1
            and baten.get(_IFRS["provisielasten"]) == -1
            and any(resultaat.get(t) == -1 for t in _KREDIETVERLIEZEN)
            and all(gewicht == -1 or (gewicht == 1 and _buiten_baten(staat, _BRUTO, post, ankers))
                    for post, gewicht in resultaat.items() if post != _BRUTO))


def _ankers_van(post, ankers):
    # Een eigen begrip kan zowel breder als smaller zijn dan een standaardpost.
    return {b for a, b in ankers if a == post} | {a for a, b in ankers if b == post}


def _is(post, begrippen, ankers):
    """Het standaardbegrip zelf of een post die eraan is verankerd."""
    return post in begrippen or bool(_ankers_van(post, ankers) & begrippen)


def _baten_met_kosten(staat, ankers):
    """Of een batentotaal al bedrijfskosten aftrekt. Dan zijn de inkomsten en de kosten allebei onvolledig."""
    totalen = (_INKOMSTEN | {_BRUTO}) & {post for post, _ in _onderdelen(staat, _VOOR_BELASTING)}
    return any(_is(post, _BEDRIJFSKOSTEN, ankers) for totaal in totalen for post, _ in _onderdelen(staat, totaal))


def _afleiding(staat, ankers):
    if _baten_met_kosten(staat, ankers):
        return
    resultaat = staat[_VOOR_BELASTING]
    posten = [post for post, _ in _onderdelen(staat, _VOOR_BELASTING)]
    if len(set(posten)) != len(posten):
        return  # overlappende takken
    if any(resultaat == {t: 1, _KOSTEN: -1} for t in _INKOMSTEN):
        # Alleen personeel, overige bedrijfskosten en één kredietlast.
        lasten = staat.get(_KOSTEN, {})
        if len(lasten) != 3 or lasten.get(_PERSONEEL) != 1 or set(lasten.values()) != {1}:
            return
        eigen = lasten.keys() - {_PERSONEEL}
        for post in eigen:
            if post in staat or (_KOSTEN, post) not in ankers:
                return
        krediet = [post for post in eigen if any((post, t) in ankers for t in _KREDIETVERLIEZEN)]
        if len(krediet) == 1:
            overig, = eigen - set(krediet)
            # De verankering bepaalt de indeling: de kredietlast alleen aan kredietverliezen
            # en de bedrijfskosten, de overige post alleen aan de bedrijfskosten.
            if (_ankers_van(krediet[0], ankers) <= _KREDIETANKERS | {_KOSTEN}
                    and _ankers_van(overig, ankers) == {_KOSTEN}):
                return _KOSTEN, -1, krediet[0]

    if resultaat.get(_BEHEER) != -1 or resultaat.get(_AFSCHRIJVING) != -1:
        return
    # De kosten staan los van de volledigheid van de baten. Wel is de kredietlast een eigen post
    # en salderen alleen de baten zelf nog lasten.
    if (not any(resultaat.get(t) == -1 for t in _KREDIETVERLIEZEN)
            or any(w != -1 and post in staat and post not in _INKOMSTEN | {_BRUTO} for post, w in resultaat.items())):
        return
    beheer = staat.get(_BEHEER, {})
    if len(beheer) != 2 or beheer.get(_PERSONEEL) != 1 or _AFSCHRIJVING in staat:
        return
    overig, = beheer.keys() - {_PERSONEEL}
    # Alleen verankerd aan de beheerskosten: geen afschrijving, rente of kredietlast.
    if (beheer[overig] != 1 or overig in staat or (_BEHEER, overig) not in ankers
            or _ankers_van(overig, ankers) != {_BEHEER}):
        return
    if any(_is(post, _BEDRIJFSKOSTEN, ankers) for post in set(posten) - {_BEHEER, _PERSONEEL, overig, _AFSCHRIJVING}):
        return
    # Extra lasten mogen geen derde bedrijfskostenpost zijn.
    uitzonderingen = set(_IFRS["extra_lasten"])
    for post, gewicht in resultaat.items():
        if gewicht == -1 and post not in _KREDIETVERLIEZEN | {_BEHEER, _AFSCHRIJVING}:
            if not _ankers_van(post, ankers) <= uitzonderingen or not any((t, post) in ankers for t in uitzonderingen):
                return
    return _BEHEER, 1, _AFSCHRIJVING


def _passend(staat, ankers):
    # De rekenrelaties bewijzen de plaats van een totaal. We rekenen geen bedragen terug.
    if _baten_met_kosten(staat, ankers):
        return
    resultaat = dict(_onderdelen(staat, _VOOR_BELASTING))
    # Alleen een standaardbegrip of de verankering wijst een kredietlast aan.
    apart = any(resultaat.get(t) == -1 for t in _KREDIETVERLIEZEN)
    krediet = {t for t in resultaat if t in _KREDIETANKERS or _ankers_van(t, ankers) & _KREDIETANKERS}
    for tag in (_INKOMSTEN | {_BRUTO}) & resultaat.keys():
        delen = dict(_onderdelen(staat, tag))
        if (resultaat[tag] == 1 and staat.get(tag, {}).get(_NETTORENTE) == 1
                and len(staat[tag]) > 1 and not krediet.intersection(delen)
                and (_brutobaten(staat, ankers) if tag == _BRUTO else
                     _volledige_baten(staat, _VOOR_BELASTING, tag, _KREDIETVERLIEZEN, ankers))):
            yield tag
    kosten = dict(_onderdelen(staat, _KOSTEN))
    # Bij eigen kostenbegrippen moet de staat kredietverliezen apart plaatsen.
    # De kosten bevatten afschrijvingen en geen rente of winstbelasting, volgens
    # standaardbegrip of verankering.
    if (resultaat.get(_KOSTEN) == -1 and kosten.get(_PERSONEEL) == 1
            and any(w == 1 and _is(t, _AFSCHRIJVINGEN, ankers) for t, w in kosten.items())
            and (apart or all(voorvoegsel(t) == IFRS for t in kosten))
            and not krediet.intersection(kosten)
            and not any(_is(t, _GEEN_BEDRIJFSKOSTEN, ankers) for t in kosten)):
        yield _KOSTEN


def _esef_jaar(jaar, publicatie, sleutel, posten, staten, ankers=(), marges=None):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, inkomsten=None, kosten=None)
    rij["gemeld"] = [naam for naam, tags in (("inkomsten", _INKOMSTEN | {_BRUTO}),
                     ("kosten", {_KOSTEN}), ("voor_belasting", {_VOOR_BELASTING})) if posten.keys() & tags]
    waarden = {tag: next(iter(v)) for tag, v in posten.items() if len(v) == 1 and None not in v}
    if _VOOR_BELASTING in waarden:
        rij["voor_belasting"] = str(waarden[_VOOR_BELASTING])
        rij["bronposten"]["voor_belasting"] = [_VOOR_BELASTING]
    # Tegenstrijdige rekenstaten mogen elkaar niet aanvullen.
    staten = [staat for staat in staten if _VOOR_BELASTING in staat]
    bewijzen = [set(_passend(staat, ankers)) for staat in staten]
    passend = set.intersection(*bewijzen) if bewijzen else set()
    for naam, tags in (("inkomsten", _INKOMSTEN), ("kosten", {_KOSTEN})):
        keuzes = passend & tags & posten.keys()
        if naam == "inkomsten" and not keuzes and _BRUTO in passend and _BRUTO in waarden:
            keuzes = {_BRUTO}
        if len(keuzes) == 1:
            tag, = keuzes
            if tag in waarden:
                rij[naam] = str(waarden[tag])
                rij["bronposten"][naam] = [tag]
    if _KOSTEN not in passend:
        formules = {_afleiding(staat, ankers) for staat in staten}
        if len(formules) == 1 and None not in formules:
            eerste, teken, tweede = formules.pop()
            afronding = marges.get(sleutel, {}) if marges else {}
            if (eerste in waarden and tweede in waarden
                    and all(sluit_aan(s, eerste, posten, waarden, afronding) for s in staten)):
                rij["kosten"] = str(waarden[eerste] + teken * waarden[tweede])
                rij["bronposten"]["kosten"] = [eerste, tweede]
                rij["herkomst"] = {"kosten": {"strategie": "kosten_volgens_verankering",
                                              "termen": [[eerste, 1], [tweede, teken]],
                                              "waarden": {t: str(waarden[t]) for t in (eerste, tweede)}}}
    ontbreekt = [label for veld, label in (("inkomsten", "inkomsten"), ("kosten", "bedrijfskosten"))
                 if rij[veld] is None]
    if ontbreekt:
        rij["reden"] = "Geen eenduidig onderbouwd ESEF-totaal voor " + " en ".join(ontbreekt)
    return rij


# Het rapportpakket onderbouwt de afgeleide bedragen.
RAPPORTPAKKETTEN = True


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
    reeks = {"model": "bank", "bron": "SEC" if bestand else "EODHD",
             "opgehaald_op": (bestand or bestanden["EODHD"]).opgehaald_op.isoformat(), "jaren": []}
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
