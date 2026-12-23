from datetime import UTC, datetime
from types import SimpleNamespace

from aimm.app import melding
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


def test_alleen_een_nieuwere_levering_verdringt_een_onleesbare_keuze():
    # Na een nieuwe publicatiekeuze zijn de cijfers van levering 2 verouderd en nu niet opnieuw te berekenen.
    onleesbaar = reeks(2, versie=PUBLICATIEKEUZE - 1)
    assert gegevensbasis({1: reeks(1), 2: onleesbaar}, 2, {2}) == 2
    assert gegevensbasis({2: onleesbaar, 3: reeks(3)}, 2, {2}) == 3


def test_een_vastgelegde_fout_wijkt_voor_wat_de_leveringen_nu_laten_zien():
    def nu(reeksen, actueel, begonnen):
        opslag = SimpleNamespace(ontbrekend=lambda _: [])
        return melding(opslag, reeksen, actueel, "Oude fout.", datetime(2026, 12, 1, begonnen, tzinfo=UTC))

    onvolledig = {**reeks(4), "onbereikbaar": [{"soort": "jaarverslag", "boekjaar": 2025, "landen": ["GB"]}]}
    assert nu({1: reeks(1)}, 1, 3) == "Oude fout."  # de opvraag leverde niets op
    assert "jaarverslag 2025 (GB)" in nu({1: reeks(1), 2: onvolledig}, 1, 3)
    assert nu({1: reeks(1), 2: reeks(4)}, 2, 3) is None  # sindsdien geslaagd, ook via een ander aandeel
