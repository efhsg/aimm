"""Dividend en inkoop: een ontbrekende post is niet vanzelf nul en een grens wijst de goede kant op."""

from decimal import Decimal

import pytest

from aimm.analyse.uitkering import _jaar
from aimm.normalisatie.ondernemingen.uitkering import _Opgave, _dividend, _US

INKOOP, OVERIG, SCHULD = _US["inkoop"], "us-gaap:ProceedsFromPaymentsForOtherFinancingActivities", "us-gaap:RepaymentsOfDebt"


@pytest.mark.parametrize("posten, sluit, verwacht", [
    ({INKOOP: 600, SCHULD: 500}, True, "0"),
    ({INKOOP: 600, SCHULD: 500}, False, None),
    # Een overige post kan het dividend bevatten; een gemelde nul in die post niet.
    ({INKOOP: 600, OVERIG: 6}, True, None),
    ({INKOOP: 600, OVERIG: 0}, True, "0"),
])
def test_ontbrekend_dividend_is_alleen_nul_als_geen_andere_post_het_kan_bevatten(posten, sluit, verwacht):
    opgave = _Opgave({t: {Decimal(w)} for t, w in posten.items()}, dict.fromkeys(posten, -1) if sluit else None, {}, (), [],
                     lambda begrip, bedrag, id=None: {"begrip": begrip, "naam": None}, _US, "financiering")
    assert _dividend(opgave).get("waarde") == verwacht


@pytest.mark.parametrize("kas, dividend, verschil, aandeel", [
    ("bedrag", {"reden": "Open."}, ("40", "hoogstens"), ("60", "minstens")),
    ("bedrag", {"waarde": "10", "grens": "hoogstens"}, ("30", "minstens"), ("70", "hoogstens")),
    ("grens", {"waarde": "10"}, ("30", "hoogstens"), ("70", "minstens")),
    # Twee bovengrenzen: het verschil is hoogstens de kas min wat vaststaat, de verhouding blijft open.
    ("grens", {"waarde": "10", "grens": "hoogstens"}, ("40", "hoogstens"), (None, None)),
])
def test_een_grens_werkt_omgekeerd_in_het_verschil(kas, dividend, verschil, aandeel):
    vrij = {"bedragen": {"vrij": "100"}} if kas == "bedrag" else {"grenzen": {"vrij": {"bedrag": "100", "reden": "Bovengrens."}}}
    uit = _jaar({"jaar": 2025, "kas": {**vrij, "valuta": "EUR", "kasmaat": {}}}, {"dividend": dividend, "inkoop": {"waarde": "60"}})
    assert [(u.get("waarde") and f"{Decimal(u['waarde']):.0f}", u.get("grens")) for u in (uit["verschil"], uit["van_de_kas"])] == [verschil, aandeel]
