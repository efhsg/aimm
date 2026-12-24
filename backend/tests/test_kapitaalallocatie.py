"""Een conclusie over het deel per aandeel die de bron niet draagt: een bovengrens als aantal, een marge die de richting openlaat,
of winst en aantal die niet bij elkaar horen."""

from aimm.analyse.groei import groei
from aimm.analyse.kapitaalallocatie import kapitaalallocatie


def keten(begin, eind):
    """Elk jaar: (moederwinst en winst per aandeel, status en bedrag van de teller, gemeld aantal)."""
    rijen, winsten, houders, inkoop = [], [], [], []
    for jaar, (moeder, per_aandeel, status, teller, aantal) in ((2021, begin), (2025, eind)):
        periode = {"start": f"{jaar}-01-01", "eind": f"{jaar}-12-31", "valuta": "EUR"}
        rijen.append({"jaar": jaar, "omzet": "9000000000", "valuta": "EUR", "start": periode["start"], "datum": periode["eind"]})
        winsten.append({"jaar": jaar, "bedragen": {"alle": {"waarde": per_aandeel, "gemeld": per_aandeel, "valuta": "EUR", "voortgezet": False,
                        "verslag": jaar, "splitsingen": [], "breuken": [], "feit": {**periode}}}})
        houders.append({"jaar": jaar, **periode, "moederwinst": {"waarde": f"{moeder}000000"},
                        "teller": {"waarde": f"{teller}000000", "status": status}, **({"aantal": {"waarde": f"{aantal}000000"}} if aantal else {})})
        inkoop.append({"jaar": jaar, "valuta": "EUR", "inkoop": {"waarde": "1000000"}})
    return kapitaalallocatie(groei(rijen, winsten, ()), rijen, winsten, houders, inkoop)["perioden"]["5"]["keten"]


def test_het_deel_per_aandeel_krijgt_alleen_een_richting_met_bewijs():
    # Ahold Delhaize: afgeleid zonder bewijs over een vergoeding. Sligro: de afronding laat beide richtingen toe.
    ahold = keten((2246, "2.17", "onzeker", 2246, None), (2264, "2.50", "onzeker", 2264, None))
    assert round(float(ahold["deel"]["groei"]), 1) == 14.3 and ahold["deel"]["onzeker"] and "reden" not in ahold
    sligro = keten((20, "0.45", "onzeker", 20, None), (24, "0.54", "onzeker", 24, None))["deel"]
    assert sligro["onbeslist"] and [round(float(g), 1) for g in sligro["grenzen"]] == [-6.4, 6.8]
    # TotalEnergies: een bovengrens geeft geen verandering, wel het verschil in groei.
    total = keten((16032, "5.92", "hoogstens", 16032, None), (13127, "5.78", "hoogstens", 13127, None))
    assert "groei" not in total["deel"] and total["reden"] and round(float(total["verschil"]), 1) == 15.8
    # Philip Morris: de keten begint met de bewezen teller. Staat die maar in één jaar vast, dan blijft de verklaring open.
    pm = keten((9109, "5.83", "bewezen", 9083, 1559), (11348, "7.26", "bewezen", 11316, 1558))
    assert pm["soort"] == "gewoon" and "reden" not in pm
    assert keten((9109, "5.83", "onzeker", 9109, 1559), (11348, "7.26", "bewezen", 11316, 1558))["reden"]
    # Winst en gemeld aantal die niet bij de winst per aandeel horen, verklaren niets.
    assert keten((9109, "5.83", "onzeker", 9109, 1559), (11348, "7.26", "onzeker", 11348, 1558))["reden"]
