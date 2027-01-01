from aimm.analyse.winstover import GENOEG, OPEN, TE_WEINIG, winst_over


def _uitkomst(winst, dividend, groei, kapitaal):
    """De winst per jaar na 2021 met een dividend zonder inkoop; bedragen in miljoenen."""
    boekjaren = {str(2021 + i): {"valuta": "USD", "eind": f"{2021 + i}-12-31", "moederwinst": {"waarde": str(w)}} for i, w in enumerate(winst)}
    jaren = [{"jaar": int(j), "valuta": "USD", "eind": b["eind"], "dividend": dividend, "inkoop": {"waarde": "0"}} for j, b in boekjaren.items()]
    return winst_over(boekjaren, jaren, {"valuta": "USD", **kapitaal}, [{"cijfers": [groei]}])


def test_een_ondergrens_voor_de_groei_bewijst_wel_te_weinig_maar_nooit_genoeg():
    groei = {"waarde": "6", "grens": "minstens"}
    scenario, = _uitkomst([21, 30, 85], {"waarde": "0"}, groei, {"waarde": "512"})["scenarios"]
    assert list(scenario["oordelen"].values()) == [TE_WEINIG, TE_WEINIG, OPEN]
    assert scenario["verschil"] == {"oordeel": OPEN}


def test_de_aanname_over_de_beginschuld_begrenst_wat_overbleef_en_elk_oordeel():
    uit = _uitkomst([300, 800], {"waarde": "200", "aanname": {"beginschuld": "120"}}, {"waarde": "5"}, {"waarde": "4000"})
    assert [j["over"] for j in uit["jaren"]] == [(100, 220), (600, 720)] and uit["gemiddeld"]["over"] == (350, 470)
    scenario, = uit["scenarios"]
    assert list(scenario["oordelen"].values()) == [OPEN, GENOEG]
    assert scenario["verschil"]["delen"] == (350, -200) and scenario["verschil"]["grens"]
