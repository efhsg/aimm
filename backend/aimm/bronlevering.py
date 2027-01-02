"""De centrale opvraag van financiële bronleveringen: onderdeel van de applicatie, los van de webserver.

Zonder webframework en zonder database, zodat zowel Verdienkracht (app.py) als de beheeropdracht voor
de gedeelde broncache (scripts/broncache.py) dezelfde beslissing over hergebruik of ophalen gebruiken.
"""

from dataclasses import dataclass
from datetime import UTC, datetime

from .brondata import Bronbestand, Levering
from .ophalen import BESCHRIJVING, haal_aanvulling, ongewijzigd
from .opslag import Leesfout, Vermelding, bewijs
from . import normalisatie


@dataclass(frozen=True)
class Bronlevering:
    """Wat `lever` deed: een levering hergebruikt, na identificatie gedeeld of opgehaald.

    `vervangt` noemt de sleutels die volgens deze opvraag dezelfde onderneming aanduiden als `sleutel`:
    de door `controleer_koppeling` geaccepteerde registratie en wat Normalisatie uit de identificatie
    bevestigt. Opslag legt ze bij publicatie vast."""
    soort: str
    sleutel: str | None
    levering: object
    opgevraagd: tuple[str, ...] = ()
    vervangt: tuple[str, ...] = ()


def bevestigingen(cache, *zoek):
    """Alle bevestigingen in de broncache voor `normalisatie.bevestigde_koppeling`: per levering haar bewijs, haar
    onderneming en de sleutels die haar eigen identificatie bevestigt. Een vastgelegde overgang waarvan het
    bewijs niet meer in de cache staat, telt daarna mee, zodat zij een strijdige koppeling blijft tegenhouden."""
    bewijzen, overgangen = [], []
    for bron, item, vervangt in cache.identificaties(*zoek):
        if not normalisatie.kan_bevestigen(item["onderneming"]):
            continue
        bevestigd = normalisatie.bevestigt(bron.levering(item))
        verwijzing = Vermelding(bron, None, item)
        bewijzen.append((verwijzing, item["onderneming"], bevestigd))
        overgangen.append((verwijzing, item["onderneming"], sorted(vervangt - set(bevestigd))))
    return [b for b in bewijzen + overgangen if b[2]]


def gekozen(vermeldingen):
    """De levering die telt als niemand eerder koos: de gegevensbasis van Normalisatie, niet vanzelf de nieuwste."""
    if len(vermeldingen) < 2:
        return next(iter(vermeldingen), None)
    keuze = normalisatie.gegevensbasis({i: normalisatie.normaliseer(v.cache.levering(v.item))
                                        for i, v in enumerate(vermeldingen)})
    return vermeldingen[keuze]


class Gedeeld:
    """De gedeelde broncache als opslag van `lever`, zonder database, voor de beheeropdracht op de host.

    Opslag bepaalt uit welke vindplaats te kiezen is; daarbinnen beslist `gekozen`. Alleen leveringen onder de
    huidige sleutel tellen, omdat de nieuwe lijst één levering per onderneming onder die sleutel noemt."""

    def __init__(self, cache, lijst, verwacht, lokaal=None):
        self.cache, self.zoek, self.registratie = cache, (lijst, verwacht, lokaal), None

    @staticmethod
    def _gekozen(vermeldingen):
        keuze = gekozen(vermeldingen)
        if keuze is not None:
            keuze.cache.controleer(keuze.item)
        return keuze

    def beschikbaar(self, isin, code):
        self.registratie, vermeldingen = self.cache.beschikbaar(isin, *self.zoek, alleen_huidig=True)
        return self.registratie, self._gekozen(vermeldingen)

    def onderneming(self, sleutel, vervangt):
        return self.cache.onderneming(sleutel, vervangt, *self.zoek)

    def eerdere(self, sleutels):
        return self.cache.eerdere(sleutels, *self.zoek)

    def laatste_indeling(self, isin, sleutels):
        """De levering waaruit Normalisatie de laatst bevestigde indeling kiest, of None."""
        leveringen = [cache.levering(item) for cache, item, _ in self.cache.identificaties(*self.zoek) if item["onderneming"] in sleutels]
        keuze = normalisatie.kies_indeling([{"id": i, "opgehaald_op": normalisatie.opgehaald_op(v.bestanden), "eigen": v.isin == isin,
                                             "indeling": normalisatie.indeling(v)} for i, v in enumerate(leveringen)])
        return keuze and leveringen[keuze["id"]]

    def lees(self, verwijzingen):
        return self.cache.lees(verwijzingen, self.zoek[2])

    def koersbegin(self, sleutels):
        return None  # de gedeelde cache kent geen koersen, dus ook geen grens

    def bevestigingen(self):
        return bevestigingen(self.cache, *self.zoek)

    @staticmethod
    def bevestiging(verwijzing):
        return verwijzing.cache.levering(verwijzing.item)

    @staticmethod
    def bewaar_isin(levering):
        return None  # alleen de database van de app bewaart bewijs zonder jaarstukken

    @staticmethod
    def bewaar_identificatie(sleutel, isin, code, bestanden, kenmerken, bevestiging, eigen):
        return None  # om dezelfde reden

    def deel(self, sleutel, code, kenmerken, identificatie):
        # Een levering voor alleen identificatie volstaat niet; alleen een volledige levering telt.
        return self._gekozen(self.cache.van(sleutel, *self.zoek, alleen_huidig=True))

    def bewaar_bestand(self, naam, bestand):
        return self.cache.bewaar_bestand(naam, bestand)

    def bewaar(self, sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging=None, identificatie=None):
        levering = {"onderneming": sleutel, "isin": isin, "code": code, "volledig": True,
                    "bestanden": [self.cache.bewaar_bestand(naam, b) for naam, b in bestanden.items()] + bijlagen}
        if bevestiging is not None:
            self.cache.neem_over(bevestiging)
            levering["bevestiging"] = bewijs(bevestiging.item)
        self.cache.registreer(levering, {self.registratie, *normalisatie.voorgangers(kenmerken)} - {None})
        return levering


def _bewaard(opslag, eerdere, bron, identificatie):
    """Wat Ophalen uit eerdere leveringen kan gebruiken, gelezen uit Opslag: Ophalen wijst aan, de applicatie laat Opslag lezen.
    Wat bevestigd ontbreekt, ontbreekt ook hier en levert de bron opnieuw. Een leesfout van Opslag gaat door."""
    lijst = BESCHRIJVING.get(bron)
    lijsten = {e[lijst]["sha256"]: e[lijst] for e in eerdere if lijst in e}
    beschreven = {digest: b.inhoud for digest, v in lijsten.items() if (b := opslag.lees([v]))}
    return {naam: bestand for naam, verwijzingen in ongewijzigd(bron, identificatie, eerdere, beschreven).items()
            if (bestand := opslag.lees(verwijzingen))}


def lever(opslag, isin, code, *, ververs=False):
    """De enige ingang voor het ophalen van financiële bronleveringen, voor één verzoek.

    Eerst vraagt zij Opslag wat beschikbaar is voor het verzoek en een bestaande registratie, ook bij
    verversen. Een lees- of koppelingsfout stopt daar, zonder opvraag. Een bruikbare levering wordt
    hergebruikt, behalve bij uitdrukkelijk verversen. Daarna volgen de identificatie en de controle
    van de koppeling. Zonder rekenmodel stopt zij met de reden. Heeft de onderneming al een bruikbare levering, dan deelt deze notering die.
    Alleen anders volgt de volledige levering. De aanroeper bepaalt met `opslag` waar zij staat:
    `beschikbaar(isin, code)`, `bevestigingen()`, `bevestiging(verwijzing)`, `onderneming(sleutel, vervangt)`,
    `eerdere(sleutels)`, `laatste_indeling(isin, sleutels)`, `koersbegin(sleutels)`, `lees(verwijzingen)`, `bewaar_identificatie(sleutel, isin, code, bestanden, kenmerken, bevestiging, eigen)`,
    `deel(sleutel, code, kenmerken, identificatie)`, `bewaar_bestand(naam, bestand)`, `cache.verzoeksloten()` en
    `bewaar(sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging, identificatie)`.

    Normalisatie kiest welke identificatiebron volgt. Koppelt EODHD precies dit ISIN aan de notering, dan legt `bewaar_isin(levering)` dat met
    de indeling vast, vóór elk ander register en elke koppelingstoets. Dat volstaat voor de indeling van dit aandeel en koppelt geen onderneming.
    Zodra de koppeling is getoetst, brengt `bewaar_identificatie` dat bewijs bij de onderneming. Wat daarna mislukt, laat haar staan voor de indeling.

    Bij het ophalen beslist de bron opnieuw wat geldt. Een verslag dat zij ongewijzigd noemt, leest Opslag uit een
    eerdere levering van de onderneming (`_bewaard`); Ophalen krijgt het mee en vraagt het niet op.
    Een bewaard labelbestand geldt alleen als de taxonomie zelf niet levert.
    Antwoordt een bron uit `normalisatie.MAG_ONTBREKEN` niet, dan gaat de opvraag door: de indeling en de regels van de AFM komen dan uit
    een eerdere levering van de onderneming, met hun eigen ophaaldatum.

    Na de jaarstukken volgt de zoekopdracht bij de SEC naar tussentijdse berichten en jaarverslagen van vóór ESEF, niet
    ouder dan de koersen kunnen gebruiken; een fout
    daarbij houdt de levering nooit tegen, een leesfout van Opslag wel.

    Normalisatie toetst een CIK aan alle eerdere bevestigingen in Opslag. Levert een notering alleen een CIK
    op waarbij eerder een LEI is bevestigd, dan verwijst de levering naar die bevestiging en volgt de
    publicatiekeuze dezelfde LEI.
    """
    registratie, bestaand = opslag.beschikbaar(isin, code)
    if bestaand is not None and not ververs:
        return Bronlevering("hergebruikt", registratie, bestaand)
    opgevraagd, bestanden, eigen = [], {}, None

    def haal(bron, identificatie, **hulp):
        """Haal de bestanden van deze bron bij de levering. False als zij niet antwoordt en mag ontbreken."""
        opgevraagd.append(bron)
        try:
            bestanden.update(haal_aanvulling(bron, identificatie, **hulp))
        except ValueError:
            if bron not in normalisatie.MAG_ONTBREKEN:
                raise
            return False
        return True

    try:
        while bronnen := normalisatie.identificatiebronnen(bestanden, isin, code, opgevraagd):
            if eigen is None and bestanden:
                los = Levering(normalisatie.onderneming(isin, []), isin, code, dict(bestanden))
                gevonden = normalisatie.indeling(los)
                eigen = opslag.bewaar_isin(los) if gevonden["isin"] and gevonden["bron"] else None
            for bron, identificatie in bronnen.items():
                haal(bron, identificatie)
        kenmerken = normalisatie.identiteit(bestanden, isin, code)
        bevestiging = normalisatie.bevestigde_koppeling(opslag.bevestigingen(), kenmerken)
        if bevestiging is not None:
            kenmerken = normalisatie.identiteit(bestanden, isin, code, opslag.bevestiging(bevestiging))
        sleutel = normalisatie.onderneming(isin, [kenmerken])
        normalisatie.controleer_koppeling(registratie, sleutel, kenmerken)
        vervangt = tuple(sorted(({registratie} | normalisatie.voorgangers(kenmerken)) - {None, sleutel}))
        # Dezelfde toets tegen wat Opslag al over deze onderneming weet, vóór elke verdere opvraag.
        normalisatie.controleer_koppeling(opslag.onderneming(sleutel, vervangt), sleutel, kenmerken)
        if normalisatie.zonder_groep(kenmerken):
            if (vorige := opslag.laatste_indeling(isin, {sleutel, *vervangt})) and (oud := normalisatie.eerdere_indeling(vorige.bestanden)):
                bestanden.update(oud)
                kenmerken = normalisatie.identiteit(bestanden, isin, code, bevestiging and opslag.bevestiging(bevestiging))
        vastgelegd = opslag.bewaar_identificatie(sleutel, isin, code, bestanden, kenmerken, bevestiging, eigen)
        if reden := normalisatie.zonder_jaarstukken(kenmerken):
            raise ValueError(reden)
        if not ververs and (gedeeld := opslag.deel(sleutel, code, kenmerken, vastgelegd)) is not None:
            return Bronlevering("gedeeld", sleutel, gedeeld, tuple(opgevraagd), vervangt)

        eerdere, sloten = opslag.eerdere({sleutel, *vervangt}), opslag.cache.verzoeksloten()
        # Elke bron eenmaal; Normalisatie kiest de volgende op grond van wat er al is.
        while bronnen := {b: i for b, i in normalisatie.aanvullende_bronnen(kenmerken, bestanden, isin).items()
                          if b not in opgevraagd}:
            for bron, identificatie in bronnen.items():
                if not haal(bron, identificatie, sloten=sloten):
                    bestanden.update(next(({bron: b} for e in eerdere if bron in e and (b := opslag.lees([e[bron]]))), {}))
        # Sla elk rapport op zodra het binnenkomt en bewaar alleen de verwijzingen voor de levering.
        bijlagen = []
        for bron, identificatie in normalisatie.bijlagen(kenmerken, bestanden).items():
            opgevraagd.append(bron)
            for naam, bestand in haal_aanvulling(bron, identificatie, _bewaard(opslag, eerdere, bron, identificatie), sloten):
                bijlagen.append(opslag.bewaar_bestand(naam, bestand))
        sinds = opslag.koersbegin({sleutel, *vervangt})
        try:
            while bronnen := {b: i for b, i in normalisatie.sec_bronnen(kenmerken, bestanden, opgevraagd, sinds).items()
                              if b not in opgevraagd}:
                for bron, identificatie in bronnen.items():
                    opgevraagd.append(bron)
                    bestanden.update(haal_aanvulling(bron, identificatie, _bewaard(opslag, eerdere, bron, identificatie)))
        except Leesfout:
            raise  # een bewaard bericht dat niet te lezen is, is niet hetzelfde als geen bericht
        except (AttributeError, KeyError, TypeError, ValueError) as fout:
            # Zonder deze berichten en oudere jaarverslagen blijven de jaarcijfers staan; de levering bewaart waarom ze ontbreken.
            reden = str(fout) if type(fout) is ValueError else "De SEC gaf een onleesbaar antwoord."
            bestanden[normalisatie.SEC_ZOEKFOUT] = Bronbestand(datetime.now(UTC), reden.encode())
        levering = opslag.bewaar(sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging, vastgelegd)
    except Exception as fout:
        # Ook bij een onderbreking blijft zichtbaar welke bronnen al zijn opgevraagd.
        fout.add_note(f"Opgevraagd: {', '.join(opgevraagd) or 'geen'}.")
        raise
    return Bronlevering("opgehaald", sleutel, levering, tuple(opgevraagd), vervangt)
