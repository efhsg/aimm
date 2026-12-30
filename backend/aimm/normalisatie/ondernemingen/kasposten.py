"""Gedeeld bewijs en gedeelde bewerkingen voor de kasopgave van één publicatie.

Wat alleen voor één presentatiewijze geldt, staat in haar strategie in `kas/strategieen/`. De strategieën importeren
deze module, nooit elkaar of de aanroeper `kasstroom`.
"""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import NamedTuple

from .. import koppeltabellen
from ..publicaties import actuele_opgaven
from ..xbrl import controleer_bedragen

# Per grondslag de totalen van het kasstroomoverzicht en de winst; True is IFRS.
KASSTROOM = {True: koppeltabellen.ifrs("ondernemingen")["kasstroom"],
             False: koppeltabellen.us_gaap("ondernemingen")["kasstroom"]}

# Bij een aflossing op leases die niet rechtstreeks is gemeld; elke uitkomst die erop rust neemt dit over.
UIT_TOELICHTING = "afgeleid uit toelichting"
_KAN_AANKOOP_ZIJN = "Een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten"
_GEEN_AANKOOP = "De publicatie meldt geen afzonderlijke aankoop van bedrijfsmiddelen"
_NIET_INGEDEELD = ("De publicatie laat niet zien welk deel van deze post een aankoop van bedrijfsmiddelen is. "
                   "Daarom telt zij niet mee")
_GEEN_POST, _ONGELDIG = "Geen afzonderlijke XBRL-post", "Tegenstrijdig of ongeldig bedrag"
# De redenen die uit de feiten alleen volgen.
UIT_FEITEN = {_GEEN_POST, _ONGELDIG}
_NIET_NEGATIEF = {"investeringen", "leases", "rente", "rente_ontvangen", "dividend_ontvangen"}
ONTVANGEN = {"rente_ontvangen": "ontvangen rente", "dividend_ontvangen": "ontvangen dividend"}

# Wat een post in de investeringskasstroom is. Een ontvangst is hier een ontvangst die niet is in te delen: zij valt
# alleen onder het algemene saldo, of is het positieve algemene saldo zelf.
AANKOOP, ANDERS, ONTVANGST, ONVERKLAARD, STRIJDIG = "aankoop", "anders", "ontvangst", "onverklaard", "strijdig"


def stromen(publicatie):
    """De koppeltabel met kastotalen en winst voor de grondslag van deze publicatie."""
    return KASSTROOM[bool(publicatie.verslagperiode)]


def alle_posten(publicatie, posten, feiten):
    """Companyfacts mist de eigen begrippen van een SEC-dossier; de bijlage van hetzelfde dossier bevat ze wel.

    Een al gemeld (ook tegenstrijdig) bedrag blijft staan.
    """
    return posten if publicatie.verslagperiode else {
        **posten, **{t: {w} for t, (w, _) in feiten.items() if t not in posten}}


class Winst(NamedTuple):
    """De groepswinst, of de belasting daarop, waarover alle actuele opgaven het eens zijn."""
    begrip: str
    opgaven: dict            # (publicatie, periode) -> gemelde bedragen
    actueel: list
    uitleg: str | None = None

    @property
    def periode(self):
        return self.actueel[0][1]

    @property
    def waarden(self):
        return self.opgaven[self.actueel[0]]

    @property
    def bevestigd(self):
        """Elke publicatie die voor dezelfde periode en valuta hetzelfde bedrag meldt."""
        return sorted({pub.referentie for (pub, periode), waarden in self.opgaven.items()
                       if periode == self.periode and waarden == self.waarden})


def eenduidige_winst(begrip, opgaven, naam="groepswinst"):
    """De winst, of met `naam` de winstbelasting, uit de actuele opgaven en None, of None en de reden waarom zij open blijft."""
    if not opgaven:
        return None, _GEEN_POST
    winst = Winst(begrip, opgaven, actuele_opgaven(opgaven))
    if any(k[1] != winst.periode or opgaven[k] != winst.waarden for k in winst.actueel):
        return None, f"Geen eenduidige {naam}, periode of valuta"
    if len(winst.waarden) != 1 or None in winst.waarden:
        return None, _ONGELDIG
    return winst, None


class Begrippen(NamedTuple):
    """De standaardbegrippen van één grondslag voor de investeringskasstroom."""
    aankopen: frozenset      # aankopen van bedrijfsmiddelen
    andere: frozenset        # aankopen van bedrijven of financiële beleggingen
    ontvangsten: frozenset
    saldo: str               # het algemene saldo van overige investeringskasstromen; telt niet mee en blokkeert niet


@dataclass
class Opgave:
    """Wat één publicatie over één periode meldt, en wat de strategie daaruit vastlegt."""
    posten: dict
    staten: dict
    feiten: dict
    ankers: object
    stromen: dict
    voortgezet: bool
    segmentfeiten: object    # begrip -> bedragen per segment, of None
    gemeld: set = field(default_factory=set)
    # De posten die al in de operationele kasstroom zitten en daarom als nul meetellen.
    verwerkt: set = field(default_factory=set)
    namen: dict = field(default_factory=dict)
    bedragen: dict = field(default_factory=dict)
    bronnen: dict = field(default_factory=dict)
    ontbreekt: dict = field(default_factory=dict)
    uitleg: dict = field(default_factory=dict)
    herkomst: dict = field(default_factory=dict)
    grenzen: dict = field(default_factory=dict)
    # Eén eigen aankooppost voor precies alle soorten bedrijfsmiddelen. Haar naam mag per publicatie verschillen.
    gecombineerd: bool = False
    # Bepaalt uit alle opgaven de groepswinst als geen enkele haar rechtstreeks meldt; zie `eenduidige_winst`.
    vervang_groepswinst: object = None

    def __post_init__(self):
        self.financiering = (self.kasstaat("financiering") or ({}, (), {}))[0]

    def kasstaat(self, soort, bruto=()):
        return kasstaat(self.posten, self.staten, self.feiten, self.stromen, soort, bruto, self.voortgezet)

    def neem(self, veld, *tags, verwerkt=False):
        if verwerkt:
            # Ook een ongeldig bedrag zit al in de operationele kasstroom.
            self.verwerkt.add(veld)
        if not all(t in self.posten for t in tags):
            self.ontbreekt[veld] = _GEEN_POST
            return
        self.gemeld.add(veld)
        waarden = [next(iter(self.posten[t])) if len(self.posten[t]) == 1 else None for t in tags]
        if any(v is None or (veld in _NIET_NEGATIEF and v < 0) for v in waarden):
            self.ontbreekt[veld] = _ONGELDIG
            return
        self.bronnen[veld] = {t: str(v) for t, v in zip(tags, waarden)}
        self.bedragen[veld] = "0" if verwerkt else str(sum(waarden))
        if verwerkt:
            self.uitleg[veld] = "Al betaald uit de operationele kasstroom."
            # Het feit verklaart de nul; het telt niet mee.
            self.herkomst[veld] = {"strategie": "al_in_operationele_kasstroom", "termen": [[t, 0] for t in tags]}
        elif len(tags) > 1:
            self.herkomst[veld] = {"strategie": "som_van_posten", "termen": [[t, 1] for t in tags]}

    def neem_eerste(self, veld, tags):
        """De eerste gemelde post in de volgorde van de tabel, anders de laatste als ontbrekend."""
        self.neem(veld, next((t for t in tags if t in self.posten), tags[-1]))


class Investeringen:
    """De investeringskasstroom van één opgave: de uitsplitsing en, na `deel_in`, de aankopen daarin."""

    def __init__(self, opgave, begrippen, materieel, immaterieel, bruto, kandidaten):
        self.opgave, self.begrippen, self.kandidaten = opgave, begrippen, kandidaten
        self.immaterieel = immaterieel
        # De aankopen die een volledig totaal minstens moet bevatten.
        self.vereist = [materieel, immaterieel] if immaterieel in opgave.posten else [materieel]
        self.delen, self.verantwoord, self.staat = opgave.kasstaat("investeringen", bruto) or (None, (), {})
        self.aankopen, self.onverklaard = None, []
        if kandidaten:
            opgave.gemeld.add("investeringen")
        if materieel in opgave.posten:
            opgave.gemeld.add("materieel")
            if (self.delen and self.delen.get(materieel) == -1 and next(iter(opgave.posten[materieel])) >= 0
                    and materieel in opgave.feiten):
                opgave.neem("materieel", materieel)

    def standaardsoort(self, tag, gewicht, waarde):
        """De soort volgens de koppeltabel, of None als alleen de strategie haar kan bepalen."""
        begrippen = self.begrippen
        if tag == begrippen.saldo:
            return ONTVANGST if gewicht * waarde > 0 else ANDERS
        if tag in begrippen.andere:
            return ANDERS
        if tag in self.kandidaten:
            return None if gewicht == -1 else STRIJDIG
        if tag in begrippen.ontvangsten:
            # Een negatieve ontvangst is per saldo een betaling.
            return STRIJDIG if gewicht != 1 else ONVERKLAARD if waarde < 0 else ANDERS

    def deel_in(self, soort):
        """Onderscheid aankopen, aantoonbaar andere kasstromen en onverklaarde posten met `soort(tag, gewicht, waarde)`.

        Elke post wordt beoordeeld, zodat de onverklaarde posten ook bij een open totaal en in elke volgorde
        vindbaar blijven. Een strijdige post laat de aankopen open.
        """
        opgave, ontvangsten = self.opgave, None
        if self.delen:
            per_soort = {}
            for tag, gewicht in self.delen.items():
                per_soort.setdefault(soort(tag, gewicht, next(iter(opgave.posten[tag]))), []).append(tag)
            self.aankopen = None if STRIJDIG in per_soort else per_soort.get(AANKOOP, [])
            self.onverklaard = per_soort.get(ONVERKLAARD, [])
            ontvangsten = {t: self.delen[t] for t in per_soort.get(ONTVANGST, ())}
        elif self.delen == {} and not opgave.voortgezet and self.immaterieel in opgave.posten:
            # Zonder investeringsstaat blijven twee rechtstreeks gerapporteerde standaardposten bruikbaar.
            self.aankopen = self.verantwoord = self.vereist
        _niet_in_te_delen(ontvangsten, opgave)

    def reden_open(self):
        """Waarom de aankopen samen geen volledig totaal zijn, of None."""
        if self.onverklaard and self.aankopen is not None:
            return _KAN_AANKOOP_ZIJN if self.aankopen else _GEEN_AANKOOP
        if not self.aankopen or not set(self.vereist).issubset(self.aankopen):
            return ("Investeringen voor voortgezette activiteiten niet bevestigd" if self.opgave.voortgezet
                    else "Niet alle investeringsuitgaven zijn eenduidig ingedeeld")
        if self._buiten():
            return "Onzeker of afzonderlijk gemelde investeringen al zijn inbegrepen"

    def _buiten(self):
        return {t for t in self.kandidaten.difference(self.verantwoord) if self.opgave.posten[t] != {0}}

    def neem(self, aankopen):
        """Leg de volledige aankopen vast."""
        opgave = self.opgave
        opgave.neem("investeringen", *aankopen)
        if self.begrippen.saldo in self.verantwoord and "investeringen" in opgave.bedragen:
            opgave.uitleg["investeringen"] = (opgave.uitleg.get("investeringen", "Alleen gerapporteerde aankopen.")
                                              + " Overige investeringskasstromen zijn niet meegeteld.")

    def houd_open(self, reden, materieel_bekend, ook=()):
        """Laat het totaal open met de reden, zo mogelijk met een ondergrens.

        `materieel_bekend`: de aankopen bevatten een herkenbare aankoop van materiële activa. `ook`: gemelde posten
        die daarnaast vindbaar blijven.
        """
        opgave, posten = self.opgave, self.opgave.posten
        opgave.ontbreekt["investeringen"] = reden
        geteld = ()
        if self.delen and self.aankopen:
            # De eenduidige aankopen staan vast. Wat daarnaast nog een aankoop kan zijn, maakt ze een ondergrens.
            onzeker = sorted({*self.onverklaard, *self._buiten()})
            bedragen = [next(iter(posten[t])) for t in self.aankopen]
            if onzeker and materieel_bekend and min(bedragen) >= 0:
                geteld = self.aankopen
                opgave.grenzen["investeringen"] = {"soort": "minstens", "bedrag": str(sum(bedragen)),
                                                   "posten": onzeker, "reden": reden}
        # Bewaar de bedragen voor de bronweergave zonder een onzeker totaal te vormen.
        # Ook de posten die het totaal onzeker maken, zonder ze af te trekken.
        bronnen = opgave.bronnen["investeringen"] = {
            t: str(next(iter(posten[t]))) for t in sorted({*self.kandidaten, *self.onverklaard, *ook})
            if len(posten[t]) == 1 and None not in posten[t]}
        opgave.herkomst["investeringen"] = _niet_opgeteld(bronnen, geteld, reden, self.begrippen.aankopen, opgave.ankers)


def vaste_aankoop(kas):
    """De volledige bruto aankopen of anders hun ondergrens, of None."""
    bedrag = kas["bedragen"].get("investeringen") or kas["grenzen"].get("investeringen", {}).get("bedrag")
    return None if bedrag is None else Decimal(bedrag)


def kasstaat(posten, staten, feiten, stromen, soort, bruto=(), voortgezet=False):
    """De uitsplitsing van een van de kasstromen, of None als haar opbouw niet vaststaat."""
    totaal, vervolg = stromen[soort], stromen[soort + "_voortgezet"]
    # Een apart subtotaal voor voortgezette activiteiten moet zelf de aftrekken dragen.
    if any(vervolg in staat for _, staat in staten.values()):
        if not voortgezet and posten.get(vervolg) != posten.get(totaal):
            return None
        totaal = vervolg
    elif voortgezet:
        return None
    return uitsplitsing(posten, staten, feiten, totaal, bruto)


def uitsplitsing(posten, staten, feiten, totaal, bruto):
    # Alleen de rekenrelaties van de publicatie tonen de uitsplitsing van een kastotaal.
    rollen = [staat for _, staat in staten.values() if totaal in staat]
    if not rollen and totaal not in posten:
        return {}, (), {}
    if not rollen:
        return None

    # Volg bij investeringen ook saldi die per saldo nul of positief zijn.
    # Controleer elke tak, maar tel onder een gerapporteerde bruto-aankoop
    # de specificatie niet opnieuw mee.
    staat, geordend, regels = {}, {}, {}
    stapel = [(totaal, 1, False)]
    while stapel:
        tag, teken, gedekt = stapel.pop()
        waarden = posten.get(tag, ())
        if tag in geordend or len(waarden) != 1 or None in waarden:
            # Ook een kring of twee routes naar dezelfde betaling zijn onzeker.
            return None
        geordend[tag] = feiten.get(tag, (next(iter(waarden)), 0))
        delen = None
        if bruto or tag == totaal:
            delen = rollen[0].get(tag)
            if any(rol.get(tag) != delen for rol in rollen[1:]):
                return None
            if not delen and tag not in bruto and any(tag in s for _, s in staten.values()):
                # Een losse specificatie in een andere rol hoort niet vanzelf bij deze staat.
                return None
        if not gedekt and (not delen or tag in bruto):
            regels[tag] = teken
        if delen:
            staat[tag] = delen
            for deel, gewicht in delen.items():
                if gewicht not in (-1, 1):
                    return None
                stapel.append((deel, teken * gewicht, gedekt or tag in bruto))

    if not controleer_bedragen(staat, geordend.keys(), posten, geordend):
        # Ook een specificatie onder een brutopost is al verantwoord.
        return regels, geordend.keys(), staat


def _niet_opgeteld(gemeld, geteld, reden, aankopen, ankers):
    """De herkomst bij een open bedrag of een ondergrens: wat telt en waarom de overige posten niet.

    Bij een open bedrag staan hier alleen standaardposten en eigen posten die de publicatie eraan verankert. Een
    andere post die het bedrag onzeker maakt, blijft als bronpost zonder teken vindbaar. Een ondergrens noemt elke
    post die niet is opgeteld.
    """
    niet = []
    for tag, waarde in gemeld.items():
        verankerd = tag in aankopen or any(tag in paar and not aankopen.isdisjoint(paar) for paar in ankers)
        if tag not in geteld and (geteld or verankerd):
            niet.append([tag, 0, {"waarde": waarde, "reden": reden if tag in aankopen and not geteld
                                  else _NIET_INGEDEELD}])
    return {**({"termen": [[t, 1] for t in geteld]} if geteld else {}), "niet_gebruikt": niet}


def _niet_in_te_delen(ontvangsten, opgave):
    """Ontvangsten die de indeling niet kan toewijzen. Ze tellen niet mee, maar begrenzen de conclusie."""
    veld = "overige_ontvangsten"
    if ontvangsten is None:
        opgave.ontbreekt[veld] = "De investeringskasstroom is niet eenduidig uitgesplitst"
        return
    waarden = {t: next(iter(opgave.posten[t])) for t in ontvangsten}
    opgave.bedragen[veld] = str(sum(w * waarden[t] for t, w in ontvangsten.items()))
    opgave.bronnen[veld] = {t: str(v) for t, v in waarden.items()}
    # Het gewicht is een XBRL-rekengewicht van ±1; als teken in de herkomst is het een int (JSON).
    opgave.herkomst[veld] = {"strategie": "niet_in_te_delen_ontvangsten",
                             "termen": [[t, int(w)] for t, w in ontvangsten.items()]}
