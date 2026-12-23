"""Een aannemelijk maar verkeerd getal op Prijs van een bank: een instrument dat ten onrechte of twee keer van het eigen
vermogen afgaat, een onbekende post die als gewoon telt, een tegenspraak die van de leesvolgorde afhangt, en een grens die
de verkeerde kant op wijst."""

from datetime import date
from decimal import Decimal

from types import SimpleNamespace

import pytest

from aimm.analyse.boekwaarde import verhoudingen
from aimm.normalisatie import boekwaarde

TOTAAL, PREFERENT = "us-gaap:StockholdersEquity", "us-gaap:PreferredStockValue"
GEWOON, WINSTEN = "us-gaap:CommonStockValue", "us-gaap:RetainedEarningsAccumulatedDeficit"


@pytest.mark.parametrize("staat, bedragen, kolom, aftrek, vast", [
    ({TOTAAL: {PREFERENT: 1, GEWOON: 1, WINSTEN: 1}}, {}, 20, [20], True),
    # Een subtotaal met hetzelfde instrument eronder: één aftrek.
    ({TOTAAL: {"x:Kapitaal": 1, WINSTEN: 1}, "x:Kapitaal": {PREFERENT: 1, GEWOON: 1}}, {}, 0, [20], True),
    # Gemeld, maar buiten het totaal.
    ({TOTAAL: {GEWOON: 1, WINSTEN: 1}, "x:Alles": {TOTAAL: 1, PREFERENT: 1}}, {TOTAAL: 80}, 0, [], True),
    ({TOTAAL: {"x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {}, 0, [], False),
    # De kolom bewijst het instrument; de hele rest van de opbouw is gewoon.
    ({TOTAAL: {"x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {}, 20, [20], True),
    # Een andere post van hetzelfde bedrag is geen bewijs: één aftrek en een bovengrens.
    ({TOTAAL: {PREFERENT: 1, "x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {WINSTEN: 30}, 20, [20], False),
    # Algemeen agio kan ook van preferente aandelen zijn.
    ({TOTAAL: {PREFERENT: 1, "us-gaap:AdditionalPaidInCapital": 1, WINSTEN: 1}}, {}, 0, [20], False),
    # Een onderdeel ontbreekt: de som sluit niet.
    ({TOTAAL: {PREFERENT: 1, WINSTEN: 1}}, {}, 0, [20], False),
    ({}, {}, 0, [], False),
])
def test_alleen_een_bewezen_ander_instrument_in_het_totaal_gaat_een_keer_af(staat, bedragen, kolom, aftrek, vast):
    waarden = {TOTAAL: 100, PREFERENT: 20, GEWOON: 30, WINSTEN: 50, "x:Kapitaal": 50, "x:Onbekend": 20,
               "us-gaap:AdditionalPaidInCapital": 30, **bedragen}
    verslag = boekwaarde._Verslag("", "USD", "", None, lambda b: Decimal(waarden[b]), lambda _: Decimal(0), [staat],
                                  lambda *_: {}, lambda _: None)
    kolommen = [boekwaarde._Aftrek(Decimal(kolom), {}, True, "", "")] if kolom else []
    posten, reden = boekwaarde._ontleed(verslag, TOTAAL, boekwaarde._US, False, [PREFERENT], True, kolommen)
    assert ([p.bedrag for p in posten], reden is None) == (aftrek, vast)


@pytest.mark.parametrize("bedragen, verwacht", [((19078, 15000), None), ((19078, 19078), 19078)])
def test_tegenstrijdige_feiten_blijven_open_in_elke_leesvolgorde(bedragen, verwacht):
    feiten = [SimpleNamespace(begrip="ifrs-full:Equity", periode=("", date(2025, 12, 31)), valuta="EUR", decimalen=-6, uitsplitsing={},
                              waarde=str(b), id=str(i)) for i, b in enumerate(bedragen)]
    for volgorde in (feiten, feiten[::-1]):
        (waarde, *_), = boekwaarde._feitenboek({None: {"verslag": volgorde}}, "verslag").values()
        assert waarde == verwacht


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


def test_zonder_boekwaarde_blijft_het_rendement_op_de_koers():
    uit = verhoudingen({"reden": "Balans ontbreekt.", "winst": {"waarde": "10"}}, {"waarde": "200"})
    assert [Decimal(v["waarde"]) if "waarde" in v else v["reden"] for v in uit.values()] == [*["Balans ontbreekt."] * 3, 5]
