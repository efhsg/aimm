"""Een post die financiering kan bevatten, verhoogt alleen de bovengrens. Hij bewijst nooit een tekort of overschot."""

from decimal import Decimal

import pytest

from aimm.analyse.weerbaarheid import _kasdekking
from aimm.normalisatie import koppeltabellen
from aimm.normalisatie.ondernemingen.verplichtingen import Begrippen, band, met_leases, opbouw

_TABEL = koppeltabellen.ifrs("ondernemingen")["weerbaarheid"]
LENING, HANDEL, OVERIG, BELASTING = ("ifrs-full:CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
    "ifrs-full:TradeAndOtherCurrentPayablesToTradeSuppliers", "ifrs-full:TradeAndOtherCurrentPayables", "ifrs-full:CurrentTaxLiabilitiesCurrent")


@pytest.mark.parametrize("kas, posten, grenzen, oordeel", [
    ("50", {LENING: 60, OVERIG: 100}, ("60", "160"), "tekort"),
    ("80", {LENING: 60, OVERIG: 100}, ("60", "160"), "onzeker"),
    ("170", {LENING: 60, OVERIG: 100}, ("60", "160"), "overschot"),
    # Zonder zekere post is er geen ondergrens; ontbrekend is geen nul.
    ("80", {OVERIG: 100}, (None, "100"), "onzeker"),
    # Handelsschulden en belastingen tellen aan geen van beide kanten mee.
    ("80", {LENING: 60, HANDEL: 500, BELASTING: 40}, ("60", "60"), "overschot"),
])
def test_alleen_bewezen_financiering_bewijst_een_tekort(kas, posten, grenzen, oordeel):
    begrippen, kort = Begrippen(_TABEL), _TABEL["kortlopend"][0]
    totaal = sum(posten.values())
    feiten = {t: (Decimal(w), Decimal(0)) for t, w in {**posten, kort: totaal, _TABEL["passiva"]: totaal}.items()}
    staten = {"balans": ({}, {_TABEL["passiva"]: {kort: 1}, kort: dict.fromkeys(posten, 1)})}
    delen, waarden = opbouw(begrippen, feiten, staten, (), lambda _: {}, True, set())
    delen, volledig, _ = met_leases(begrippen, feiten, staten, delen, waarden, {}, True)
    uit = band(begrippen, delen, False, volledig)
    assert (uit["laag"], uit["hoog"]) == grenzen
    assert _kasdekking({"waarde": kas}, uit)["oordeel"] == oordeel
