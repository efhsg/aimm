"""Een plausibel ogend maar verkeerd bedrag op Prijs: gesplitste of ongelijke aandelenbasis, een deel van het
aantal, pence als ponden, en een mislukte opvraag die een ouder gegeven zou wissen of als nieuw zou tonen."""

import json
from datetime import UTC, datetime

import pytest

from aimm import analyse, app, normalisatie
from aimm.brondata import Bronbestand

NU = datetime(2026, 12, 22, 8, tzinfo=UTC)
ISIN = "GB00BP6MXD84"


def bestand(inhoud, moment=NU):
    return Bronbestand(moment, json.dumps(inhoud).encode())


def prijs(splitsing=None, soorten="bewezen", winst="3.00", vanaf="2026-03-12", soort="publicatie", cfi="ESVUFR",
          valuta="EUR", koers=44.62, geteld=NU, aantal="5604436725", bedragen=None):
    reeks = {"model": "onderneming", "per_aandeel": {
        "winst": {"boekjaar": 2025, "eind": "2025-12-31", "valuta": "USD", "voortgezet": False,
                  "controle_vanaf": vanaf, "controle_soort": soort,
                  "jaren": [{"jaar": 2025, "bedragen": bedragen or {"alle": {"waarde": winst, "feit": {}}}}]},
        "aantal": {"bron": "EODHD", "isin": ISIN, "opgehaald_op": NU.isoformat(), "waarde": aantal,
                   "controle": {"datum": "2026-09-30", "waarde": "5604436725"},
                   "enige_soort": {"stand": soorten, "reden": "Reden.", "bronnen": []}}}}
    bronnen = {
        "koers": bestand([{"date": "2026-12-21", "close": koers}]),
        "splitsingen": bestand([{"date": splitsing, "split": "2/1"}] if splitsing else [], geteld),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": cfi}]}}),
        "wisselkoers EURUSD": bestand([{"date": "2026-12-21", "close": 1.07044}]),
        "wisselkoers GBPUSD": bestand([{"date": "2026-12-21", "close": 1.27}]),
    }
    return analyse.prijs(reeks, normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "SHELL.AS", valuta))


@pytest.mark.parametrize("geval, kw, bw", [
    ({}, "15.9", "250070"),
    ({"soorten": "open"}, "15.9", None),
    # Volkswagen: beide aantallen bij EODHD zijn gelijk en toch slechts één van de twee soorten.
    ({"soorten": "meer", "bedragen": {"gewoon": {"waarde": "3.00"}, "preferent": {"waarde": "3.06"}}}, "15.9", None),
    ({"aantal": "4500000000"}, "15.9", None),
    ({"cfi": "EDSNDR"}, None, None),
    ({"winst": "-1.20"}, None, "250070"),
    # Een splitsing vóór de kwartaaldatum raakt de winst, niet het aantal; erna raakt zij beide.
    ({"splitsing": "2026-06-08"}, None, "250070"),
    ({"splitsing": "2026-11-02"}, None, None),
    # Zonder publicatiedatum telt ook een splitsing tussen boekjaareinde en registratie.
    ({"splitsing": "2026-02-10"}, "15.9", "250070"),
    ({"splitsing": "2026-02-10", "vanaf": "2025-12-31", "soort": "boekjaareinde"}, None, "250070"),
    ({"geteld": datetime(2026, 12, 1, tzinfo=UTC)}, None, None),
    # 3.722,5 pence is 37,225 pond.
    ({"valuta": "GBX", "koers": 3722.5}, "15.8", "208625"),
])
def test_een_uitkomst_verschijnt_alleen_op_een_gelijke_en_volledige_basis(geval, kw, bw):
    uit = prijs(**geval)
    waarden = [uit[naam].get("waarde") for naam in ("koers_winst", "beurswaarde")]
    assert [w and f"{float(w) / deel:.{n}f}" for w, deel, n in zip(waarden, (1, 1e6), (1, 0))] == [kw, bw]
    assert uit["koers"]["waarde"] and uit["winst"]["jaar"]["waarde"]


def test_na_een_mislukte_opvraag_blijft_de_vorige_koers_met_haar_datum(monkeypatch):
    def haal(soort, identificatie):
        raise ValueError("EODHD is niet bereikbaar.")

    monkeypatch.setattr(app, "haal_prijsbron", haal)
    vorige = {"koers": bestand([{"date": "2026-12-18", "close": 44.1}], datetime(2026, 12, 19, 8, tzinfo=UTC))}
    nieuw, fouten = app._haal_prijsbronnen({"koers": ("koersen", "SHELL.AS")}, vorige)
    assert (nieuw, fouten) == ({}, {"koers": "EODHD is niet bereikbaar."})
    koers = normalisatie.normaliseer_prijs({**vorige, **nieuw}, None, ISIN, "SHELL.AS", "EUR")["koers"]
    assert (koers["waarde"], koers["datum"]) == ("44.1", "2026-12-18")
