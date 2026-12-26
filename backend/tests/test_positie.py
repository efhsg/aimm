"""Een te grote positielimiet valt op het scherm niet op: door een ander pad, een afgerond getal of een tekort dat als verlies telt."""

from copy import deepcopy

from test_prijsgrenzen import GEEN_CONVENANT, _kies, _krediet
from test_waardering import BASIS, INVOER

from aimm.analyse import PADEN, positie, prijsgrenzen, waardeer


def _reken(pad="negatief", *, prijs=None, koers="36.52", horizon=5, kasbehoefte=None, krediet=None, motivering="zware stress", paden=None, **normen):
    """De stresskeuze is vastgelegd bij jaar vijf en de paden van 14, ook als de horizon of het pad hierna anders is."""
    def bereken():
        uitkomst = waardeer(invoer, BASIS)
        grenzen = prijsgrenzen(invoer, BASIS, uitkomst)
        return grenzen, positie(invoer, BASIS, uitkomst, grenzen)

    invoer = deepcopy(INVOER)
    invoer["start"]["koers"] = koers
    if kasbehoefte:
        invoer["paden"]["alle"]["kasbehoefte"] = ["0"]
        invoer["paden"]["negatief"]["kasbehoefte"] = kasbehoefte
    invoer["persoonlijk"] = {
        "gewichten": {"waarden": dict(zip(PADEN, ("0", "25", "60", "15"))), "motivering": "", "bij": None},
        "verkoop": {"alle": _kies("wijze", "vervolgwaarde", prijs=None, motivering="", bij=None)}, "horizon": 5}
    versies = bereken()[0]["versies"]
    if prijs is not None:
        invoer["persoonlijk"]["verkoop"]["negatief"] = _kies("wijze", "eigen", prijs=prijs, motivering="", bij={"horizon": 5, "versie": versies["negatief"]})
    if krediet:
        invoer["persoonlijk"]["krediet"] = {"alle": _krediet(krediet, {"horizon": 5, "versie": versies["alle"]})}
    moment = bereken()[1]["momenten"][pad]
    invoer["persoonlijk"] |= {"horizon": horizon, "positie": {"pad": pad, "keuzes": {pad: {"motivering": motivering, "bij": moment}}, "belang": "8", **normen}}
    for naam, velden in (paden or {}).items():
        invoer["paden"][naam] |= velden
    return bereken()[1]


def _rond(uit, *velden):
    return [round(float(uit[v]), 6) for v in velden]


def test_de_bronproef():
    velden = ("totaal", "verliesdeel", "maximum", "ruimte")
    assert _rond(_reken(prijs="8"), *velden, "portefeuilleverlies") == [14.745567, 59.62331, 6.708785, -1.291215, 4.769865]
    assert _rond(_reken(), *velden) == [28.426319, 22.162325, 10, 2]
    assert _rond(_reken(prijs="0"), *velden) == [6.745567, 81.529116, 4.906223, -3.093777]
    assert _rond(_reken("basis", budget="0"), *velden) == [45.746736, 0, 10, 2]
    assert _reken(prijs="8")["stand"] == "voorwaardelijk"


def test_precies_op_de_grens_is_er_geen_ruimte():
    # Zonder uitkering en met €20 verkoop is het verlies bij €30 een derde: 4% ÷ ⅓ is precies 12%, ook al eindigt ⅓ niet.
    invoer = deepcopy(INVOER) | {"persoonlijk": {"positie": {"pad": "negatief", "keuzes": {}, "concentratie": "12", "belang": "12", "budget": None}, "verkoop": {}}}
    rij = {"ontvangsten": ["0"], "verkoop": "20", "wijze": "eigen", "blokkades": [], "mist": [], "voorbehouden": []}
    uit = positie(invoer, BASIS, waardeer(invoer, BASIS) | {"koers": {"waarde": "30"}}, {"horizon": 1, "versies": dict.fromkeys(PADEN, ""), "paden": dict.fromkeys(PADEN, rij), "herzien": []})
    assert (uit["plaats"], uit["ruimte"], sorted(uit["bindend"])) == ("gelijk", "0", ["budget", "concentratie"])
    assert _reken(prijs="8", belang="6.71")["plaats"] == "boven"


def test_een_tekort_blokkeert_alleen_zijn_eigen_pad():
    volledig = {"kasbehoefte": ["0"], "krediet": GEEN_CONVENANT}
    assert _reken(prijs="8", **volledig)["stand"] == "bruikbaar"
    tekort = {**volledig, "kasbehoefte": ["3800", "0", "0", "0", "0"]}
    dicht = _reken(belang="11", **tekort)
    assert dicht["stand"] == "geblokkeerd" and "195,00" in dicht["redenen"][0] and not {"verlies", "maximum", "ruimte"} & dicht.keys()
    assert float(dicht["boven_concentratie"]) == 1
    assert _reken("basis", **tekort)["stand"] == "bruikbaar"


def test_een_oude_of_ongeldige_keuze_telt_niet_stil_mee():
    ander_jaar = _reken(prijs="8", horizon=3)
    assert ander_jaar["stand"] == "open" and "maximum" not in ander_jaar and [v["wat"] for v in ander_jaar["veranderd"]] == ["horizon", "verkoop"]
    volledig = {"kasbehoefte": ["0"], "krediet": GEEN_CONVENANT}
    assert _reken(motivering="", **volledig)["stand"] == _reken(horizon=3, **volledig)["stand"] == "voorwaardelijk"
    # De eindgroei raakt geen uitkering vóór de verkoop: ook dan staat er welke aanname veranderde.
    pad, = _reken(prijs="8", paden={"negatief": {"eindgroei": ["1"]}})["veranderd"]
    assert pad["toen"]["uitkeringen"] == pad["nu"]["uitkeringen"] and pad["aannames"] == [{"veld": "eindgroei", "toen": ["2"], "nu": ["1"]}]
    ongeldig = _reken(prijs="8", budget="101")
    assert ongeldig["fout"].keys() == {"budget"} and ongeldig["maximum"] is None
