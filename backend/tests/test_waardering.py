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
    "start": {"koers": "36.52", "koersdatum": "2026-12-24", "wisselkoers": None, "aandelen": "873", "omzet": "92352", "kas": "3605", "schuld": "16000", "wisseldatum": None, "toelichting": ""},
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
    """`None` laat een veld van het basispad leeg."""
    invoer = deepcopy(INVOER)
    invoer["paden"]["basis"] = {k: w for k, w in (invoer["paden"]["basis"] | basispad).items() if w is not None}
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
    # Een later gebrek in dezelfde reeks mag de eerste ontbrekende tegenpost niet verbergen.
    for basispad in ({"emissie": ["1000"]}, {"beloning": ["1"]}, {"inkoop": ["1000"]}, {"emissie": ["1000"], "emissieprijs": [None, "30", "30", "30", "-1"]},
                     {"beloning": ["1"], "uitgegeven": ["0", "0", "0", "0", None]}):
        uit = _reken(**basispad)
        assert "jaren" not in uit["paden"]["basis"] and _waarde(uit, "positief") == 40.05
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


def test_ontbrekende_invoer_begrenst_alleen_wat_ervan_afhangt():
    assert round(float(_reken(marge=None)["vereist"]["marge"]), 7) == 4.2152884
    zonder_rendement = _reken(rendement=[None], kasbehoefte=["3800"])["paden"]["basis"]
    assert "waarde" not in zonder_rendement and "tekort van 195,00" in zonder_rendement["reden"]
    # De kas aan het begin van jaar 5 bewijst het tekort, ook zonder de investeringen van dat jaar. Zonder tekort blijft de stand open.
    tot_vier = {"capex": ["2.8", "2.8", "2.8", "2.8", None]}
    assert "Binnen jaar 5 is er een ongedekt financieringstekort van 195,00" in _reken(**tot_vier, kasbehoefte=["0", "0", "0", "0", "3800"])["paden"]["basis"]["reden"]
    assert _reken(**tot_vier)["paden"]["basis"]["financiering"]["stand"] == "open"


def test_een_tekort_na_een_onvolledig_jaar_volgt_alleen_uit_wat_vaststaat():
    gat, piek = ["2.8", "2.8", "2.8", None, "2.8"], ["0", "0", "0", "0", "3800"]
    uit = _reken(capex=gat, kasbehoefte=piek)
    pad, f = uit["paden"]["basis"], uit["paden"]["basis"]["financiering"]
    assert "Binnen jaar 5" in pad["reden"] and "minstens 195,00" in pad["reden"] and pad["ontbreekt"] == ["investeringen vanaf jaar 4"]
    assert (f["stand"], f["getoetst_tot"], f["hoogstens"]) == ("tekort", 3, True) and "minstens 195,00" in uit["vereist"]["reden"]
    assert [_waarde(uit, pad) for pad in PADEN] == [19.87, 26.91, None, 40.05]
    # Een hogere of onbekende buffer in jaar 4 begrenst de kas niet op die van een ander jaar.
    for buffer in ("4000", None):
        assert _reken(capex=gat, kasbehoefte=piek, buffer=["3605", "3605", "3605", buffer, "3605"])["paden"]["basis"]["financiering"]["stand"] != "tekort"
    # Ook een uitgave na het gat en een tekort aan buffer volgen uit dezelfde grens; een ontbrekende opbrengst bewijst niets.
    assert "Aan het eind van jaar 5" in _reken(capex=gat, eenmalig=["0", "0", "0", "0", "9000"])["paden"]["basis"]["reden"]
    assert _reken(capex=gat, kasbehoefte=["0", "0", "0", "0", "1000"])["paden"]["basis"]["financiering"]["stand"] == "buffertekort"
    # Een bewezen moment heet niet tegelijk niet getoetst; alleen het bedrag is een ondergrens.
    f = _reken(capex=gat, kasbehoefte=piek, buffer=["3605", "3605", "3605", "4000", "3605"])["paden"]["basis"]["financiering"]
    assert f["ruimte"] == "-3405" and f["tussentijds_open"] == [] and f["begrensd"] == [{"jaar": 5, "moment": "binnen"}]
    assert _reken(marge=["3.8", "3.8", "3.8", None, "3.8"], eenmalig=["0", "0", "0", "9000", "0"])["paden"]["basis"]["financiering"]["stand"] == "open"


def test_een_grens_rust_nooit_op_invoer_die_het_pad_afwijst():
    gat = ["2.8", "2.8", "2.8", None, "2.8"]
    for start, rente, basispad in (({"omzet": "0"}, "3.25584", {"eenmalig": ["4000", "0", "0", "0", "0"]}),
                                   ({}, "3.25584", {"capex": gat, "aflossing": ["0", "0", "0", "17000", "0"]}),
                                   ({}, "3.25584", {"capex": gat, "inkoop": ["0", "0", "0", "900", "0"], "inkoopprijs": ["1"], "eenmalig": ["0", "0", "0", "0", "9000"]}),
                                   # Een geweigerde rente op schuld is onbekend en valt niet terug op de kapitaalkosten, los of als hele reeks.
                                   *(({}, "3.25584", {"capex": gat, "eenmalig": ["0", "0", "0", "0", "6000"], "schuldrente": rente})
                                     for rente in (["5", "5", "5", "5", "-0.5"], ["5", "5"])),
                                   # Een lege rente op schuld volgt de kapitaalkosten en kan negatief zijn: nul is daar geen gunstigste geval.
                                   ({}, None, {"eenmalig": ["0", "0", "0", "0", "6120"]})):
        invoer = deepcopy(INVOER)
        invoer["start"] |= start
        invoer["kapitaal"]["rente"]["waarde"] = rente
        invoer["paden"]["basis"] |= basispad
        assert waardeer(invoer, BASIS)["paden"]["basis"].get("financiering", {}).get("stand") != "tekort"


def test_dekking_van_de_eindbuffer_blijft_open_tot_zij_bekend_is():
    uitgave = {"eenmalig": ["0", "0", "0", "0", "3000"]}
    assert [_reken(**uitgave, rendement=[r])["paden"]["basis"]["eindfase"]["dekking"] for r in (None, "12", "2.1")] == ["open", "gedekt", "tekort"]


def test_koers_en_wisselkoers_horen_bij_dezelfde_dag():
    basis = BASIS | {"rekenvaluta": "USD"}
    invoer = deepcopy(INVOER)
    invoer["start"] |= {"wisselkoers": "1.07", "wisseldatum": "2026-12-24"}
    assert "waarde" in waardeer(invoer, basis)["koers"]
    invoer["start"]["koersdatum"] = "2024-12-24"
    uit = waardeer(invoer, basis)
    assert "waarde" not in uit["koers"] and uit["oordeel"]["stand"] == "open" and _waarde(uit) == 31.87
