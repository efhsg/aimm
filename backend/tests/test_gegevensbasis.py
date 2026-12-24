from datetime import UTC, datetime
from types import SimpleNamespace

from aimm.app import melding, opmerking
from aimm.normalisatie import PUBLICATIEKEUZE, gegevensbasis
from aimm.opslag import Bronfout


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


def test_een_melding_verdringt_geen_andere():
    def nu(reeksen, actueel, begonnen, onleesbaar=None, fout="Oude fout.", gebreken=()):
        return melding(SimpleNamespace(gebreken=lambda _: gebreken), reeksen, actueel, fout,
                       datetime(2026, 12, 1, begonnen, tzinfo=UTC), onleesbaar)

    def onvolledig(uur, *jaren):
        return {**reeks(uur), "jaren": [{"jaar": 2024}],
                "onbereikbaar": [{"soort": "jaarverslag", "boekjaar": jaar, "landen": ["GB"]} for jaar in jaren]}

    assert "Oude fout." in nu({1: reeks(1)}, 1, 3)  # de opvraag leverde niets op
    assert "jaarverslag 2025 (GB)" in nu({1: reeks(1), 2: onvolledig(4, 2025)}, 1, 3)
    assert nu({1: reeks(1), 2: reeks(4)}, 2, 3) is None  # sindsdien geslaagd, ook via een ander aandeel
    # Het voorbehoud, de afgevallen nieuwere levering, de opvraagfout en een leesfout elders blijven naast elkaar staan.
    alles = nu({1: reeks(1), 2: onvolledig(2, 2025), 3: onvolledig(3, 2025, 2024)}, 2, 4,
               {1: Bronfout("levering 1 · GLEIF", PermissionError(13, "Permission denied"), "a" * 64)})
    for deel in ("jaarverslag 2025 (GB). Alleen uitkomsten die daarop rusten", "ontbreekt ook jaarverslag 2024 (GB).",
                 "bevatten 2024 wel", "Oude fout.", "Levering 1 · GLEIF (bestand aaaaaaaaaaaa) kon niet worden gelezen: Geen toegang"):
        assert alles.count(deel) == 1
    # Een leesfout bij alleen een oudere levering maakt volledige, nieuwere cijfers niet mislukt; bij een nieuwere wel.
    dicht = Bronfout("levering 1 · GLEIF", PermissionError(13, "Permission denied"), "a" * 64)
    assert nu({1: reeks(1), 2: reeks(4)}, 2, 3, {1: dicht}) is None
    assert "Geen toegang" in opmerking(SimpleNamespace(gebreken=lambda _: []), 2, {1: dicht})
    assert "Geen toegang" in nu({1: reeks(5), 2: reeks(4)}, 2, 3, {1: dicht}, fout=None)
    # Twee verslagen over hetzelfde boekjaar zijn twee publicaties.
    brits = onvolledig(1, 2021)
    beide = {**onvolledig(2, 2021), "onbereikbaar": [*brits["onbereikbaar"], {**brits["onbereikbaar"][0], "landen": ["NL"]}]}
    assert "Daarin ontbreekt ook jaarverslag 2021 (NL)." in nu({1: brits, 2: beide}, 1, 0)
    # Hetzelfde bestand met een andere oorzaak is nieuwe informatie; alleen een gelijke oorzaak staat er eenmaal.
    weg, dicht = (Bronfout("levering 1 · GLEIF", fout, "a" * 64) for fout in (FileNotFoundError(), PermissionError(13, "Permission denied")))
    for toen, later in ((weg, dicht), (dicht, weg), (weg, weg), (dicht, dicht)):
        assert nu({1: reeks(1)}, 1, 3, fout=str(toen), gebreken=[later]).count(later.oorzaak) == 1
