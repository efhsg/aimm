"""Een te stellige overschrijding van de rente, of een achterhaalde rente, valt op het scherm niet op en draait het oordeel over de prijs om."""

from datetime import UTC, date, datetime

import pytest

from aimm import app, normalisatie
from aimm.analyse.vereistegroei import vereiste_groei
from aimm.brondata import Bronbestand
from aimm.normalisatie import rente

RENTE = {"valuta": "EUR", "waarde": "3.26"}


@pytest.mark.parametrize("maat, rente, bij_9_en_10", [
    ({"ontvangsten": "0"}, RENTE, [None, "meer"]),
    ({"ontvangsten": "1"}, RENTE, [None, "meer"]),         # 0,2 per jaar: ook dan nog boven de rente
    ({"ontvangsten": "10"}, RENTE, [None, "onzeker"]),     # 2 per jaar: de overschrijding valt weg
    ({"onzeker": ["Andere ontvangsten onbekend"]}, RENTE, [None, "onzeker"]),
    ({"ontvangsten": "0", "voor": ["leasebetalingen"]}, RENTE, ["niet_uitgesloten", "meer"]),
    ({"ontvangsten": "0", "grens": "hoogstens"}, RENTE, ["niet_uitgesloten", "meer"]),
    ({"ontvangsten": "0", "grens": "minstens"}, RENTE, [None, "niet_uitgesloten"]),
    ({"ontvangsten": "0"}, {"valuta": "CHF", "reden": "Geen bron."}, [None, None]),
])
def test_een_overschrijding_van_de_rente_staat_alleen_vast_als_niets_haar_kan_wegnemen(maat, rente, bij_9_en_10):
    kas = {"jaar": 2025, "bedrag": "-1", "beurswaarde": "100", "wisselkoers": None, "kasmaat": {"voor": [], "onzeker": []},
           "gemiddeld": {"jaren": [2021, 2022, 2023, 2024, 2025], "bedrag": "6.2", "kasmaat": {"voor": [], "onzeker": [], **maat}}}
    regels = vereiste_groei(kas, rente, {"reden": "Verlies."}, 2025, {})["regels"]
    assert "cellen" not in regels["jaar"]
    assert [c.get("toets") for c in regels["gemiddeld"]["cellen"][2:]] == bij_9_en_10


def _treasury(**dagen):
    rijen = "".join(f"<m:properties><d:NEW_DATE>{dag[1:5]}-{dag[5:7]}-{dag[7:]}T00:00:00</d:NEW_DATE><d:BC_10YEAR>{waarde}</d:BC_10YEAR></m:properties>"
                    for dag, waarde in dagen.items())
    ruimte = "http://schemas.microsoft.com/ado/2007/08/dataservices"
    return Bronbestand(datetime(2026, 12, 5, 8, tzinfo=UTC), f'<feed xmlns:d="{ruimte}" xmlns:m="{ruimte}/metadata">{rijen}</feed>'.encode())


NOVEMBER = _treasury(d20261130="4.90")


@pytest.mark.parametrize("december, bewaard, dag", [
    (_treasury(d20261203="4.99", d20261204="5.01"), None, "2026-12-04"),
    (_treasury(d20261203="4.99", d20261204="NaN"), None, "2026-12-03"),
    (_treasury(), None, "2026-11-30"),                                    # de maand is nog leeg
    (_treasury(d20261204="NaN"), _treasury(d20261203="4.99"), None),      # november is ouder dan de bewaarde rente
])
def test_de_grens_is_de_nieuwste_geldige_rente(monkeypatch, december, bewaard, dag):
    reeks = {"model": "onderneming", "jaren": [{"kas": {"valuta": "USD"}}]}
    monkeypatch.setattr(app, "haal_prijsbron", lambda _, identificatie: {"202612": december, "202611": NOVEMBER}[identificatie[1]])
    bronnen = normalisatie.rentebron(reeks, date(2026, 12, 5))
    nieuw, fouten = app._haal_prijsbronnen(bronnen, {"rente USD": bewaard} if bewaard else {}, "", "", "USD")
    assert (rente.normaliseer(reeks, nieuw).get("datum"), bool(fouten)) == (dag, dag is None)
