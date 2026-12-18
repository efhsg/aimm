"""Eén geconsolideerde kasopgave per boekjaar, inclusief de bron van elke aftrek."""

from .publicaties import laatste

_IFRS = "ifrs-full:"
_US = "us-gaap:"
_KAS = _IFRS + "CashFlowsFromUsedInOperatingActivities"
_US_KAS = _US + "NetCashProvidedByUsedInOperatingActivities"
KASPOSTEN = {_KAS, _KAS + "ContinuingOperations", _US_KAS, _US_KAS + "ContinuingOperations"}


def kasopgave(opties):
    # Meng geen herzien resultaat met betalingen uit een oudere publicatie.
    recent = laatste({pub for pub, sleutel in opties})
    kandidaten = [k for k in opties if k[0] in recent]
    if len(kandidaten) != 1:
        return {"reden": "Geen eenduidige publicatie, periode of valuta voor de kasstromen."}
    pub, sleutel = kandidaten[0]
    start, datum, valuta = sleutel
    posten = opties[pub, sleutel]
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
    if ifrs:
        materieel = _IFRS + "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
        immaterieel = _IFRS + "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
        neem("leases", _IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities")
        financiering = _IFRS + "InterestPaidClassifiedAsFinancingActivities"
        operationeel = _IFRS + "InterestPaidClassifiedAsOperatingActivities"
        if financiering in posten or operationeel not in posten:
            neem("rente", financiering)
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
    neem("investeringen", materieel, *([immaterieel] if immaterieel in posten else []))
    return dict(start=start, datum=datum, valuta=valuta, publicatie=pub.gepubliceerd,
                referentie=pub.referentie, basis=basis, winstbasis=winstbasis,
                bedragen=bedragen, bronnen=bronnen, ontbreekt=ontbreekt, uitleg=uitleg)
