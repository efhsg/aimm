from aimm.normalisatie.banken import _esef_jaar
from aimm.normalisatie.publicaties import laatste
from aimm.normalisatie.xbrl import Publicatie


def test_registratie_voor_afsluiting_volgend_boekjaar_bewijst_volgorde():
    oud = Publicatie("2023-12-31", "2024-03-05T12:16:22", "oud", None, True)
    nieuw = Publicatie("2024-12-29", "2025-02-26", "nieuw", "2025-02-26")
    assert laatste([nieuw, oud]) == [nieuw]
    assert len(laatste([oud._replace(bekend_op="2024-12-29"), nieuw])) == 2
    assert len(laatste([oud, nieuw._replace(ook_ongedateerd=True)])) == 2


def test_samenstelling_van_de_gerapporteerde_banktotalen():
    publicatie = Publicatie("2025-12-31", "2026-03-11", "verslag", "2026-03-11")
    inkomsten = "ifrs-full:RevenueAndOperatingIncome"
    kosten = "ifrs-full:OperatingExpense"
    verlies = "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9"
    posten = {inkomsten: {100}, kosten: {60}}
    lasten = {kosten: 1, verlies: 1}
    staat = {
        "ifrs-full:ProfitLossBeforeTax": {inkomsten: 1, "bank_Expenses": -1},
        "bank_Expenses": lasten,
        inkomsten: {"ifrs-full:InterestRevenueExpense": 1, "ifrs-full:FeeAndCommissionIncomeExpense": 1},
        kosten: {"ifrs-full:EmployeeBenefitsExpense": 1, "bank_Depreciation": 1},
    }

    # De verankering, niet de naam, toont de afschrijving en de kredietlast.
    ankers = {("ifrs-full:DepreciationAndAmortisationExpense", "bank_Depreciation")}

    def bedragen():
        jaar = _esef_jaar(2025, publicatie, ("2025-01-01", "2025-12-31", "EUR"), posten, [staat], ankers)
        return jaar["inkomsten"], jaar["kosten"]

    oud = "ifrs-full:ImpairmentLossOnFinancialAssets"
    lasten[oud] = lasten.pop(verlies)
    assert bedragen() == ("100", "60")
    lasten[verlies] = lasten.pop(oud)
    assert bedragen() == ("100", "60")
    resultaat = staat["ifrs-full:ProfitLossBeforeTax"]
    resultaat["ifrs-full:TradingIncomeExpense"] = 1
    assert bedragen() == (None, "60")
    del resultaat["ifrs-full:TradingIncomeExpense"]

    staat[kosten]["ifrs-full:FinanceCosts"] = 1
    assert bedragen() == ("100", None)
    del staat[kosten]["ifrs-full:FinanceCosts"]

    staat[kosten]["bank_AdditionToLoanLossProvision"] = 1
    ankers.add((verlies, "bank_AdditionToLoanLossProvision"))
    assert bedragen() == ("100", None)
    del staat[kosten]["bank_AdditionToLoanLossProvision"]

    staat[kosten][verlies] = lasten.pop(verlies)
    assert bedragen() == ("100", None)


def test_afleiding_vereist_samenstelling_in_dezelfde_rekenstaat():
    publicatie = Publicatie("2025-12-31", "2026-03-11", "verslag", "2026-03-11")
    omzet = "ifrs-full:Revenue"
    lasten = "ifrs-full:OperatingExpense"
    personeel = "ifrs-full:EmployeeBenefitsExpense"
    krediet = "bank:AdditionToLoanLossProvision"
    overig = "bank:OtherOperatingExpenses"
    verlies = "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9"
    resultaat = "ifrs-full:ProfitLossBeforeTax"
    baten = {"ifrs-full:InterestRevenueExpense": 1, "ifrs-full:FeeAndCommissionIncome": 1,
             "ifrs-full:FeeAndCommissionExpense": -1}

    def jaar(posten, staat, ankers):
        waarden = {k: {v} for k, v in posten.items()}
        return _esef_jaar(2025, publicatie, ("2025-01-01", "2025-12-31", "EUR"), waarden, [staat], ankers)

    posten = {omzet: 23035, lasten: 13887, krediet: 1304}
    staat = {resultaat: {omzet: 1, lasten: -1}, omzet: baten, lasten: {personeel: 1, overig: 1, krediet: 1}}
    ankers = {(lasten, overig), (lasten, krediet), (krediet, verlies)}
    rij = jaar(posten, staat, ankers)
    assert rij["kosten"] == "12583" and rij["bronposten"]["kosten"] == [lasten, krediet]
    assert jaar(posten, staat, ankers - {(krediet, verlies)})["kosten"] is None
    gemengd = ankers | {(krediet, "ifrs-full:RestructuringExpense")}
    rij = jaar(posten, staat, gemengd)
    assert rij["inkomsten"] == "23035" and rij["kosten"] is None and "bedrijfskosten" in rij["reden"]
    posten.update({personeel: 8000, overig: 4583})
    assert jaar(posten, staat, ankers)["kosten"] == "12583"
    posten[overig] = 4683
    assert jaar(posten, staat, ankers)["kosten"] is None
    posten[overig] = 4583
    del staat[lasten]
    rij = jaar(posten, staat, ankers)
    assert rij["inkomsten"] == "23035" and rij["kosten"] is None and "bedrijfskosten" in rij["reden"]

    bruto = "ifrs-full:GrossProfit"
    beheer = "ifrs-full:AdministrativeExpense"
    afschrijving = "ifrs-full:DepreciationAndAmortisationExpense"
    ander = "bank:OtherAdministrativeExpenses"
    posten = {bruto: 58670, beheer: 21533, afschrijving: 3178}
    staat = {resultaat: {bruto: 1, beheer: -1, afschrijving: -1, verlies: -1},
             bruto: baten, beheer: {personeel: 1, ander: 1}}
    rij = jaar(posten, staat, {(beheer, ander)})
    assert (rij["inkomsten"], rij["kosten"]) == ("58670", "24711")
    baten["bank:Deterioro"] = -1
    rij = jaar(posten, staat, {(beheer, ander), ("bank:Deterioro", verlies)})
    assert rij["inkomsten"] is None and "inkomsten" in rij["reden"] and rij["kosten"] == "24711"
    del baten["bank:Deterioro"]
    posten.update({personeel: 13633, ander: 8000})
    assert jaar(posten, staat, {(beheer, ander)})["kosten"] is None
    del posten[ander]
    del staat[beheer]
    assert jaar(posten, staat, {(beheer, ander)})["kosten"] is None
