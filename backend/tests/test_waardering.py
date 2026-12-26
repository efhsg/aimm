"""De rekenproef uit de spec, en geld dat in de jaarbrug niet mag verdwijnen of ontstaan: dan klopt een waarde ongemerkt niet."""

from copy import deepcopy

from aimm.analyse import PADEN, waardeer
from aimm.analyse.waardering import ONDERBOUWING

NUL = ("werkkapitaal", "beloning", "cashrente", "nieuwe_schuld", "aflossing", "eenmalig", "uitgegeven", "emissie", "inkoop")
BASIS = {"ongeschikt": None, "koersvaluta": "EUR", "rekenvaluta": "EUR", "jaren": [{"jaar": 2021, "marge": "4.39"}, {"jaar": 2025, "marge": "3.84"}]}


def _aanname(waarde):
    return {"waarde": waarde, "bron": "bron", "datum": "2026", "motivering": "proef"}


INVOER = {
    "soort": "eigen", "jaren": 5, "aanspraken": "geen", "vergelijkingsgroep": "supermarkten", "zoek": {"van": "0", "tot": "10"},
    "start": {"koers": "36.52", "koersdatum": "2026-12-24", "wisselkoers": None, "aandelen": "873", "omzet": "92352", "kas": "3605", "schuld": "16000", "toelichting": ""},
    "kapitaal": {k: _aanname(w) for k, w in (("rente", "3.25584"), ("premie", "4.62"), ("beta", "0.80"), ("verhouding", "50"), ("opslag", "1.74416"), ("voordeel", "25"))},
    "variant": {"schuld": "18403", "verhouding": "57.72"},
    "paden": {"alle": {**{k: ["0"] for k in NUL}, "capex": ["2.8"], "afschrijvingen": ["3.9"], "leases": ["1.5"], "belasting": ["25"], "buffer": ["3605"],
                       "eindgroei": ["2"], "rendement": ["12"]},
              "negatief": {"groei": ["0"], "marge": ["3.1"], "rendement": ["8.33784"]}, "tegenvaller": {"groei": ["1"], "marge": ["3.5"]},
              "basis": {"groei": ["2"], "marge": ["3.8"]}, "positief": {"groei": ["4"], "marge": ["4.4"], "capex": ["3.4"]}},
    "onderbouwing": {pad: dict.fromkeys(ONDERBOUWING, "tekst") for pad in PADEN},
    "oordeel": {"label": "duur", "voorkeur": "basis", "alternatief": "positief", "motivering": "m", "tegenargument": "t", "omslag": "o", "bij": None},
}


def _reken(**basispad):
    invoer = deepcopy(INVOER)
    invoer["paden"]["basis"] |= basispad
    return waardeer(invoer, BASIS)


def _waarde(uitkomst, pad="basis"):
    waarde = uitkomst["paden"][pad].get("waarde")
    return waarde and round(float(waarde), 2)


def test_de_rekenproef_vooruit_en_terug():
    uit = _reken()
    assert [_waarde(uit, pad) for pad in PADEN] == [19.87, 26.91, 31.87, 40.05]
    assert round(float(uit["vereist"]["marge"]), 7) == 4.2152884
    assert round(float(uit["variant"]["pad"]["waarde"]), 2) == 29.53


def test_een_tekort_verdwijnt_niet():
    kas = _reken(eenmalig=["5500", "0", "0", "0", "0"])
    assert _waarde(kas) is None and "tekort van 187,12" in kas["paden"]["basis"]["reden"]
    assert _waarde(kas, "positief") == 40.05
    assert _waarde(_reken(eenmalig=["2000", "0", "0", "0", "0"])) == 29.78
    # Ook een buffer die pas na het jaarpad wordt aangevuld, kost de aandeelhouder geld.
    assert _waarde(_reken(eenmalig=["0", "0", "0", "0", "3000"])) == 29.63
    assert _waarde(_reken(eenmalig=["0", "0", "0", "0", "5000"])) is None


def test_geen_geld_uit_aandelen_zonder_aandelen():
    for basispad in ({"emissie": ["1000"]}, {"beloning": ["1"]}, {"inkoop": ["1000"]}):
        assert _waarde(_reken(**basispad)) is None
    # Uitgeven en inkopen tegen dezelfde prijs verandert niets.
    assert _waarde(_reken(emissie=["1000"], emissieprijs=["36.52"], inkoop=["1000"], inkoopprijs=["36.52"])) == 31.87


def test_een_oordeel_geldt_alleen_bij_zijn_eigen_berekening():
    uit = _reken()
    assert uit["oordeel"]["stand"] == "te bevestigen"
    invoer = deepcopy(INVOER)
    invoer["oordeel"]["bij"] = uit["kenmerk"]
    assert waardeer(invoer, BASIS)["oordeel"]["stand"] == "geldig"
    invoer["start"]["koers"] = "30"
    assert waardeer(invoer, BASIS)["oordeel"]["stand"] == "te bevestigen"
