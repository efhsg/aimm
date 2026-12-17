"""Geconsolideerde jaarbedragen uit ESEF en SEC Companyfacts."""

import json
import re
from decimal import Decimal

from .identificatie import sec_bron
from .xbrl import esef, jaarreeks, sec, sluit_aan

_POSTEN = {
    "InterestIncomeExpenseNet": "rente",
    "NoninterestIncome": "overig",
    "NoninterestExpense": "kosten",
    "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest": "voor_belasting",
}


def _jaarbedragen(opties):
    # Alleen gevraagde posten bepalen welke periode en valuta bij elkaar horen.
    aantal = max(map(len, opties.values()))
    passend = [sleutel for sleutel, posten in opties.items() if len(posten) == aantal]
    rij = dict.fromkeys(_POSTEN.values())
    if len(passend) != 1:
        return {**rij, "reden": "Periode of valuta is niet eenduidig"}

    sleutel, = passend
    start, einde, valuta = sleutel
    rij.update(start=start, datum=einde, valuta=valuta)
    posten = opties[sleutel]
    for naam, waarden in posten.items():
        if len(waarden) == 1 and None not in waarden:
            rij[naam] = str(next(iter(waarden)))

    afwijkend = [k for k, andere in opties.items() if andere.keys() - posten.keys()]
    if afwijkend:
        verschillen = []
        if any(k[:2] != sleutel[:2] for k in afwijkend):
            verschillen.append("periode")
        if any(k[2] != valuta for k in afwijkend):
            verschillen.append("valuta")
        rij["reden"] = "Afwijkende " + " en ".join(verschillen) + " bij de ontbrekende post"
    return rij


def _rij(jaar, publicatie, opties):
    """De bedragen van één boekjaar zoals één publicatie ze rapporteert."""
    bedragen = _jaarbedragen({
        k: {_POSTEN[tag]: posten["us-gaap:" + tag] for tag in _POSTEN if "us-gaap:" + tag in posten}
        for k, posten in opties.items()
    })
    rente, overig = bedragen["rente"], bedragen["overig"]
    inkomsten = str(Decimal(rente) + Decimal(overig)) if rente is not None and overig is not None else None
    bronposten = {naam: [f"us-gaap:{tag}"] for tag, naam in _POSTEN.items() if bedragen[naam] is not None}
    if inkomsten is not None:
        bronposten["inkomsten"] = bronposten["rente"] + bronposten["overig"]
    return {"jaar": jaar, "publicatie": publicatie.gepubliceerd, "referentie": publicatie.referentie,
            "schaal": 1, "bronposten": bronposten, "inkomsten": inkomsten, **bedragen}


_INKOMSTEN = {"ifrs-full:Revenue", "ifrs-full:RevenueAndOperatingIncome"}
_KOSTEN = "ifrs-full:OperatingExpense"
_KREDIETVERLIEZEN = {
    "ifrs-full:ImpairmentLossOnFinancialAssets",
    "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9",
}
_KREDIETANKERS = _KREDIETVERLIEZEN | {"ifrs-full:ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances"}
_NETTORENTE = "ifrs-full:InterestRevenueExpense"
_VOOR_BELASTING = "ifrs-full:ProfitLossBeforeTax"
_RESULTAATPOSTEN = _INKOMSTEN | {_KOSTEN, _NETTORENTE, _VOOR_BELASTING, "ifrs-full:ProfitLoss"}


def _onderdelen(staat, totaal, pad=()):
    if totaal in pad:
        raise ValueError("Cirkel in de ESEF-rekenrelaties.")
    for deel, gewicht in staat.get(totaal, {}).items():
        yield deel, gewicht
        for post, factor in _onderdelen(staat, deel, (*pad, totaal)):
            yield post, gewicht * factor


def _volledige_baten(staat, totaal, inkomsten, krediet):
    # Volg de baten naar het resultaat vóór belasting. Een afzonderlijke
    # batenpost naast het totaal maakt dat totaal onvolledig.
    if totaal == inkomsten:
        return True
    takken = staat.get(totaal, {})
    for tak, gewicht in takken.items():
        if gewicht != 1 or not _volledige_baten(staat, tak, inkomsten, krediet):
            continue
        # Na een resultaat vóór kredietlasten kunnen nog eigen posten
        # bij de kredietlast staan. Dat is geen uitsplitsing van de baten.
        daarnaast = {post for post, w in takken.items() if w > 0 and post != tak}
        if not daarnaast:
            return True
        if not krediet.intersection(takken) or _KOSTEN not in dict(_onderdelen(staat, tak)):
            return False
        return all(not post.startswith("ifrs-full:") and post not in staat
                   and not re.search("Income|Revenue|Trading|Fee|Commission", post, re.I)
                   for post in daarnaast)
    return False


_BRUTO = "ifrs-full:GrossProfit"
_BEHEER = "ifrs-full:AdministrativeExpense"
_AFSCHRIJVING = "ifrs-full:DepreciationAndAmortisationExpense"
_PERSONEEL = "ifrs-full:EmployeeBenefitsExpense"


def _brutobaten(staat, ankers, delen):
    # Onder de brutobaten staan nog afzonderlijke verkoopresultaten,
    # voorzieningen en waardeverminderingen. Geen extra bedrijfsbaten.
    resultaat = staat[_VOOR_BELASTING]
    baten = staat.get(_BRUTO, {})
    if not (resultaat.get(_BRUTO) == 1 and not {_BEHEER, _AFSCHRIJVING, _KOSTEN, _PERSONEEL}.intersection(delen)
            and baten.get("ifrs-full:FeeAndCommissionIncome") == 1
            and baten.get("ifrs-full:FeeAndCommissionExpense") == -1
            and any(resultaat.get(t) == -1 for t in _KREDIETVERLIEZEN)):
        return False
    for post, gewicht in resultaat.items():
        if gewicht == -1 or post in {_BRUTO, "ifrs-full:GainRecognisedInBargainPurchaseTransaction"}:
            continue
        if not (gewicht == 1 and post not in staat
                and re.search(r":(GainsLosses|Ganancias).*(Disposals|HeldForSale|Enajenaciones|Venta)", post)
                and (("ifrs-full:ProfitLoss", post) in ankers or (_VOOR_BELASTING, post) in ankers)):
            return False
    return True


def _ankers_van(post, ankers):
    # Een eigen begrip kan zowel breder als smaller zijn dan een standaardpost.
    return {b for a, b in ankers if a == post} | {a for a, b in ankers if b == post}


def _afleiding(staat, ankers):
    resultaat = staat[_VOOR_BELASTING]
    posten = [post for post, _ in _onderdelen(staat, _VOOR_BELASTING)]
    if len(set(posten)) != len(posten):
        return  # overlappende takken
    if any(resultaat == {t: 1, _KOSTEN: -1} for t in _INKOMSTEN):
        # Alleen personeel, overige bedrijfskosten en één kredietlast.
        lasten = staat.get(_KOSTEN, {})
        if len(lasten) != 3 or lasten.get(_PERSONEEL) != 1 or set(lasten.values()) != {1}:
            return
        eigen = lasten.keys() - {_PERSONEEL}
        for post in eigen:
            if post in staat or (_KOSTEN, post) not in ankers:
                return
        krediet = [post for post in eigen if any((post, t) in ankers for t in _KREDIETVERLIEZEN)]
        if len(krediet) == 1:
            overig, = eigen - set(krediet)
            if (_ankers_van(krediet[0], ankers) <= _KREDIETANKERS | {_KOSTEN}
                    and _ankers_van(overig, ankers) == {_KOSTEN}
                    and re.fullmatch(r"[^:]+:OtherOperatingExpenses?", overig)
                    and re.search("CreditLoss|LoanLoss|LoanImpairment", krediet[0], re.I)):
                return _KOSTEN, -1, krediet[0]

    if resultaat.get(_BEHEER) != -1 or resultaat.get(_AFSCHRIJVING) != -1:
        return
    if not _brutobaten(staat, ankers, dict(_onderdelen(staat, _BRUTO))):
        return
    beheer = staat.get(_BEHEER, {})
    if len(beheer) != 2 or beheer.get(_PERSONEEL) != 1 or _AFSCHRIJVING in staat:
        return
    overig, = beheer.keys() - {_PERSONEEL}
    if (beheer[overig] != 1 or overig in staat or (_BEHEER, overig) not in ankers
            or _ankers_van(overig, ankers) != {_BEHEER}
            or re.search("Depreciation|Amortisation|Interest|CreditLoss|LoanLoss", overig)):
        return
    # Extra lasten mogen geen derde bedrijfskostenpost zijn.
    uitzonderingen = {"ifrs-full:Provisions", "ifrs-full:ImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss"}
    for post, gewicht in resultaat.items():
        if gewicht == -1 and post not in _KREDIETVERLIEZEN | {_BEHEER, _AFSCHRIJVING}:
            if not _ankers_van(post, ankers) <= uitzonderingen or not any((t, post) in ankers for t in uitzonderingen):
                return
    return _BEHEER, 1, _AFSCHRIJVING


def _passend(staat, ankers):
    # De rekenrelaties bewijzen de plaats van een totaal. We rekenen geen bedragen terug.
    resultaat = dict(_onderdelen(staat, _VOOR_BELASTING))
    # Een naam kan op kredietverlies wijzen, maar bewijst geen afzonderlijke kredietlast.
    apart = any(resultaat.get(t) == -1 for t in _KREDIETVERLIEZEN)
    krediet = {t for t in resultaat if t in _KREDIETANKERS
               or _ankers_van(t, ankers) & _KREDIETANKERS
               or re.search("IFRS9|CreditLoss|LoanLoss|LoanImpairment", t, re.I)}
    for tag in (_INKOMSTEN | {_BRUTO}) & resultaat.keys():
        delen = dict(_onderdelen(staat, tag))
        if (resultaat[tag] == 1 and staat.get(tag, {}).get(_NETTORENTE) == 1
                and len(staat[tag]) > 1 and not krediet.intersection(delen)
                and (_brutobaten(staat, ankers, delen) if tag == _BRUTO else
                     _volledige_baten(staat, _VOOR_BELASTING, tag, _KREDIETVERLIEZEN))):
            yield tag
    kosten = dict(_onderdelen(staat, _KOSTEN))
    # Bij eigen kostenbegrippen moet de staat kredietverliezen apart plaatsen.
    if (resultaat.get(_KOSTEN) == -1 and kosten.get(_PERSONEEL) == 1
            and any("Depreciation" in t and w == 1 for t, w in kosten.items())
            and (apart or all(t.startswith("ifrs-full:") for t in kosten))
            and not krediet.intersection(kosten)
            and not any(re.search("Interest|FinanceCost|FinancingCost|BorrowingCost|IncomeTax", t, re.I)
                        for t in kosten)):
        yield _KOSTEN


def _esef_jaar(jaar, publicatie, opties, staten, ankers=(), marges=None):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, inkomsten=None, kosten=None)
    kandidaten = [k for k, posten in opties.items() if posten.keys() & (_INKOMSTEN | {_KOSTEN, _VOOR_BELASTING})]
    if not kandidaten:
        kandidaten = [k for k, posten in opties.items() if _BRUTO in posten]
    if len(kandidaten) > 1:
        return {**rij, "reden": "Periode of valuta is niet eenduidig"}
    if not kandidaten:
        return rij
    sleutel, = kandidaten
    start, einde, valuta = sleutel
    rij.update(start=start, datum=einde, valuta=valuta)
    waarden = {tag: next(iter(v)) for tag, v in opties[sleutel].items() if len(v) == 1 and None not in v}
    if _VOOR_BELASTING in waarden:
        rij["voor_belasting"] = str(waarden[_VOOR_BELASTING])
        rij["bronposten"]["voor_belasting"] = [_VOOR_BELASTING]
    # Tegenstrijdige rekenstaten mogen elkaar niet aanvullen.
    staten = [staat for staat in staten if _VOOR_BELASTING in staat]
    bewijzen = [set(_passend(staat, ankers)) for staat in staten]
    passend = set.intersection(*bewijzen) if bewijzen else set()
    for naam, tags in (("inkomsten", _INKOMSTEN), ("kosten", {_KOSTEN})):
        keuzes = passend & tags & opties[sleutel].keys()
        if naam == "inkomsten" and not keuzes and _BRUTO in passend and _BRUTO in waarden:
            keuzes = {_BRUTO}
        if len(keuzes) == 1:
            tag, = keuzes
            if tag in waarden:
                rij[naam] = str(waarden[tag])
                rij["bronposten"][naam] = [tag]
    if _KOSTEN not in passend:
        formules = {_afleiding(staat, ankers) for staat in staten}
        if len(formules) == 1 and None not in formules:
            eerste, teken, tweede = formules.pop()
            afronding = marges.get(sleutel, {}) if marges else {}
            if (eerste in waarden and tweede in waarden
                    and all(sluit_aan(s, eerste, opties[sleutel], waarden, afronding) for s in staten)):
                rij["kosten"] = str(waarden[eerste] + teken * waarden[tweede])
                rij["bronposten"]["kosten"] = [eerste, tweede]
    ontbreekt = [label for veld, label in (("inkomsten", "inkomsten"), ("kosten", "bedrijfskosten"))
                 if rij[veld] is None]
    if ontbreekt:
        rij["reden"] = "Geen eenduidig onderbouwd ESEF-totaal voor " + " en ".join(ontbreekt)
    return rij


def _eigen_vermogen(stand, posten, ifrs):
    if ifrs:
        totaal = "ifrs-full:Equity"
        aandeelhouders = "ifrs-full:EquityAttributableToOwnersOfParent"
        activa, verplichtingen = "ifrs-full:Assets", "ifrs-full:Liabilities"
        passiva = "ifrs-full:EquityAndLiabilities"
        minderheid = "ifrs-full:NoncontrollingInterests"
    else:
        totaal = "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
        aandeelhouders = "us-gaap:StockholdersEquity"
        activa, verplichtingen = "us-gaap:Assets", "us-gaap:Liabilities"
        passiva = "us-gaap:LiabilitiesAndStockholdersEquity"
        minderheid = "us-gaap:MinorityInterest"

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if len(waarden) != 1 or None in waarden:
            return
        bedragen[tag] = next(iter(waarden))

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    stand["bronposten"].update({tag: str(v) for tag, v in bedragen.items()})
    if totaal not in posten:
        # Voorwaarden van de afleiding, geen gerapporteerde bronposten.
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def _esef_reeks(lei, bestanden):
    tijd = max(b.opgehaald_op for b in bestanden.values())
    staten = {}

    def maak_jaar(jaar, publicatie, opties):
        return _esef_jaar(jaar, publicatie, opties, *staten[publicatie])

    try:
        jaren = jaarreeks(esef(bestanden, lei, staten), tijd.date(), _RESULTAATPOSTEN, maak_jaar, "voor_belasting",
                          _eigen_vermogen, {"vermogen"})
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige ESEF-levering.") from fout
    reden = None
    if not any(r["bronposten"] for r in jaren):
        jaren = []
        reden = "Geen bruikbare XBRL-jaarbedragen voor deze bank."
    return dict(model="bank", bron="ESEF", grondslag="IFRS", verslag="ESEF", jaren=jaren,
                opgehaald_op=tijd.isoformat(), reden=reden)


def normaliseer(kenmerken, bestanden):
    if kenmerken.lei and "ESEF-register" in bestanden:
        return _esef_reeks(kenmerken.lei, bestanden)
    verwacht_cik = kenmerken.cik
    bestand = bestanden.get("SEC")
    reeks = {"model": "bank", "bron": "SEC" if bestand else "EODHD",
             "opgehaald_op": (bestand or bestanden["EODHD"]).opgehaald_op.isoformat(), "jaren": []}
    if not verwacht_cik and "GLEIF" in bestanden:
        return {**reeks, "reden": "Geen kostenratio. Er zijn geen eenduidige XBRL-jaarcijfers voor deze bank."}
    if not verwacht_cik:
        return {**reeks, "reden": "Geen kostenratio. De SEC-identificatie (CIK) ontbreekt of is ongeldig bij EODHD."}
    if not bestand:
        return {**reeks, "reden": "Haal de SEC-jaarcijfers op voor de kostenratio."}
    bron = sec_bron(bestand, verwacht_cik)
    try:
        jaren = jaarreeks([(None, sec(bron["facts"]["us-gaap"]))], bestand.opgehaald_op.date(), None, _rij, "voor_belasting",
                          _eigen_vermogen, {"vermogen"})
    except (ValueError, KeyError, TypeError, AttributeError):
        jaren = []
    if not any(r.get(k) is not None for r in jaren for k in _POSTEN.values()):
        return {**reeks, "reden": "Geen bruikbare US GAAP-jaarcijfers voor de kostenratio in SEC-jaarverslagen (10-K)."}
    return {**reeks, "reden": None, "jaren": jaren, "grondslag": "10-K · US GAAP", "verslag": "SEC 10-K"}
