"""De brug naar groepswinst: een herziening die nog niet in alle drie de bedragen zit, telt niet als overige post."""

import pytest

from aimm.analyse.winstbrug import winstbrug


@pytest.mark.parametrize("belasting, bronnen, saldo", [
    ("30", ["oud", "nieuw"], "5"),
    ("-30", ["nieuw"], "-55"),  # een bate telt bij de winst op
    ("30", ["oud"], None),
])
def test_saldo_vraagt_een_publicatie_met_alle_drie_de_bedragen(belasting, bronnen, saldo):
    periode = {"start": "2025-01-01", "datum": "2025-12-31", "valuta": "EUR"}
    rij = {"jaar": 2025, **periode, "resultaat": "100", "bronnen": {"resultaat": ["nieuw"]},
           "winstbelasting": {**periode, "bedrag": belasting, "bronnen": bronnen},
           "kas": {**periode, "winstbasis": "Hele groep", "bedragen": {"groepswinst": "75"}, "winst_bevestigd": ["oud", "nieuw"]}}
    winstbrug([rij], {"perioden": {}}, ())
    assert rij["winstbrug"]["saldo"].get("bedrag") == saldo, rij["winstbrug"]
