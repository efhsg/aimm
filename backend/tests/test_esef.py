from aimm.jaarcijfers.banken import _esef_jaar
from aimm.jaarcijfers.xbrl import Publicatie


def test_samenstelling_van_de_gerapporteerde_banktotalen():
    publicatie = Publicatie("2025-12-31", "2026-03-11", "verslag", "2026-03-11")
    inkomsten = "ifrs-full:RevenueAndOperatingIncome"
    kosten = "ifrs-full:OperatingExpense"
    verlies = "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9"
    posten = {("2025-01-01", "2025-12-31", "EUR"): {inkomsten: {100}, kosten: {60}}}
    lasten = {kosten: 1, verlies: 1}
    staat = {
        "ifrs-full:ProfitLossBeforeTax": {inkomsten: 1, "bank_Expenses": -1},
        "bank_Expenses": lasten,
        inkomsten: {"ifrs-full:InterestRevenueExpense": 1, "ifrs-full:FeeAndCommissionIncomeExpense": 1},
        kosten: {"ifrs-full:EmployeeBenefitsExpense": 1, "bank_Depreciation": 1},
    }

    def bedragen():
        jaar = _esef_jaar(2025, publicatie, posten, [staat])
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
    assert bedragen() == ("100", None)
    del staat[kosten]["bank_AdditionToLoanLossProvision"]

    staat[kosten][verlies] = lasten.pop(verlies)
    assert bedragen() == ("100", None)
