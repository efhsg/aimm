"""Gerapporteerde en afgeleide geconsolideerde jaarbedragen."""

import json
import re
from functools import cache

from .identificatie import sec_bron
from .sec_xbrl import indiening
from .xbrl import esef, jaarreeks, sec, sluit_aan

_BALANS = {
    "activa": ("us-gaap:Assets", "ifrs-full:Assets"),
    "kortlopend": ("us-gaap:LiabilitiesCurrent", "ifrs-full:CurrentLiabilities"),
}
_OMZET = ("ifrs-full:Revenue", "us-gaap:Revenues",
          "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "us-gaap:SalesRevenueNet")
_RESULTAAT = ("ifrs-full:ProfitLossFromOperatingActivities", "us-gaap:OperatingIncomeLoss")
_BELASTING = "ifrs-full:TaxExpenseOtherThanIncomeTaxExpense"
_INCLUSIEF = "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax"
_JAARPOSTEN = {*_OMZET, *_RESULTAAT, _INCLUSIEF}
_RESULTATENREKENING = _JAARPOSTEN | {
    "us-gaap:GrossProfit", "us-gaap:NetIncomeLoss", "us-gaap:ProfitLoss",
    "ifrs-full:GrossProfit", "ifrs-full:ProfitLoss",
}


def _bedrag(posten, tags):
    waarden = {v for tag in tags for v in posten.get(tag, ())}
    if len(waarden) == 1:
        return next(iter(waarden))


def _omzet(posten):
    tags = [t for t in _OMZET if t in posten]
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

    kostprijs = _bedrag(posten, ["us-gaap:CostOfGoodsAndServicesSold", "us-gaap:CostOfRevenue"])
    bruto = _bedrag(posten, ["us-gaap:GrossProfit"])
    if kostprijs is not None and bruto is not None and omzet - kostprijs - bruto > abs(omzet) / 1000:
        return None, [], ("Omzet sluit niet aan op kostprijs en brutowinst. "
                          "Netto-omzet exclusief accijnzen is niet eenduidig gerapporteerd.")
    return omzet, tags, None


_BRUTO = "us-gaap:GrossProfit"
_LASTEN = "us-gaap:OperatingExpenses"
_VOOR = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
_OVERIG = "us-gaap:NonoperatingIncomeExpense"
_ROUTE = (_BRUTO, _LASTEN, _VOOR, _OVERIG)


def _gerapporteerd(posten, feiten, staten):
    # Companyfacts blijft beschikbaar als de instantie ontbreekt. Combineer
    # alleen dezelfde periode en valuta en overschrijf geen afwijkende bedragen.
    bedragen = {t: _bedrag(posten, [t]) for t in posten}
    for t, (v, _) in feiten.items():
        bedragen[t] = v if t not in bedragen or bedragen[t] == v else None
    tags = [t for t in _RESULTAAT if t in bedragen]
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
    return waarde, {"status": "gerapporteerd", "posten": {t: str(waarde) for t in tags}}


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


def _controleer_bedragen(staat, volgorde, posten, feiten):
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


def _indeling(presentatie, groepen):
    # Volg de volgorde over tussenkoppen heen. Elke geldpost tussen
    # brutowinst en winst vóór belasting moet in de uitsplitsing passen.
    bezocht = set()

    def volg(wortel):
        resterend = [wortel]
        while resterend:
            tag = resterend.pop()
            if tag in bezocht:
                raise ValueError
            bezocht.add(tag)
            yield tag
            kinderen = presentatie.get(tag, {})
            if len(set(kinderen.values())) != len(kinderen):
                raise ValueError
            resterend.extend(sorted(kinderen, key=kinderen.get, reverse=True))

    wortels = presentatie.keys() - {t for groep in presentatie.values() for t in groep}
    try:
        regels, = [lijst for t in wortels if _VOOR in (lijst := list(volg(t)))]
    except ValueError:
        return False
    if [t for t in regels if t in _ROUTE] != [_BRUTO, _LASTEN, _OVERIG, _VOOR]:
        return False
    if not groepen[_BRUTO] <= set(regels[:regels.index(_BRUTO)]):
        return False
    for begin, totaal in ((_BRUTO, _LASTEN), (_LASTEN, _OVERIG)):
        tussen = regels[regels.index(begin) + 1:regels.index(totaal)]
        if {t for t in tussen if not t.endswith("Abstract")} != groepen[totaal]:
            return False
    return regels.index(_VOOR) == regels.index(_OVERIG) + 1


def _afgeleid(posten, feiten, staten):
    onbekend = {"status": "onbekend"}
    if "ifrs-full:OperatingExpense" in posten and "ifrs-full:InterestExpense" in posten:
        rente = any("ifrs-full:InterestExpense" in staat.get("ifrs-full:OperatingExpense", {})
                    for _, staat in staten.values())
        gemengd = any(re.search(r"interestandotherincome$", t, re.I) for t in posten)
        if rente or gemengd:
            redenen = []
            if rente:
                redenen.append("De operationele lasten bevatten rente.")
            if gemengd:
                redenen.append("Rente en overige baten zijn samengevoegd.")
            return None, {**onbekend, "reden": " ".join(redenen) + " Het operationele deel is onzeker."}
    if not feiten and not staten and all(t in posten for t in _ROUTE):
        return None, {**onbekend, "reden": (
            "De vier bedragen staan in SEC Companyfacts. Zonder bruikbare XBRL-feiten en "
            "rekenrelaties uit de indiening zijn de indeling en bronprecisie niet te controleren.")}
    if not feiten or not staten:
        return None, {**onbekend, "reden": (
            "Geen bedrijfsresultaat gemeld. De XBRL-gegevens bevestigen de operationele indeling niet.")}

    kandidaten = [(rol, pre, cal) for rol, (pre, cal) in staten.items() if _VOOR in cal and _BRUTO in cal[_VOOR]]
    if len(kandidaten) != 1:
        return None, {**onbekend, "reden": "Geen eenduidige rekenstaat voor winst vóór belasting."}
    rol, presentatie, staat = kandidaten[0]
    if not presentatie:
        return None, {**onbekend, "reden": "Een bruikbare XBRL-presentatie bij de rekenstaat ontbreekt."}
    if (not re.search(r"(consolidated|statements?of).*(income|operations|earnings|profit)", rol, re.I)
            or re.search(r"segment|unconsolidated|parentonly|detail", rol, re.I)):
        return None, {**onbekend, "reden": "Geen herkenbare geconsolideerde resultatenrekening."}
    uitsplitsing = _uitsplitsing(staat)
    if uitsplitsing is None:
        return None, {**onbekend, "reden": "De rekenstaat verdeelt de posten niet eenduidig over de resultatenrekening."}
    groepen, volgorde = uitsplitsing
    for tag in sorted(groepen[_LASTEN] | groepen[_BRUTO]):
        if re.search(r"interest|nonoperating", tag, re.I):
            return None, {**onbekend, "reden": f"De operationele indeling is onzeker door de post {tag}."}
    if reden := _controleer_bedragen(staat, volgorde, posten, feiten):
        return None, {**onbekend, "reden": reden}
    if not _indeling(presentatie, groepen):
        return None, {**onbekend, "reden": "De presentatie bevestigt de volledige uitsplitsing van de rekenstaat niet."}
    waarden = {t: feiten[t][0] for t in _ROUTE}
    return waarden[_BRUTO] - waarden[_LASTEN], {
        "status": "afgeleid", "rol": rol, "posten": {t: str(waarden[t]) for t in _ROUTE},
        "controle": str(waarden[_VOOR] - waarden[_OVERIG] * staat[_VOOR][_OVERIG]),
    }


def _jaar(jaar, publicatie, posten, feiten, staten):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    rij["gemeld"] = ["omzet"] if posten.keys() & {*_OMZET, _INCLUSIEF} else []
    omzet, tags, reden = _omzet(posten)
    direct = any(t in posten or t in feiten for t in _RESULTAAT)
    strategie = _gerapporteerd if direct else _afgeleid
    resultaat, keuze = strategie(posten, feiten, staten)
    keuze.update(referentie=publicatie.referentie, publicatie=publicatie.gepubliceerd)
    rij["onderbouwing"] = {"resultaat": keuze}
    if direct or all(t in posten or t in feiten for t in _ROUTE):
        rij["gemeld"].append("resultaat")
    redenen = [reden] if reden else []
    if omzet is not None:
        rij["omzet"] = str(omzet)
        rij["bronposten"]["omzet"] = tags
    if resultaat is not None:
        rij["resultaat"] = str(resultaat)
        rij["bronposten"]["resultaat"] = list(keuze["posten"])
    else:
        redenen.append(keuze["reden"])
    if redenen:
        rij["reden"] = ". ".join(redenen)
    return rij


def normaliseer(kenmerken, bestanden):
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    pakketten = {}
    if "ESEF-register" in bestanden and kenmerken.lei:
        leveringen = esef(bestanden, kenmerken.lei, pakketten)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        leveringen = [(None, sec(sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})))]
        reeks.update(bron="SEC", grondslag="10-K · US GAAP")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())

    @cache
    def bewijs(nummer):
        return indiening(bestanden, nummer, kenmerken.cik)

    def maak_jaar(jaar, publicatie, sleutel, posten):
        if publicatie in pakketten:
            berekeningen, _, marges = pakketten[publicatie]
            staten = {i: ({}, staat) for i, staat in enumerate(berekeningen)}
            feiten = {t: (_bedrag(posten, [t]), m) for t, m in marges.get(sleutel, {}).items()}
            return _jaar(jaar, publicatie, posten, feiten, staten)
        perioden, staten = bewijs(publicatie.referentie)
        return _jaar(jaar, publicatie, posten, perioden.get(sleutel, {}), staten)

    try:
        jaren = jaarreeks(leveringen, tijd.date(), _RESULTATENREKENING, maak_jaar, "resultaat",
                           _balans, _BALANS.keys(), omzet="omzet")
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    for rij in jaren:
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
