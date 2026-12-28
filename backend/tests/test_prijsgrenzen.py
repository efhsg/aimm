"""Een handelingslabel dat er niet mag staan, en een grens die ongemerkt op andere ontvangsten rust: beide vallen op het scherm niet op."""

from copy import deepcopy

from test_waardering import BASIS
from test_waardering import INVOER as _MET_ZOEKEN

from aimm.analyse import PADEN, prijsgrenzen, waardeer

# Prijsgrenzen en positie lezen de vereiste marge niet. Zonder zoekinterval zoekt `waardeer` haar niet bij elke berekening.
INVOER = _MET_ZOEKEN | {"zoek": {"van": None, "tot": None}}

GEEN_CONVENANT = {"stand": "geen", "voorwaarden": [], "motivering": "De lening kent geen beperkende voorwaarden."}
SCHULDLIMIET = {"stand": "getoetst", "motivering": "contract", "voorwaarden": [
    {"definitie": "Schuld", "soort": "hoogstens", "grens": "15000", "uitkomst": "16000", "moment": "eind jaar 1"}]}


def _kies(veld, gekozen, **gegevens):
    return {veld: gekozen, "keuzes": {gekozen: gegevens}}


def _krediet(toets, bij):
    return _kies("stand", toets["stand"], bij=bij, **{k: w for k, w in toets.items() if k != "stand"})


def _reken(*, koers="36.52", kasbehoefte="0", krediet=GEEN_CONVENANT, basispad=None, horizon=5, prijs=None, gewichten=("15", "25", "45", "15"), **persoonlijk):
    """De toetsen en een eigen prijs zijn vastgelegd bij de paden van 14 en jaar vijf, ook als het pad of de horizon hierna anders is."""
    def bereken(invoer):
        return prijsgrenzen(invoer, BASIS, waardeer(invoer, BASIS))

    invoer = deepcopy(INVOER)
    invoer["start"]["koers"] = koers
    invoer["paden"]["alle"]["kasbehoefte"] = [kasbehoefte]
    invoer["persoonlijk"] = {
        "gewichten": {"waarden": dict(zip(PADEN, gewichten)), "motivering": "", "bij": None}, "horizon": horizon,
        "peil": {"koers": "36.52", "koersdatum": "2026-12-24", "wisselkoers": None, "wisseldatum": None}, "realisatie": "90", **persoonlijk}
    bij = {"horizon": 5, "versie": bereken(invoer)["versies"]["alle"]}
    invoer["persoonlijk"] |= {"krediet": {"alle": _krediet(krediet, bij)} if krediet else {},
                              "verkoop": {"alle": _kies("wijze", "eigen" if prijs else "vervolgwaarde", prijs=prijs, motivering="", bij=bij)}}
    invoer["paden"]["basis"] |= basispad or {}
    return bereken(invoer)


def _rond(uit, *velden):
    return [round(float(uit[v]["waarde"] if v.endswith("grens") else uit[v]), 4) for v in velden]


def test_de_bronproef():
    uit = _reken(kasbehoefte=None, krediet=None)
    assert _rond(uit, "koopgrens", "houdgrens", "rendement", "verkoop") == [28.0797, 34.6050, 3.7584, 33.8366]
    assert [round(float(uit["vereist"][k]["verkoop"]), 4) for k in ("koop", "quitte")] == [47.4299, 27.1508]
    lager, behoud = uit["varianten"]
    assert _rond(lager, "koopgrens", "houdgrens", "rendement") == [25.9787, 31.9538, 1.9293]
    assert _rond(behoud, "koopgrens", "houdgrens", "rendement") == [29.8852, 36.8834, 5.2288]
    assert _rond(_reken(horizon=3), "koopgrens", "houdgrens", "rendement") == [28.7872, 32.8543, 1.1750]
    assert uit["stand"] == uit["zone"] == "voorwaardelijk"


def test_het_label_volgt_de_onafgeronde_grens():
    grens = _reken()
    koop, houd = (grens[f"{naam}grens"]["waarde"][:23] for naam in ("koop", "houd"))
    assert [_reken(koers=k)["zone"] for k in ("28", koop, "30", houd, "36.52")] == ["KOPEN", "KOPEN", "HOUDEN", "HOUDEN", "VERKOPEN"]
    assert _reken(koers="28")["varianten"][1]["verkoop"] == grens["varianten"][1]["verkoop"]


def test_geen_label_zonder_volledige_toets():
    assert _reken(kasbehoefte=None)["zone"] == _reken(krediet=None)["zone"] == "voorwaardelijk"
    # Een goede krediettoets geldt niet vanzelf voor een ander pad, een schending verdwijnt niet door een pad te wijzigen.
    assert _reken(basispad={"marge": ["3.9"]})["zone"] == "voorwaardelijk"
    for geblokkeerd in (_reken(krediet=SCHULDLIMIET), _reken(krediet=SCHULDLIMIET, basispad={"marge": ["3.9"]}),
                        *(_reken(basispad={"eenmalig": [uitgave, "0", "0", "0", "0"]}) for uitgave in ("2000", "5500"))):
        assert geblokkeerd["zone"] == "geblokkeerd" and not {"koopgrens", "houdgrens", "haalt"} & geblokkeerd.keys()


def test_een_gewogen_pad_of_oude_prijs_verdwijnt_niet_stil():
    for uit in (_reken(basispad={"groei": [None]}), _reken(gewichten=("0", "0", "0", "0")), _reken(gewichten=("15", None, "45", "15")), _reken(prijs="30", horizon=3)):
        assert uit["stand"] == "open" and "koopgrens" not in uit
    assert _reken(basispad={"groei": [None]}, gewichten=("1", "1", "0", "1"))["stand"] == "voorwaardelijk"
    assert _rond(_reken(prijs="30"), "verkoop") == [30]


def test_de_omslagverhouding_laat_een_eigen_verkoopprijs_staan():
    invoer = deepcopy(INVOER)
    invoer["start"]["koers"] = "27"
    invoer["persoonlijk"] = {"gewichten": {"waarden": dict(zip(PADEN, ("15", "25", "45", "15"))), "motivering": "", "bij": None}, "verkoop": {
        "alle": _kies("wijze", "vervolgwaarde", prijs=None, motivering="", bij=None),
        "negatief": _kies("wijze", "eigen", prijs="5", motivering="", bij={"horizon": 5, "versie": ""})}}
    vereist = prijsgrenzen(invoer, BASIS, waardeer(invoer, BASIS))["vereist"]["koop"]
    assert round(float(vereist["verhouding"]), 2) == 17.75 and "negatief" not in vereist["verhouding_paden"]


def test_een_afgekeurde_wisselkoers_rekent_geen_grens_om():
    invoer = deepcopy(INVOER)
    invoer["start"] |= {"wisselkoers": "1.25", "wisseldatum": "2025-12-24"}
    invoer["persoonlijk"] = {"gewichten": {"waarden": dict.fromkeys(PADEN, "1"), "motivering": "", "bij": None},
                             "verkoop": {"alle": _kies("wijze", "vervolgwaarde", prijs=None, motivering="", bij=None)}}
    basis = BASIS | {"rekenvaluta": "USD"}
    oud = prijsgrenzen(invoer, basis, waardeer(invoer, basis))["koopgrens"]
    invoer["start"]["wisseldatum"] = "2026-12-24"
    goed = prijsgrenzen(invoer, basis, waardeer(invoer, basis))["koopgrens"]
    assert oud["in_koersvaluta"] is None and goed["in_koersvaluta"] and oud["waarde"] == goed["waarde"]


def test_een_bevestiging_geldt_alleen_voor_haar_eigen_keuze():
    invoer = deepcopy(INVOER)
    invoer["persoonlijk"] = {"horizon": 3, "gewichten": {"waarden": dict.fromkeys(PADEN, "1"), "motivering": "", "bij": None}}
    versie = prijsgrenzen(invoer, BASIS, waardeer(invoer, BASIS))["versies"]["alle"]
    nu, toen = {"horizon": 3, "versie": versie}, {"horizon": 5, "versie": "eerder pad"}
    invoer["persoonlijk"] |= {
        "verkoop": {"alle": {"wijze": "eigen", "keuzes": {"vervolgwaarde": {"prijs": None, "motivering": "m", "bij": nu}, "eigen": {"prijs": "40", "motivering": "m", "bij": toen}}}},
        "krediet": {"alle": {"stand": "getoetst", "keuzes": {"geen": {"voorwaarden": [], "motivering": "m", "bij": nu}, "getoetst": {
            "motivering": "m", "bij": toen, "voorwaarden": [{**SCHULDLIMIET["voorwaarden"][0], "grens": "16500"}]}}}}}
    uit = prijsgrenzen(invoer, BASIS, waardeer(invoer, BASIS))
    assert uit["stand"] == "open" and "koopgrens" not in uit and uit["paden"]["basis"]["krediet"]["stand"] == "onbekend"


def test_voorbeeld_4_van_het_rekenkader():
    ontvangsten = {"negatief": (0, 0, 1, 35), "tegenvaller": (1, 1, 1, 55), "basis": (2, 2, 2, 75), "positief": (2, 2, 2, 95)}
    invoer = {**INVOER, "jaren": 3, "persoonlijk": {"gewichten": {"waarden": dict(zip(PADEN, ("15", "25", "45", "15"))), "motivering": "", "bij": None}}}
    uitkomst = {**waardeer(INVOER, BASIS), "koers": {"waarde": "58"}, "paden": {
        pad: {"jaren": [{"per_aandeel": str(d)} for d in reeks[:3]], "financiering": {"stand": "voldoet", "getoetst_tot": 3, "tussentijds_open": []}}
        for pad, reeks in ontvangsten.items()}}
    versies = prijsgrenzen(invoer, BASIS, uitkomst)["versies"]
    invoer["persoonlijk"] |= {
        "verkoop": {pad: _kies("wijze", "eigen", prijs=str(reeks[3]), motivering="", bij={"horizon": 3, "versie": versies[pad]}) for pad, reeks in ontvangsten.items()},
        "krediet": {"alle": _krediet(GEEN_CONVENANT, {"horizon": 3, "versie": versies["alle"]})}}
    uit = prijsgrenzen(invoer, BASIS, uitkomst)
    assert [float(w) for w in uit["uitkeringen"]] == [1.45, 1.45, 1.6] and float(uit["verkoop"]) == 67
    assert [round(w, 2) for w in _rond(uit, "koopgrens", "houdgrens", "rendement")] == [54.06, 61.96, 7.39] and uit["zone"] == "HOUDEN"
