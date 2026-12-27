"""Een citaat breekt een absolute waarde niet af: `|−3%` of `−3%` zegt iets anders dan `|−3%|`."""

import pytest

from aimm.duiding.vraag import Bronnen, Opdrachtfout, vraagtekst

# Zoals Rapportage een antwoord met een alinea en twee tabelrijen teruggeeft; \x02 scheidt twee cellen.
GELEZEN = "Omzet | winst: ≈ |a − b| groter dan 2|c − d|.\nMarge\n\x02\n|−3%|\nKosten\n\x02\n-4%"


def _citeer(passage):
    bronnen = Bronnen({"b": {"nummer": 1, "rol": "Tegenstem", "historie": False, "gelezen": GELEZEN}}, {}, "", 5)
    return vraagtekst({"type": "doc", "content": [{"type": "citaat", "attrs": {"beurt": "b", "nummer": 1, "rol": "Tegenstem", "passage": passage}}]}, bronnen)


@pytest.mark.parametrize("passage", ["Marge | |−3%|", "|−3%|", "≈ |a − b|", "2|c − d|", "Omzet | winst", "Kosten | -4%"])
def test_hele_formule_en_gewone_tekst(passage):
    assert passage in _citeer(passage)[0]


@pytest.mark.parametrize("passage", ["Marge | |−3%", "|−3%", "−3%|", "−3%", "|a", "b| groter", "2|c"])
def test_afgebroken_formule(passage):
    with pytest.raises(Opdrachtfout):
        _citeer(passage)
