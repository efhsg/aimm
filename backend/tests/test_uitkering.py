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


def reeks(*betalingen, dag="2026-03-03"):
    return Bronbestand(datetime(2026, 3, 4, tzinfo=UTC), json.dumps(
        [{"date": dag, "value": b, "unadjustedValue": b, "currency": "EUR"} for b in betalingen]).encode())


# De koers gaat van 20 naar 18 EUR op de ex-datum van een regulier dividend van 0,50 en een bijzonder dividend van 1,50 EUR.
@pytest.mark.parametrize("levering, gecorrigeerd, verwacht", [
    (reeks(0.5, 1.5), ("18", "18", "18", "18"), "0"),
    (reeks(0.5), ("18", "18", "18", "18"), "meer dividend dan de reeks noemt"),
    (reeks(), ("18", "18", "18", "18"), "meer dividend dan de reeks noemt"),
    # Zonder dividend in de koers is een lege reeks volledig.
    (reeks(), ("20", "20", "18", "18"), "-10"),
    # Een ontbrekende gecorrigeerde koers wijst niet op een ontbrekend dividend; de volgende dag toetst de betaling alsnog.
    (reeks(0.5, 1.5), ("18", "18", None, "18"), "0"),
    (reeks(0.5), ("18", "18", None, "18"), "meer dividend dan de reeks noemt"),
    (reeks(0.5, 1.5), ("18", "18", None, None), "geen gecorrigeerde koers"),
])
def test_alleen_een_aantoonbaar_volledige_dividendreeks_telt(levering, gecorrigeerd, verwacht):
    koersen = dict(zip((f"2026-03-0{d}" for d in range(1, 5)), ("20", "20", "18", "18")))
    dagen = {dag: (Decimal(k), g and Decimal(g)) for (dag, k), g in zip(koersen.items(), gecorrigeerd)}
    punten = [list(p) for p in koersen.items()]
    uit = _met_dividend(normalisatieprijs._dividend(levering, punten, [], dagen), punten[0], punten[-1], "EUR")
    assert verwacht in uit["reden"] if "reden" in uit else Decimal(uit["verandering"]) == Decimal(verwacht)


def test_een_verversing_zonder_een_eerdere_betaling_vervangt_de_dividendreeks_niet():
    vol = reeks(0.5, 1.5)
    for korter in (reeks(), reeks(0.5), reeks(1.5)):
        with pytest.raises(ValueError):
            normalisatieprijs.controleer("dividenden", korter, vol, "", "")
    # Dezelfde betalingen op een bijgestelde dag, samengevoegd, of een reeks die altijd leeg was.
    for vorige, nieuw in ((vol, reeks(0.5, 1.5, dag="2026-03-02")), (vol, reeks(2)), (reeks(), reeks())):
        normalisatieprijs.controleer("dividenden", nieuw, vorige, "", "")
