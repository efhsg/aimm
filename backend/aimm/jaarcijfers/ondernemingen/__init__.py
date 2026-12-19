"""Normaliseer de jaarcijfers van een reguliere onderneming."""

import json
from functools import cache

from ..identificatie import sec_bron
from ..jaarreeks import jaarreeks
from ..sec_xbrl import herzieningen as sec_herzieningen, indiening, sec
from ..xbrl import esef
from . import voortgezet
from .balans import _BALANS, _balans, _kortlopend
from .bedrijfsresultaat import _RESULTATENREKENING, _jaar, _kosten
from .groepsstaat import _bedrag
from .herzieningen import _herziening, bevestig_indeling
from .kasposten import bruto_kasuitgaven
from .kasstroom import KAS_EN_WINST, kasopgave


def normaliseer(kenmerken, bestanden):
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    pakketten, inline = {}, {}
    if "ESEF-register" in bestanden and kenmerken.lei:
        leveringen = esef(bestanden, kenmerken.lei, pakketten, per_rol=True, inline=inline)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        feiten = sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})
        herzien = sec_herzieningen(feiten, bestanden, kenmerken.cik, reeks)
        leveringen = [(None, sec(feiten, herzien))]
        reeks.update(bron="SEC", grondslag="10-K en 8-K · US GAAP" if herzien else "10-K · US GAAP")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())

    segmenten, controle = {}, {}

    @cache
    def bewijs(nummer):
        segmenten[nummer] = {}
        return indiening(bestanden, nummer, kenmerken.cik, segmenten[nummer])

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

    kas = {}

    def kasgegevens(jaar, publicatie, sleutel, posten):
        if publicatie in pakketten:
            staten, _, marges = pakketten[publicatie]
            feiten = {t: (_bedrag(posten, [t]), m) for t, m in marges.get(sleutel, {}).items()}
        else:
            perioden, staten = bewijs(publicatie.referentie)
            feiten = perioden.get(sleutel, {})
        kas.setdefault(jaar, {})[publicatie, sleutel] = posten, staten, feiten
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
    def bruto_per_publicatie(publicatie):
        if publicatie.verslagperiode:
            return bruto_kasuitgaven(*inline[publicatie]) if publicatie in inline else {}
        return {k: v for k, v in segmenten[publicatie.referentie].items() if len(k) == 2}

    ankers = {p: relaties for p, (_, relaties, _) in pakketten.items()}
    for rij in jaren:
        if reeks["bron"] == "SEC":
            _herziening(rij, kas[rij["jaar"]], bewijs, feiten,
                        bestanden["SEC"].opgehaald_op.date().isoformat(), controle)
            voortgezet.toets_leases(rij, bewijs)
        else:
            voortgezet.toets_afstoting(rij, kas[rij["jaar"]])
        _kosten(rij, kas[rij["jaar"]])
        if any(f.keys() & KAS_EN_WINST for f, _, _ in kas[rij["jaar"]].values()):
            rij["kas"] = kasopgave(kas[rij["jaar"]], ankers, bruto_per_publicatie)
        if rij.get("resultaat") is None:
            reden = rij.setdefault("onzeker", {}).setdefault("resultaat", "Geen eenduidige operationele indeling.")
            rij.setdefault("onderbouwing", {})["resultaat"] = {"status": "onbekend", "reden": reden}
    bevestig_indeling(jaren)
    return {**reeks, "jaren": jaren, "reden": None}
