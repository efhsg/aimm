"""Normaliseer de jaarcijfers van een reguliere onderneming."""

import json
from collections import defaultdict
from decimal import Decimal
from functools import cache

from .. import grondslag, herkomst, per_aandeel, voor_esef
from ..identificatie import opgehaald_op
from ..gedeeld import dossiers as sec_dossiers, herzieningen as sec_herzieningen, sec
from ..jaarreeks import jaarreeks
from ..lezers.sec import indiening, verwijzingen
from ..lezers.xbrl import beste_feit
from ..xbrl import esef
from . import aandeelhouders, afschrijvingen, kostprijs, leasebetalingen, leasetoelichting, segmenten as segmentregels, tussentijds, uitkering, voortgezet, weerbaarheid, winstbelasting, winstposten
from .balans import _BALANS, _balans, _kortlopend
from .bedrijfsresultaat import _jaar
from .groepsstaat import _bedrag
from .herzieningen import _herziening, bevestig_indeling
from .kasbrug import kasbruggen
from .kasstroom import KAS_EN_WINST, kasopgaven
from .resultatenrekening import _RESULTATENREKENING


def dossiers(feiten):
    """De SEC-dossiers met bijlagen die dit model vraagt: de herzieningen en elk jaarverslag."""
    return sec_dossiers(feiten, True)


def normaliseer(kenmerken, bestanden, publicaties):
    reeks = dict(model="onderneming", jaren=[], bron="Alleen identificatie",
                 opgehaald_op=opgehaald_op(bestanden).isoformat())
    aandeelfeiten, uitsplitsingen, minderheden = {}, {uitkering.AS: {}, None: {}}, {}
    pakketten, vindplaatsen, toelichtingen = {}, {}, {
        begrip: {} for begrip in (*afschrijvingen.TOELICHTINGEN, *leasebetalingen.TOELICHTINGEN,
                             per_aandeel.TOELICHTING)}
    if grondslag.esef(kenmerken, bestanden):
        leveringen = esef(bestanden, kenmerken.lei, publicaties, pakketten, per_rol=True, vindplaatsen=vindplaatsen,
                           toelichtingen=toelichtingen, per_aandeel=aandeelfeiten, uitsplitsingen=uitsplitsingen,
                           per_verslag=lambda pub, feiten: minderheden.update({pub: uitkering.minderheid_esef(feiten)}))
        reeks.update(bron="ESEF", verslag="ESEF")
    elif "SEC" in bestanden:
        feiten = grondslag.us_gaap(bestanden, kenmerken.cik, publicaties)
        herzien = sec_herzieningen(feiten, bestanden, kenmerken.cik, reeks)
        leveringen = [(None, sec(feiten, herzien))]
        reeks.update(bron="SEC", verslag="SEC 10-K en 8-K" if herzien else "SEC 10-K")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())

    segmenten, controle = {}, {}

    @cache
    def bewijs(nummer):
        segmenten[nummer] = {}
        return indiening(bestanden, nummer, kenmerken.cik, segmenten[nummer], segmentregels.REGELS)

    @cache
    def per_nummer():
        return {pub.referentie: pakket for pub, pakket in pakketten.items()}

    def balans(stand, posten, ifrs):
        _balans(stand, posten, ifrs)
        if ifrs:
            return _kortlopend(stand, posten, per_nummer()[stand["referentie"]])
        else:
            voortgezet.splitsing(stand, posten, bewijs)
            if posten:
                perioden, _ = bewijs(stand["referentie"])
                feiten = perioden.get((None, stand["datum"], stand["valuta"]), {})
                voortgezet.segmentbalans(stand, feiten, segmenten[stand["referentie"]], posten, controle)

    kas = defaultdict(dict)

    def kasgegevens(jaar, publicatie, sleutel, posten):
        if publicatie in pakketten:
            staten, _, marges = pakketten[publicatie]
            feiten = {t: (_bedrag(posten, [t]), m) for t, m in marges.get(sleutel, {}).items()}
        else:
            perioden, staten = bewijs(publicatie.referentie)
            feiten = perioden.get(sleutel, {})
        kas[jaar][publicatie, sleutel] = posten, staten, feiten
        return staten, feiten

    def maak_jaar(jaar, publicatie, sleutel, posten):
        staten, feiten = kasgegevens(jaar, publicatie, sleutel, posten)
        ankers = pakketten[publicatie][1] if publicatie in pakketten else ()
        return _jaar(jaar, publicatie, posten, feiten, staten, ankers)

    try:
        jaren = jaarreeks(leveringen, tijd.date(), _RESULTATENREKENING | KAS_EN_WINST, maak_jaar, "resultaat",
                           balans, _BALANS.keys(), omzet="omzet", deelopgave=kasgegevens)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}

    @cache
    def segmentgegevens(publicatie):
        return {k: v for k, v in segmenten[publicatie.referentie].items() if len(k) == 2}

    ankers = {p: relaties for p, (_, relaties, _) in pakketten.items()}

    leasedatums = frozenset(pub.verslagperiode for t in weerbaarheid.LEASETOELICHTINGEN for pub in toelichtingen[t])

    def verslag(pub):
        """Alle groepsfeiten en rekenrelaties van één publicatie."""
        if pub in pakketten:
            perioden = defaultdict(lambda: defaultdict(list))
            for feit in uitsplitsingen[None].get(pub, ()):
                if feit.valuta and feit.periode and feit.begrip:
                    waarde = None if feit.waarde is None else Decimal(feit.waarde)
                    perioden[feit.periode[0] or None, feit.periode[1].isoformat(), feit.valuta][feit.begrip].append((waarde, feit.marge))
            return weerbaarheid.Verslag(pub, {k: {t: beste_feit(w) for t, w in v.items()} for k, v in perioden.items()},
                                        pakketten[pub][0], ankers[pub], dict, dict,
                                        leasedatums)
        nummer = pub.referentie

        @cache
        def onderdelen():
            delen = {}
            indiening(bestanden, nummer, kenmerken.cik, delen, weerbaarheid.ONDERDEELREGELS)
            return delen

        @cache
        def plaatsen():
            bestand = bestanden.get(nummer + "_htm.xml")
            return verwijzingen(bestand.inhoud, weerbaarheid.LEASEPLAATSEN) if bestand else {}

        return weerbaarheid.Verslag(pub, *bewijs(nummer), (), plaatsen, onderdelen)
    for rij in jaren:
        if reeks["bron"] == "SEC":
            _herziening(rij, kas[rij["jaar"]], bewijs, feiten,
                        bestanden["SEC"].opgehaald_op.date().isoformat(), controle)
            voortgezet.toets_leases(rij, bewijs)
        else:
            voortgezet.toets_afstoting(rij, kas[rij["jaar"]], ankers)
        kostprijs.vul_aan(rij, kas[rij["jaar"]], ankers)
        if rij.get("resultaat") is None:
            reden = rij.setdefault("onzeker", {}).setdefault("resultaat", "Geen eenduidige operationele indeling.")
            rij.setdefault("onderbouwing", {})["resultaat"] = {"status": "onbekend", "reden": reden}
    kasopgaven(jaren, kas, ankers, segmentgegevens)
    kasbruggen(jaren, kas, ankers)
    winstbelasting.vul_aan(jaren, kas)
    zonder_leases = (leasetoelichting.vul_aan(jaren, kas, feiten, bestanden, dossiers(feiten))
                     if reeks["bron"] == "SEC" else ())
    afschrijvingen.vergelijkbaar(jaren, kas, toelichtingen, uitsplitsingen[None], zonder_leases)
    leasebetalingen.vul_aan(jaren, kas, toelichtingen, ankers)
    bevestig_indeling(jaren)
    bron = (herkomst.sec("ondernemingen", bestanden, kenmerken.cik) if reeks["bron"] == "SEC"
            else herkomst.esef("ondernemingen", vindplaatsen, pakketten, bestanden))
    aandeel = (per_aandeel.sec(feiten, bron.feiten, bestanden, bron) if reeks["bron"] == "SEC" else
               per_aandeel.esef(aandeelfeiten, toelichtingen[per_aandeel.TOELICHTING], bron, bestanden))
    if aandeel:
        aandeel["tussentijds"] = {
            **(tussentijds.sec(kenmerken, aandeel["winst"], feiten, bestanden, bron) if reeks["bron"] == "SEC"
               else tussentijds.esef(kenmerken, aandeel["winst"], vindplaatsen, bestanden)),
            "jaarbasis": tussentijds.jaarbasis(aandeel["winst"], None if reeks["bron"] == "SEC" else vindplaatsen)}
        if reeks["bron"] == "ESEF":
            aandeel["voor_esef"] = voor_esef.jaarverslagen(kenmerken, aandeel["verslagen"], vindplaatsen, bestanden)
    bewijzen = (aandeelhouders.sec(feiten, bron, bestanden, kenmerken.cik, bewijs) if reeks["bron"] == "SEC"
                else aandeelhouders.esef(uitsplitsingen, pakketten, bron))
    per_boekjaar = aandeelhouders.boekjaren(jaren, (aandeel or {}).get("boekjaren", ()), bewijzen)
    if aandeel:
        # Dit aantal is hierboven per boekjaar genormaliseerd; Prijs gebruikt hetzelfde gegeven met hetzelfde bewijs.
        gewogen = next((j["aantal"] for j in per_boekjaar if "aantal" in j and j["aantal"]["feit"]["eind"] == aandeel["winst"]["eind"]), None)
        aandeel = per_aandeel.met_gewogen_aantal(aandeel, gewogen, *((feiten, bron, bestanden) if reeks["bron"] == "SEC" else ()))
    # Ook een verslag dat voor de resultaatreeks niet telt, kan een balans of betaalde rente bewijzen.
    verslagen = {pub.referentie: verslag(pub) for pub in {*pakketten, *(pub for opgaven in kas.values() for pub, _ in opgaven)}}
    winstposten.vul_aan(jaren, verslagen)

    @cache
    def dividendverloop(pub, valuta):
        if pub in pakketten:
            return uitkering.verloop_esef([f for per_pub in uitsplitsingen.values() for f in per_pub.get(pub, ())], minderheden[pub], valuta)
        return uitkering.verloop_sec(bestanden, pub.referentie, kenmerken.cik, valuta)

    weerbaar = weerbaarheid.weerbaarheid(jaren, kas, verslagen, bron)
    return {**reeks, "jaren": herkomst.vul_aan(jaren, bron), "per_aandeel": aandeel, "reden": None, "weerbaarheid": weerbaar,
            "aandeelhouders": per_boekjaar, "uitkering": uitkering.uitkeringen(
                jaren, kas, ankers, uitsplitsingen[uitkering.AS], dividendverloop, bron)}
