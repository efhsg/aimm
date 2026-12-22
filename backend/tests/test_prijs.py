"""Een plausibel ogend maar verkeerd bedrag op Prijs: gesplitste of ongelijke aandelenbasis, een deel van het
aantal, pence als ponden, en een mislukte opvraag die een ouder gegeven zou wissen of als nieuw zou tonen."""

import json
from datetime import UTC, date, datetime
from types import SimpleNamespace
from typing import NamedTuple

import pytest

from aimm import analyse, app, normalisatie
from aimm.brondata import Bronbestand
from aimm.normalisatie.lezers.toelichting import andere_soort, enige_soort
from aimm.normalisatie.ondernemingen import per_aandeel

NU = datetime(2026, 12, 22, 8, tzinfo=UTC)
ISIN = "GB00BP6MXD84"


def bestand(inhoud, moment=NU):
    return Bronbestand(moment, json.dumps(inhoud).encode())


def prijs(splitsing=None, soorten="bewezen", winst="3.00", vanaf="2026-03-12", soort="publicatie", cfi="ESVUFR",
          valuta="EUR", koers=44.62, dag="2026-12-21", geteld=NU, aantal="5604436725", bedragen=None):
    reeks = {"model": "onderneming", "per_aandeel": {
        "winst": {"boekjaar": 2025, "eind": "2025-12-31", "valuta": "USD", "voortgezet": False,
                  "controle_vanaf": vanaf, "controle_soort": soort, "bekend_op": "2026-03-18",
                  "jaren": [{"jaar": 2025, "bedragen": bedragen or {"alle": {"waarde": winst, "feit": {}}}}]},
        "aantal": {"bron": "EODHD", "isin": ISIN, "opgehaald_op": NU.isoformat(), "waarde": aantal,
                   "controle": {"datum": "2026-09-30", "waarde": "5604436725"},
                   "enige_soort": {"stand": soorten, "reden": "Reden.", "bronnen": []}}}}
    bronnen = {
        "koers": bestand([{"date": dag, "close": koers}]),
        "splitsingen": bestand([{"date": splitsing, "split": "2/1"}] if splitsing else [], geteld),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": cfi}]}}),
        "wisselkoers EURUSD": bestand([{"date": dag, "close": 1.07044}]),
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
    # Na een mislukte opvraag is de koers ouder dan de winst of de controledatum: een omgekeerde periode bewijst niets.
    ({"dag": "2026-02-20"}, None, None),
    ({"dag": "2026-08-20"}, "15.9", None),
    # De koers is van vóór een splitsing die een ongedateerde publicatie of het aantal al kan bevatten.
    ({"dag": "2026-02-20", "splitsing": "2026-03-01", "vanaf": "2025-12-31", "soort": "boekjaareinde"}, None, None),
    ({"dag": "2026-11-20", "splitsing": "2026-12-01"}, "15.9", None),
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


def tabel(*rijen):
    return "<table>" + "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in rij.split('|'))}</tr>" for rij in rijen) + "</table>"


AHOLD = "As of December 28, 2025, and December 29, 2024, the common shares comprise 100% of the issued share capital."


@pytest.mark.parametrize("tekst, bewezen", [
    (f"{AHOLD} Ahold Delhaize had no cumulative preferred shares outstanding. A common share has one vote.", True),
    ("As of December 29, 2024, the common shares comprise 100% of the issued share capital.", False),
    ("The common shares comprise 100% of the issued share capital.", False),
    ("As of December 28, 2025, the share capital was \u20ac5. There is only one category of shares.", True),
    ("As of December 29, 2024, the share capital was \u20ac5. There is only one category of shares.", False),
    (f"{AHOLD}</p><p>In 2026 preference shares were issued.", False),
    (f"{AHOLD} The issued capital comprises 60 million ordinary shares A and 40 million ordinary shares B.", False),
    (f"{AHOLD} The A and B ordinary shares carry different rights.", False),
    (f"{AHOLD}</p><table><tr><td>Common shares \u201cB\u201d</td><td>5</td></tr></table><p>", False),
    (f"{AHOLD} The shares are divided into two classes.", False),
    # Een tabel zegt pas met haar koppen of zij het verloop toont of het kapitaal over soorten verdeelt.
    (AHOLD + tabel("|Issued|Treasury", "As of December 29, 2024|920|7", "Cancellation|(29)|(3)", "As of December 28, 2025|891|4"), True),
    (AHOLD + tabel("Class|Number|Dividend rights", "A|60 million|Full", "B|40 million|None"), False),
    (AHOLD + tabel("|2025|2024", "Ordinary|60|60", "Founders|40|40", "Total|100|100"), False),
    (AHOLD + tabel("|Number|Dividend rights", "Ordinary|60 million|Full", "Founders|40 million|None"), False),
    (AHOLD + tabel("|A|B", "As of December 28, 2025|60|40", "As of December 29, 2024|60|40"), False),
])
def test_alleen_een_verklaring_over_het_verslageinde_zonder_andere_soort_bewijst_een_soort(tekst, bewezen):
    html = f"<p>{tekst}</p>"
    assert bool(enige_soort(html, "en", "2025-12-28") and not andere_soort(html)) == bewezen


class Indiening(NamedTuple):
    referentie: str
    verslagperiode: str = "2025-12-31"
    gepubliceerd: str | None = None
    ook_ongedateerd: bool = True
    bekend_op: str | None = "2026-03-18"


class Bron:
    def feit(self, *_, **__):
        return None, None, None, None

    def naam(self, *_):
        return None

    regel = naam


@pytest.mark.parametrize("herpublicatie, vorige", [
    ({2025: "3.00"}, "2.53"),  # zonder vergelijkingsbedrag: beide jaren uit de eerste indiening
    ({2025: "0.30", 2024: "0.25"}, "open"),  # een andere aandelenbasis: geen keuze
])
def test_beide_jaren_komen_uit_dezelfde_indiening(herpublicatie, vorige):
    begrip = per_aandeel._IFRS["winst"][0]
    feiten = {}
    for naam, bedragen in (("eerste", {2025: "3.00", 2024: "2.53"}), ("tweede", herpublicatie)):
        pub = Indiening(naam)
        feiten[pub] = [SimpleNamespace(begrip=begrip, periode=(f"{jaar}-01-01", date(jaar, 12, 31)), id=None, waarde=waarde,
                                       valuta_per_aandeel="USD", uitsplitsing={}) for jaar, waarde in bedragen.items()]
    winst = per_aandeel.esef(list(feiten), feiten, {}, Bron(), {"EODHD": bestand({}), "ESEF-register": bestand({})})["winst"]
    if vorige == "open":
        assert "jaren" not in winst and winst["reden"]
    else:
        assert [(b["waarde"], b["feit"]["referentie"]) for j in winst["jaren"] for b in j["bedragen"].values()] == [
            ("3.00", "eerste"), (vorige, "eerste")]


@pytest.mark.parametrize("preferent, stand", [
    ([("Value", "USD", "2025-12-31", 0)], "open"),  # een afgeronde nominale waarde
    ([("SharesOutstanding", "shares", "2025-12-31", 0)], "bewezen"),
    ([("SharesOutstanding", "shares", "2025-12-31", 0), ("Value", "USD", "2025-12-31", 5)], "meer"),
    # Een vergelijkend aantal van een jaar eerder in de nieuwste indiening.
    ([("SharesOutstanding", "shares", "2024-12-31", 0), ("Value", "USD", "2025-12-31", 0)], "open"),
    ([("SharesOutstanding", "shares", "2024-12-31", 7), ("SharesOutstanding", "shares", "2025-12-31", 0)], "bewezen"),
])
def test_alleen_nul_aandelen_op_het_verslageinde_bewijst_dat_er_geen_preferente_uitstaan(preferent, stand):
    def opgave(waarde, eind="2025-12-31", **extra):
        return {"accn": "1", "filed": "2026-01-23", "form": "10-K", "end": eind, "val": waarde, **extra}

    xml = (b'<x xmlns="http://www.xbrl.org/2003/instance" xmlns:d="http://xbrl.sec.gov/dei/2025">'
           b'<context id="c"/><d:EntityCommonStockSharesOutstanding contextRef="c">9</d:EntityCommonStockSharesOutstanding></x>')
    gaap = {"NetIncomeLoss": {"units": {"USD": [opgave(1, start="2025-01-01")]}}}
    for naam, eenheid, eind, waarde in preferent:
        gaap.setdefault(f"PreferredStock{naam}", {"units": {eenheid: []}})["units"][eenheid].append(opgave(waarde, eind))
    feiten = {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [opgave(9)]}}}, "us-gaap": gaap}
    soort = per_aandeel._voorblad(feiten, {"1_htm.xml": Bronbestand(NU, xml)}, Bron())["enige_soort"]
    assert soort["stand"] == stand
    if stand == "bewezen":
        assert [(b["naam"], b["waarde"]) for b in soort["bronnen"]][1] == ("Uitstaande preferente aandelen", "0")
