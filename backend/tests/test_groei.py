"""Groei die stil fout zou zijn: een gemengde aandelenbasis, en verlies of een wissel die de broncache niet in begin- of eindjaar toont."""

import pytest

from aimm.analyse.groei import groei
from aimm.normalisatie.winstreeks import boekjaren


def _verslag(jaar, *winsten):
    return {"boekjaar": jaar, "eind": f"{jaar}-12-31", "versies": [{
        "valuta": "USD", "voortgezet": False, "referentie": str(jaar), "soort": "SEC", "bekend_op": f"{jaar + 1}-02-01", "jaren": [
            {"jaar": jaar - n, "eind": f"{jaar - n}-12-31", "bedragen": {"alle": {"waarde": w, "feit": {
                "start": f"{jaar - n}-01-01", "eind": f"{jaar - n}-12-31"}}}} for n, w in enumerate(winsten)]}]}


@pytest.mark.parametrize("herhaald, gemeld, bedrag, zeker", [
    ("10.00", None, "10.00", True),    # het latere verslag herhaalt het bedrag
    ("1.00", "10", "1.00", True),      # een gemelde splitsing verklaart het verschil
    ("2.50", "10", "10.00", False),    # een andere verhouding verklaart het niet
    ("9.09", None, "10.00", False),    # bonusaandelen of een herziening zonder gemelde verhouding
])
def test_aandelenbasis_volgt_uit_de_jaarverslagen(herhaald, gemeld, bedrag, zeker):
    feiten = lambda referentie: [{"waarde": gemeld}] if gemeld and referentie == "2025" else []
    reeks = {j["jaar"]: j["bedragen"]["alle"] for j in boekjaren([_verslag(2024, "10.00"), _verslag(2025, "1.50", herhaald)], feiten)}
    assert float(reeks[2024]["waarde"]) == float(bedrag)
    assert (reeks[2024]["breuken"] == reeks[2025]["breuken"]) == zeker


def _jaar(jaar, resultaat, valuta="EUR", basis="Hele groep"):
    context = {"start": f"{jaar}-01-01", "datum": f"{jaar}-12-31", "valuta": valuta}
    return {"jaar": jaar, "omzet": "100000000", "resultaat": resultaat, **context, "onderbouwing": {"resultaat": {"status": "gerapporteerd"}},
            "kas": {**context, "bedragen": {"groepswinst": "20000000"}, "winstbasis": basis}}


@pytest.mark.parametrize("begin, eind, reeks, uitkomst", [
    (_jaar(2024, "-5000000"), _jaar(2025, "5000000"), "resultaat", {"woorden": "van verlies naar winst"}),
    (_jaar(2024, "5000000"), _jaar(2025, "-5000000"), "resultaat", {"woorden": "van winst naar verlies"}),
    (_jaar(2024, "5000000"), _jaar(2025, "9000000", "USD"), "resultaat", {"reden": "Gerapporteerd in USD, 2024 in EUR."}),
    (_jaar(2024, "5000000"), _jaar(2025, "9000000", basis="Voortgezette activiteiten"), "groepswinst",
     {"reden": "Betreft alleen de voortgezette activiteiten, 2024 de hele groep."}),
])
def test_geen_percentage_zonder_vergelijking(begin, eind, reeks, uitkomst):
    gevonden = groei([begin, eind], (), ())["perioden"]["5"]["reeksen"][reeks]
    assert gevonden["groei"] == uitkomst
    assert [p["bedrag"] for p in gevonden["punten"]] and "index" not in gevonden["punten"][-1]
