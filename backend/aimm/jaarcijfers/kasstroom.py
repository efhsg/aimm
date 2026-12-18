"""Eén geconsolideerde kasopgave per boekjaar, inclusief de bron van elke aftrek."""

import re

from .publicaties import laatste
from .xbrl import sluit_aan

_IFRS = "ifrs-full:"
_US = "us-gaap:"
_KAS = _IFRS + "CashFlowsFromUsedInOperatingActivities"
_US_KAS = _US + "NetCashProvidedByUsedInOperatingActivities"
KASPOSTEN = {_KAS, _KAS + "ContinuingOperations", _US_KAS, _US_KAS + "ContinuingOperations"}


def _indeling(posten, activiteit):
    """Zonder linkbase alleen herkenbare kasposten met een controleerbaar teken."""
    positief = ("OtherInflowsOutflowsOfCash", "ProceedsFrom", "CashFlowsFromLosingControl",
                "DividendsReceived", "InterestReceived")
    negatief = ("PurchaseOf", "CashFlowsUsedInObtainingControl", "OtherCashPayments", "InterestPaid",
                "RepaymentsOf", "PaymentsOf", "DividendsPaid")
    indeling = {}
    for tag in posten:
        prefix, _, naam = tag.partition(":")
        if prefix == "ifrs-full" and naam.endswith("ClassifiedAs" + activiteit):
            if naam.startswith(positief):
                indeling[tag] = 1
            elif naam.startswith(negatief):
                indeling[tag] = -1
            else:
                return {}
        elif activiteit == "InvestingActivities" and naam == "LeasePaymentsReceivedOnLeaseReceivables":
            indeling[tag] = 1
        elif activiteit == "FinancingActivities":
            if tag == _IFRS + "CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings":
                indeling[tag] = 1
            if tag == _IFRS + "PaymentsToAcquireOrRedeemEntitysShares":
                indeling[tag] = -1
    return indeling


# Deze uitgaven kopen bedrijven of financiële beleggingen, geen bedrijfsmiddelen.
_OVERIGE_AANKOPEN = {
    _IFRS + "CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities",
    _IFRS + "OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities",
    _IFRS + "CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities",
    _US + "PaymentsToAcquireBusinessesNetOfCashAcquired",
    _US + "PaymentsToAcquireAvailableForSaleSecurities",
    _US + "PaymentsToAcquireInvestments",
}
_SOFTWARE = re.compile(r"(?:PaymentsFor|ExpendituresFor|CashPaidFor)?Capitali[sz]edSoftwareDevelopment(?:Costs)?"
                       r"(?:ClassifiedAsInvestingActivities)?", re.I)


def _investeringen(delen, posten, materieel, immaterieel, ankers):
    """Classificeer elke afzonderlijke uitgave van de gecontroleerde investeringsstaat."""
    aankopen = []
    for tag, gewicht in delen.items():
        if tag in _OVERIGE_AANKOPEN:
            continue
        if gewicht == 1:
            if next(iter(posten[tag])) < 0 and tag not in {
                _IFRS + "CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities",
                _IFRS + "OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities",
            }:
                return None
            continue
        if gewicht != -1:
            return None
        ouders = {breed for breed, smal in ankers if smal == tag}
        if tag in (materieel, immaterieel) or (ouders and ouders <= {materieel, immaterieel}):
            aankopen.append(tag)
        elif not ouders and _SOFTWARE.fullmatch(tag.partition(":")[2]):
            aankopen.append(tag)
        else:
            return None
    return aankopen


def _uitsplitsing(posten, staten, marges, totaal, alternatief):
    sommen = [staat[totaal] for _, staat in staten.values() if totaal in staat]
    if not sommen and totaal not in posten:
        return {}
    if not sommen and len(alternatief) > 1:
        sommen = [alternatief]
    if not sommen or any(som != sommen[0] for som in sommen):
        return None
    delen = sommen[0]
    waarden = {}
    for tag in (totaal, *delen):
        feiten = posten.get(tag, ())
        if len(feiten) != 1 or None in feiten:
            return None
        waarden[tag] = next(iter(feiten))
    if sluit_aan({totaal: delen}, totaal, posten, waarden, marges):
        return delen


def kasopgave(opties, ankers_per_publicatie=None):
    # Meng geen herzien resultaat met betalingen uit een oudere publicatie.
    kasopties = [k for k, (posten, _, _) in opties.items() if posten.keys() & KASPOSTEN] or list(opties)
    recent = laatste({pub for pub, sleutel in kasopties})
    kandidaten = [k for k in kasopties if k[0] in recent]
    if len(kandidaten) != 1:
        return {"reden": "Geen eenduidige publicatie, periode of valuta voor de kasstromen."}
    pub, sleutel = kandidaten[0]
    start, datum, valuta = sleutel
    posten, staten, feiten = opties[pub, sleutel]
    ankers = (ankers_per_publicatie or {}).get(pub, ())
    # SEC-bedrijfseigen feiten staan alleen in de bijlage van deze indiening.
    if not pub.verslagperiode:
        posten = {**posten, **{t: {v} for t, (v, _) in feiten.items() if t not in posten}}
    marges = {t: m for t, (_, m) in feiten.items() if m is not None}
    ifrs = bool(pub.verslagperiode)
    prefix = _IFRS if ifrs else _US
    kas = _KAS if ifrs else _US_KAS
    winst = prefix + "ProfitLoss"
    voortgezet = kas not in posten and kas + "ContinuingOperations" in posten
    basis = "Voortgezette activiteiten" if voortgezet else "Hele groep"
    bedragen, bronnen, ontbreekt, uitleg = {}, {}, {}, {}

    def neem(veld, *tags, verwerkt=False, opgave=posten):
        if not all(t in opgave for t in tags):
            ontbreekt[veld] = "Geen afzonderlijke XBRL-post"
            return
        waarden = [next(iter(opgave[t])) if len(opgave[t]) == 1 else None for t in tags]
        if any(v is None or (veld in ("investeringen", "leases", "rente") and v < 0) for v in waarden):
            ontbreekt[veld] = "Tegenstrijdig of ongeldig bedrag"
            return
        bronnen[veld] = {t: str(v) for t, v in zip(tags, waarden)}
        bedragen[veld] = "0" if verwerkt else str(sum(waarden))
        if verwerkt:
            uitleg[veld] = "Al betaald uit de operationele kasstroom."

    if voortgezet:
        kas += "ContinuingOperations"
    vervolg = (_IFRS + "ProfitLossFromContinuingOperations" if ifrs else
               _US + "IncomeLossFromContinuingOperationsIncludingPortionAttributableToNoncontrollingInterest")
    voorkeur = (vervolg, winst) if voortgezet else (winst, vervolg)
    winst = next((t for t in voorkeur if any(t in f for f, _, _ in opties.values())), voorkeur[0])
    winstbasis = "Voortgezette activiteiten" if winst == vervolg else "Hele groep"
    neem("operationeel", kas)
    afwijking = winstbron = None
    opgaven = {k: f for k, (f, _, _) in opties.items() if winst in f}
    recent = laatste({p for p, _ in opgaven})
    actueel = [k for k in opgaven if k[0] in recent]
    if len(actueel) > 1:
        ontbreekt["groepswinst"] = "Geen eenduidige winstpublicatie, periode of valuta"
    elif actueel:
        bron, periode = actueel[0]
        opgave = opgaven[bron, periode]
        neem("groepswinst", winst, opgave=opgave)
        if bron != pub or periode != sleutel:
            winstbron = dict(referentie=bron.referentie, publicatie=bron.gepubliceerd,
                             start=periode[0], datum=periode[1], valuta=periode[2])
            if periode != sleutel:
                afwijking = "Winst en kasstroom hebben een andere periode of valuta"
            elif winst not in posten:
                afwijking = "Geen gezamenlijke bevestiging van winst en kasstroom in dezelfde publicatie"
            elif opgave[winst] != posten[winst]:
                afwijking = "De herziene groepswinst wijkt af van de winst in de kasopgave"
    else:
        ontbreekt["groepswinst"] = "Geen afzonderlijke XBRL-post"

    def controle(activiteit):
        totaal = (_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit
        vervolg = totaal + "ContinuingOperations"
        # Een apart subtotaal voor voortgezette activiteiten moet zelf de aftrekken dragen.
        if any(vervolg in staat for _, staat in staten.values()):
            if not voortgezet and posten.get(vervolg) != posten.get(totaal):
                return None
            totaal = vervolg
        elif voortgezet:
            return None
        alternatief = _indeling(posten, activiteit) if ifrs and not voortgezet else {}
        return _uitsplitsing(posten, staten, marges, totaal, alternatief)

    financieringsposten = controle("FinancingActivities") or {}
    if ifrs:
        materieel = _IFRS + "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
        immaterieel = _IFRS + "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
        lease = _IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
        neem("leases", lease)
        financiering = _IFRS + "InterestPaidClassifiedAsFinancingActivities"
        operationeel = _IFRS + "InterestPaidClassifiedAsOperatingActivities"
        if financiering in posten or operationeel not in posten:
            neem("rente", financiering)
            if "rente" in bedragen and not all(financieringsposten.get(t) == -1 for t in (lease, financiering)):
                del bedragen["rente"]
                ontbreekt["rente"] = "Leningrente niet afzonderlijk van de leasebetaling bevestigd"
        else:
            neem("rente", operationeel, verwerkt=True)
        kosten = _IFRS + "ExpenseFromSharebasedPaymentTransactions"
        neem("beloning", kosten if kosten in posten else _IFRS + "AdjustmentsForSharebasedPayments")
    else:
        materieel = _US + "PaymentsToAcquirePropertyPlantAndEquipment"
        immaterieel = _US + "PaymentsToAcquireIntangibleAssets"
        neem("leases", _US + "FinanceLeasePrincipalPayments")
        # US GAAP verwerkt betaalde rente en operationele leases al in de bedrijfsvoering.
        bedragen["rente"] = "0"
        uitleg["rente"] = "Onder US GAAP valt betaalde rente in de operationele kasstroom."
        neem("beloning", _US + "ShareBasedCompensation")
    delen = controle("InvestingActivities")
    direct = [materieel, immaterieel] if immaterieel in posten else [materieel]
    if delen == {} and not voortgezet and immaterieel in posten:
        # Zonder investeringsstaat blijven twee rechtstreeks gerapporteerde standaardposten bruikbaar.
        investeringen = direct
    else:
        investeringen = _investeringen(delen, posten, materieel, immaterieel, ankers) if delen else None
    neem("investeringen", *(investeringen or direct))
    if not investeringen or not set(direct).issubset(investeringen):
        bedragen.pop("investeringen", None)
        ontbreekt["investeringen"] = ("Investeringen voor voortgezette activiteiten niet bevestigd"
                                      if voortgezet else "Niet alle investeringsuitgaven zijn eenduidig ingedeeld")
    if voortgezet and "leases" in bedragen and any(financieringsposten.get(t) != -1 for t in bronnen["leases"]):
        del bedragen["leases"]
        ontbreekt["leases"] = "De groepsbetaling is niet uitgesplitst naar voortgezette activiteiten"
    return dict(winstbron=winstbron, afwijking=afwijking, start=start, datum=datum, valuta=valuta,
                publicatie=pub.gepubliceerd, referentie=pub.referentie, basis=basis, winstbasis=winstbasis,
                bedragen=bedragen, bronnen=bronnen, ontbreekt=ontbreekt, uitleg=uitleg)
