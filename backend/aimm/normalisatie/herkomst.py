"""De herkomst van elk bedrag in de jaarcijfers: de regel, de feiten en hun vindplaats.

De modelcode legt bij een bedrag alleen vast wat zij al besliste: de publicatie, de begrippen
met hun teken en zo nodig de strategie. Deze module vult dat aan met de tabelregel, het bewijs
voor een eigen begrip en per feit naam, id, periode, bedrag en link. Bedragen wijzigen niet.
Alles staat onder de sleutel `herkomst`.
"""

from functools import cache

from . import koppeltabellen
from .identificatie import sec_bron
from .lezers import esef as esef_lezer, sec as sec_lezer
from .lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel

_STANDAARD = {IFRS, US_GAAP, SRT}


class _Bron:
    """De vindplaatsen van de feiten in één levering."""

    tabel = ""

    def __init__(self, groep, onderbouwing=None):
        self.groep = groep
        # Per publicatie de rekenrelaties en de verankering, als de levering die bevat.
        self.onderbouwing = onderbouwing or {}

    def regel(self, tag):
        return koppeltabellen.regel(self.tabel, self.groep, tag)

    def bewijs(self, referentie, tag):
        """Voor een eigen begrip: de ankers en rekenrelaties uit de publicatie zelf."""
        if voorvoegsel(tag) in _STANDAARD:
            return None
        staten, ankers = self.onderbouwing.get(referentie, ((), ()))
        relaties = sorted({(tag, totaal, str(delen[tag])) for staat in staten for totaal, delen in staat.items()
                           if tag in delen})
        return {"ankers": sorted([a, b] for a, b in ankers if tag in (a, b)),
                "rekenrelaties": [list(r) for r in relaties]}


class _Esef(_Bron):
    tabel = "ifrs.json"

    def __init__(self, groep, vindplaatsen, onderbouwing=None):
        super().__init__(groep, onderbouwing)
        self.vindplaatsen = vindplaatsen

    @cache
    def _namen(self, referentie):
        plaats = self.vindplaatsen.get(referentie)
        return esef_lezer.labels(plaats.pakket, plaats.namen) if plaats and plaats.pakket else {}

    def naam(self, referentie, tag):
        return self._namen(referentie).get(tag)

    def feit(self, referentie, start, eind, valuta, tag):
        """Id, gerapporteerd bedrag, link en zo nodig de reden zonder (volledige) link."""
        plaats = self.vindplaatsen.get(referentie)
        if plaats is None:
            return None, None, None, "De publicatie ontbreekt in de opgeslagen levering."
        id, waarde = plaats.ids.get((start or "", eind, valuta, tag), (None, None))
        if not plaats.viewer_url:
            return id, waarde, None, "Het ESEF-register noemt geen viewer voor deze publicatie."
        reden = None if id else "Het feit heeft geen id. De viewer opent zonder selectie."
        return id, waarde, esef_lezer.viewer(plaats.viewer_url, id), reden


class _Sec(_Bron):
    tabel = "us-gaap.json"

    def __init__(self, groep, bestanden, cik):
        super().__init__(groep)
        feiten = sec_bron(bestanden["SEC"], cik)["facts"].get("us-gaap", {})
        self.cik = cik
        self.namen = sec_lezer.labels(feiten)
        self.documenten = {}
        if "SEC-indieningen" in bestanden:
            try:
                self.documenten = sec_lezer.hoofddocumenten(bestanden["SEC-indieningen"].inhoud)
            except (KeyError, TypeError, ValueError):
                self.documenten = {}

    def naam(self, referentie, tag):
        return self.namen.get(tag)

    def feit(self, referentie, start, eind, valuta, tag):
        document, inline = self.documenten.get(referentie, (None, False))
        reden = None if document else (
            "De opgeslagen levering noemt het hoofddocument niet. De link opent de indexpagina van de indiening.")
        return None, None, sec_lezer.link(self.cik, referentie, document, inline), reden


def esef(groep, vindplaatsen, onderbouwing=None):
    """De bron van een ESEF-levering. `onderbouwing`: per publicatie (staten, ankers, …)."""
    relaties = {}
    for publicatie, (staten, ankers, *_) in (onderbouwing or {}).items():
        lijst = staten.values() if isinstance(staten, dict) else staten
        relaties[publicatie.referentie] = ([s[1] if isinstance(s, tuple) else s for s in lijst], ankers)
    return _Esef(groep, vindplaatsen, relaties)


def sec(groep, bestanden, cik):
    return _Sec(groep, bestanden, cik)


def _feit(bron, referentie, publicatie, periode, tag, teken, bedrag):
    start, eind, valuta = periode
    id, waarde, link, reden = bron.feit(referentie, start, eind, valuta, tag)
    gepubliceerd, bekend_op = publicatie or (None, None)
    feit = {"begrip": tag, "naam": bron.naam(referentie, tag), "id": id, "start": start or None, "eind": eind,
            "valuta": valuta, "waarde": str(bedrag if waarde is None else waarde), "teken": teken,
            "referentie": referentie, "publicatie": gepubliceerd, "bekend_op": bekend_op,
            "link": link, "link_reden": reden}
    if regel := bron.regel(tag):
        feit["regel"] = regel
    elif (bewijs := bron.bewijs(referentie, tag)) is not None:
        feit["bewijs"] = bewijs
    return feit


def _bedrag(bron, ruw, referentie, publicatie, periode, bevestigd=(), reden=None):
    """Zet de vastgelegde keuze om in de herkomst van één bedrag."""
    if reden is not None:
        return {"reden": reden, "feiten": []}
    termen = ruw.get("termen") or []
    waarden = ruw.get("waarden", {})
    return {
        "strategie": ruw.get("strategie"),
        "feiten": [_feit(bron, referentie, publicatie, periode, tag, teken, waarden.get(tag))
                   for tag, teken in termen],
        "bevestigd": sorted(set(bevestigd) - {referentie}),
    }


def _termen(tags, bedragen, enkel=None):
    """Begrippen die elk hetzelfde bedrag melden, of één begrip met zijn bedrag."""
    if not tags:
        return {}
    if isinstance(tags, dict):
        return {"termen": [[t, 1] for t in tags], "waarden": dict(tags)}
    teken = 1 if len(tags) == 1 else None
    return {"termen": [[t, teken] for t in tags], "waarden": {t: bedragen.get(t, enkel) for t in tags}}


def _stand(bron, stand, gezien, bevestigd=()):
    """De herkomst van de standen op een balansdatum: per AIMM-begrip en per bronpost."""
    if not isinstance(stand, dict) or id(stand) in gezien:
        return
    gezien.add(id(stand))
    ruw = stand.pop("herkomst", {})
    referentie = stand.get("referentie")
    if not stand.get("bronposten") or not stand.get("valuta") or referentie not in bron.bekend:
        return
    periode = None, stand["datum"], stand["valuta"]
    publicatie = bron.bekend[referentie]
    posten = stand["bronposten"]
    herkomst = {veld: _bedrag(bron, {**r, "waarden": {**posten, **r.get("waarden", {})}}, referentie, publicatie,
                              periode, bevestigd) for veld, r in ruw.items()}
    for tag, waarde in posten.items():
        herkomst.setdefault(tag, _bedrag(bron, {"termen": [[tag, 1]], "waarden": {tag: waarde}},
                                         referentie, publicatie, periode))
    stand["herkomst"] = herkomst


def _kas(bron, kas):
    ruw = kas.pop("herkomst", {})
    herkomst = {}
    for veld, posten in kas.get("bronnen", {}).items():
        if not posten:
            continue
        r = ruw.get(veld, {})
        winst = veld == "groepswinst" and kas.get("winstbron")
        bronrij = winst or kas
        referentie = r.get("referentie") or kas["referentie"]
        periode = bronrij["start"], bronrij["datum"], bronrij["valuta"]
        herkomst[veld] = _bedrag(bron, _termen(posten, {}), referentie, bron.bekend.get(referentie), periode)
    for veld, reden in kas.get("ontbreekt", {}).items():
        herkomst.setdefault(veld, {"reden": reden, "feiten": []})
    kas["herkomst"] = herkomst


def _rij(bron, rij):
    ruw = rij.pop("herkomst", {})
    herkomst = {}
    for veld, tags in rij.get("bronposten", {}).items():
        r = ruw.get(veld, {})
        referentie = r.get("referentie") or rij["referentie"]
        p = rij.get("perioden", {}).get(veld, rij)
        if "datum" not in p:
            continue
        standaard = _termen(tags, rij.get("onderbouwing", {}).get(veld, {}).get("posten", {}), rij.get(veld))
        keuze = {**standaard, **r, "waarden": {**standaard.get("waarden", {}), **r.get("waarden", {})}}
        herkomst[veld] = _bedrag(bron, keuze, referentie, bron.bekend.get(referentie),
                                 (p.get("start"), p["datum"], p.get("valuta")), rij.get("bronnen", {}).get(veld, ()))
    for veld, reden in rij.get("onzeker", {}).items():
        if rij.get(veld) is None:
            herkomst[veld] = {"reden": reden, "feiten": []}
    if herkomst:
        rij["herkomst"] = herkomst


def _publicaties(jaren):
    """Per referentie de publicatiedatum (of None) en de datum waarop de publicatie bekend was."""
    bekend = {}

    def neem(deel):
        if isinstance(deel, dict) and deel.get("referentie") and deel.get("bekend_op"):
            bekend.setdefault(deel["referentie"], (deel.get("publicatie"), deel["bekend_op"]))

    for rij in jaren:
        for opgave in rij.get("opgaven", ()):
            neem(opgave)
            for kant in ("begin", "eind"):
                neem(opgave.get(kant))
        for kant in ("begin", "eind"):
            for stand in (rij.get(kant) or {}).get("opgaven", ()):
                neem(stand)
    return bekend


def vul_aan(jaren, bron):
    """Leg bij elk bedrag van de jaarreeks de herkomst vast."""
    bron.bekend = _publicaties(jaren)
    gezien = set()
    for rij in jaren:
        # Een bedrag noemt alleen de publicatie waaruit het komt; de opgaven zelf krijgen geen herkomst.
        for opgave in rij.get("opgaven", ()):
            opgave.pop("herkomst", None)
        _rij(bron, rij)
        for deel in (rij, rij.get("batenbasis") or {}):
            for kant in ("begin", "eind"):
                stand = deel.get(kant) or {}
                _stand(bron, stand, gezien, deel.get("bronnen", {}).get(kant, ()))
                for s in stand.get("opgaven", ()):
                    _stand(bron, s, gezien)
        if rij.get("kas"):
            _kas(bron, rij["kas"])
    # Een stand die alleen in een opgave voorkomt, wordt niet getoond en houdt geen tussenstap.
    for rij in jaren:
        for opgave in rij.get("opgaven", ()):
            for kant in ("begin", "eind"):
                stand = opgave.get(kant)
                if isinstance(stand, dict) and id(stand) not in gezien:
                    stand.pop("herkomst", None)
    return jaren
