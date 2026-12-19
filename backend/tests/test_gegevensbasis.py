from itertools import permutations

from aimm.normalisatie import PUBLICATIEKEUZE, gegevensbasis


def reeks(uur, model="onderneming", jaren=True, reden=None, bevestigd=True, versie=PUBLICATIEKEUZE):
    return {"opgehaald_op": f"2026-12-01T{uur:02}:00:00+00:00", "model": model, "jaren": [{}] if jaren else [],
            "reden": reden, "bevestigd": bevestigd, "publicatiekeuze": versie}


def kies_in_elke_volgorde(reeksen):
    keuzes = {gegevensbasis(dict(volgorde)) for volgorde in permutations(reeksen.items())}
    assert len(keuzes) == 1
    return keuzes.pop()


def test_keuze_hangt_alleen_af_van_de_opgeslagen_reeksen():
    basis = {1: reeks(1), 2: reeks(2)}
    assert kies_in_elke_volgorde(basis) == 2
    # Een nieuwere reeks zonder jaren, met reden, onbevestigd of van een oudere versie verdringt niets.
    assert kies_in_elke_volgorde({**basis, 3: reeks(3, jaren=False, reden="Geen jaarcijfers.")}) == 2
    assert kies_in_elke_volgorde({**basis, 3: reeks(3, model=None, bevestigd=False, reden="ISIN wijkt af.")}) == 2
    assert kies_in_elke_volgorde({**basis, 3: reeks(3, versie=PUBLICATIEKEUZE - 1), 4: None}) == 2
    # Een nieuwe bevestigde indeling geldt, ook zonder jaren.
    assert kies_in_elke_volgorde({**basis, 3: reeks(3, model=None, jaren=False, reden="Geen passend model.")}) == 3
    # Zonder bevestigde reeks blijft de nieuwste zichtbaar met haar reden.
    assert kies_in_elke_volgorde({1: reeks(1, bevestigd=False), 2: reeks(2, bevestigd=False)}) == 2
    assert gegevensbasis({}) is None
