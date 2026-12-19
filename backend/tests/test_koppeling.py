"""Karakterisering van controleer_koppeling: de gevallen die de proefset niet dekt."""

from dataclasses import replace

import pytest

from aimm.normalisatie import controleer_koppeling
from aimm.normalisatie.identificatie import Identificatie

APPLE = Identificatie("Technology Hardware & Equipment", 320193)
LEI = "HWUPKR0MPOU8FGXBT394"


def test_een_eerdere_isin_maakt_plaats_voor_een_cik():
    controleer_koppeling("ISIN:US0378331005", "CIK:320193", APPLE)


@pytest.mark.parametrize("vorige, nieuwe, kenmerken", [
    ("CIK:320193", "CIK:1652044", APPLE),
    ("LEI:724500C9GNBV20UYRX36", f"LEI:{LEI}", replace(APPLE, lei=LEI)),
    ("CIK:320193", f"LEI:{LEI}", APPLE),
    ("CIK:320193", f"LEI:{LEI}", replace(APPLE, lei=LEI, fout="Geen eenduidige LEI bij dit ISIN.")),
])
def test_een_onbevestigde_wijziging_van_cik_of_lei_wordt_geweigerd(vorige, nieuwe, kenmerken):
    with pytest.raises(ValueError):
        controleer_koppeling(vorige, nieuwe, kenmerken)


def test_de_bevestigde_overgang_van_cik_naar_lei_blijft_toegestaan():
    controleer_koppeling("CIK:320193", f"LEI:{LEI}", replace(APPLE, lei=LEI))
    controleer_koppeling(f"LEI:{LEI}", f"LEI:{LEI}", replace(APPLE, lei=LEI))
