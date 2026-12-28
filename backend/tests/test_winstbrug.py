"""De winst als stroom: alles wat de kaart toont sluit op de groepswinst, zonder iets dubbel te tellen of een herziening als overige post."""

from decimal import Decimal

import pytest

from aimm.analyse.winstbrug import winstbrug
from aimm.normalisatie.ondernemingen import winstposten
from aimm.normalisatie.ondernemingen.weerbaarheid import Verslag
from aimm.normalisatie.xbrl import Publicatie

RESULTAAT, VOOR, WINST, RENTE, SALDO, DEELNEMINGEN = (f"us-gaap:{naam}" for naam in (
    "OperatingIncomeLoss", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "ProfitLoss",
    "InterestExpense", "InterestIncomeExpenseNonoperatingNet", "IncomeLossFromEquityMethodInvestments"))
BUITEN = {VOOR: {RESULTAAT: 1, SALDO: 1, DEELNEMINGEN: 1, "x:Overig": 1}, SALDO: {RENTE: -1, "x:Rentebaten": 1}}


@pytest.mark.parametrize("rente, berekening, bevestigd, verwacht", [
    ("20", BUITEN, ["a"], {"rente": "-20", "deelnemingen": "-5", "overig": "-10"}),
    ("-20", BUITEN, ["a"], {"rente": "-20", "deelnemingen": "-5", "overig": "-10"}),  # het verslag meldt de last met een min
    # Deelnemingen in het bedrijfsresultaat: niet nog eens apart.
    ("20", {**BUITEN, VOOR: {RESULTAAT: 1, SALDO: 1, "x:Overig": 1}, RESULTAAT: {"x:Omzet": 1, DEELNEMINGEN: 1}}, ["a"],
     {"rente": "-20", "deelnemingen": None, "overig": "-15"}),
    ("20", BUITEN, ["b"], {"rente": None, "deelnemingen": None, "overig": None}),  # een andere publicatie herzag de belasting
])
def test_stroom_sluit_met_alleen_bewezen_posten(rente, berekening, bevestigd, verwacht):
    periode = {"start": "2025-01-01", "datum": "2025-12-31", "valuta": "USD"}
    voor = "65" if DEELNEMINGEN in berekening[VOOR] else "70"
    feiten = {RESULTAAT: "100", RENTE: rente, DEELNEMINGEN: "-5", SALDO: "-15", "x:Rentebaten": "5", "x:Overig": "-15", "x:Omzet": "105", VOOR: voor}
    verslag = Verslag(Publicatie("", "2026-02-01", "a", "2026-02-01"),
                      {tuple(periode.values()): {t: (Decimal(w), Decimal(0)) for t, w in feiten.items()}},
                      {"winststaat": ({}, {**berekening, WINST: {VOOR: 1, "us-gaap:IncomeTaxExpenseBenefit": -1}})}, (), dict, dict)
    rij = {"jaar": 2025, **periode, "resultaat": "100", "perioden": {"resultaat": periode}, "bronnen": {"resultaat": ["a"]},
           "opgaven": [{"referentie": "a", **periode}], "winstbelasting": {**periode, "bedrag": "-8", "bronnen": bevestigd},
           "kas": {**periode, "winstbasis": "Hele groep", "bedragen": {"groepswinst": "73"}, "winst_bevestigd": ["a"]}}
    winstposten.vul_aan([rij], {"a": verslag})
    winstbrug([rij], {"perioden": {}}, ())
    stroom = rij["winstbrug"]
    assert {veld: stroom[veld].get("bedrag") for veld in verwacht} == verwacht, stroom
    if verwacht["overig"]:
        getoond = ("resultaat", "deelnemingen", "overig", "belasting", "rente")
        assert sum(Decimal(stroom[veld].get("bedrag", 0)) for veld in getoond) == Decimal(stroom["groepswinst"]["bedrag"])
