"""Wat de strategieën voor het bedrijfsresultaat delen: begrippen, invoer, beslissingen en hulpregels.

De strategieën in `strategieen/` importeren alleen deze module, nooit elkaar of de aanroeper.
"""

from collections import Counter
from dataclasses import dataclass, field, replace

from .. import koppeltabellen
from ..gedeeld import VOOR_BELASTING as _VOOR, VOOR_BELASTING_OUD as _VOOR_OUD  # noqa: F401 - voor de strategieën
from ..lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel
from ..xbrl import bereik, controleer_bedragen

_IFRS = koppeltabellen.ifrs("ondernemingen")
_US = koppeltabellen.us_gaap("ondernemingen")

# De standaardbegrippen in de volgorde van de tabellen: eerst IFRS, dan US GAAP.
_OMZET_US = tuple(_US["omzet"])
_OMZET = (*_IFRS["omzet"], *_OMZET_US)
_RESULTAAT = (_IFRS["bedrijfsresultaat"], _US["bedrijfsresultaat"])
_KOSTPRIJS_US = tuple(_US["kostprijs"])
_GOEDEREN = _US["goederenomzet"]
_GOEDERENKOSTEN = _US["goederenkostprijs"]
_KOSTPRIJS = (*_IFRS["kostprijs"], *_KOSTPRIJS_US)
_BRUTO = _US["brutowinst"]
_BRUTO_IFRS = _IFRS["brutowinst"]
_KOSTENPOSTEN = {*_KOSTPRIJS, _BRUTO, _BRUTO_IFRS}
_INCLUSIEF = _US["omzet_inclusief_belasting"]
_JAARPOSTEN = {*_OMZET, *_RESULTAAT, _INCLUSIEF}
_RESULTATENREKENING = _JAARPOSTEN | {_BRUTO, _US["nettowinst"], _BRUTO_IFRS}
# Een afgedragen belasting die de omzet kan bevatten: de accijns als standaardbegrip, of een post
# die aan de algemene belastinglast of aan zo'n accijns is verankerd.
_ACCIJNZEN = set(_US["accijnzen"])
_BELASTINGEN = {_IFRS["overige_belastingen"], *_ACCIJNZEN}

_LASTEN = _US["bedrijfslasten"]
_KOSTEN = _US["kosten_en_lasten"]
_OVERIG = _US["overige_baten_en_lasten"]
_ROUTE = (_BRUTO, _LASTEN, _VOOR, _OVERIG)

_WINST = {*_US["winsttotalen"], *_IFRS["winsttotalen"]}

# De operationele grens volgens de koppeltabellen: standaardbegrippen binnen en buiten het bedrijfsresultaat.
_OPERATIONEEL = {*_IFRS["grens"]["binnen"], *_US["grens"]["binnen"]}
_NIET_OPERATIONEEL = {*_IFRS["grens"]["buiten"], *_US["grens"]["buiten"]}

_OMZET_IFRS, = _IFRS["omzet"]
_LASTEN_IFRS = _IFRS["bedrijfslasten"]
_RENTE = _IFRS["rentelasten"]
_VOOR_IFRS = _IFRS["voor_belasting"]
_CONTRACT = _IFRS["contractomzet"]
_NETTO = _IFRS["nettowinst"]
# Alle begrippen die (een deel van) de omzet aanduiden.
_OMZETBEGRIPPEN = {*_OMZET, _CONTRACT, _GOEDEREN, _INCLUSIEF}
# Per grondslag: de winst vóór belasting, het lastentotaal, de lasten erin die buiten het
# bedrijfsresultaat vallen en de erkende bedrijfskosten.
_LASTEN_MET_RENTE = tuple({k: set(v) if isinstance(v, list) else v for k, v in g.items()}
                          for g in (_IFRS["lasten_met_rente"], _US["lasten_met_rente"]))
_BREED = _US["omzet_totaal"]  # breed totaal: omzet en mogelijk overige baten
_STANDAARD = {IFRS, US_GAAP, SRT}


# ---------------------------------------------------------------- invoer en beslissingen


@dataclass(frozen=True)
class Rol:
    """Een rekenrol met de relaties die volgens de groepsstaat bij de groepsrekening horen."""
    naam: str
    pre: dict  # de presentatie van de groepsrekening
    cal: dict  # de rekenrelaties van de groepsrekening
    berekening: dict  # alle rekenrelaties van de rol, inclusief de opbouw van de nettowinst
    regels: frozenset  # de posten die de groepsrekening presenteert of optelt


@dataclass(frozen=True)
class Invoer:
    """Wat iedere strategie over één periode van één publicatie krijgt."""
    posten: dict
    feiten: dict
    staten: dict  # de rekenrollen zoals gepubliceerd
    ankers: frozenset
    tags: tuple  # de gerapporteerde standaardbegrippen voor het bedrijfsresultaat
    rollen: tuple  # alleen rollen met groepsrelaties, in publicatievolgorde
    segment: bool  # een rol toont het bedrijfsresultaat per segment
    baten: object = None  # de netto-omzet volgens de staat met totale baten en lasten (Batenstaat), of None

    @property
    def aanwezig(self):
        return self.posten.keys() | self.feiten.keys()


@dataclass(frozen=True)
class NietVanToepassing:
    """De presentatie past niet bij de strategie. De aanroeper probeert de volgende."""
    groepsrekening: bool = False  # er was wel een kandidaat-groepsrekening, voor de slotreden


@dataclass(frozen=True)
class Vastgesteld:
    """Het gerapporteerde of afgeleide bedrag met onderbouwing; de aanroeper stopt."""
    bedrag: object
    onderbouwing: dict
    herkomst: dict | None = None  # bij een afleiding: strategie, termen en tegenproef
    omzet: frozenset = field(default_factory=frozenset)  # omzetbegrippen die de afleiding als volledige omzet bevestigt
    gemeld = True


@dataclass(frozen=True)
class Onzeker:
    """Het bedrag blijft open met deze reden; de aanroeper stopt."""
    reden: str
    gemeld: bool = True
    bedrag = None
    herkomst = None
    omzet = frozenset()

    @property
    def onderbouwing(self):
        return {"status": "onbekend", "reden": self.reden}


def termen(paren):
    return [[t, int(w)] for t, w in paren]


def afgeleid(invoer, rol, bedrag, onderbouwing, strategie, berekening, tegenproef, uitsplitsing=False):
    """Een afgeleid bedrag met de termen van de berekening en van de tegenproef.

    Een groepsstaat waarin de brutowinst precies goederenomzet min goederenkostprijs is, bevestigt
    goederenomzet als volledige omzet. Een dubbele berekening tot de nettowinst bevestigt de contractomzet.
    Begint een sluitende uitsplitsing bij het brede omzetbegrip, zonder herkende niet-operationele baten daarin,
    dan is dat de omzet.
    """
    omzet = set()
    if _GOEDEREN in invoer.posten and invoer.staten[rol][1].get(_BRUTO) == {_GOEDEREN: 1, _GOEDERENKOSTEN: -1}:
        omzet.add(_GOEDEREN)
    if uitsplitsing and _CONTRACT in invoer.posten and _NETTO in invoer.feiten:
        omzet.add(_CONTRACT)
    if uitsplitsing and dict(berekening).get(_BREED) == 1:
        omzet.add(_BREED)
    herkomst = {"strategie": strategie, "termen": termen(berekening),
                "tegenproef": {"uitkomst": onderbouwing["controle"], "termen": termen(tegenproef)}}
    return Vastgesteld(bedrag, onderbouwing, herkomst, frozenset(omzet))


# ---------------------------------------------------------------- gedeelde hulpregels


def _verankerd(post, begrippen, ankers):
    """Het standaardbegrip zelf, of een post die volgens de ESEF-verankering eraan is gekoppeld."""
    return post in begrippen or any(a in begrippen and post == b or b in begrippen and post == a for a, b in ankers)


def _raakt_buiten(post, ankers=()):
    """Een standaardbegrip buiten het bedrijfsresultaat, of een post die in de verankering daaraan raakt."""
    return _verankerd(post, _NIET_OPERATIONEEL, ankers)


@dataclass(frozen=True)
class Batenstaat:
    """De groepsstaat met winst vóór belasting = totale baten − totale lasten.

    De netto-omzet volgt alleen uit de batenkant, onafhankelijk van iedere kostensoort: `omzet` is de
    bewezen omzetpost, `reden` het tegenbewijs, `uitkomst` de definitieve omzetkeuze (bedrag, begrippen,
    reden), inclusief de controle op belastingen. Afleiding, marge en omloop gebruiken die ene uitkomst;
    een afgewezen omzet krijgt geen tweede schatting. `opzet` noemt waarom de staat zelf niet eenduidig is.
    """
    rol: object = None
    grondslag: dict = field(default_factory=dict)
    voor: str = ""
    totaal: str = ""
    omzet: str | None = None
    overig: dict = field(default_factory=dict)
    reden: str | None = None  # zonder slotpunt, zoals de andere omzetredenen
    opzet: str | None = None
    uitkomst: tuple | None = None
    kandidaat: str | None = None  # de enige onafhankelijke omzetpost die de staat toont, zonder bewezen uitsplitsing


def _kan_omzet_zijn(post, ankers):
    """Een post naast de netto-omzet die zelf omzet kan zijn: een omzetbegrip, een eigen post die de
    ESEF-verankering aan een omzetbegrip koppelt, of een standaardbegrip dat de koppeltabellen niet buiten
    de omzet plaatsen. De aard van een uitgesloten eigen post hoeft verder niet bekend te zijn."""
    if post in _OMZETBEGRIPPEN or any((o, post) in ankers for o in _OMZETBEGRIPPEN):
        return True
    return voorvoegsel(post) in _STANDAARD and post not in (_OPERATIONEEL | _NIET_OPERATIONEEL)


def omzetposten(rol, posten, feiten, ankers):
    """Bewezen omzetposten in de groepsstaat en per bewezen onderdeel de post waarin het valt.

    Bewezen is een smal omzetbegrip, of een getoonde post die omzet kan zijn en volgens de rekenrelaties binnen
    de bronprecisie optelt uit delen met ten minste één omzetbegrip. Zo'n sluitende optelling maakt haar directe delen
    ondergeschikt, ook eigen posten; een onderdeel is zelf geen bewezen totaal. Winst vóór belasting, andere
    winsttotalen en het brede totaal zijn geen omzetpost.
    """
    staat = rol.berekening
    geen = {*_WINST, _BREED, *(v for g in _LASTEN_MET_RENTE for v in g["voor_belasting"])}
    getoond = {t for rij in rol.pre.values() for t, _, _ in rij if t in feiten and t not in geen}

    def sluit(t):
        delen = staat.get(t)
        return bool(delen) and set(delen.values()) == {1} and not controleer_bedragen(
            {t: delen}, [t, *delen], posten, feiten)

    bewezen = {t for t in getoond if t in _OMZETBEGRIPPEN
               or (_kan_omzet_zijn(t, ankers) and sluit(t) and not _OMZETBEGRIPPEN.isdisjoint(staat[t]))}
    onderdelen = {d: t for t in sorted(bewezen) if sluit(t) for d in staat[t]}
    return bewezen - onderdelen.keys(), onderdelen


def extra_omzet(rol, totaal, posten, feiten, ankers):
    """De onafhankelijke posten vóór `totaal` in de presentatie die omzet kunnen zijn, met de bewezen posten en onderdelen.

    Alleen de batenregels vóór het totaal tellen; een bewezen onderdeel is geen extra omzet.
    """
    bewezen, onderdelen = omzetposten(rol, posten, feiten, ankers)
    getoond = sorted({t for t in _presentatieregels(rol.pre, None, totaal)
                      if t != totaal and t in feiten and _kan_omzet_zijn(t, ankers)} - onderdelen.keys())
    return getoond, bewezen, onderdelen


def batenstaat(rollen, ankers, posten=None, feiten=None):
    """De Batenstaat van deze periode, of None als de groepsrekening deze presentatie niet heeft.

    Het batentotaal vóór alle lasten bewijst zelf geen netto-omzet, ook niet als een uitsplitsing ontbreekt.
    Alleen het begrip of de uitsplitsing kan dat: een smal omzetbegrip als totaal is omzet, ongeacht zijn
    delen; anders moet de uitsplitsing de netto-omzet aanwijzen. Zonder omzet en zonder `reden` stelt de
    staat de omzet niet vast; de gewone keuze geldt dan, zonder het batentotaal.
    """
    # Alleen de vorm van de staat telt (winst vóór belasting = totale baten − totale lasten),
    # niet welke kostensoorten de lasten bevatten.
    kandidaten = [(r, g, voor, totaal) for r in rollen for g in _LASTEN_MET_RENTE for voor in g["voor_belasting"]
                  for totaal in r.cal.get(voor, {}) if totaal != g["lasten"] and r.cal[voor] == {totaal: 1, g["lasten"]: -1}]
    if not kandidaten:
        return None
    if len(kandidaten) != 1:
        return Batenstaat(opzet="Geen eenduidige rekenstaat voor winst vóór belasting.")
    (r, g, voor, totaal), = kandidaten
    staat = r.berekening
    basis = Batenstaat(r, g, voor, totaal)
    if totaal in _OMZETBEGRIPPEN - {_BREED}:
        return replace(basis, omzet=totaal)
    delen = staat.get(totaal, {})
    omzet = [t for t in delen if t in _OMZETBEGRIPPEN]
    # Alleen een sluitende uitsplitsing in uitsluitend omzetposten bewijst het totaal als omzet. Sluit ze niet,
    # dan gelden de gewone toetsen op de omzetposten, inclusief het tegenbewijs van meerdere omzetposten.
    if (delen and len(omzet) == len(delen) and set(delen.values()) == {1}
            and not controleer_bedragen({totaal: delen}, [totaal, *delen], posten or {}, feiten or {})):
        return replace(basis, omzet=totaal)
    # Tegenbewijs uit dezelfde groepsstaat, vóór iedere terugval: toont ze onder de baten meer dan één post
    # met een bedrag die omzet kan zijn, dan staat niet vast welke de volledige netto-omzet is.
    # Alleen onafhankelijke posten tellen: een onderdeel van een sluitende uitsplitsing van een andere
    # omzetpost (bestaande rekenrelaties) zit aantoonbaar in die post en is geen extra omzet.
    feiten = feiten or {}
    getoond, bewezen, onderdelen = extra_omzet(r, totaal, posten or {}, feiten, ankers)
    if len(getoond) > 1:
        return replace(basis, reden=f"De groepsstaat toont onder de baten {' en '.join(getoond)}, die elk omzet "
                                    "kunnen zijn. Welke de volledige netto-omzet is, is onzeker")
    # De enige onafhankelijke, bewezen omzetpost in de staat is de omzet; een onderdeel ervan nooit.
    eigen = getoond[0] if getoond and getoond[0] in bewezen else None
    if not omzet:
        return replace(basis, kandidaat=eigen)
    if len(omzet) != 1 or delen[omzet[0]] != 1:
        return replace(basis, reden="De totale baten bevatten niet precies één netto-omzet")
    omzet, = omzet
    if omzet in onderdelen or (eigen and omzet != eigen):
        return replace(basis, kandidaat=eigen)
    overig = {t: w for t, w in delen.items() if t != omzet}
    # Ook de onderliggende rekenrelaties van een overige batenpost in dezelfde staat kunnen omzet tonen.
    for t in sorted(bereik(staat, overig)):
        if _kan_omzet_zijn(t, ankers):
            return replace(basis, reden=f"De baten bevatten naast {omzet} ook {t}, dat omzet kan zijn. "
                                        f"Of {omzet} de volledige bedrijfsomzet dekt, is onzeker")
    return replace(basis, omzet=omzet, overig=overig)


def _presentatieregels(presentatie, begin, einde):
    # Volg de volgorde over tussenkoppen heen tot het gewenste totaal.
    def volg(wortel):
        resterend = [(wortel, True)]
        bezocht = set()
        while resterend:
            tag, eenduidig = resterend.pop()
            if not eenduidig or (tag in bezocht and tag in presentatie):
                raise ValueError
            if tag == begin:
                bezocht.clear()  # Een eerder getoonde tak mag hier opnieuw worden uitgesplitst.
            bezocht.add(tag)
            yield tag
            if tag == einde:
                return  # Latere presentatieregels vallen buiten de uitsplitsing.
            kinderen = sorted(presentatie.get(tag, ()), key=lambda r: r[1], reverse=True)
            posities = Counter(positie for _, positie, _ in kinderen)
            resterend.extend((t, posities[positie] == 1) for t, positie, _ in kinderen)

    wortels = presentatie.keys() - {t for groep in presentatie.values() for t, _, _ in groep}
    try:
        regels, = [lijst for t in wortels if einde in (lijst := list(volg(t)))]
    except ValueError:
        return []
    return regels


def _met_bedrag(presentatie, regels, feiten):
    """De presentatieregels zonder koppen: een kop heeft onderliggende regels en draagt zelf geen bedrag."""
    return [t for t in regels if t not in presentatie or t in feiten]


def _dubbele_berekening(invoer, rol, bedrijf, controle):
    """Het bedrijfsresultaat uit de uitsplitsing, alleen als de tegenproef vanaf de winst hetzelfde geeft."""
    feiten = invoer.feiten

    def som(termen):
        return sum(feiten[t][0] * w for t, w in termen.items())

    uitkomst = som(bedrijf)
    if uitkomst != som(controle):
        return Onzeker("De twee berekeningen van het bedrijfsresultaat verschillen.")
    return afgeleid(invoer, rol, uitkomst, {
        "status": "afgeleid", "rol": rol, "methode": "uitsplitsing",
        "posten": {t: str(feiten[t][0]) for t in (*bedrijf, *controle)},
        "berekening": list(bedrijf.items()), "tegenproef": list(controle.items()), "controle": str(uitkomst),
    }, "uitsplitsing", bedrijf.items(), controle.items(), uitsplitsing=True)
