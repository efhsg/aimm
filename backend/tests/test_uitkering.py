"""Dividend en inkoop: een ontbrekende post is niet vanzelf nul en een grens wijst de goede kant op."""

import json
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from aimm.analyse.prijs import _met_dividend
from aimm.analyse.uitkering import _jaar
from aimm.brondata import Bronbestand
from aimm.normalisatie import prijs as normalisatieprijs
from aimm.normalisatie.ondernemingen.uitkering import _Opgave, _dividend, _US

INKOOP, OVERIG, SCHULD = _US["inkoop"], "us-gaap:ProceedsFromPaymentsForOtherFinancingActivities", "us-gaap:RepaymentsOfDebt"


@pytest.mark.parametrize("posten, sluit, verwacht", [
    ({INKOOP: 600, SCHULD: 500}, True, "0"),
    ({INKOOP: 600, SCHULD: 500}, False, None),
    # Een overige post kan het dividend bevatten, ook als betaling en ontvangst daarin samen nul zijn.
    ({INKOOP: 600, OVERIG: 6}, True, None),
    ({INKOOP: 600, OVERIG: 0}, True, None),
])
def test_ontbrekend_dividend_is_alleen_nul_als_geen_andere_post_het_kan_bevatten(posten, sluit, verwacht):
    opgave = _Opgave({t: {Decimal(w)} for t, w in posten.items()}, dict.fromkeys(posten, -1) if sluit else None, {}, (), [],
                     lambda begrip, bedrag, id=None: {"begrip": begrip, "naam": None}, _US, "financiering")
    assert _dividend(opgave).get("waarde") == verwacht


@pytest.mark.parametrize("kas, dividend, verschil, bewijst, aandeel", [
    ("bedrag", {"reden": "Open."}, ("40", "hoogstens"), None, ("60", "minstens")),
    ("bedrag", {"waarde": "10", "grens": "hoogstens"}, ("30", "minstens"), "overschot", ("70", "hoogstens")),
    ("bedrag", {"waarde": "90", "grens": "hoogstens"}, ("-50", "minstens"), None, ("150", "hoogstens")),
    # Een bovengrens bewijst geen positieve kas: het verschil blijft staan, het percentage niet.
    ("grens", {"waarde": "10"}, ("30", "hoogstens"), None, (None, None)),
    ("grens", {"waarde": "90"}, ("-50", "hoogstens"), "tekort", (None, None)),
])
def test_een_grens_bewijst_alleen_wat_aan_haar_kant_ligt(kas, dividend, verschil, bewijst, aandeel):
    vrij = {"bedragen": {"vrij": "100"}} if kas == "bedrag" else {"grenzen": {"vrij": {"bedrag": "100", "reden": "Bovengrens."}}}
    uit = _jaar({"jaar": 2025, "kas": {**vrij, "valuta": "EUR", "kasmaat": {}}}, {"dividend": dividend, "inkoop": {"waarde": "60"}})
    assert [(u.get("waarde") and f"{Decimal(u['waarde']):.0f}", u.get("grens")) for u in (uit["verschil"], uit["van_de_kas"])] == [verschil, aandeel]
    assert uit["verschil"].get("bewijst") == bewijst


@pytest.mark.parametrize("dividenden, koers_ervoor, verwacht", [
    (["2026-03-03"], "9.5", {"som": "0.5", "verandering": "5.0"}),
    # Een lege of ingekorte reeks is geen bewijs van nul: de gecorrigeerde koers verwerkt het dividend wel.
    ([], "9.5", None),
    ([], "10", {"som": "0", "verandering": "0"}),
])
def test_alleen_een_aantoonbaar_volledige_dividendreeks_telt(dividenden, koers_ervoor, verwacht):
    dagen = {f"2026-03-0{d}": (Decimal(10), Decimal(koers_ervoor if d < 3 else 10)) for d in range(1, 6)}
    punten = [[d, "10"] for d in dagen]
    levering = Bronbestand(datetime(2026, 3, 5, tzinfo=UTC), json.dumps(
        [{"date": d, "value": 0.5, "unadjustedValue": 0.5, "currency": "EUR"} for d in dividenden]).encode())
    uit = _met_dividend(normalisatieprijs._dividend(levering, punten, [], dagen), punten[0], punten[-1], "EUR")
    assert ({k: Decimal(v) for k, v in uit.items()} if "reden" not in uit else None) == (verwacht and {k: Decimal(v) for k, v in verwacht.items()})


def test_een_ingekorte_verversing_vervangt_de_eerdere_dividendreeks_niet():
    def levering(*dagen):
        return Bronbestand(datetime(2026, 12, 23, tzinfo=UTC), json.dumps([{"date": d, "value": 0.5, "currency": "EUR"} for d in dagen]).encode())
    vol = levering("2026-05-21", "2026-08-13")
    for korter in (levering(), levering("2026-08-13")):
        with pytest.raises(ValueError):
            normalisatieprijs.controleer("dividenden", korter, vol, "", "")
    normalisatieprijs.controleer("dividenden", levering(), levering(), "", "")
