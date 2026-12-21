"""Wat de strategieën voor het bedrijfsresultaat delen: begrippen, invoer, beslissingen en hulpregels.

De strategieën in `strategieen/` importeren alleen deze module, nooit elkaar of de aanroeper.
"""

from collections import Counter
from dataclasses import dataclass, field

from .. import koppeltabellen
from ..gedeeld import VOOR_BELASTING as _VOOR, VOOR_BELASTING_OUD as _VOOR_OUD  # noqa: F401 - voor de strategieën
from ..gedeeld import groepsstaat
from ..lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel
from ..xbrl import bereik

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
_PRODUCTASSEN = set(_US["productassen"])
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


def afgeleid(invoer, rol, bedrag, onderbouwing, strategie, berekening, tegenproef, uitsplitsing=False, omzet=()):
    """Een afgeleid bedrag met de termen van de berekening en van de tegenproef.

    Een groepsstaat waarin de brutowinst precies goederenomzet min goederenkostprijs is, bevestigt
    goederenomzet als volledige omzet. Een dubbele berekening tot de nettowinst bevestigt de contractomzet.
    `omzet` noemt het omzetbegrip dat de strategie zelf als volledige netto-omzet heeft bevestigd.
    """
    omzet = set(omzet)
    if _GOEDEREN in invoer.posten and invoer.staten[rol][1].get(_BRUTO) == {_GOEDEREN: 1, _GOEDERENKOSTEN: -1}:
        omzet.add(_GOEDEREN)
    if uitsplitsing and _CONTRACT in invoer.posten and _NETTO in invoer.feiten:
        omzet.add(_CONTRACT)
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


def buiten_omzet(post):
    """Een standaardbegrip dat volgens de koppeltabellen geen omzet is. Een eigen begrip telt alleen via
    de verankering of de rekenrelaties; een onbekend standaardbegrip kan ook omzet zijn."""
    return voorvoegsel(post) not in _STANDAARD or post in (_OPERATIONEEL | _NIET_OPERATIONEEL) - _OMZETBEGRIPPEN


def omzet_via_eigen_leden(staten, tags):
    """Waarom de netto-omzet open blijft als de groepsstaat een omzetbegrip alleen via eigen leden op de
    productas uitsplitst, anders None.

    Het totaal zonder dimensies kan dan ook overige baten bevatten. Zonder standaardlid
    blijkt niet welke leden omzet zijn; een optelsom bewijst hun betekenis niet.
    """
    for pre, _ in (staten or {}).values():
        if not groepsstaat(pre, "resultaat"):
            continue
        kinderen = {kop: [t for t, _, _ in regels] for kop, regels in pre.items()}
        for tabel, delen in kinderen.items():
            assen = [t for t in delen if t in _PRODUCTASSEN]
            leden = bereik(kinderen, assen) - set(assen)
            if any(voorvoegsel(t) not in _STANDAARD for t in leden):
                for tag in sorted(bereik(kinderen, [tabel]) & set(tags)):
                    return (f"De groepsstaat onderscheidt omzet en overige baten onder {tag} alleen via eigen "
                            "leden op de productas. De groepsdekking van de netto-omzet is onzeker")
    return None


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
