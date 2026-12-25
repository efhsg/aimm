"""Een te stellige overschrijding van de rente valt op het scherm niet op en draait het oordeel over de prijs om."""

import pytest

from aimm.analyse.vereistegroei import vereiste_groei

RENTE = {"valuta": "EUR", "waarde": "3.26"}


@pytest.mark.parametrize("maat, rente, bij_9_en_10", [
    ({"ontvangsten": "0"}, RENTE, [None, "meer"]),
    ({"ontvangsten": "1"}, RENTE, [None, "meer"]),         # 0,2 per jaar: ook dan nog boven de rente
    ({"ontvangsten": "10"}, RENTE, [None, "onzeker"]),     # 2 per jaar: de overschrijding valt weg
    ({"onzeker": ["Andere ontvangsten onbekend"]}, RENTE, [None, "onzeker"]),
    ({"ontvangsten": "0", "voor": ["leasebetalingen"]}, RENTE, ["niet_uitgesloten", "meer"]),
    ({"ontvangsten": "0", "grens": "hoogstens"}, RENTE, ["niet_uitgesloten", "meer"]),
    ({"ontvangsten": "0", "grens": "minstens"}, RENTE, [None, "niet_uitgesloten"]),
    ({"ontvangsten": "0"}, {"valuta": "CHF", "reden": "Geen bron."}, [None, None]),
])
def test_een_overschrijding_van_de_rente_staat_alleen_vast_als_niets_haar_kan_wegnemen(maat, rente, bij_9_en_10):
    kas = {"jaar": 2025, "bedrag": "-1", "beurswaarde": "100", "wisselkoers": None, "kasmaat": {"voor": [], "onzeker": []},
           "gemiddeld": {"jaren": [2021, 2022, 2023, 2024, 2025], "bedrag": "6.2", "kasmaat": {"voor": [], "onzeker": [], **maat}}}
    regels = vereiste_groei(kas, rente, {"reden": "Verlies."}, 2025, {})["regels"]
    assert "cellen" not in regels["jaar"]
    assert [c.get("toets") for c in regels["gemiddeld"]["cellen"][2:]] == bij_9_en_10
