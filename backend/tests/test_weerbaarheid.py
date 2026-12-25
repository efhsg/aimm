"""Een post die financiering kan bevatten, verhoogt alleen de bovengrens. Kas telt eenmaal en een saldo is geen betaalde rente."""

from collections import namedtuple
from decimal import Decimal

import pytest

from aimm.analyse.weerbaarheid import _kasdekking
from aimm.normalisatie import koppeltabellen
from aimm.normalisatie.ondernemingen import weerbaarheid
from aimm.normalisatie.ondernemingen.rentelast import NEGATIEF, betaalt_saldo, rentelast
from aimm.normalisatie.ondernemingen.verplichtingen import Begrippen, band, met_leases, opbouw

_TABEL = koppeltabellen.ifrs("ondernemingen")["weerbaarheid"]
LENING, HANDEL, OVERIG, BELASTING = ("ifrs-full:CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
    "ifrs-full:TradeAndOtherCurrentPayablesToTradeSuppliers", "ifrs-full:TradeAndOtherCurrentPayables", "ifrs-full:CurrentTaxLiabilitiesCurrent")
EIGEN, DERIVAAT, REST = "x:Eigen", "ifrs-full:CurrentDerivativeFinancialLiabilities", "ifrs-full:OtherCurrentFinancialLiabilities"
_PUB = namedtuple("Pub", "referentie verslagperiode gepubliceerd bekend_op")("a", "2025-12-31", None, "2026-01-01")


@pytest.mark.parametrize("kas, posten, grenzen, oordeel", [
    ("50", {LENING: 60, OVERIG: 100}, ("60", "160"), "tekort"),
    ("80", {LENING: 60, OVERIG: 100}, ("60", "160"), "onzeker"),
    ("170", {LENING: 60, OVERIG: 100}, ("60", "160"), "overschot"),
    # Zonder zekere post is er geen ondergrens; ontbrekend is geen nul.
    ("80", {OVERIG: 100}, (None, "100"), "onzeker"),
    # Handelsschulden en belastingen tellen aan geen van beide kanten mee.
    ("80", {LENING: 60, HANDEL: 500, BELASTING: 40}, ("60", "60"), "overschot"),
    # Een eigen post naast handelsschulden en derivaten kan zelf de verzamelpost zijn. Pas met een aparte restpost niet.
    ("80", {EIGEN: 100, HANDEL: 40, DERIVAAT: 10}, (None, "100"), "onzeker"),
    ("80", {EIGEN: 100, HANDEL: 40, DERIVAAT: 10, REST: 30}, ("100", "130"), "tekort"),
])
def test_alleen_bewezen_financiering_bewijst_een_tekort(kas, posten, grenzen, oordeel):
    begrippen, kort = Begrippen(_TABEL), _TABEL["kortlopend"][0]
    totaal = sum(posten.values())
    feiten = {t: (Decimal(w), Decimal(0)) for t, w in {**posten, kort: totaal, _TABEL["passiva"]: totaal}.items()}
    staten = {"balans": ({}, {_TABEL["passiva"]: {kort: 1}, kort: dict.fromkeys(posten, 1)})}
    delen, waarden = opbouw(begrippen, feiten, staten, {("ifrs-full:CurrentFinancialLiabilities", EIGEN)}, lambda _: {}, True, set())
    delen, volledig, _ = met_leases(begrippen, feiten, staten, delen, waarden, {}, True)
    uit = band(begrippen, delen, False, volledig)
    assert (uit["laag"], uit["hoog"]) == grenzen
    assert _kasdekking({"waarde": kas}, uit)["oordeel"] == oordeel


def test_een_belegging_binnen_een_getelde_belegging_telt_eenmaal():
    kas, binnen, activa = "us-gaap:CashAndCashEquivalentsAtCarryingValue", "us-gaap:AvailableForSaleSecuritiesDebtSecuritiesCurrent", "us-gaap:Assets"
    buiten, stand = "us-gaap:ShortTermInvestments", (None, "2025-12-31", "USD")
    bedragen = {t: (Decimal(w), Decimal(0)) for t, w in {kas: 40, buiten: 50, binnen: 50, activa: 90}.items()}
    verslag = weerbaarheid.Verslag(_PUB, {stand: bedragen}, {"balans": ({}, {activa: {kas: 1, buiten: 1}, buiten: {binnen: 1}})}, (), dict, dict)
    bron = namedtuple("Bron", "naam postnaam feit regel")(lambda *_: "x", None, lambda *_, **__: (None,) * 4, lambda _: None)
    assert weerbaarheid._kas(weerbaarheid._TABELLEN[False], verslag, stand, bron)["waarde"] == "90"


def test_een_negatief_jaar_met_een_andere_rentebron_maakt_betaalde_rente_overal_een_saldo():
    betaald, lease = _TABEL["betaalde_rente"][0], "x:Lease"
    eerder = {"ifrs-full:FinanceCosts": (Decimal(90), Decimal(0)), betaald: (Decimal(-71), Decimal(0))}
    later = {betaald: (Decimal(200), Decimal(0)), lease: (Decimal(50), Decimal(0))}
    verslag = weerbaarheid.Verslag(_PUB, {("2021-01-01", "2021-12-31", "EUR"): eerder, ("2025-01-01", "2025-12-31", "EUR"): later}, {}, (), dict, dict)
    assert rentelast(_TABEL, later, {}, (), lease)["soort"] == "betaald"
    assert rentelast(_TABEL, later, {}, (), lease, betaalt_saldo(_TABEL, [verslag], {"a": lease})) == {"reden": NEGATIEF}
