"""Een aannemelijk maar verkeerd getal op Prijs van een bank: een instrument dat ten onrechte of twee keer van het eigen
vermogen afgaat, een onbekende post die als gewoon telt, en een grens die de verkeerde kant op wijst."""

from decimal import Decimal

import pytest

from aimm.analyse.boekwaarde import verhoudingen
from aimm.normalisatie import boekwaarde

TOTAAL, PREFERENT = "us-gaap:StockholdersEquity", "us-gaap:PreferredStockValue"
GEWOON, WINSTEN = "us-gaap:CommonStockValue", "us-gaap:RetainedEarningsAccumulatedDeficit"


@pytest.mark.parametrize("staat, bedragen, aftrek, vast", [
    ({TOTAAL: {PREFERENT: 1, GEWOON: 1, WINSTEN: 1}}, {}, [20], True),
    # Een subtotaal met hetzelfde instrument eronder: één aftrek.
    ({TOTAAL: {"x:Kapitaal": 1, WINSTEN: 1}, "x:Kapitaal": {PREFERENT: 1, GEWOON: 1}}, {}, [20], True),
    # Gemeld, maar buiten het totaal.
    ({TOTAAL: {GEWOON: 1, WINSTEN: 1}, "x:Alles": {TOTAAL: 1, PREFERENT: 1}}, {TOTAAL: 80}, [], True),
    ({TOTAAL: {"x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {}, [], False),
    # Algemeen agio kan ook van preferente aandelen zijn.
    ({TOTAAL: {PREFERENT: 1, "us-gaap:AdditionalPaidInCapital": 1, WINSTEN: 1}}, {}, [20], False),
    # Een onderdeel ontbreekt: de som sluit niet.
    ({TOTAAL: {PREFERENT: 1, WINSTEN: 1}}, {}, [20], False),
    ({}, {}, [], False),
])
def test_alleen_een_bewezen_ander_instrument_in_het_totaal_gaat_een_keer_af(staat, bedragen, aftrek, vast):
    waarden = {TOTAAL: 100, PREFERENT: 20, GEWOON: 30, WINSTEN: 50, "x:Kapitaal": 50, "x:Onbekend": 20,
               "us-gaap:AdditionalPaidInCapital": 30, **bedragen}
    verslag = boekwaarde._Verslag("", "", "USD", lambda b: Decimal(waarden[b]), lambda _: Decimal(0), [staat], None, lambda _: None)
    posten, reden = boekwaarde._ontleed(verslag, TOTAAL, boekwaarde._US, False,
                                        lambda b, _: b == PREFERENT and {"begrip": b, "preferent": True, "bewijs": ""})
    assert ([p["bedrag"] for p in posten], reden is None) == (aftrek, vast)


@pytest.mark.parametrize("boek, winst, verwacht", [
    ((100, False), (10, False), [("2", None), ("4", None), ("10", None), ("5", None)]),
    ((100, True), (10, False), [("2", "minstens"), ("4", "minstens"), ("10", "minstens"), ("5", None)]),
    ((100, True), (-10, False), [("2", "minstens"), ("4", "minstens"), ("-10", "hoogstens"), ("-5", None)]),
    ((100, True), (0, False), [("2", "minstens"), ("4", "minstens"), ("0", None), ("0", None)]),
    ((100, False), (10, True), [("2", None), ("4", None), ("10", "hoogstens"), ("5", "hoogstens")]),
    ((100, True), (10, True), [("2", "minstens"), ("4", "minstens"), (None, None), ("5", "hoogstens")]),
    # Een grens geldt alleen bij een positieve noemer, ook voor de tastbare vergelijking.
    ((40, True), (10, False), [("5", "minstens"), (None, None), ("25", "minstens"), ("5", None)]),
    ((-5, True), (10, False), [(None, None), (None, None), (None, None), ("5", None)]),
])
def test_een_grens_wijst_de_goede_kant_op(boek, winst, verwacht):
    def bedrag(paar):
        return {"waarde": str(paar[0]), **({"grens": "hoogstens", "grens_reden": "Reden."} if paar[1] else {})}

    uit = verhoudingen({**bedrag(boek), "winst": bedrag(winst), "immaterieel": {"waarde": "50"}}, {"waarde": "200"})
    assert [(v.get("waarde") and str(Decimal(v["waarde"]).normalize().__format__("f")), v.get("grens")) for v in uit.values()] == verwacht
    assert all("waarde" in v or v["reden"] for v in uit.values())
