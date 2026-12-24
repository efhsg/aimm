"""De brug van winst naar kas: het teken volgt uit de rekenrelaties en zonder bewijs blijft zij open."""

from decimal import Decimal

import pytest

from aimm.normalisatie.ondernemingen.kasbrug import kasbruggen
from aimm.normalisatie.xbrl import Publicatie

KAS, WINST, VOOR = ("ifrs-full:" + n for n in ("CashFlowsFromUsedInOperatingActivities", "ProfitLoss", "ProfitLossBeforeTax"))
PERIODE = "2025-01-01", "2025-12-31", "EUR"


def publicatie(jaar, bedragen, staat):
    feiten = {t: (Decimal(w), Decimal("0.5")) for t, w in bedragen.items()}
    relaties = {van: {t: Decimal(g) for t, g in delen.items()} for van, delen in staat.items()}
    return (Publicatie(f"{jaar}-12-31", "", f"n{jaar}", None), PERIODE), ({t: {w} for t, (w, _) in feiten.items()}, {"rol": ({}, relaties)}, feiten)


def brug(*publicaties, ankers=()):
    jaar = {"jaar": 2025, "kas": {"start": PERIODE[0], "datum": PERIODE[1], "valuta": "EUR",
                                  "bedragen": {"groepswinst": "100", "operationeel": "70"},
                                  "bronnen": {"operationeel": {KAS: "70"}, "groepswinst": {WINST: "100"}}}}
    kasbruggen([jaar], {2025: dict(publicaties)}, {pub: ankers for (pub, _), _ in publicaties})
    uit = jaar["kas"]["brug"]
    return "open" if "reden" in uit else (uit.get("andere_winst", {}).get("begrip"),
                                          {p["begrip"]: p["teken"] * Decimal(p["waarde"]) for p in uit["posten"]})


EIGEN = {KAS: 70, WINST: 100, "x:Start": 130, "x:Tax": 60}
VIA_EIGEN = {KAS: {"x:Start": 1, "x:Tax": -1}}
HALF = {KAS: 70, WINST: 100, "x:NietKas": 20, "x:Afschrijving": 60, "x:Werkkapitaal": -50, "x:Debiteuren": -90}
IN_DELEN = {KAS: {WINST: 1, "x:NietKas": 1, "x:Werkkapitaal": 1}, "x:NietKas": {"x:Afschrijving": 1, "x:Overig": 1},
            "x:Werkkapitaal": {"x:Debiteuren": 1, "x:Voorraad": 1}}


@pytest.mark.parametrize("bedragen, staat, ankers, verwacht", [
    # Het minteken van een tussentotaal werkt door in de onderdelen.
    ({KAS: 70, WINST: 100, "x:Uit": 30, "x:A": 50, "x:B": 20}, {KAS: {WINST: 1, "x:Uit": -1}, "x:Uit": {"x:A": 1, "x:B": -1}}, (),
     (None, {"x:A": -50, "x:B": 20})),
    ({KAS: 70, WINST: 100, "x:A": 40}, {KAS: {WINST: 1, "x:A": -1}}, (), "open"),
    # Twee ontbrekende details vallen in het totaal tegen elkaar weg, maar niet in de gemelde tussentotalen.
    (HALF, IN_DELEN, (), "open"),
    ({t: w for t, w in HALF.items() if t not in ("x:NietKas", "x:Werkkapitaal")}, IN_DELEN, (), (None, {"x:Afschrijving": 60, "x:Debiteuren": -90})),
    # Een eigen begrip is alleen een winst als de publicatie het daaraan verankert.
    (EIGEN, VIA_EIGEN, ((VOOR, "x:Start"),), ("x:Start", {"x:Tax": -60})),
    (EIGEN, VIA_EIGEN, (), "open"),
])
def test_alleen_een_sluitende_uitsplitsing_vanaf_een_winst_is_een_brug(bedragen, staat, ankers, verwacht):
    assert brug(publicatie(2025, bedragen, staat), ankers=ankers) == verwacht


def test_de_nieuwste_publicatie_met_dezelfde_bedragen_verdeelt_de_posten():
    def verslag(jaar, post, winst=100):
        return publicatie(jaar, {KAS: 70, WINST: winst, post: winst - 70}, {KAS: {WINST: 1, post: -1}})
    assert brug(verslag(2025, "x:Oud"), verslag(2026, "x:Nieuw"), verslag(2027, "x:Herzien", 90)) == (None, {"x:Nieuw": -30})
