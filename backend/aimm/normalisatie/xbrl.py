"""Geconsolideerde feiten uit ESEF en de controle van rekenrelaties."""

from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import NamedTuple

from ..boekjaren import MAX_BOEKJAREN
from . import grondslag, verslagvaluta
from .lezers import esef as lezer, identificatie as leverancier
from .lezers.xbrl import IFRS, boekjaar, jaarperiode
from .publicaties import laatste


class Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None
    ook_ongedateerd: bool = False


class Vindplaats(NamedTuple):
    """Waar de feiten van één ESEF-publicatie staan: viewer, rapportpakket en per feit id en bedrag."""
    viewer_url: str | None
    pakket: object
    namen: dict
    ids: dict            # het eerste feit per periode, valuta en begrip
    herhalingen: dict    # de volgende feiten onder dezelfde sleutel
    valuta: tuple = ()   # de valutakeuze per boekjaar dat het verslag in parallelle valuta's geeft


class Onbeslist(NamedTuple):
    """Staat in een feit op de plaats van de valuta: het verslag geeft het boekjaar in parallelle valuta's en de keuze staat niet vast."""
    reden: str


class _Gelezen(NamedTuple):
    """Eén verslag van de onderneming, zonder de tekstblokken die niemand vraagt."""
    publicatie: Publicatie
    viewer_url: str | None
    pakket: object
    namen: dict
    feiten: list


class GeenPakket(dict):
    """De rekenrelaties van een publicatie zonder bruikbaar rapportpakket: leeg, met de `reden`. Dat er geen relatie bekend is, bewijst
    niet dat de publicatie er geen heeft. Een regel die op relaties of verankeringen rust, toetst dit met `zonder_pakket`."""

    def __init__(self, reden):
        super().__init__()
        self.reden = reden


def zonder_pakket(staten):
    """Waarom de rekenrelaties en verankeringen van deze publicatie onbekend zijn, zonder punt; None als haar pakket gelezen is."""
    return staten.reden if isinstance(staten, GeenPakket) else None


def groepen(register):
    """De opgaven in het register per verslagperiode en pakket: hetzelfde pakket kan vaker zijn ingediend."""
    groepen = defaultdict(list)
    for p in lezer.register(register.inhoud):
        groepen[date.fromisoformat(p["period_end"]), p.get("sha256") or p.get("json_url")].append(p)
    return groepen


def onbereikbaar(bestanden, *, pakketten, onleesbaar=()):
    """De bestanden die de levering mist of waarvan zij een onleesbare versie heeft, voor zover de getoonde reeks erop kan rusten.
    `pakketten`: of ook het rapportpakket telt. `onleesbaar`: de publicaties waarvan de lezer het rapportpakket niet kon lezen.
    Een verslag van vóór het eerste getoonde boekjaar telt niet: het verslag over dat eerste jaar bevat zelf zijn beginbalans.
    `bekend_op` is de eerste dag waarop het register het bestand noemt."""
    per_pakket = groepen(bestanden["ESEF-register"])
    eerste = max((boekjaar(einde) for einde, _ in per_pakket), default=0) + 1 - MAX_BOEKJAREN
    uit = []
    for (einde, _), versies in per_pakket.items():
        for soort, veld in (("jaarverslag", "json_url"), ("rapportpakket", "package_url")):
            if soort == "rapportpakket" and not pakketten:
                continue
            stuk = soort == "rapportpakket" and any(p.get("fxo_id") in onleesbaar for p in versies)
            if boekjaar(einde) >= eerste and (stuk or not any(p.get(veld) in bestanden for p in versies)):
                eerst = min(versies, key=lambda p: lezer.opgave(p).date())
                uit.append({"soort": soort, "boekjaar": boekjaar(einde), "eind": einde.isoformat(),
                            "bekend_op": lezer.opgave(eerst).date().isoformat(), "bekend_soort": "publicatie" if eerst.get("published") else "register",
                            "landen": sorted({p["country"] for p in versies if p.get("country")}),
                            **({"onleesbaar": True} if stuk else {})})
                break  # zonder jaarverslag zegt het pakket niets extra
    return sorted(uit, key=lambda b: (b["eind"], b["soort"], b["landen"]), reverse=True)


def esef(bestanden, lei, publicaties, onderbouwing=None, *, per_rol=False, vindplaatsen=None, toelichtingen=None,
         per_aandeel=None, uitsplitsingen=None, gebruikt=None):
    """De feiten per verslag. `publicaties` krijgt van elk gelezen verslag het bewijs voor de grondslag;
    een verslag waarvan de taxonomie niet uitsluitend IFRS bewijst, levert geen feiten. `toelichtingen` krijgt
    per begrip dat er al in staat de tekstblokken over het verslagjaar: per publicatie (feit-id, taal, tekst).
    Is een verslag aantoonbaar vervangen door een later over hetzelfde boekjaar, dan levert alleen het latere feiten en bewijs.
    `per_aandeel` krijgt per publicatie de feiten in valuta per aandeel en in aandelen, ook met een uitsplitsing. Alleen hier staat ook
    een vervangen verslag: het toont wat al eerder bekend was.
    `uitsplitsingen` krijgt per as die er al in staat en per publicatie de feiten die alleen naar die as zijn uitgesplitst,
    en onder None die zonder uitsplitsing. Ook herhalingen van hetzelfde feit staan erin.
    `gebruikt` krijgt per publicatie elk begrip en elk lid in haar feiten, ook in een andere uitsplitsing.
    Geeft het verslag een jaarrekening in parallelle valuta's, dan komen alleen de feiten in de verslaggevingsvaluta verder
    (`verslagvaluta`). Staat die niet vast, dan komt er voor dat boekjaar één `Onbeslist` in de plaats."""
    bestand = bestanden["ESEF-register"]
    gelezen = [(einde, verslag) for (einde, _), versies in sorted(groepen(bestand).items(), key=lambda paar: paar[0][0], reverse=True)
               if (verslag := _lees(versies, bestanden, lei, einde, bestand.opgehaald_op.date(), publicaties, toelichtingen or {}))]
    per_einde = defaultdict(list)
    for einde, verslag in gelezen:
        per_einde[einde].append(verslag.publicatie)
    geldig = {pub for pubs in per_einde.values() for pub in laatste(pubs)}
    keuzes = verslagvaluta.keuzes({verslag.publicatie: (einde, verslag.feiten) for einde, verslag in gelezen},
                                  lambda: leverancier.groepsbedragen(bestanden["EODHD"].inhoud) if "EODHD" in bestanden else {}, geldig)
    for einde, verslag in gelezen:
        keuze, geldt = keuzes[verslag.publicatie], verslag.publicatie in geldig
        if per_aandeel is not None:
            # Een vervangen verslag levert geen bedrag. Dat zijn valuta openblijft, verbergt dus niet dat een bedrag er al in stond.
            grens = [k for k in keuze if geldt or k.valuta]
            per_aandeel[verslag.publicatie] = [f for f in verslag.feiten if (f.valuta_per_aandeel or f.in_aandelen) and verslagvaluta.telt(grens, f)]
        if gebruikt is not None:
            gebruikt[verslag.publicatie] = {naam for f in verslag.feiten for naam in (f.begrip, *f.uitsplitsing.values())}
        if geldt:
            yield einde, _feiten(verslag, einde, keuze, publicaties, onderbouwing, per_rol, vindplaatsen, toelichtingen or {}, uitsplitsingen or {})


def _lees(versies, bestanden, lei, einde_verslag, peildatum, publicaties, toelichtingen):
    # Het pakket onderbouwt afleidingen. Directe feiten blijven zelfstandig bruikbaar; wat op het pakket rust, houdt `GeenPakket` open.
    beschikbaar = [r for r in versies if r.get("json_url") in bestanden]
    bron = max(beschikbaar, key=lambda r: r.get("package_url") in bestanden, default=None)
    if bron is None:
        return None  # `onbereikbaar` meldt wat hierdoor ontbreekt
    # Een pakket met dezelfde hash onderbouwt de feiten ook als het via een andere indiening binnenkwam.
    rapport = next((bestanden[r["package_url"]] for r in (bron, *versies) if r.get("package_url") in bestanden), None)
    pad = bron["json_url"]
    verslag = lezer.Verslag(bestanden[pad].inhoud)
    # Hetzelfde pakket kan in meerdere landen zijn ingediend.
    gedateerd = [r for r in versies if r.get("published")]
    p = min(gedateerd or versies, key=lezer.opgave)
    datum = p.get("published") or None
    # Houd beschikbaarheid los van de gedateerde indieningen van hetzelfde pakket.
    bekend = min(map(lezer.opgave, versies), key=lambda tijd: tijd.date())
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum, len(gedateerd) < len(versies))
    if lezer.eigenaar(pad) != lei:
        raise ValueError("Het verslag hoort bij een andere onderneming.")
    feiten = [feit for feit in verslag.feiten if feit.lei == lei]
    if not feiten:
        raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")
    taxonomieen = {feit.taxonomie for feit in feiten} - {None}
    publicaties[publicatie.referentie] = grondslag.publicatie(
        "ESEF", publicatie.referentie, publicatie.bekend_op, boekjaar(einde_verslag), taxonomieen)
    if taxonomieen != {IFRS}:
        return None
    # Een verslag kan tientallen megabytes aan tekst bevatten; bewaar alleen wat iemand leest.
    feiten = [f for f in feiten if not f.tekstblok or f.begrip == verslagvaluta.PRESENTATIE or f.begrip in toelichtingen]
    # De viewer van de vermelde indiening zelf; hetzelfde pakket geeft dezelfde feit-id's.
    return _Gelezen(publicatie, p.get("viewer_url"), rapport, verslag.namen, feiten)


def _feiten(verslag, einde_verslag, keuzes, publicaties, onderbouwing, per_rol, vindplaatsen, toelichtingen, uitsplitsingen):
    publicatie, viewer_url, rapport, namen, feiten = verslag
    marges = defaultdict(dict)
    if onderbouwing is not None:
        try:
            staten, ankers = lezer.berekeningen(rapport, namen, per_rol) if rapport else (_geen_pakket(publicatie, "ontbreekt"), set())
        except ValueError:
            staten, ankers = _geen_pakket(publicatie, "is onleesbaar"), set()
            publicaties[publicatie.referentie]["pakket_onleesbaar"] = True
        onderbouwing[publicatie] = staten, ankers, marges
    ids, herhalingen = {}, defaultdict(list)
    if vindplaatsen is not None:
        vindplaatsen[publicatie.referentie] = Vindplaats(viewer_url, rapport, namen, ids, herhalingen, tuple(keuzes))
    for keuze in keuzes:
        if keuze.valuta is None:
            yield publicatie, keuze.start, keuze.eind, Onbeslist(keuze.reden), None, None
    for feit in feiten:
        if not verslagvaluta.telt(keuzes, feit):
            continue
        if feit.tekstblok:
            if feit.begrip in toelichtingen and feit.periode and feit.periode[1] == einde_verslag:
                toelichtingen[feit.begrip].setdefault(publicatie, []).append((feit.id, feit.taal, feit.waarde))
            continue
        if uitsplitsingen and len(feit.uitsplitsing) <= 1 and (as_ := next(iter(feit.uitsplitsing), None)) in uitsplitsingen:
            uitsplitsingen[as_].setdefault(publicatie, []).append(feit)
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if not feit.zonder_dimensies or feit.valuta is None or feit.periode is None:
            continue
        start, einde = feit.periode
        if einde > einde_verslag:
            continue
        tag, valuta = feit.begrip, feit.valuta
        if tag is None:
            continue
        sleutel = start, einde.isoformat(), valuta
        if onderbouwing is not None:
            periode = marges[sleutel]
            periode[tag] = min(feit.marge, periode.get(tag, feit.marge))
        # Het eerste feit in het verslag is de vindplaats. Een herhaling is dat alleen voor een bedrag dat het eerste niet noemt.
        plek = start, einde.isoformat(), valuta, tag
        if ids.setdefault(plek, (feit.id, feit.waarde)) != (feit.id, feit.waarde):
            herhalingen[plek].append((feit.id, feit.waarde))
        yield publicatie, start, einde.isoformat(), valuta, tag, feit.waarde


def _geen_pakket(pub, oorzaak):
    return GeenPakket(f"Het rapportpakket bij {verslagnaam(pub)} {oorzaak}")


def verslagnaam(pub):
    """Het verslag in gewone taal; het dossiernummer blijft bij de bronverwijzing."""
    if pub.verslagperiode:
        return f"het jaarverslag over {boekjaar(date.fromisoformat(pub.verslagperiode))}"
    return f"het SEC-verslag van {pub.gepubliceerd}" if pub.gepubliceerd else "een verslag zonder datum"


def bereik(takken, wortels):
    # Alleen van ouder naar kind. Een gedeelde post verbindt geen twee staten.
    gezien = set()
    stapel = list(wortels)
    while stapel:
        post = stapel.pop()
        if post not in gezien:
            gezien.add(post)
            stapel.extend(takken.get(post, ()))
    return gezien


def controleer_bedragen(staat, volgorde, posten, feiten):
    # Elke post komt maar één keer voor. Van onder naar boven blijft per
    # subtotaal precies het interval over dat alle onderliggende posten toelaten.
    intervallen = {}
    for tag in reversed(volgorde):
        waarde, marge = feiten.get(tag, (None, None))
        if waarde is None or marge is None or (tag in posten and posten[tag] != {waarde}):
            return f"Ontbrekend of tegenstrijdig XBRL-bedrag voor {tag}."
        laag, hoog = waarde - marge, waarde + marge
        if tag in staat:
            minimum = maximum = 0
            for deel, gewicht in staat[tag].items():
                links, rechts = intervallen[deel]
                if gewicht < 0:
                    links, rechts = rechts, links
                minimum += gewicht * links
                maximum += gewicht * rechts
            laag, hoog = max(laag, minimum), min(hoog, maximum)
            if laag > hoog:
                return f"{tag} en de onderliggende posten sluiten niet tegelijk aan binnen de bronprecisie."
        intervallen[tag] = laag, hoog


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
