from aimm.jaarcijfers.banken import _esef_jaar
from aimm.jaarcijfers.xbrl import Publicatie


def test_kredietverlies_binnen_of_buiten_hetzelfde_kostentotaal():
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
        kosten: {"ifrs-full:EmployeeBenefitsExpense": 1, "ifrs-full:DepreciationExpense": 1},
    }
    assert _esef_jaar(2025, publicatie, posten, [staat])["kosten"] == "60"

    staat[kosten][verlies] = lasten.pop(verlies)
    jaar = _esef_jaar(2025, publicatie, posten, [staat])
    assert jaar["inkomsten"] == "100" and jaar["kosten"] is None
