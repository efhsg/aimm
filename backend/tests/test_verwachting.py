from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from aimm.analyse import jaarverslag

NL = ZoneInfo("Europe/Amsterdam")


@pytest.mark.parametrize("datum, laatste, opgehaald, vandaag, verwacht", [
    # De uiterste maand telt tot en met haar laatste dag.
    ("2025-12-31", 2025, "2026-12-20", "2027-04-30", ("actueel", 2026, "april 2027")),
    ("2025-12-31", 2025, "2027-04-30", "2027-05-01", ("nieuw", 2026, "april 2027")),
    ("2025-12-31", 2025, "2027-05-01", "2027-05-01", ("ontbreekt", 2026, "april 2027")),
    # Een ontbrekend jaar verbergt het volgende nieuwe jaarverslag niet.
    ("2024-12-31", 2024, "2026-12-22", "2026-12-22", ("ontbreekt", 2025, "april 2026")),
    ("2024-12-31", 2024, "2026-12-22", "2027-05-01", ("nieuw", 2026, "april 2027")),
    # Een boekjaar dat in de eerste week eindigt, hoort bij de maand ervoor, ook over de jaargrens.
    ("2026-10-03", 2026, "2026-12-22", "2026-12-22", ("actueel", 2027, "januari 2028")),
    ("2027-01-02", 2026, "2027-03-01", "2027-05-01", ("actueel", 2027, "april 2028")),
    # Het nieuwste jaar telt ook als alleen een eerder jaar een einddatum heeft.
    ("2024-12-31", 2025, "2026-12-22", "2026-12-22", ("actueel", 2026, "april 2027")),
    (None, 2025, "2026-12-22", "2026-12-22", None),
])
def test_stand_van_het_jaarverslag(datum, laatste, opgehaald, vandaag, verwacht):
    jaar = int(datum[:4]) - (datum[5:] == "01-02") if datum else 2024
    jaren = [{"jaar": jaar, "datum": datum}] + ([{"jaar": laatste}] if laatste != jaar else [])
    uitkomst = jaarverslag({"jaren": jaren, "opgehaald_op": f"{opgehaald}T10:00:00+00:00"},
                           datetime.fromisoformat(vandaag).replace(tzinfo=NL))
    assert (uitkomst and (uitkomst["stand"], uitkomst["boekjaar"], uitkomst["uiterlijk"])) == verwacht
