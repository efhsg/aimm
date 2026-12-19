"""Gerapporteerde en afgeleide geconsolideerde jaarbedragen."""

import json
import re
from collections import Counter
from decimal import Decimal
from functools import cache

from . import voortgezet
from .identificatie import sec_bron
from .kasstroom import KAS_EN_WINST, bruto_kasuitgaven, kasopgave
from .publicaties import actuele_opgaven, eerder
from .sec_xbrl import herzieningen, indiening, sec
from .xbrl import RESULTAATKOP, TOELICHTING, bereik, controleer_bedragen, esef, jaarreeks, sluit_aan

_BALANS = {
    "activa": ("us-gaap:Assets", "ifrs-full:Assets"),
    "kortlopend": ("us-gaap:LiabilitiesCurrent", "ifrs-full:CurrentLiabilities"),
}
_OMZET = ("ifrs-full:Revenue", "us-gaap:Revenues",
          "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "us-gaap:SalesRevenueNet")
_RESULTAAT = ("ifrs-full:ProfitLossFromOperatingActivities", "us-gaap:OperatingIncomeLoss")
_KOSTPRIJS_US = ("us-gaap:CostOfGoodsAndServicesSold", "us-gaap:CostOfRevenue")
_GOEDEREN = "us-gaap:SalesRevenueGoodsNet"
_GOEDERENKOSTEN = "us-gaap:CostOfGoodsSold"
_KOSTPRIJS = ("ifrs-full:CostOfSales", *_KOSTPRIJS_US)
_BRUTO = "us-gaap:GrossProfit"
_KOSTENPOSTEN = {*_KOSTPRIJS, _BRUTO, "ifrs-full:GrossProfit"}
_BELASTING = "ifrs-full:TaxExpenseOtherThanIncomeTaxExpense"
_INCLUSIEF = "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax"
_JAARPOSTEN = {*_OMZET, *_RESULTAAT, _INCLUSIEF}
_RESULTATENREKENING = _JAARPOSTEN | {
    "us-gaap:GrossProfit", "us-gaap:NetIncomeLoss", "ifrs-full:GrossProfit",
}


def _bedrag(posten, tags):
    waarden = {v for tag in tags for v in posten.get(tag, ())}
    if len(waarden) == 1:
        return next(iter(waarden))


def _omzet(posten, goederen=False):
    tags = [t for t in _OMZET if t in posten]
    if not tags and goederen:
        tags = [_GOEDEREN]
    omzet = _bedrag(posten, tags)
    netto = [t for t in posten if re.search(r"(revenue|sales).*(less|excluding|netof)excise", t, re.I)]
    accijnzen = [t for t in posten if t not in netto and "excise" in t.split(":")[-1].lower()]
    if netto:
        # Een specifieke accijnspost gaat voor een algemene belastinglast.
        belasting = _bedrag(posten, accijnzen or [_BELASTING])
        # Alleen een expliciet gerapporteerd subtotaal dat exact aansluit.
        waarde = _bedrag(posten, netto)
        if (omzet is not None and belasting is not None and belasting > 0 and waarde is not None
                and waarde + belasting == omzet and len(netto) == 1):
            return waarde, netto, None
        return None, [], "Netto-omzet exclusief accijnzen is niet eenduidig"
    if omzet is None:
        if _INCLUSIEF in posten:
            return None, [], "Alleen omzet inclusief belasting gerapporteerd"
        return None, [], "Geconsolideerde netto-omzet ontbreekt of is tegenstrijdig"

    # Een sluitende brutowinst bewijst niet dat de omzet netto is.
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


_LASTEN = "us-gaap:OperatingExpenses"
_VOOR = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
_OVERIG = "us-gaap:NonoperatingIncomeExpense"
_ROUTE = (_BRUTO, _LASTEN, _VOOR, _OVERIG)
_NIET_OPERATIONEEL = re.compile(r"interest|nonoperating", re.I)

_WINST = {_VOOR, "us-gaap:NetIncomeLoss", "us-gaap:ProfitLoss",
          "ifrs-full:ProfitLossBeforeTax", "ifrs-full:ProfitLoss"}


def _groepstitel(rol) -> bool | None:
    # Ook een toelichting kan de omzet en nettowinst van de groep bevatten.
    rol = re.sub(r"[-_ ]", "", rol).lower()
    if TOELICHTING.search(rol):
        return False
    naam = rol.rstrip("/").rsplit("/", 1)[-1]
    # Een rolnummer kan voor of achter de titel staan. Toets de volledige
    # resterende titel zodat een samenvatting geen groepsstaat wordt.
    if not re.fullmatch(r"(?:role)?[0-9]+", naam):
        naam = re.sub(r"^(?:role)?[0-9]+|[0-9]+$", "", naam)
        resultaat = r"(?:income|operations|earnings|profit|profitloss|profitorloss|comprehensiveincome)"
        staat = rf"(?:statements?of(?:consolidated)?{resultaat}|{resultaat}statements?)"
        titel = rf"(?:consolidated{resultaat}|(?:consolidated)?{staat})"
        if re.fullmatch(titel + r"(?:and(?:other)?comprehensiveincome(?:loss)?)?", naam):
            return True

    return None  # Een onbekende titel laat de beoordeling aan de XBRL-relaties.


def _volledige_staat(rol, pre, cal, feiten):
    # Sommige ESEF-taxonomieën geven ook de volledige winst-en-verliesrekening
    # het achtervoegsel Details. Verlang één hoofdkop en een sluitende keten
    # van bedrijfsresultaat tot nettowinst, inclusief alle tussenposten.
    zonder_details = re.sub(r"Details$", "", rol, flags=re.I)
    kop = "ifrs-full:IncomeStatementAbstract"
    if (zonder_details == rol or kop not in pre or _groepstitel(zonder_details) is False
            or re.search("summary|supplement|otherinformation|parenthetical", zonder_details, re.I)):
        return False
    wortels = pre.keys() - {k for regels in pre.values() for k, _, _ in regels}
    takken = {t: [k for k, _, _ in regels] for t, regels in pre.items() if not TOELICHTING.search(t)}
    winst, bedrijf = "ifrs-full:ProfitLoss", "ifrs-full:ProfitLossFromOperatingActivities"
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


def _groepsrelaties(rol, pre, cal, tags, feiten):
    titel = _groepstitel(rol)
    if titel is False and _volledige_staat(rol, pre, cal, feiten):
        titel = None
    segmentrol = re.search("segment", rol, re.I)
    if titel is False and not (segmentrol and tags):
        return {}, {}, set(), False

    kinderen = {kop: [t for t, _, _ in regels] for kop, regels in pre.items()}
    segment = False
    if tags:
        for takken in (kinderen, cal):
            koppen = takken.keys() if segmentrol else [t for t in takken if re.search("segment", t, re.I)]
            if not bereik(takken, koppen).isdisjoint(tags):
                segment = True
                break
    if titel is False:
        return {}, {}, set(), segment

    # Bepaal de wortels vóór het afsnijden van toelichtingen. Hun kinderen
    # mogen daarna niet als zelfstandige groepsrekening terugkomen.
    wortels = kinderen.keys() - {t for tak in kinderen.values() for t in tak}
    toelichting = {t for t in kinderen if TOELICHTING.search(t)}
    toelichtingsposten = bereik(kinderen, toelichting)
    wortels -= toelichting
    for kop in toelichting:
        del kinderen[kop]
    koppen = {t for t in kinderen if RESULTAATKOP.fullmatch(t)}
    if koppen:
        koppen &= bereik(kinderen, wortels)
    if titel and not koppen and len(wortels) == 1:
        koppen = wortels
    regels = bereik(kinderen, koppen) - toelichting
    alleen_toelichting = toelichtingsposten - regels
    pre = {kop: [r for r in pre[kop] if r[0] in regels] for kop in kinderen.keys() & regels}

    # Rekenrelaties leveren ook zelfstandig bewijs. Volg de winsttotalen,
    # of een afzonderlijke uitsplitsing van een gepresenteerd groepstotaal.
    totalen = cal.keys() - {t for delen in cal.values() for t in delen}
    # Een winsttotaal uit alleen de toelichting geeft geen toegang tot
    # de groepsrekening, ook niet via een hoger totaal.
    cal = {t: delen for t, delen in cal.items()
           if not TOELICHTING.search(t) and not (t in _WINST and t in alleen_toelichting)}
    totalen &= cal.keys()
    begin = totalen & regels
    if titel or koppen:
        begin |= totalen & _WINST
        # Een los totaal uit de toelichting vraagt zelfstandig groepsbewijs.
        # De groepsomzet of brutowinst min de volledige operationele lasten
        # onderbouwt het bedrag ook als de presentatie het alleen daar herhaalt.
        basis = {*_OMZET, _BRUTO, "ifrs-full:GrossProfit"}
        for totaal in totalen.intersection(tags) - regels:
            delen = cal[totaal]
            posten = bereik(cal, delen)
            if posten & alleen_toelichting or any(_NIET_OPERATIONEEL.search(t) for t in posten):
                continue
            if totaal in alleen_toelichting:
                lasten = _LASTEN if totaal == "us-gaap:OperatingIncomeLoss" else "ifrs-full:OperatingExpense"
                if any(delen == {post: 1, lasten: -1} for post in basis & regels):
                    begin.add(totaal)
            elif (-1 in delen.values() and any(delen.get(t) == 1 for t in basis)
                  and all(t in regels or t.startswith(("us-gaap:", "ifrs-full:")) for t in delen)):
                begin.add(totaal)
    else:
        voor = "ifrs-full:ProfitLossBeforeTax"
        if (voor in cal.get("ifrs-full:ProfitLoss", {})
                and any(t in cal.get(voor, {}) for t in ("ifrs-full:OperatingExpense", *_RESULTAAT))):
            begin |= totalen & {"ifrs-full:ProfitLoss"}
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


def _indeling(presentatie, groepen):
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
        if Counter(t for t in tussen if not t.endswith("Abstract")) != Counter(groepen[totaal]):
            return False
    return regels.index(_VOOR) == regels.index(_OVERIG) + 1


_OMZET_IFRS = "ifrs-full:Revenue"
_LASTEN_IFRS = "ifrs-full:OperatingExpense"
_RENTE = "ifrs-full:InterestExpense"
_VOOR_IFRS = "ifrs-full:ProfitLossBeforeTax"
_DEELNEMINGEN = "ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod"
_GEMENGDE_BATEN = re.compile(r":InterestAndOtherIncome$", re.I)


_BEDRIJFSKOSTEN = {
    "ifrs-full:CostOfSales", "ifrs-full:RawMaterialsAndConsumablesUsed", "ifrs-full:OtherExpenseByNature",
    "ifrs-full:SellingGeneralAndAdministrativeExpense", "ifrs-full:ResearchAndDevelopmentExpense",
    "ifrs-full:ExpenseArisingFromExplorationForAndEvaluationOfMineralResources",
    "ifrs-full:DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss",
}


def _vermengd(posten, feiten, staten):
    # Morningstar Operating Income (20109): alleen omzet en operationele kosten.
    # Deelnemingen en de volledige post rente en overige baten blijven erbuiten.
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
    overige = [t for t in inkomsten if _GEMENGDE_BATEN.search(t)]
    if len(overige) != 1 or inkomsten != {_OMZET_IFRS: 1, _DEELNEMINGEN: 1, overige[0]: 1}:
        return onbekend("De omzet, deelnemingen en rente en overige baten zijn niet eenduidig uitgesplitst.")

    lasten = staat.get(_LASTEN_IFRS, {})
    kosten = lasten.keys() - {_RENTE}
    if (_RENTE not in lasten or not kosten or not kosten <= _BEDRIJFSKOSTEN
            or any(w != 1 for w in lasten.values())):
        return onbekend("De rentelasten zijn niet eenduidig te scheiden van de bedrijfskosten.")
    regels = [t for t in _presentatieregels(presentatie, _OMZET_IFRS, _VOOR_IFRS)
              if not t.endswith("Abstract")]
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
        if _NIET_OPERATIONEEL.search(tag):
            return None, {**onbekend, "reden": f"De operationele indeling is onzeker door de post {tag}."}
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return None, {**onbekend, "reden": reden}
    if not _indeling(presentatie, groepen):
        return None, {**onbekend, "reden": "De presentatie bevestigt de volledige uitsplitsing van de rekenstaat niet."}
    waarden = {t: feiten[t][0] for t in _ROUTE}
    return waarden[_BRUTO] - waarden[_LASTEN], {
        "status": "afgeleid", "rol": rol, "posten": {t: str(waarden[t]) for t in _ROUTE},
        "controle": str(waarden[_VOOR] - waarden[_OVERIG] * staat[_VOOR][_OVERIG]),
    }


def _bedrijfsresultaat(posten, feiten, staten):
    aanwezig = posten.keys() | feiten.keys()
    tags = [t for t in _RESULTAAT if t in aanwezig]
    direct, gescheiden, vermengd = {}, {}, {}
    segment = False
    for rol, (pre, berekening) in staten.items():
        pre, cal, regels, in_segment = _groepsrelaties(rol, pre, berekening, tags, feiten)
        segment |= in_segment
        if not regels:
            continue
        if not regels.isdisjoint(tags):
            direct[rol] = pre, cal
        lasten = (_RENTE in cal.get(_LASTEN_IFRS, {}) and {_LASTEN_IFRS, _RENTE} <= feiten.keys())
        baten = any(_GEMENGDE_BATEN.search(t) for t in regels & feiten.keys())
        # De afleiding controleert de volledige rekentak vanaf winst vóór belasting.
        if lasten or baten:
            vermengd[rol] = pre, berekening
        elif _BRUTO in cal.get(_VOOR, {}):
            gescheiden[rol] = pre, berekening

    if direct:
        if not set(tags) <= feiten.keys():
            return None, {"status": "onbekend", "reden": "Een passend XBRL-groepsfeit ontbreekt."}
        return _gerapporteerd(posten, feiten, direct, tags)
    if vermengd:
        return _vermengd(posten, feiten, vermengd)
    if gescheiden and aanwezig.issuperset(_ROUTE):
        return _gescheiden(posten, feiten, gescheiden)
    if tags and not segment:
        return None, {"status": "onbekend", "reden": "De XBRL-relaties bevestigen geen bedrijfsresultaat van de groep."}
    if aanwezig.issuperset(_ROUTE):
        return None, {"status": "onbekend", "reden": "Geen eenduidige geconsolideerde XBRL-rekenstaat voor winst vóór belasting."}
    reden = ("Alleen segmentwinst gerapporteerd." if segment else
             "De XBRL-relaties bevestigen de operationele indeling niet.")
    return None, {"status": "onbekend", "reden": reden, "gemeld": False}


def _jaar(jaar, publicatie, posten, feiten, staten):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    rij["gemeld"] = ["omzet"] if posten.keys() & {*_OMZET, _INCLUSIEF} else []
    resultaat, keuze = _bedrijfsresultaat(posten, feiten, staten)
    # Goederenomzet kan een deelpost zijn. Alleen de sluitende groepsstaat
    # mag deze oudere tag als de volledige omzet aanwijzen.
    goederen = (keuze.get("status") == "afgeleid" and _GOEDEREN in posten
                and staten[keuze["rol"]][1].get(_BRUTO) == {_GOEDEREN: 1, _GOEDERENKOSTEN: -1})
    if goederen and "omzet" not in rij["gemeld"]:
        rij["gemeld"].append("omzet")
    omzet, tags, reden = _omzet(posten, goederen)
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
        if (len(gemeld) > 1 and _INCLUSIEF not in gemeld and _bedrag(posten, gemeld) is None
                and not any("excise" in t.lower() for t in posten)
                and all(feiten.get(t, (None,))[0] is not None and posten[t] == {feiten[t][0]} for t in gemeld)):
            rij["omzetposten"] = {t: str(feiten[t][0]) for t in gemeld}
    if resultaat is not None:
        rij["resultaat"] = str(resultaat)
        rij["bronposten"]["resultaat"] = list(keuze["posten"])
    else:
        redenen.append(keuze["reden"])
    if redenen:
        rij["reden"] = ". ".join(redenen)
    return rij


_PENSIOEN = "us-gaap:DefinedBenefitPlanNetPeriodicBenefitCost"
_DIENSTTIJD = "us-gaap:DefinedBenefitPlanServiceCost"


def _pensioen(oud, nieuw, feiten, vorige_feiten):
    # De verschuiving tussen beide kostengroepen moet volledig aansluiten
    # op het verschil tussen de totale pensioenlast en de diensttijdkosten.
    if not all(k["status"] == "afgeleid" and set(k["posten"]) == set(_ROUTE) for k in (oud, nieuw)):
        return False
    winst = "us-gaap:NetIncomeLoss"
    netto = feiten.get(winst, (None,))[0]
    if netto is None or vorige_feiten.get(winst, (None,))[0] != netto:
        return False
    (totaal, mt), (dienst, md) = (feiten.get(t, (None, None)) for t in (_PENSIOEN, _DIENSTTIJD))
    if totaal is None or dienst is None or abs(totaal - dienst) <= mt + md:
        return False
    verschil = {t: Decimal(nieuw["posten"][t]) - Decimal(oud["posten"][t]) for t in _ROUTE}
    return (verschil[_BRUTO] == verschil[_VOOR] == 0
            and verschil[_LASTEN] == verschil[_OVERIG] == dienst - totaal)


def _herziening(rij, opgaven, bewijs, sec_feiten, peildatum, controle):
    bronnen = rij.get("bronnen", {})
    samen = set(bronnen.get("omzet", ())).intersection(bronnen.get("resultaat", ()))
    if not samen or rij.get("marge_reden"):
        return
    context = rij["start"], rij["datum"], rij["valuta"]
    versies = {p.referentie: (p, feiten) for (p, sleutel), (_, _, feiten) in opgaven.items()
               if sleutel == context}
    oude = [o for o in rij["opgaven"] if o.get("omzet") is not None
            and (o["start"], o["datum"], o["valuta"]) == context]
    # Een latere herhaling zonder toelichting maakt de verkoop niet ongedaan.
    herzien = False
    afzonderlijk = set()
    for ref in samen:
        pub, feiten = versies[ref]
        afgestoten = feiten.get(voortgezet.OMZET, (None,))[0]
        if not afgestoten:
            continue
        if any(eerder(versies[o["referentie"]][0], pub)
               and Decimal(o["omzet"]) == Decimal(rij["omzet"]) + afgestoten for o in oude):
            herzien = True
        if feiten.get(voortgezet.RESULTAAT, (None,))[0] is not None:
            herzien = True
            if voortgezet.afzonderlijk(feiten, bewijs(ref)[1]):
                afzonderlijk.add(ref)
    if herzien:
        voortgezet.pas_toe(rij, afzonderlijk, bewijs, sec_feiten, peildatum, controle)
        return

    # Alleen een al goedgekeurde volledige balans bij dezelfde omzet kan
    # ook het anders ingedeelde resultaat dragen. De bron van de teller blijft intact.
    keuze = rij["onderbouwing"]["resultaat"]
    if "rendementsbeperking" not in rij or keuze["referentie"] not in samen:
        return
    pub, feiten = versies[keuze["referentie"]]
    volledig = set(bronnen["omzet"]).intersection(bronnen["begin"], bronnen["eind"])
    for oud in oude:
        ref = oud["referentie"]
        eerder_pub, vorige_feiten = versies[ref]
        if (ref in volledig and eerder(eerder_pub, pub)
                and _pensioen(oud["onderbouwing"]["resultaat"], keuze, feiten, vorige_feiten)):
            rij.pop("rendementsbeperking")
            keuze["reden"] = (f"Het verschil met {ref} sluit aan op de herindeling van pensioenlasten. "
                              "Omzet, brutowinst, winst vóór belasting en nettowinst bleven gelijk.")
            keuze["herindeling"] = {t: str(feiten[t][0]) for t in (_PENSIOEN, _DIENSTTIJD)}
            return


def _kosten(rij, opgaven):
    """Neem de twee gerapporteerde bedragen samen over bij de gekozen omzet."""
    bronnen = rij.get("bronnen", {})
    samen = set(bronnen.get("omzet", ())).intersection(bronnen.get("resultaat", ()))
    if not samen or rij.get("marge_reden"):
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
        bruto = "ifrs-full:GrossProfit" if p.verslagperiode else _BRUTO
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


def normaliseer(kenmerken, bestanden):
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    pakketten, inline = {}, {}
    if "ESEF-register" in bestanden and kenmerken.lei:
        leveringen = esef(bestanden, kenmerken.lei, pakketten, per_rol=True, inline=inline)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        feiten = sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})
        herzien = herzieningen(feiten, bestanden, kenmerken.cik, reeks)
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

    def balans(stand, posten, ifrs):
        _balans(stand, posten, ifrs)
        if not ifrs:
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
        return _jaar(jaar, publicatie, posten, feiten, staten)

    try:
        jaren = jaarreeks(leveringen, tijd.date(), _RESULTATENREKENING | KAS_EN_WINST, maak_jaar, "resultaat",
                           balans, _BALANS.keys(), omzet="omzet", deelopgave=kasgegevens)
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    @cache
    def bruto_per_publicatie(publicatie):
        return bruto_kasuitgaven(*inline[publicatie]) if publicatie in inline else {}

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
    return {**reeks, "jaren": jaren, "reden": None}


def _balans(stand, posten, ifrs):
    for veld, (us_gaap, ifrs_full) in _BALANS.items():
        tag = ifrs_full if ifrs else us_gaap
        waarde = _bedrag(posten, [tag])
        if tag in posten and (waarde is None or waarde < 0):
            stand["onvolledig"] = True
        if waarde is not None and waarde >= 0:
            stand[veld] = stand["bronposten"][tag] = str(waarde)
