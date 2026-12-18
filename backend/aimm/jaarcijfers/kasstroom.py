"""Eén geconsolideerde kasopgave per boekjaar, inclusief de bron van elke aftrek."""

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


def _bevestigd(posten, staten, marges, totaal, aftrek, alternatief=None):
    """Alle aftrekken moeten zelfstandig en tegelijk aansluiten op hetzelfde totaal."""
    sommen = [staat[totaal] for _, staat in staten.values() if totaal in staat]
    if not sommen and alternatief and len(alternatief) > 1:
        sommen = [alternatief]
    if not sommen:
        return False
    for delen in sommen:
        if any("intangible" in tag.lower() and gewicht < 0 and tag not in aftrek
               for tag, gewicht in delen.items()):
            return False
        if not all(delen.get(tag) == -1 for tag in aftrek):
            return False
        waarden = {}
        for tag in (totaal, *delen):
            feiten = posten.get(tag, ())
            if len(feiten) != 1 or None in feiten:
                return False
            waarden[tag] = next(iter(feiten))
        if not sluit_aan({totaal: delen}, totaal, posten, waarden, marges):
            return False
    return True


def kasopgave(opties):
    # Meng geen herzien resultaat met betalingen uit een oudere publicatie.
    kasopties = [k for k, (posten, _, _) in opties.items() if posten.keys() & KASPOSTEN] or list(opties)
    recent = laatste({pub for pub, sleutel in kasopties})
    kandidaten = [k for k in kasopties if k[0] in recent]
    if len(kandidaten) != 1:
        return {"reden": "Geen eenduidige publicatie, periode of valuta voor de kasstromen."}
    pub, sleutel = kandidaten[0]
    start, datum, valuta = sleutel
    posten, staten, feiten = opties[pub, sleutel]
    marges = {t: m for t, (_, m) in feiten.items() if m is not None}
    ifrs = bool(pub.verslagperiode)
    prefix = _IFRS if ifrs else _US
    kas = _KAS if ifrs else _US_KAS
    winst = prefix + "ProfitLoss"
    voortgezet = kas not in posten and kas + "ContinuingOperations" in posten
    basis = "Voortgezette activiteiten" if voortgezet else "Hele groep"
    bedragen, bronnen, ontbreekt, uitleg = {}, {}, {}, {}

    def neem(veld, *tags, verwerkt=False):
        if not all(t in posten for t in tags):
            ontbreekt[veld] = "Geen afzonderlijke XBRL-post"
            return
        waarden = [next(iter(posten[t])) if len(posten[t]) == 1 else None for t in tags]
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
    if vervolg in posten and (voortgezet or winst not in posten):
        winst = vervolg
    winstbasis = "Voortgezette activiteiten" if winst == vervolg else "Hele groep"
    neem("groepswinst", winst)
    neem("operationeel", kas)
    afwijking = None
    winstbronnen = laatste({p for (p, _), (feiten, _, _) in opties.items() if winst in feiten})
    for (p, periode), (feiten, _, _) in opties.items():
        if p in winstbronnen and p != pub and winst in feiten and (
                periode != sleutel or feiten[winst] != posten.get(winst)):
            afwijking = f"De winst uit {p.referentie} sluit niet aan bij de kasopgave uit {pub.referentie}"
            break

    def controle(activiteit, aftrek):
        totaal = (_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit
        vervolg = totaal + "ContinuingOperations"
        # Een apart subtotaal voor voortgezette activiteiten moet zelf de aftrekken dragen.
        if any(vervolg in staat for _, staat in staten.values()):
            if not voortgezet and posten.get(vervolg) != posten.get(totaal):
                return False
            totaal = vervolg
        elif voortgezet:
            return False
        alternatief = _indeling(posten, activiteit) if ifrs and not voortgezet else None
        return _bevestigd(posten, staten, marges, totaal, aftrek, alternatief)

    if ifrs:
        materieel = _IFRS + "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
        immaterieel = _IFRS + "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
        lease = _IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
        neem("leases", lease)
        financiering = _IFRS + "InterestPaidClassifiedAsFinancingActivities"
        operationeel = _IFRS + "InterestPaidClassifiedAsOperatingActivities"
        if financiering in posten or operationeel not in posten:
            neem("rente", financiering)
            if "rente" in bedragen and not controle("FinancingActivities", [lease, financiering]):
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
    investeringen = [materieel, immaterieel] if immaterieel in posten else [materieel]
    neem("investeringen", *investeringen)
    if ("investeringen" in bedragen and (voortgezet or immaterieel not in posten)
            and not controle("InvestingActivities", investeringen)):
        del bedragen["investeringen"]
        ontbreekt["investeringen"] = ("Investeringen voor voortgezette activiteiten niet bevestigd"
                                      if voortgezet else "Onzeker of immateriële investeringen zijn inbegrepen")
    if voortgezet and "leases" in bedragen and not controle("FinancingActivities", bronnen["leases"]):
        del bedragen["leases"]
        ontbreekt["leases"] = "De groepsbetaling is niet uitgesplitst naar voortgezette activiteiten"
    return dict(afwijking=afwijking, start=start, datum=datum, valuta=valuta, publicatie=pub.gepubliceerd,
                referentie=pub.referentie, basis=basis, winstbasis=winstbasis,
                bedragen=bedragen, bronnen=bronnen, ontbreekt=ontbreekt, uitleg=uitleg)
