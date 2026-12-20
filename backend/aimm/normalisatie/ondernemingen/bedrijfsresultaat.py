"""Omzet, bedrijfsresultaat en de onderliggende bedrijfskosten."""

from collections import Counter

from .. import koppeltabellen
from ..publicaties import actuele_opgaven
from ..gedeeld import (VOOR_BELASTING as _VOOR, VOOR_BELASTING_OUD as _VOOR_OUD, groepsstaat, segmentstaat,
                       staatkoppen, uitgesplitst)
from ..lezers.xbrl import IFRS, US_GAAP, voorvoegsel
from ..xbrl import bereik, controleer_bedragen, sluit_aan
from .groepsstaat import _bedrag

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


def _verankerd(post, begrippen, ankers):
    """Het standaardbegrip zelf, of een post die volgens de ESEF-verankering eraan is gekoppeld."""
    return post in begrippen or any(a in begrippen and post == b or b in begrippen and post == a for a, b in ankers)


def _accijnsstructuur(staten, ankers):
    """Wat de rekenrelaties van de geconsolideerde winststaat over belasting in de omzet zeggen.

    Per totaal dat precies omzet min een belastingpost is: het omzetbegrip en die post.
    Twijfel als een belastingpost op een andere manier in of van de omzet wordt geteld.
    """
    omzetbegrippen = {*_OMZET, _CONTRACT, _GOEDEREN, _INCLUSIEF}
    netto, twijfel = {}, False
    for pre, cal in (staten or {}).values():
        if not groepsstaat(pre, "resultaat"):
            continue
        for totaal, delen in cal.items():
            belasting = [t for t, w in delen.items() if _verankerd(t, _BELASTINGEN, ankers)]
            if not belasting:
                continue
            omzet = [t for t, w in delen.items() if w == 1 and t in omzetbegrippen]
            if totaal in omzetbegrippen:
                twijfel = True  # de belastingpost is in de omzet opgenomen
            elif omzet and len(delen) == 2 and delen[belasting[0]] == -1:
                netto.setdefault(totaal, set()).add((omzet[0], belasting[0]))
            elif omzet:
                twijfel = True
    return netto, twijfel


def _omzet(posten, staten=None, ankers=(), goederen=False, contract=False):
    tags = [t for t in _OMZET if t in posten]
    if not tags and contract:
        tags = [_CONTRACT]
    if not tags and goederen:
        tags = [_GOEDEREN]
    omzet = _bedrag(posten, tags)
    # Een standaardbegrip voor omzet geldt als netto-omzet, tenzij de geconsolideerde staat twijfel wekt.
    netto, twijfel = _accijnsstructuur(staten, ankers)
    if netto or twijfel:
        # Alleen een gerapporteerd nettobedrag dat de rekenrelaties bevestigen en exact aansluit.
        if len(netto) == 1 and not twijfel:
            (totaal, paren), = netto.items()
            if len(paren) == 1:
                (bruto, post), = paren
                waarde, belasting = _bedrag(posten, [totaal]), _bedrag(posten, [post])
                if (omzet is not None and bruto in tags and belasting is not None and belasting > 0
                        and waarde is not None and waarde + belasting == omzet):
                    return waarde, [totaal], None
        return None, [], "Netto-omzet exclusief accijnzen is niet eenduidig"
    if omzet is None:
        if _INCLUSIEF in posten:
            return None, [], "Alleen omzet inclusief belasting gerapporteerd"
        return None, [], "Geconsolideerde netto-omzet ontbreekt of is tegenstrijdig"

    # Een sluitende brutowinst bewijst niet dat de omzet netto is.
    accijnzen = [t for t in posten if t in _ACCIJNZEN]
    belasting = _bedrag(posten, accijnzen)
    inclusief = _bedrag(posten, [_INCLUSIEF])
    bevestigd = belasting and belasting > 0 and inclusief == omzet + belasting
    if omzet in posten.get(_INCLUSIEF, ()) or (not bevestigd and any(v for t in accijnzen for v in posten[t])):
        return None, [], "Geen eenduidige netto-omzet exclusief accijnzen en verkoopbelastingen"

    kostprijs = _bedrag(posten, _KOSTPRIJS_US)
    bruto = _bedrag(posten, [_BRUTO])
    if kostprijs is not None and bruto is not None and omzet - kostprijs - bruto > abs(omzet) / 1000:
        return None, [], ("Omzet sluit niet aan op kostprijs en brutowinst. "
                          "Netto-omzet exclusief accijnzen is niet eenduidig gerapporteerd.")
    return omzet, tags, None


_LASTEN = _US["bedrijfslasten"]
_OVERIG = _US["overige_baten_en_lasten"]
_ROUTE = (_BRUTO, _LASTEN, _VOOR, _OVERIG)

_WINST = {*_US["winsttotalen"], *_IFRS["winsttotalen"]}

# De operationele grens volgens de koppeltabellen: standaardbegrippen binnen en buiten het bedrijfsresultaat.
_OPERATIONEEL = {*_IFRS["grens"]["binnen"], *_US["grens"]["binnen"]}
_NIET_OPERATIONEEL = {*_IFRS["grens"]["buiten"], *_US["grens"]["buiten"]}


def _raakt_buiten(post, ankers=()):
    """Een standaardbegrip buiten het bedrijfsresultaat, of een post die in de verankering daaraan raakt."""
    return _verankerd(post, _NIET_OPERATIONEEL, ankers)


def _indeling_volgens_ankers(post, ankers):
    """Binnen of buiten het bedrijfsresultaat volgens standaardbegrip of het bredere standaardbegrip, anders None.

    Een eigen post die smaller is dan een standaardbegrip krijgt diens indeling. Ankers aan beide
    kanten laten de indeling open.
    """
    if post in _OPERATIONEEL or post in _NIET_OPERATIONEEL:
        return "binnen" if post in _OPERATIONEEL else "buiten"
    breder = {a for a, b in ankers if b == post}
    kanten = {"binnen" for t in breder if t in _OPERATIONEEL} | {"buiten" for t in breder if t in _NIET_OPERATIONEEL}
    return kanten.pop() if len(kanten) == 1 else None


def _gemengd(post, ankers):
    """De post omvat volgens de verankering standaardbegrippen aan beide kanten van de operationele grens."""
    smaller = {b for a, b in ankers if a == post}
    return bool(smaller & _OPERATIONEEL) and bool(smaller & _NIET_OPERATIONEEL)


def _volledige_staat(pre, cal, feiten):
    # Een winststaat onder de algemene winstkop telt alleen met één hoofdkop en een sluitende
    # keten van bedrijfsresultaat tot nettowinst, inclusief alle tussenposten.
    kop = _IFRS["resultaatkop"]
    if _IFRS["winstkop"] in pre and kop not in pre:
        kop = _IFRS["winstkop"]
    if kop not in pre or uitgesplitst(pre):
        return False
    wortels = pre.keys() - {k for regels in pre.values() for k, _, _ in regels}
    takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
    winst, bedrijf = _IFRS["nettowinst"], _IFRS["bedrijfsresultaat"]
    if wortels != {kop} or not {winst, bedrijf} <= bereik(takken, wortels):
        return False
    keten, volgorde = {}, [winst]
    totaal = winst
    while totaal != bedrijf:
        delen = cal.get(totaal, {})
        verder = [t for t in delen if bedrijf in bereik(cal, [t])]
        if len(verder) != 1 or delen[verder[0]] != 1 or not delen.keys().isdisjoint(volgorde):
            return False
        keten[totaal] = delen
        volgorde.extend(delen)
        totaal = verder[0]
    return not controleer_bedragen(keten, volgorde, {}, feiten)


def _groepsrelaties(pre, cal, tags, feiten, ankers=()):
    # Een staat met de segmentas is een toelichting per segment. Staat het bedrijfsresultaat
    # daar, dan is het segmentwinst.
    kinderen = {kop: [t for t, _, _ in regels] for kop, regels in pre.items()}
    segment = bool(tags) and segmentstaat(pre) and not (
        bereik(kinderen, kinderen) | bereik(cal, cal)).isdisjoint(tags)
    # Alleen een standaardkop wijst de winst-en-verliesrekening van de groep aan. Een presentatie
    # zonder die kop of met een uitsplitsing per segment of entiteit is een toelichting.
    koppen = staatkoppen(pre, "resultaat")
    wortels = kinderen.keys() - {t for tak in kinderen.values() for t in tak}
    if not koppen and len(wortels) == 1 and _volledige_staat(pre, cal, feiten):
        koppen = wortels
    if pre and (not koppen or uitgesplitst(pre)):
        return {}, {}, set(), segment

    koppen &= bereik(kinderen, wortels)
    regels = bereik(kinderen, koppen)
    # Wat de presentatie alleen onder een andere wortel dan de standaardkop toont, is toelichting.
    alleen_toelichting = bereik(kinderen, wortels) - regels
    pre = {kop: [r for r in pre[kop] if r[0] in regels] for kop in kinderen.keys() & regels}

    # Rekenrelaties leveren ook zelfstandig bewijs. Volg de winsttotalen,
    # of een afzonderlijke uitsplitsing van een gepresenteerd groepstotaal.
    totalen = cal.keys() - {t for delen in cal.values() for t in delen}
    # Een winsttotaal uit alleen de toelichting geeft geen toegang tot
    # de groepsrekening, ook niet via een hoger totaal.
    cal = {t: delen for t, delen in cal.items() if not (t in _WINST and t in alleen_toelichting)}
    totalen &= cal.keys()
    begin = totalen & regels
    if koppen:
        begin |= totalen & _WINST
    else:
        voor, netto = _IFRS["voor_belasting"], _IFRS["nettowinst"]
        if (voor in cal.get(netto, {})
                and any(t in cal.get(voor, {}) for t in (_IFRS["bedrijfslasten"], *_RESULTAAT))):
            begin |= totalen & {netto}
    if koppen or not pre:
        # Een los totaal uit de toelichting of een rekenrol zonder presentatie vraagt zelfstandig
        # groepsbewijs. De groepsomzet of brutowinst min de volledige operationele lasten
        # onderbouwt het bedrag ook als de presentatie het niet of alleen daar toont.
        basis = {*_OMZET, _BRUTO, _BRUTO_IFRS}
        for totaal in totalen.intersection(tags) - regels:
            delen = cal[totaal]
            posten = bereik(cal, delen)
            if posten & alleen_toelichting or any(_raakt_buiten(t, ankers) for t in posten):
                continue
            if totaal in alleen_toelichting:
                lasten = _LASTEN if totaal == _US["bedrijfsresultaat"] else _IFRS["bedrijfslasten"]
                if any(delen == {post: 1, lasten: -1} for post in basis & regels):
                    begin.add(totaal)
            elif (-1 in delen.values() and any(delen.get(t) == 1 for t in basis)
                  and all(t in regels or voorvoegsel(t) in (US_GAAP, IFRS) for t in delen)):
                begin.add(totaal)
    sommen = bereik(cal, begin)
    cal = {t: cal[t] for t in cal.keys() & sommen}
    return pre, cal, regels | sommen, segment


def _gerapporteerd(posten, feiten, staten, tags):
    bedragen = {t: _bedrag(posten, [t]) for t in posten}
    for t, (v, _) in feiten.items():
        bedragen[t] = v if t not in bedragen or bedragen[t] == v else None
    waarde = bedragen[tags[0]]
    if waarde is None or any(bedragen[t] != waarde for t in tags):
        return None, {"status": "onbekend", "reden": "Het gerapporteerde bedrijfsresultaat is tegenstrijdig of ongeldig."}

    waarden = {t: v for t, v in bedragen.items() if v is not None}
    marges = {t: m for t, (_, m) in feiten.items() if m is not None}
    for _, staat in staten.values():
        for totaal, delen in staat.items():
            if totaal not in tags and delen.keys().isdisjoint(tags):
                continue
            if totaal not in bedragen:
                continue
            if totaal not in waarden or not sluit_aan(staat, totaal, bedragen, waarden, marges):
                return None, {"status": "onbekend", "reden": (
                    f"Het bedrijfsresultaat wijkt af van de rekenstaat voor {totaal}.")}
    return waarde, {"status": "gerapporteerd", "rol": sorted(staten)[0], "posten": {t: str(waarde) for t in tags}}


def _uitsplitsing(staat):
    if staat.get(_VOOR) != {_BRUTO: 1, _LASTEN: -1, _OVERIG: 1}:
        return None

    # Volg alleen de drie takken van de resultatenrekening. Een kring of
    # dubbel getelde post laat geen eenduidige toerekening toe.
    groepen = {}
    volgorde = dict.fromkeys((_VOOR, _BRUTO, _LASTEN, _OVERIG))
    for totaal in (_BRUTO, _LASTEN, _OVERIG):
        groep = groepen[totaal] = set()
        resterend = list(staat.get(totaal, ()))
        while resterend:
            tag = resterend.pop()
            if tag in volgorde:
                return None
            volgorde[tag] = None
            groep.add(tag)
            resterend.extend(staat.get(tag, ()))
    return groepen, volgorde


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


def _indeling(presentatie, groepen, feiten):
    regels = _presentatieregels(presentatie, _BRUTO, _VOOR)
    if _BRUTO not in regels:
        return False
    # Elke tak heeft een eigen venster. Vóór brutowinst controleren we
    # alleen de posten die de rekenstaat aan brutowinst toerekent.
    grens = regels.index(_BRUTO)
    bruto = Counter(regels[:grens])
    if any(bruto[t] != 1 for t in groepen[_BRUTO]):
        return False
    regels = regels[grens:]
    if [t for t in regels if t in _ROUTE] != [_BRUTO, _LASTEN, _OVERIG, _VOOR]:
        return False
    for begin, totaal in ((_BRUTO, _LASTEN), (_LASTEN, _OVERIG)):
        tussen = regels[regels.index(begin) + 1:regels.index(totaal)]
        if Counter(_met_bedrag(presentatie, tussen, feiten)) != Counter(groepen[totaal]):
            return False
    return regels.index(_VOOR) == regels.index(_OVERIG) + 1


_OMZET_IFRS, = _IFRS["omzet"]
_LASTEN_IFRS = _IFRS["bedrijfslasten"]
_RENTE = _IFRS["rentelasten"]
_VOOR_IFRS = _IFRS["voor_belasting"]
_DEELNEMINGEN = _IFRS["deelnemingen"]


_BEDRIJFSKOSTEN = set(_IFRS["bedrijfskosten"])


def _vermengd(posten, feiten, staten, ankers=()):
    # Morningstar Operating Income (20109): alleen omzet en operationele kosten.
    # Deelnemingen en een volledige post met baten buiten de bedrijfsvoering blijven erbuiten.
    def onbekend(reden):
        return None, {"status": "onbekend", "reden": reden}

    if len(staten) != 1:
        return onbekend("Geen eenduidige rekenstaat voor winst vóór belasting.")
    rol, (presentatie, staat) = next(iter(staten.items()))
    voor = staat.get(_VOOR_IFRS, {})
    baten = [t for t in voor if t != _LASTEN_IFRS]
    if len(baten) != 1 or voor != {baten[0]: 1, _LASTEN_IFRS: -1}:
        return onbekend("De totale baten en lasten zijn niet afzonderlijk bevestigd.")
    totaal = baten[0]
    inkomsten = staat.get(totaal, {})
    overige = [t for t in inkomsten if t not in (_OMZET_IFRS, _DEELNEMINGEN)]
    if len(overige) != 1 or inkomsten != {_OMZET_IFRS: 1, _DEELNEMINGEN: 1, overige[0]: 1}:
        return onbekend("De omzet, deelnemingen en overige baten zijn niet eenduidig uitgesplitst.")
    # Alleen de verankering kan de overige baten buiten het bedrijfsresultaat plaatsen.
    if _gemengd(overige[0], ankers):
        return onbekend(f"De post {overige[0]} omvat volgens de ESEF-verankering baten binnen én buiten "
                        "de bedrijfsvoering. De operationele grens is daardoor onzeker.")
    if _indeling_volgens_ankers(overige[0], ankers) != "buiten":
        return onbekend(f"De verankering toont niet dat {overige[0]} buiten de bedrijfsvoering valt.")

    lasten = staat.get(_LASTEN_IFRS, {})
    kosten = lasten.keys() - {_RENTE}
    if (_RENTE not in lasten or not kosten or not kosten <= _BEDRIJFSKOSTEN
            or any(w != 1 for w in lasten.values())):
        return onbekend("De rentelasten zijn niet eenduidig te scheiden van de bedrijfskosten.")
    regels = _met_bedrag(presentatie, _presentatieregels(presentatie, _OMZET_IFRS, _VOOR_IFRS), feiten)
    grens = len(inkomsten)
    if (regels[grens:grens + 1] != [totaal] or regels[-2:] != [_LASTEN_IFRS, _VOOR_IFRS]
            or Counter(regels[:grens]) != inkomsten or Counter(regels[grens + 1:-2]) != lasten
            or len(set(regels)) != len(regels) or staat.keys() & (inkomsten.keys() | lasten.keys())):
        return onbekend("De presentatie bevestigt de uitsplitsing van de baten en lasten niet.")
    volgorde = [_VOOR_IFRS, totaal, _LASTEN_IFRS, *inkomsten, *lasten]
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return onbekend(reden)
    tags = (_OMZET_IFRS, _LASTEN_IFRS, _RENTE, _VOOR_IFRS, _DEELNEMINGEN, overige[0])
    omzet, uitgaven, rente, winst, deelnemingen, overig = (feiten[t][0] for t in tags)
    return omzet - uitgaven + rente, {
        "status": "afgeleid", "rol": rol, "methode": "omzet_min_lasten_exclusief_rente",
        "posten": {t: str(feiten[t][0]) for t in tags},
        "controle": str(winst + rente - deelnemingen - overig),
        "herkomst": {"tegenproef": [[tags[3], 1], [tags[2], 1], [tags[4], -1], [tags[5], -1]]},
    }


def _gescheiden(posten, feiten, staten):
    onbekend = {"status": "onbekend"}
    if len(staten) != 1:
        return None, {**onbekend, "reden": "Geen eenduidige rekenstaat voor winst vóór belasting."}
    rol, (presentatie, staat) = next(iter(staten.items()))
    if not presentatie:
        return None, {**onbekend, "reden": "Een bruikbare XBRL-presentatie bij de rekenstaat ontbreekt."}
    uitsplitsing = _uitsplitsing(staat)
    if uitsplitsing is None:
        return None, {**onbekend, "reden": "De rekenstaat verdeelt de posten niet eenduidig over de resultatenrekening."}
    groepen, volgorde = uitsplitsing
    for tag in sorted(groepen[_LASTEN] | groepen[_BRUTO]):
        if _raakt_buiten(tag):
            return None, {**onbekend, "reden": f"De operationele indeling is onzeker door de post {tag}."}
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return None, {**onbekend, "reden": reden}
    if not _indeling(presentatie, groepen, feiten):
        return None, {**onbekend, "reden": "De presentatie bevestigt de volledige uitsplitsing van de rekenstaat niet."}
    waarden = {t: feiten[t][0] for t in _ROUTE}
    return waarden[_BRUTO] - waarden[_LASTEN], {
        "status": "afgeleid", "rol": rol, "posten": {t: str(waarden[t]) for t in _ROUTE},
        "controle": str(waarden[_VOOR] - waarden[_OVERIG] * staat[_VOOR][_OVERIG]),
        "herkomst": {"tegenproef": [[_VOOR, 1], [_OVERIG, -int(staat[_VOOR][_OVERIG])]]},
    }


_VERKOOP = _US["verkoopkosten"]
_KOSTEN = _US["kosten_en_lasten"]
_BEDRIJF = set(_US["bedrijfskosten"])
# Per post buiten het bedrijfsresultaat het teken in de winst vóór belasting.
_BUITEN = _US["buiten_bedrijfsresultaat"]
# De rente onder die posten: de afleiding vraagt een afzonderlijke rentepost.
_RENTE_BUITEN = set(_US["rente_buiten_bedrijfsresultaat"])


def _dubbele_berekening(rol, feiten, bedrijf, controle):
    def som(termen):
        return sum(feiten[t][0] * w for t, w in termen.items())

    uitkomst = som(bedrijf)
    if uitkomst != som(controle):
        return None, {"status": "onbekend", "reden": "De twee berekeningen van het bedrijfsresultaat verschillen."}
    return uitkomst, {
        "status": "afgeleid", "rol": rol, "methode": "uitsplitsing",
        "posten": {t: str(feiten[t][0]) for t in (*bedrijf, *controle)},
        "berekening": list(bedrijf.items()), "tegenproef": list(controle.items()), "controle": str(uitkomst),
    }


def _jaarposten(rol, pre, cal, voor, posten, feiten):
    # De winst vóór belasting moet volledig zijn verdeeld. Laat geen restpost
    # stilzwijgend meetellen en neem ieder gerapporteerd subtotaal eenmaal.
    delen = cal[voor]
    basis = _BRUTO if _BRUTO in delen else _US["omzetbasis"]
    lasten = _VERKOOP if basis == _BRUTO else _KOSTEN
    if delen.get(basis) != 1 or delen.get(lasten) != -1:
        return
    buiten = {t: w for t, w in _BUITEN.items() if t in delen}
    if not buiten or any(delen[t] != w for t, w in buiten.items()):
        return
    kosten = delen.keys() - buiten.keys() - {basis}
    regels = _presentatieregels(pre, basis, voor)
    if (basis not in regels or voor not in regels or (_KOSTEN in delen and basis == _BRUTO)
            or buiten.keys().isdisjoint(_RENTE_BUITEN)):
        return
    # Alleen standaardbegrippen voor bedrijfskosten, elk afgetrokken.
    if any(t not in _BEDRIJF or delen[t] != -1 for t in kosten):
        return

    # Controleer ook de samenstelling van de brede kostenpost. De groep
    # kan de kostprijs alleen per product uitsplitsen. Het groepstotaal
    # moet zelf in de instantie staan en in de winstberekening sluiten.
    if basis == _BRUTO:
        bruto = cal.get(_BRUTO, {})
        if not any(bruto == {o: 1, k: -1} for o in (*_OMZET_US, _GOEDEREN) for k in (*_KOSTPRIJS_US, _GOEDERENKOSTEN)):
            return
    elif cal.get(_KOSTEN) != _US["opbouw_kosten_en_lasten"]:
        return
    takken = {voor: delen}
    volgorde = [voor, *delen]
    getoond = set(delen)
    for t in (basis, *kosten):
        if t not in cal:
            continue
        tak = cal[t]
        if (not tak.keys().isdisjoint(volgorde) or not tak.keys().isdisjoint(cal)
                or any(_raakt_buiten(k) for k in tak)
                or any(k not in regels or t not in regels or regels.index(k) > regels.index(t) for k in tak)):
            return
        if t != basis:
            getoond.update(tak)
        kostprijs = _US["kostprijs_goederen_en_diensten"]
        if t == _KOSTEN and kostprijs not in feiten and kostprijs not in posten:
            volgorde.extend(tak.keys() - {kostprijs})
        else:
            volgorde.extend(tak)
            takken[t] = tak
    venster = _met_bedrag(pre, regels[regels.index(basis):-1], feiten)
    if Counter(venster) != Counter(getoond):
        return
    if reden := controleer_bedragen(takken, volgorde, posten, feiten):
        return None, {"status": "onbekend", "reden": reden}
    return _dubbele_berekening(rol, feiten, {basis: 1, **{t: -1 for t in venster if t in kosten}},
                                {voor: 1, **{t: -w for t, w in buiten.items()}})


_CONTRACT = _IFRS["contractomzet"]
_NETTO = _IFRS["nettowinst"]
_FINANCIEEL = _IFRS["financieel_resultaat"]
_TAKS = _IFRS["winstbelasting"]


def _gemengde_posten(staat, bedrijf, ankers=()):
    # Toets ook onderliggende rekenregels op financiering, beleggingen en winstbelasting,
    # volgens standaardbegrip of verankering.
    return any(_raakt_buiten(t, ankers) for t in bereik(staat, bedrijf))


def _voor_financiering(staat, ankers):
    # Een subtotaal vóór financiering en belasting kan ook beleggingsbaten
    # omvatten. Scheid die expliciet van het resultaat uit bedrijfsvoering.
    top = staat[_NETTO]
    over = top.keys() - {_FINANCIEEL, _TAKS}
    if len(over) != 1:
        return
    totaal, = over
    if top != {totaal: 1, _FINANCIEEL: 1, _TAKS: -1}:
        return
    delen = staat.get(totaal, {})
    bruto = _BRUTO_IFRS
    omzet = staat.get(bruto, {})
    kostprijs, = _IFRS["kostprijs"]
    if not any(omzet == {o: 1, kostprijs: -1} for o in (_OMZET_IFRS, _CONTRACT)):
        return
    buiten = _IFRS["buiten_bedrijf_functioneel"]
    bedrijf = {bruto: 1, **_IFRS["functionele_lasten"]}
    if delen == bedrijf | buiten and not _gemengde_posten(staat, bedrijf, ankers):
        return bedrijf, {totaal: 1, **{t: -1 for t in buiten}}, next(t for t in omzet if omzet[t] == 1)


def _netto_omzet(staat, ankers, posten):
    # Alleen een gerapporteerd subtotaal dat volgens de rekenrelaties de contractomzet
    # min een afzonderlijke belastingpost is.
    delen = staat[_NETTO]
    netto = [t for t in delen if delen[t] == 1 and len(staat.get(t, {})) == 2
             and staat[t].get(_CONTRACT) == 1
             and any(w == -1 and _verankerd(k, _BELASTINGEN, ankers) for k, w in staat[t].items())]
    if len(netto) != 1:
        return
    omzet, = netto
    tak = staat[omzet]
    belasting = [t for t in tak if t != _CONTRACT]
    accijns = _bedrag(posten, belasting)
    if accijns is None or accijns <= 0:
        return
    # Een eigen kostenpost moet door de taxonomie als operationeel of
    # financieel zijn verankerd. Controleer ook de richting van de som.
    bedrijf = {omzet: 1}
    buiten = dict(_IFRS["buiten_bedrijf_naar_aard"])
    kosten = {t: -1 for t in _BEDRIJFSKOSTEN}
    kosten.update(_IFRS["overige_bedrijfsposten"])
    for t in delen.keys() - buiten.keys() - {omzet}:
        ouders = {h for h, kind in ankers if kind == t}
        tak = staat.get(t, {})
        if t in kosten:
            bedrijf[t] = kosten[t]
        elif ouders & {_LASTEN_IFRS, *_BEDRIJFSKOSTEN} and _FINANCIEEL not in ouders:
            bedrijf[t] = -1
        elif (len(tak) == 2 and sorted(tak.values()) == [-1, 1]
              and all((_FINANCIEEL, k) in ankers for k in tak)):
            # Beide delen zijn smaller dan het financieel resultaat: de post valt erbuiten.
            buiten[t] = -1
        else:
            return
    if delen == bedrijf | buiten and len(bedrijf) > 1 and not _gemengde_posten(staat, bedrijf, ankers):
        return bedrijf, {_NETTO: 1, **{t: -w for t, w in buiten.items()}}, _CONTRACT


def _ifrs_indeling(rol, pre, cal, posten, feiten, ankers):
    indeling = _voor_financiering(cal, ankers) or _netto_omzet(cal, ankers, posten)
    if not indeling:
        return
    bedrijf, controle, begin = indeling
    # Iedere regel in de presentatie moet precies eenmaal in de rekenboom
    # voorkomen. Controleer alle tussenbedragen tot aan de nettowinst.
    volgorde = [_NETTO]
    staat = {}
    for t in volgorde:
        if t in cal:
            if not cal[t].keys().isdisjoint(volgorde):
                return
            staat[t] = cal[t]
            volgorde.extend(cal[t])
    regels = _met_bedrag(pre, _presentatieregels(pre, begin, _NETTO), feiten)
    if (begin not in regels or Counter(regels[regels.index(begin):]) != Counter(volgorde)
            or any(regels.index(k) >= regels.index(t) for t, delen in staat.items() for k in delen)):
        return
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return None, {"status": "onbekend", "reden": reden}
    return _dubbele_berekening(rol, feiten, {t: bedrijf[t] for t in regels if t in bedrijf}, controle)


def _winstketen(pre, cal, staten, feiten):
    # Een rekenrol zonder presentatie kan de opbouw van de nettowinst bevatten waar
    # de winststaat alleen de verdeling over de aandeelhouders toont. Alleen één
    # zo'n opbouw telt, alleen met posten die deze winststaat zelf presenteert,
    # en alleen als de hele keten dan sluit. Een opbouw uit een andere toelichting
    # (bijvoorbeeld per segment) presenteert deze staat niet.
    verdeling = _IFRS["winstverdeling"]
    if not pre or cal.get(_NETTO) != verdeling:
        return cal
    opties = [som for boom, som in staten.values() if not boom and som.keys() == {_NETTO}]
    regels = {t for kinderen in pre.values() for t, _, _ in kinderen}
    if (len({tuple(sorted(o[_NETTO].items())) for o in opties}) != 1
            or not opties[0][_NETTO].keys() <= regels
            or controleer_bedragen({_NETTO: verdeling}, [_NETTO, *verdeling], {}, feiten)):
        return cal
    kandidaat = cal | opties[0]
    return kandidaat if _volledige_staat(pre, kandidaat, feiten) else cal


def _bedrijfsresultaat(posten, feiten, staten, ankers=()):
    aanwezig = posten.keys() | feiten.keys()
    tags = [t for t in _RESULTAAT if t in aanwezig]
    direct, gescheiden, vermengd = {}, {}, {}
    uitsplitsingen, ifrs = [], []
    segment = False
    for rol, (pre, berekening) in staten.items():
        berekening = _winstketen(pre, berekening, staten, feiten)
        pre, cal, regels, in_segment = _groepsrelaties(pre, berekening, tags, feiten, ankers)
        segment |= in_segment
        if not regels:
            continue
        if _NETTO in cal and _IFRS["resultaatkop"] in pre:
            ifrs.append((rol, pre, cal))
        for voor in (_VOOR, _VOOR_OUD):
            if voor in cal and staatkoppen(pre, "resultaat"):
                uitsplitsingen.append((rol, pre, cal, voor))
        if not regels.isdisjoint(tags):
            direct[rol] = pre, cal
        lasten = (_RENTE in cal.get(_LASTEN_IFRS, {}) and {_LASTEN_IFRS, _RENTE} <= feiten.keys())
        # De afleiding controleert de volledige rekentak vanaf winst vóór belasting.
        if lasten:
            vermengd[rol] = pre, berekening
        elif _BRUTO in cal.get(_VOOR, {}):
            gescheiden[rol] = pre, berekening

    if direct:
        if not set(tags) <= feiten.keys():
            return None, {"status": "onbekend", "reden": "Een passend XBRL-groepsfeit ontbreekt."}
        return _gerapporteerd(posten, feiten, direct, tags)
    if vermengd:
        return _vermengd(posten, feiten, vermengd, ankers)
    if gescheiden and aanwezig.issuperset(_ROUTE):
        return _gescheiden(posten, feiten, gescheiden)
    if len(ifrs) == 1 and not tags:
        afleiding = _ifrs_indeling(*ifrs[0], posten, feiten, ankers)
        if afleiding is not None:
            return afleiding
    if len(uitsplitsingen) == 1 and (not tags or segment):
        afleiding = _jaarposten(*uitsplitsingen[0], posten, feiten)
        if afleiding is not None:
            return afleiding
    if (uitsplitsingen or ifrs) and not (aanwezig.issuperset(_ROUTE) or tags):
        return None, {"status": "onbekend", "reden": (
            "De groepsrekening scheidt bedrijfskosten, financiering en overige posten niet eenduidig.")}
    if tags and not segment:
        return None, {"status": "onbekend", "reden": "De XBRL-relaties bevestigen geen bedrijfsresultaat van de groep."}
    if aanwezig.issuperset(_ROUTE):
        return None, {"status": "onbekend", "reden": "Geen eenduidige geconsolideerde XBRL-rekenstaat voor winst vóór belasting."}
    reden = ("Alleen segmentwinst gerapporteerd." if segment else
             "De XBRL-relaties bevestigen de operationele indeling niet.")
    return None, {"status": "onbekend", "reden": reden, "gemeld": False}


def _jaar(jaar, publicatie, posten, feiten, staten, ankers=()):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    rij["gemeld"] = ["omzet"] if posten.keys() & {*_OMZET, _INCLUSIEF} else []
    resultaat, keuze = _bedrijfsresultaat(posten, feiten, staten, ankers)
    # De termen van de controle horen bij de herkomst, niet bij de onderbouwing.
    tegenproef = keuze.pop("herkomst", {}).get("tegenproef")
    # Goederenomzet kan een deelpost zijn. Alleen de sluitende groepsstaat
    # mag deze oudere tag als de volledige omzet aanwijzen.
    goederen = (keuze.get("status") == "afgeleid" and _GOEDEREN in posten
                and staten[keuze["rol"]][1].get(_BRUTO) == {_GOEDEREN: 1, _GOEDERENKOSTEN: -1})
    if goederen and "omzet" not in rij["gemeld"]:
        rij["gemeld"].append("omzet")
    contract = (keuze.get("methode") == "uitsplitsing" and _CONTRACT in posten and _NETTO in feiten)
    if contract and "omzet" not in rij["gemeld"]:
        rij["gemeld"].append("omzet")
    omzet, tags, reden = _omzet(posten, staten, ankers, goederen, contract)
    keuze.update(referentie=publicatie.referentie, publicatie=publicatie.gepubliceerd)
    if keuze.pop("gemeld", True):
        rij["gemeld"].append("resultaat")
    rij["onderbouwing"] = {"resultaat": keuze}
    redenen = [reden] if reden else []
    if omzet is not None:
        rij["omzet"] = str(omzet)
        rij["bronposten"]["omzet"] = tags
    elif resultaat is not None:
        # Meerdere omzetbegrippen kunnen elk ongewijzigd zijn zonder dat
        # vaststaat welk bedrag de netto-omzet is. Alleen voor de aansluiting.
        gemeld = posten.keys() & {*_OMZET, _INCLUSIEF}
        netto, twijfel = _accijnsstructuur(staten, ankers)
        if (len(gemeld) > 1 and _INCLUSIEF not in gemeld and _bedrag(posten, gemeld) is None
                and not (netto or twijfel or posten.keys() & _ACCIJNZEN)
                and all(feiten.get(t, (None,))[0] is not None and posten[t] == {feiten[t][0]} for t in gemeld)):
            rij["omzetposten"] = {t: str(feiten[t][0]) for t in gemeld}
    if resultaat is not None:
        rij["resultaat"] = str(resultaat)
        rij["bronposten"]["resultaat"] = list(keuze["posten"])
        if keuze["status"] == "afgeleid":
            rij["herkomst"] = {"resultaat": _berekening(keuze, tegenproef)}
    else:
        redenen.append(keuze["reden"])
    if redenen:
        rij["reden"] = ". ".join(redenen)
    return rij


def _berekening(keuze, tegenproef):
    """De strategie en de termen waaruit het afgeleide bedrijfsresultaat bestaat, met de controle."""
    tags = list(keuze["posten"])
    if keuze.get("methode") == "uitsplitsing":
        termen = keuze["berekening"]
    elif keuze.get("methode") == "omzet_min_lasten_exclusief_rente":
        termen = [(tags[0], 1), (tags[1], -1), (tags[2], 1)]
    else:
        termen = [(_BRUTO, 1), (_LASTEN, -1)]
    if keuze.get("methode") == "uitsplitsing":
        tegenproef = keuze["tegenproef"]
    herkomst = {"strategie": keuze.get("methode", "brutowinst_min_bedrijfslasten"),
                "termen": [[t, int(w)] for t, w in termen]}
    if tegenproef and keuze.get("controle") is not None:
        herkomst["tegenproef"] = {"uitkomst": keuze["controle"], "termen": [[t, int(w)] for t, w in tegenproef]}
    return herkomst


def _kosten(rij, opgaven):
    """Neem de twee gerapporteerde bedragen samen over bij de gekozen omzet."""
    bronnen = rij.get("bronnen", {})
    samen = set(bronnen.get("omzet", ())).intersection(bronnen.get("resultaat", ()))
    if not samen or "batenbasis" in rij:
        return
    context = rij["start"], rij["datum"], rij["valuta"]
    kandidaten = [(p, sleutel) for (p, sleutel), (posten, _, _) in opgaven.items()
                  if sleutel == context and (p.referentie in samen or posten.keys() & _KOSTENPOSTEN)]
    bedragen = set()
    bewijs = []
    per_bron = {o["referentie"]: o for o in rij["opgaven"]
                if (o["start"], o["datum"], o["valuta"]) == context}
    for p, sleutel in actuele_opgaven(kandidaten):
        if p.referentie not in samen:
            return
        posten, _, feiten = opgaven[p, sleutel]
        opgave = per_bron[p.referentie]
        omzet = opgave["bronposten"]["omzet"][0]
        bruto = _BRUTO_IFRS if p.verslagperiode else _BRUTO
        tags = (_GOEDERENKOSTEN,) if omzet == _GOEDEREN else _KOSTPRIJS
        kosten = [t for t in tags if t in posten]
        if len(kosten) != 1 or bruto not in posten:
            return
        kost = kosten[0]
        staat = {bruto: {omzet: 1, kost: -1}}
        if controleer_bedragen(staat, (bruto, omzet, kost), posten, feiten):
            return
        bedragen.add((feiten[kost][0], feiten[bruto][0]))
        opgave.update(kostprijs=str(feiten[kost][0]), brutowinst=str(feiten[bruto][0]))
        opgave["bronposten"].update(kostprijs=[kost], brutowinst=[bruto])
        bewijs.append(opgave)
    if len(bedragen) != 1:
        return
    rij["kostprijs"], rij["brutowinst"] = map(str, bedragen.pop())
    for veld in ("kostprijs", "brutowinst"):
        bronnen[veld] = sorted(o["referentie"] for o in bewijs)
        rij["bronposten"][veld] = sorted({t for o in bewijs for t in o["bronposten"][veld]})
        rij.setdefault("herkomst", {})[veld] = {"referentie": bewijs[0]["referentie"]}
