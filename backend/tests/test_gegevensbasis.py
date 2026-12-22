from aimm.normalisatie import PUBLICATIEKEUZE, gegevensbasis


def reeks(uur, model="onderneming", jaren=True, reden=None, bevestigd=True, versie=PUBLICATIEKEUZE):
    return {"opgehaald_op": f"2026-12-01T{uur:02}:00:00+00:00", "model": model, "jaren": [{}] if jaren else [],
            "reden": reden, "bevestigd": bevestigd, "publicatiekeuze": versie}


def test_keuze_hangt_alleen_af_van_de_opgeslagen_reeksen():
    basis = {2: reeks(2), 1: reeks(1)}
    assert gegevensbasis(basis) == 2
    # Een nieuwere reeks zonder jaren, met reden, onbevestigd of van een oudere versie verdringt niets.
    onbruikbaar = {
        3: reeks(3, jaren=False, reden="Geen jaarcijfers."),
        4: reeks(4, model=None, bevestigd=False, reden="ISIN wijkt af."),
        5: reeks(5, versie=PUBLICATIEKEUZE - 1),
        6: None,
        # Leesbare jaren, maar een nodig verslag of rapportpakket was onbereikbaar.
        7: {**reeks(7), "onbereikbaar": [{"soort": "rapportpakket", "boekjaar": 2025}]},
    }
    for nummer, kandidaat in onbruikbaar.items():
        assert gegevensbasis({**basis, nummer: kandidaat}) == 2
    # Een nieuwe bevestigde indeling geldt, ook zonder jaren.
    assert gegevensbasis({**basis, 3: reeks(3, model=None, jaren=False, reden="Geen passend model.")}) == 3
    # Zonder bevestigde reeks blijft de nieuwste zichtbaar met haar reden.
    assert gegevensbasis({1: reeks(1, bevestigd=False), 2: reeks(2, bevestigd=False)}) == 2
