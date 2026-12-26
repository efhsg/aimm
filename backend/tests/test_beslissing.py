"""Een verkeerde stand valt op het scherm niet op: door een afgerond getal, een gemist jaar of een herziening die een oud oordeel wist."""

from copy import deepcopy

from aimm.analyse import beslissing


def _cijfers(waarden, **meer):
    """Per boekjaar de marge; None is een open jaar."""
    punten = [{"jaar": jaar, **({"reden": "Open."} if w is None else {"waarde": w})} for jaar, w in waarden.items()]
    return {"model": "onderneming", "grondslag": "IFRS", "verslag": "jaarverslag", "waarschuwing": None, "opgehaald_op": f"t/m {max(waarden)}",
            "vertrekjaar": max(waarden), "maten": {"marge": {"naam": "Marge", "formule": "", "punten": punten}}} | meer


def _volg(richting, grens, *standen):
    besluit = beslissing.leg_vast(standen[0], [{"maat": "marge", "richting": richting, "grens": grens}])
    toen, verloop = deepcopy(besluit), None
    for cijfers in standen:
        verloop = beslissing.volg(besluit, verloop, cijfers)
    assert besluit == toen
    return beslissing.beoordeel(besluit, verloop, standen[-1])


def test_de_ongeronde_waarde_beslist_en_gelijk_is_binnen():
    for richting, waarde, stand in (("minstens", "3.9", "binnen"), ("minstens", "3.8999999", "buiten"), ("hoogstens", "3.90", "binnen"), ("hoogstens", "3.9000001", "buiten")):
        uit = _volg(richting, "3.9", _cijfers({2024: "3.9"}), _cijfers({2024: "3.9", 2025: waarde}))
        assert uit["stand"] == stand
        # Ook het getoonde getal ligt dan aan die kant van de grens.
        assert (uit["toetsen"][0]["later"][0]["getoond"] in ("3.9", "3.90")) == (stand == "binnen")


def test_alleen_aansluitende_jaren_buiten_de_grens_tellen_op_rij():
    basis = {2022: "5"}
    for later, op_rij in (({2023: "1", 2024: "1"}, 2), ({2023: "1", 2024: None, 2025: "1"}, 1), ({2023: "1", 2025: "1"}, 1), ({2023: "1", 2024: "5"}, 0)):
        assert _volg("minstens", "4", _cijfers(basis), _cijfers(basis | later))["toetsen"][0]["op_rij"] == op_rij


def test_een_herziening_wist_het_eerdere_oordeel_niet_en_oude_cijfers_veranderen_niets():
    oud, nieuw = _cijfers({2022: "5", 2023: "3"}), _cijfers({2022: "4.5", 2023: None})
    uit = _volg("minstens", "4", _cijfers({2022: "5"}), oud, nieuw)
    toets = uit["toetsen"][0]
    assert (uit["stand"], toets["uitgang"][-1]["waarde"], toets["vertrek_nu"]["waarde"]) == ("open", "5", "4.5")
    assert [(p["waarde"], p["stand"]) for p in toets["later"][0]["eerder"]] == [("3", "buiten")]
    achter = _volg("minstens", "4", _cijfers({2022: "5"}), oud, _cijfers({2022: "5"}))
    assert (achter["stand"], achter["achter"], achter["bijgewerkt_met"]) == ("buiten", True, "t/m 2023")
