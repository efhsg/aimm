"""Een plausibel ogend maar verkeerd bedrag op Prijs: gesplitste of ongelijke aandelenbasis, een deel van het
aantal, pence als ponden, en een mislukte opvraag die een ouder gegeven zou wissen of als nieuw zou tonen."""

import json
import os
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import NamedTuple
from uuid import uuid4

import psycopg
import pytest
from fastapi import BackgroundTasks

from aimm import analyse, app, normalisatie
from aimm.analyse import gemiddeldewinst
from aimm.analyse.koersverantwoording import grens
from aimm.analyse.koerswinst import koers_en_winst
from aimm.analyse.prijs import _aantal, _alle_soorten, _basis, _beurswaarde, _herkomst, _jaarvakken, _nagerekend
from aimm.brondata import Bronbestand
from aimm.normalisatie import geplaatst, historie, koersreeks, per_aandeel, voor_esef, wissel
from aimm.normalisatie.lezers import jaarverslag
from aimm.normalisatie.lezers.identificatie import Handel
from aimm.normalisatie.lezers.toelichting import enige_soort
from aimm.normalisatie.ondernemingen import tussentijds
from aimm.noteringen import Notering
from aimm.ophalen import afm, haal_aanvulling, sec
from aimm.ophalen.web import Antwoord
from aimm.opslag import Aandelen, Prijzen

NU = datetime(2026, 12, 22, 8, tzinfo=UTC)
ISIN = "GB00BP6MXD84"
ONDERNEMING = {"model": "onderneming", "reden": "Geen jaarrekening in deze proef."}


def bestand(inhoud, moment=NU):
    return Bronbestand(moment, json.dumps(inhoud).encode())


def prijs(splitsing=None, soorten="bewezen", winst="3.00", vanaf="2026-03-12", soort="publicatie", cfi="ESVUFR",
          valuta="EUR", koers=44.62, dag="2026-12-21", geteld=NU, aantal="5604436725", gemeld="2026-09-30", andere=(), bedragen=None, verslagen=(), bankwinst=None, oud=None):
    reeks = {**ONDERNEMING, "per_aandeel": {
        "verslagen": verslagen,
        "winst": {"boekjaar": 2025, "eind": "2025-12-31", "valuta": "USD", "voortgezet": False,
                  "controle_vanaf": vanaf, "controle_soort": soort, "bekend_op": "2026-03-18",
                  "jaren": [{"jaar": 2025, "bedragen": bedragen or {"alle": {"waarde": winst, "feit": {}}}}]},
        "aantal": {"bron": "AFM", "opgehaald_op": NU.isoformat(), "vindplaats": "", "ontbreekt": "", "begrip": "ifrs-full:NumberOfSharesIssued", "verslageinde": "2025-12-31",
                   "meldingen": [{"datum": gemeld, "soorten": [{"isin": ISIN, "waarde": aantal}, *({"isin": i, "waarde": w} for i, w in andere)]}],
                   "jaarcijfer": {"waarde": "5604436725", "feit": {"waarde": "5604436725"}},
                   "enige_soort": {"stand": soorten, "reden": "Reden.", "bronnen": [], "gemeld": soorten == "meer"}}}}
    if oud:
        reeks["per_aandeel"]["aantal"] = oud
        reeks = normalisatie.prijsreeks({1: reeks}, 1)
    if bankwinst:
        # Een bank zonder gemeld gewogen aantal: dan toetst winst ÷ winst per aandeel een oudere melding.
        del reeks["per_aandeel"]["aantal"]["jaarcijfer"]
        reeks["per_aandeel"]["boekjaren"] = [{"jaar": 2025, "eind": "2025-12-31", "bedragen": {
            "alle": {"waarde": winst, "gemeld": winst, "valuta": "USD", "splitsingen": [], "breuken": [], "feit": {}}}}]
        reeks |= {"model": "bank", "boekwaarde": {"boekjaar": 2025, "eind": "2025-12-31", "bekend_op": "2026-03-18", "valuta": "USD", "reden": "Proef.", "winst": {"feiten": [{}], **bankwinst}}}
    bronnen = {
        "koers": bestand([{"date": dag, "close": koers}]),
        "splitsingen 1900-01-01": bestand([{"date": splitsing, "split": "2/1"}] if splitsing else [], geteld),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": cfi}]}}),
        "wisselkoers EURUSD": bestand([{"date": dag, "close": 1.07044}]),
        "wisselkoers GBPUSD": bestand([{"date": "2026-12-21", "close": 1.27}]),
    }
    return analyse.prijs(reeks, normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "SHELL.AS", valuta))


@pytest.mark.parametrize("geval, kw, bw", [
    ({}, "15.9", "250070"),
    # Eén soort met een positief aantal bewijst de soort; een tweede, of een die het jaarverslag in XBRL meldt, houdt de beurswaarde open.
    ({"soorten": "open"}, "15.9", "250070"),
    ({"soorten": "open", "andere": [("GB0000000001", "0")]}, "15.9", "250070"),
    ({"soorten": "open", "andere": [("GB0000000001", "1")]}, "15.9", None),
    ({"soorten": "open", "andere": [(None, None)]}, "15.9", None),
    ({"soorten": "meer", "bedragen": {"gewoon": {"waarde": "3.00"}, "preferent": {"waarde": "3.06"}}}, "15.9", None),
    # Een melding van vóór het verslageinde telt alleen als zij bij het gewogen aantal over het boekjaar past.
    ({"gemeld": "2025-06-30"}, "15.9", "250070"),
    ({"gemeld": "2025-06-30", "aantal": "4500000000"}, "15.9", None),
    # Zonder gewogen aantal telt dat uit de winst, ook bij een bank; een bovengrens van de winst bevestigt geen melding.
    ({"gemeld": "2025-06-30", "bankwinst": {"waarde": "16813310175"}}, "15.9", "250070"),
    ({"gemeld": "2025-06-30", "bankwinst": {"waarde": "16813310175", "grens": "hoogstens", "grens_reden": "Reden."}}, "15.9", None),
    ({"cfi": "EDSNDR"}, None, None),
    ({"winst": "-1.20"}, None, "250070"),
    # Een splitsing vóór de melding raakt de winst, niet het aantal; erna raakt zij beide.
    ({"splitsing": "2026-06-08"}, None, "250070"),
    ({"splitsing": "2026-11-02"}, None, None),
    # Zonder publicatiedatum telt ook een splitsing tussen boekjaareinde en registratie.
    ({"splitsing": "2026-02-10"}, "15.9", "250070"),
    ({"splitsing": "2026-02-10", "vanaf": "2025-12-31", "soort": "boekjaareinde"}, None, "250070"),
    ({"geteld": datetime(2026, 12, 1, tzinfo=UTC)}, None, None),
    # Na een mislukte opvraag is de koers ouder dan de winst of de melding: een omgekeerde periode bewijst niets.
    ({"dag": "2026-02-20"}, None, None),
    ({"dag": "2026-08-20"}, "15.9", None),
    # De koers is van vóór een splitsing die een ongedateerde publicatie al kan bevatten; een melding heeft haar eigen dag.
    ({"dag": "2026-02-20", "splitsing": "2026-03-01", "vanaf": "2025-12-31", "soort": "boekjaareinde"}, None, None),
    ({"dag": "2026-11-20", "splitsing": "2026-12-01"}, "15.9", "250070"),
    # 3.722,5 pence is 37,225 pond.
    ({"valuta": "GBX", "koers": 3722.5}, "15.8", "208625"),
])
def test_een_uitkomst_verschijnt_alleen_op_een_gelijke_en_volledige_basis(geval, kw, bw):
    uit = prijs(**geval)
    waarden = [uit[naam].get("waarde") for naam in ("koers_winst", "beurswaarde")]
    assert [w and f"{float(w) / deel:.{n}f}" for w, deel, n in zip(waarden, (1, 1e6), (1, 0))] == [kw, bw]
    assert uit["koers"]["waarde"] and uit["winst"]["jaar"]["waarde"]


def test_een_oude_reeks_met_een_aantal_van_de_leverancier_houdt_koers_en_winst():
    """Anders verdwijnen bij een onleesbaar bronbestand ook de koers en koers / winst, of telt het aantal uit Fundamentals nog mee."""
    oud = {"bron": "EODHD", "isin": ISIN, "waarde": "5604436725", "ontbreekt": "", "begrip": "ifrs-full:NumberOfSharesIssued", "verslageinde": "2025-12-31",
           "controle": {"datum": "2026-09-30", "waarde": "5604436725"}, "jaarcijfer": {"datum": "2025-12-31", "waarde": "5604436725"}, "enige_soort": {"stand": "bewezen", "bronnen": []}}
    uit = prijs(oud=oud)
    assert (uit["koers"]["waarde"], f"{float(uit['koers_winst']['waarde']):.1f}", uit["beurswaarde"].get("waarde")) == ("44.62", "15.9", None)


def test_een_melding_onder_een_nieuwe_naam_hoort_bij_dezelfde_instelling(monkeypatch):
    """Anders telt een ouder aantal mee, terwijl de nieuwste melding dit aandeel niet meer noemt."""
    def vermelding(naam, kvk, dag, isin, aantal):
        return (f"<vermelding><datumontstaanmelding>{dag} 00:00:00</datumontstaanmelding><statutairenaam>{naam}</statutairenaam><kvk>{kvk}</kvk><NieuweMeldingen>"
                f"<Melding><ISIN>{isin}</ISIN><AantalGeplaatst>{aantal}</AantalGeplaatst></Melding></NieuweMeldingen></vermelding>")
    register = "<register>" + vermelding("Oud N.V.", "1", "06/30/2026", ISIN, 90) + vermelding("Nieuw N.V.", "1", "09/30/2026", "", 80) + vermelding(
        "Oud N.V.", "2", "10/30/2026", "", 70) + vermelding("Ander N.V.", "", "10/30/2026", "", 60) + "</register>"
    # De AFM levert soms eerst een register zonder ISIN's; dat bewijst niet dat de onderneming ontbreekt.
    antwoorden = iter(["<register><vermelding><statutairenaam>Oud N.V.</statutairenaam></vermelding></register>", register])
    monkeypatch.setattr(afm, "haal", lambda *_, **__: Antwoord(NU, next(antwoorden).encode()))
    stand = geplaatst.stand({"AFM": Bronbestand(NU, afm.vermeldingen([ISIN]).inhoud)})
    assert [m["datum"] for m in stand["meldingen"]] == ["2026-06-30", "2026-09-30"]


def test_een_ouder_gewogen_aantal_vervangt_dat_over_de_nieuwste_periode_niet():
    """Anders slaagt de controle van het actuele aantal op een eerder kwartaal, terwijl het nieuwste verslag het gewogen aantal niet meldt."""
    def feit(start, eind, waarde):
        return {"accn": eind, "form": "10-Q", "filed": "2026-11-01", "start": start, "end": eind, "val": waarde}
    juni, september = ("2026-04-01", "2026-06-30"), ("2026-07-01", "2026-09-30")
    lijst = {"accessionNumber": ["1"], "form": ["10-Q"], "filingDate": ["2026-11-01"], "reportDate": ["2026-09-30"], "isXBRL": [1],
             "isInlineXBRL": [1], "primaryDocument": ["q.htm"]}
    bestanden = {"SEC-indieningen": bestand({"filings": {"recent": lijst}})}
    # In het laatste geval mist Companyfacts het hele 10-Q over september en noemt alleen de lijst met indieningen het.
    for resultaat, gemeld, verwacht in (((juni, september), (juni, september), "101"), ((juni, september), (juni,), None), ((juni,), (juni,), None)):
        feiten = {"EarningsPerShareDiluted": {"units": {"USD/shares": [feit(*p, 1) for p in resultaat]}},
                  "WeightedAverageNumberOfDilutedSharesOutstanding": {"units": {"shares": [feit(*p, {juni: 100, september: 101}[p]) for p in gemeld]}}}
        aantal = per_aandeel.met_gewogen_aantal({"winst": {"eind": "2025-12-31"}, "aantal": {}}, None, feiten, Bron(), bestanden)["aantal"]
        assert (aantal["controle"] and aantal["controle"]["waarde"]) == verwacht


@pytest.mark.parametrize("geval, compleet", [
    ({}, True),
    # Alphabet: het totaal zonder uitsplitsing is ongeveer de helft van alle gewone aandelen.
    ({"aantal": "5890"}, False),
    ({"jaarcijfer": "5890"}, False),
    ({"onbereikbaar": True}, False),
    # Een stand uit het jaarverslag hoort bij het jaarcijfer; er is geen nieuwere periode.
    ({"op_einde": True}, True),
    ({"op_einde": True, "aantal": "11500"}, False),
])
def test_zonder_bewijs_over_de_soorten_telt_alleen_een_compleet_nagerekend_aantal(geval, compleet):
    geval = {"aantal": "12200", "jaarcijfer": "12230", **geval}
    aantal = {"bron": "SEC", "waarde": geval["aantal"], "peildatum": "2026-10-20", "feit": {"bekend_op": "2026-10-28"},
              "enige_soort": {"stand": "open", "reden": "Reden.", "onbereikbaar": geval.get("onbereikbaar", False)},
              "jaarcijfer": {"waarde": geval["jaarcijfer"]}, **({} if geval.get("op_einde") else {"controle": {"waarde": "12368"}})}
    uit_winst = {"jaar": 2025, "waarde": Decimal(12226), "laag": Decimal(12220), "hoog": Decimal(12232)}
    uit = _beurswaarde({"waarde": "300", "valuta": "USD", "datum": "2026-12-21"}, {"soort": "gewoon"},
                                   _nagerekend(aantal, uit_winst), {"tot": "2026-12-22", "lijst": []})
    assert ("waarde" in uit) == compleet


def test_een_gebrek_in_de_uitkomst_verbergt_de_koers_in_de_lijst_niet():
    """Anders verdwijnt een leesbare koers door een fout in een ander veld, of houdt die fout het bewaren van de uitkomst tegen."""
    kern = analyse.prijskern({"basis": {}, "koers": {"waarde": "36.49"}, "winst": {"boekjaar": 2025}, "gemiddelde_winst": None})
    assert kern["koers"] == {"waarde": "36.49"}
    with pytest.raises(KeyError):  # de lijst meldt alleen koers / winst als niet te lezen
        analyse.prijsindicator(kern)


def test_na_een_mislukte_opvraag_blijft_de_vorige_koers_met_haar_datum(monkeypatch):
    def haal(soort, identificatie):
        raise ValueError("EODHD is niet bereikbaar.")

    monkeypatch.setattr(app, "haal_prijsbron", haal)
    vorige = {"koers": bestand([{"date": "2026-12-18", "close": 44.1}], datetime(2026, 12, 19, 8, tzinfo=UTC))}
    nieuw, fouten = app._haal_prijsbronnen({"koers": ("koersen", "SHELL.AS")}, vorige, ISIN, "SHELL.AS", "EUR")
    assert (nieuw, fouten) == ({}, {"koers": "EODHD is niet bereikbaar."})
    koers = normalisatie.normaliseer_prijs({**vorige, **nieuw}, None, ISIN, "SHELL.AS", "EUR")["koers"]
    assert (koers["waarde"], koers["datum"]) == ("44.1", "2026-12-18")


def test_alleen_een_splitsingshistorie_van_na_de_koers_bevestigt_haar(monkeypatch):
    """Anders rekent koers / winst na een splitsing van vandaag op de oude aandelenbasis, zonder dat het scherm dat toont."""
    url = os.environ["AIMM_TEST_DATABASE_URL"]
    schema, klok, mislukt = "proef_" + uuid4().hex, [NU], set()

    class Klok(datetime):
        @classmethod
        def now(cls, tz=None):
            return klok[0].astimezone(tz)

    def koersen():
        return [{"date": dag, "close": 44} for dag in ("2026-10-01", "2026-12-21", "2026-12-22", "2026-12-23") if dag < klok[0].date().isoformat()]

    def haal(soort, _):
        if soort in mislukt:
            raise ValueError("EODHD is niet bereikbaar.")
        klok[0] += timedelta(seconds=1)
        return bestand(koersen() if soort == "koersen" else [], klok[0])

    def bevestigd():
        with app.verbinding() as db:
            gegevens = Prijzen(db).gegevens(id, "SHELL.AS")
        periode, _ = _basis(gegevens["splitsingen"], "2026-03-12", "2026-03-18", "de publicatie", gegevens["koers"]["datum"])
        return [periode is not None, "reden" not in gegevens["dividend"]]

    def open_lijst(moment, *fout):
        klok[0] = moment
        mislukt.clear()
        mislukt.update(fout)
        daarna = BackgroundTasks()
        app.werk_koers_bij(id, "SHELL.AS", daarna)
        daarna.tasks[0].func(*daarna.tasks[0].args)
        return bevestigd()

    monkeypatch.setattr(app, "datetime", Klok)
    monkeypatch.setattr(app, "haal_prijsbron", haal)
    monkeypatch.setattr(app, "verbinding", lambda: psycopg.connect(url, options=f"-c search_path={schema}"))
    with psycopg.connect(url, autocommit=True) as beheer:
        beheer.execute(f"CREATE SCHEMA {schema}")
        try:
            with app.verbinding() as db:
                Aandelen(db).initialiseer()
                id = Aandelen(db).voeg_toe(Notering(ISIN, "Proef", "SHELL", "AS", "EUR"))[0]["id"]
                for bron, inhoud in {normalisatie.KOERS: koersen()[:2], "splitsingen 1900-01-01": [], "dividend": []}.items():
                    Prijzen(db).bewaar_bron(id, "SHELL.AS", bron, bestand(inhoud), normalisatie.bronkern(bron, bestand(inhoud)))
            middag = datetime(2026, 12, 22, 17, tzinfo=UTC)
            ja, nee = [True, True], [False, False]
            assert open_lijst(middag, "koersen") == ja                                        # het vorige koersbestand blijft bevestigd
            # Ook als het nieuwe koersbestand niet verder reikt dan de vorige handelsdag.
            assert open_lijst(middag + timedelta(minutes=40), "splitsingen", "dividenden") == nee
            assert open_lijst(middag + timedelta(minutes=41)) == ja                           # zonder wachttijd, ook bij een volledig koersbestand
            klok[0] = middag + timedelta(days=1)
            app.open_prijs(id, "SHELL.AS")
            assert bevestigd() == ja                                                         # Prijs haalt alles in één keer
        finally:
            beheer.execute(f"DROP SCHEMA {schema} CASCADE")


def test_een_leeg_firds_antwoord_na_een_storing_wist_de_bevestigde_begindatum_niet(monkeypatch):
    def firds(*mics):
        return bestand({"response": {"numFound": len(mics), "docs": [
            {"isin": ISIN, "mic": mic, "gnr_cfi_code": "ESVUFR", "mrkt_trdng_start_date": "2022-01-31T00:01:00Z"} for mic in mics]}})

    vorige = {"handel": Bronbestand(datetime(2026, 12, 19, 8, tzinfo=UTC), firds("XAMS").inhoud)}
    for antwoord, bewaard in ((firds(), False), (firds("XETB"), False), (firds("XAMS", "XETB"), True)):
        monkeypatch.setattr(app, "haal_prijsbron", lambda *_, antwoord=antwoord: antwoord)
        nieuw, fouten = app._haal_prijsbronnen({"handel": ("handel", ISIN)}, vorige, ISIN, "SHELL.AS", "EUR")
        assert (bool(nieuw), bool(fouten)) == (bewaard, not bewaard)


@pytest.mark.parametrize("tekst, bewezen", [
    ("As of December 28, 2025, the share capital was \u20ac5. There is only one category of shares.", True),
    ("As of December 29, 2024, the share capital was \u20ac5. There is only one category of shares.", False),
    # Gewone aandelen kunnen klassen met verschillende rechten hebben.
    ("As of December 28, 2025, the common shares comprise 100% of the issued share capital.", False),
])
def test_alleen_een_uitdrukkelijke_verklaring_over_het_verslageinde_bewijst_een_soort(tekst, bewezen):
    assert bool(enige_soort(f"<p>{tekst}</p>", "2025-12-28")) == bewezen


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

    verklaringen = naam

    regel = naam

    valutareden = valuta_uitleg = naam

    def valuta(self, *_):
        return ()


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
    winst = per_aandeel.esef(feiten, {}, Bron(), {"ESEF-register": bestand({})})["winst"]
    if vorige == "open":
        assert "jaren" not in winst and winst["reden"]
    else:
        assert [(b["waarde"], b["feit"]["referentie"]) for j in winst["jaren"] for b in j["bedragen"].values()] == [
            ("3.00", "eerste"), (vorige, "eerste")]


@pytest.mark.parametrize("correctie, onbeslist, verwacht", [
    ({2025: "4.64", 2024: "2.53"}, None, {2025: ("4.64", "2026-03-20"), 2024: ("2.53", "2026-03-10")}),   # een gelijk bedrag was al bekend
    ({}, "De valuta staat niet vast.", {})])                                                          # het vervangen bedrag vult niets aan
def test_een_latere_indiening_vervangt_de_winst_in_elke_reeks(correctie, onbeslist, verwacht):
    class Keuze(Bron):
        def valutareden(self, referentie, _):
            return onbeslist if referentie == "later" else None

    def pub(naam, dag):
        return Indiening(naam, gepubliceerd=dag, ook_ongedateerd=False, bekend_op=dag)

    feiten = {pub(naam, dag): [SimpleNamespace(begrip=per_aandeel._IFRS["winst"][0], periode=(f"{jaar}-01-01", date(jaar, 12, 31)), id=None, waarde=waarde,
                                               valuta_per_aandeel="USD", uitsplitsing={}) for jaar, waarde in bedragen.items()]
              for naam, dag, bedragen in (("eerst", "2026-03-10", {2025: "3.00", 2024: "2.53"}), ("later", "2026-03-20", correctie))}
    aandeel = per_aandeel.esef(feiten, {}, Keuze(), {"ESEF-register": bestand({})})
    assert {j["jaar"]: b["waarde"] for j in aandeel["winst"].get("jaren", ()) for b in j["bedragen"].values()} == {j: w for j, (w, _) in verwacht.items()}
    assert {j["jaar"]: b["waarde"] for j in aandeel["boekjaren"] for b in j["bedragen"].values()} == {j: w for j, (w, _) in verwacht.items()}
    winsten = historie.Winsten(aandeel["verslagen"], [])
    assert {j: (b["bekend"]["op"], b["feit"]["referentie"]) for j in verwacht for b in winsten.uit(0, j)[1].values()} == {
        j: (dag, "later") for j, (_, dag) in verwacht.items()}   # de aandeelhouderswinst volgt deze bron
    assert historie._bekend(aandeel["verslagen"][0]["versies"])["op"] == "2026-03-10"   # het boekjaar zelf was bij de eerste indiening bekend
    # Een gelijk vergelijkend bedrag bewijst niet dat ook de jaarwinst een splitsing tussen beide indieningen nog mist.
    gesplitst = historie.Winsten(aandeel["verslagen"], [{"datum": "2026-03-16", "nieuw": "2", "oud": "1"}])
    assert {b["basis"] for j in verwacht for b in gesplitst.uit(0, j)[1].values()} <= {None}


@pytest.mark.parametrize("winst, vorig, telt", [
    ("4.10", "3.00", False),   # het gelijke vergelijkende bedrag toont dat het verslag de splitsing mist
    ("2.05", "1.50", True),
    ("2.05", "0.00", False)])  # nul bewijst niets
def test_koers_winst_volgt_de_bewezen_aandelenbasis_en_niet_de_publicatiedag(winst, vorig, telt):
    def verslag(jaar, dag, bedragen):
        return {"boekjaar": jaar, "eind": f"{jaar}-12-31", "versies": [{
            "valuta": "USD", "voortgezet": False, "referentie": str(jaar), "soort": "ESEF", "bekend_op": dag, "bekend_soort": "publicatie",
            "jaren": [{"jaar": j, "eind": f"{j}-12-31", "bedragen": {"alle": {"waarde": w}}} for j, w in bedragen.items()]}]}

    verslagen = [verslag(2024, "2025-03-12", {2024: "3.00" if float(vorig) else vorig}), verslag(2025, "2026-03-12", {2025: winst, 2024: vorig})]
    assert ("waarde" in prijs(splitsing="2026-03-10", winst=winst, verslagen=verslagen)["koers_winst"]) is telt


GEPLAATST, INGEKOCHT = per_aandeel._IFRS["geplaatst_lid"], per_aandeel._IFRS["ingekocht_lid"]


@pytest.mark.parametrize("indieningen, bron, waarde", [
    ([[("uitstaand", GEPLAATST, 393)]], "ESEF", "393"),
    ([[("uitstaand", GEPLAATST, 393), ("uitstaand", INGEKOCHT, 9)]], "AFM", None),
    ([[("uitgegeven", GEPLAATST, 2206), ("uitgegeven", INGEKOCHT, -63)]], "ESEF", "2143"),
    # Alleen uitgegeven aandelen, of ingekochte van een jaar eerder, geven geen uitstaand aantal.
    ([[("uitgegeven", None, 500)]], "AFM", None),
    ([[("uitgegeven", GEPLAATST, 2206), ("uitgegeven", INGEKOCHT, -63, 2024)]], "AFM", None),
    ([[("uitstaand", None, 393, 2024)]], "AFM", None),
    ([[("uitstaand", None, 393)], [("uitstaand", None, 385)]], "ESEF", None),
])
def test_alleen_een_eenduidig_aantal_uit_het_laatste_verslag_telt_als_uitstaand(indieningen, bron, waarde):
    """Anders rekent de beurswaarde ongemerkt met uitgegeven, verouderde of betwiste aandelen, met een peildatum die zekerheid geeft."""
    feiten = {Indiening(str(n)): [SimpleNamespace(
        begrip=per_aandeel._IFRS[soort], periode=("", date(*(jaar or [2025]), 12, 31)), id=None, waarde=f"{getal}.0", marge=Decimal(0),
        in_aandelen=True, valuta_per_aandeel=None, uitsplitsing={per_aandeel._VERMOGENSAS: lid} if lid else {})
        for soort, lid, getal, *jaar in posten] for n, posten in enumerate(indieningen)}
    uit = per_aandeel._uitstaand(list(feiten), feiten, Bron())
    assert (uit["bron"], *(o["waarde"] for o in uit.get("opgaven", ()))) == (bron, *([waarde] if waarde else []))
    assert waarde or uit.get("reden") or uit["ontbreekt"]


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


@pytest.mark.parametrize("koersdag, per_soort, waarde", [
    ("2026-10-19", False, "8"),  # het laatste totaal geldt tot het eerste verslag zonder totaal
    ("2026-10-20", False, None),  # en daarna niet meer, ook al is het pas een kwartaal oud
    ("2026-02-19", True, "7"),
    ("2026-09-30", True, None),  # het laatste 10-K meldt per soort, ook al meldt een later verslag weer een totaal
])
def test_een_totaal_van_het_voorblad_telt_alleen_zolang_de_onderneming_het_meldt(koersdag, per_soort, waarde):
    verslagen = [("1", "10-Q", "2025-10-20", 7), ("2", "10-K", "2026-02-20", None if per_soort else 6), ("3", "10-Q", "2026-07-20", 8), ("4", "10-Q", "2026-10-20", None)]
    def opgave(accn, vorm, dag, val):
        return {"accn": accn, "form": vorm, "filed": dag, "end": dag, "val": val}

    feiten = {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [opgave(*v) for v in verslagen if v[3]]}}},
              "us-gaap": {"Assets": {"units": {"USD": [opgave(*v[:3], 1) for v in verslagen]}}}}
    lid = b'<s><d:explicitMember xmlns:d="http://xbrl.org/2006/xbrldi">x:A</d:explicitMember></s>' if per_soort else b""
    xml = (b'<x xmlns="http://www.xbrl.org/2003/instance" xmlns:e="http://xbrl.sec.gov/dei/2025"><context id="c">' + lid
           + b'</context><e:EntityCommonStockSharesOutstanding contextRef="c">6</e:EntityCommonStockSharesOutstanding></x>')
    aantal = per_aandeel._voorblad(feiten, {"2_htm.xml": Bronbestand(NU, xml)}, Bron())
    uit = _aantal(aantal, {"datum": koersdag}, {})
    assert (uit["waarde"], "reden" in uit) == (waarde, waarde is None)


@pytest.mark.parametrize("winst_a, telt", [("2.10", True), ("1.90", False)])
def test_soorten_met_een_andere_winst_per_aandeel_krijgen_geen_gezamenlijke_beurswaarde(winst_a, telt):
    """Anders krijgt elke soort dezelfde koers, ook als een aandeel A minder waard is dan een aandeel B, terwijl de aantallen passen."""
    def context(id, soort, periode):
        return (f'<context id="{id}"><entity><segment><m:explicitMember dimension="g:StatementClassOfStockAxis">g:CommonClass{soort}Member</m:explicitMember>'
                f"</segment></entity><period>{periode}</period></context>")

    jaar = "<startDate>2025-06-01</startDate><endDate>2026-05-31</endDate>"
    xml = ('<x xmlns="http://www.xbrl.org/2003/instance" xmlns:e="http://xbrl.sec.gov/dei/2025" xmlns:g="http://fasb.org/us-gaap/2025" '
           'xmlns:m="http://xbrl.org/2006/xbrldi" xmlns:i="http://www.xbrl.org/2003/iso4217">'
           + "".join(context(f"n{s}", s, "<instant>2026-07-08</instant>") + context(f"j{s}", s, jaar) for s in "AB")
           + '<unit id="s"><measure>shares</measure></unit>'
           "<unit id=\"p\"><divide><unitNumerator><measure>i:USD</measure></unitNumerator><unitDenominator><measure>shares</measure></unitDenominator></divide></unit>"
           + "".join(f'<e:EntityCommonStockSharesOutstanding contextRef="n{s}" unitRef="s" decimals="0">{n}</e:EntityCommonStockSharesOutstanding>'
                     f'<g:EarningsPerShareBasic contextRef="j{s}" unitRef="p" decimals="2">{w}</g:EarningsPerShareBasic>' for s, n, w in (("A", 281, winst_a), ("B", 1202, "2.10"))) + "</x>")
    jaarfeit = {"accn": "1", "form": "10-K", "filed": "2026-07-15", "start": "2025-06-01", "end": "2026-05-31", "val": 1}
    gemeld = per_aandeel._voorblad({"us-gaap": {"NetIncomeLoss": {"units": {"USD": [jaarfeit]}}}}, {"1_htm.xml": Bronbestand(NU, xml.encode())}, Bron())
    gemeld = per_aandeel.met_gewogen_aantal({"aantal": gemeld}, {"waarde": "1481", "feit": {"referentie": "1", "eind": "2026-05-31"}})["aantal"]
    koers = {"waarde": "32.47", "valuta": "USD", "datum": "2026-12-21"}
    aantal = _alle_soorten({**gemeld, "controle": {"datum": "2026-11-30", "waarde": "1487"}}, gemeld["soorten"], koers)
    uit = _beurswaarde(koers, {"soort": "gewoon"}, aantal, {"tot": "2026-12-22", "lijst": []})
    assert aantal["waarde"] == "1483"
    assert ("waarde" in uit, "verschilt per soort" in uit.get("reden", "")) == (telt, not telt)


def handel(*regels):
    return [Handel(isin, mic, "gewoon", date.fromisoformat(start), eind and date.fromisoformat(eind))
            for isin, mic, start, eind in regels]


OUD = [("OUD", mic, "2005-07-20", "2022-01-28") for mic in ("XETB", "MUNB", "XLON")]
NIEUW = [("NU", mic, "2022-01-31", None) for mic in ("XETB", "MUNB")]


@pytest.mark.parametrize("regels, beurs, soort, vanaf", [
    ([*OUD, *NIEUW, ("NU", "XAMS", "2022-01-31", None)], "AS", "beurs", "2022-01-31"),
    # Andere handelsplaatsen bewijzen de wisseling, niet de eerste dag op deze beurs zelf.
    ([*OUD, *NIEUW], "US", "wisseling", "2022-02-01"),
    ([*OUD, ("NU", "XETB", "2024-05-01", None)], "LSE", "vervangen", None),
    # Twee klassen naast elkaar: een klasse die ergens eindigt, vervangt de andere niet.
    ([("OUD", "XETB", "2010-01-01", "2016-12-30"), ("NU", "XETB", "2017-01-02", None), ("NU", "MUNB", "2010-01-01", None)],
     "US", "onbevestigd", None),
])
def test_een_eerder_effect_telt_niet_als_begin_van_de_lijn(regels, beurs, soort, vanaf):
    begin = koersreeks.begin(handel(*regels), "NU", beurs)
    assert (begin["soort"], begin.get("vanaf")) == (soort, vanaf)


@pytest.mark.parametrize("voor, tot, eerste", [
    ((1112, 111.2), "2025-11-18", "111.2"),     # nog niet verwerkt: één keer delen
    ((111.2, 111.2), "2025-11-18", "111.2"),    # al verwerkt: niet nog eens delen
    ((111.2, 11.12), "2025-11-18", "110.29"),   # koers en correctie spreken elkaar tegen: alleen het deel erna
    ((1112, 111.2), None, "110.29"),            # zonder splitsingshistorie
])
def test_een_splitsing_geeft_geen_daling_en_geen_dubbele_correctie(voor, tot, eerste):
    dagen = {d: (Decimal(str(k)), Decimal(str(c))) for d, k, c in (
        ("2025-11-14", *voor), ("2025-11-17", 110.29, 110.29), ("2025-11-18", 114.09, 114.09))}
    splitsingen = {"vanaf": "1900-01-01", "tot": tot, "lijst": [{"datum": "2025-11-17", "nieuw": "10", "oud": "1"}]} if tot else {"reden": "Ontbreekt."}
    reeks = koersreeks.vergelijkbaar(dagen, 1, {"soort": "onbevestigd"}, splitsingen)
    assert (reeks["punten"][0][1], bool(reeks["grenzen"])) == (eerste, eerste == "110.29")


@pytest.mark.parametrize("gemeld, punten", [
    (["2019-10-07"], ["115.45", "117.00", "115.05", "116.20"]),
    # Eén overgang onderbouwt geen twee omrekeningen, ook niet als een van de meldingen haar dag al noemt.
    (["2019-10-07", "2019-10-08"], ["116.20"]),
    (["2019-10-07", "2019-10-09"], ["116.20"]),
])
def test_een_splitsing_telt_vanaf_de_dag_waarop_de_koersreeks_overgaat(gemeld, punten):
    # Air Liquide: EODHD meldt 7 oktober, koers en correctie gaan op 9 oktober over.
    dagen = {d: (Decimal(k), Decimal(c)) for d, k, c in (("2019-10-04", "127.0001", "75.7910"), ("2019-10-07", "128.7", "76.8055"),
                                                         ("2019-10-08", "126.5551", "75.5254"), ("2019-10-09", "116.2", "76.2804"))}
    lijst = koersreeks.overgangen(dagen, [{"datum": d, "nieuw": "11", "oud": "10"} for d in gemeld], ())
    reeks = koersreeks.vergelijkbaar(dagen, 1, {"soort": "onbevestigd"}, {"vanaf": "1900-01-01", "tot": "2026-12-22", "lijst": lijst})
    assert [round(Decimal(k), 2) for _, k in reeks["punten"]] == [Decimal(k) for k in punten]


@pytest.mark.parametrize("wisselkoersen, datum", [
    ({"2026-12-18": 1.06, "2026-12-21": 1.07044}, "2026-12-21"),
    ({"2026-12-21": 1.07044, "2026-12-22": 1.07}, "2026-12-22"),
    ({"2026-03-18": 1.06}, None),  # de dag waarop de publicatie pas bekend werd
])
def test_zonder_dagwisselkoers_geldt_alleen_een_eerdere_dag_met_beide_koersen(wisselkoersen, datum):
    winst = {"boekjaar": 2025, "eind": "2025-12-31", "valuta": "USD", "voortgezet": False, "controle_vanaf": "2026-03-12",
             "controle_soort": "publicatie", "bekend_op": "2026-03-18",
             "jaren": [{"jaar": 2025, "bedragen": {"alle": {"waarde": "3.00", "feit": {}}}}]}
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": winst}}
    koersen = {"2026-03-18": 40, "2026-12-18": 44, "2026-12-21": 44.62, "2026-12-22": 45.675}
    bronnen = {
        "koers": bestand([{"date": d, "close": k, "adjusted_close": k} for d, k in koersen.items()]),
        "wisselkoers EURUSD": bestand([{"date": d, "close": k} for d, k in wisselkoersen.items()]),
        "splitsingen 1900-01-01": bestand([]),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    # Geen onderbreking van de reeks door de paar proefdagen.
    gegevens = normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "SHELL.AS", "EUR")
    gegevens["reeks"]["punten"] = [[d, str(k)] for d, k in koersen.items()]
    uit = analyse.prijs(reeks, gegevens)
    assert uit["koers"]["datum"] == "2026-12-22"
    assert (uit["koers_winst"].get("datum"), "terugval" in uit["koers_winst"]) == (datum, datum == "2026-12-21")


KLASSE = "<p>The Company has one single class of ordinary shares, each having a nominal value of \u20ac0.07.</p>"
KAPITAAL = ("<p>The percentage of the total issued share capital is given below.</p><p>Share capital percentage as at December 31, {}</p>"
            "<table><tr><td>Share class</td><td>%</td></tr><tr><td>Ordinary</td><td>{}</td></tr>{}</table>")
VOLLEDIG = KLASSE + KAPITAAL.format(2025, 100, "")


@pytest.mark.parametrize("html, stand", [
    (VOLLEDIG, "bewezen"),
    (KLASSE, "open"),
    (KLASSE + KAPITAAL.format(2024, 100, ""), "open"),
    (KAPITAAL.format(2025, 100, ""), None),
    (KLASSE + KAPITAAL.format(2025, 60, "<tr><td>Preference</td><td>40</td></tr>"), "meer"),
    # Een vermelding van preferente aandelen laat de vraag open, ook zonder stemrecht, zonder nieuwe uitgifte of met een percentage.
    *((VOLLEDIG + f"<p>{zin}</p>", "open") for zin in (
        "The Company has 10 million preference shares outstanding with no voting rights.",
        "No voting rights attach to preference shares in issue.",
        "The Company has 10 million preference shares, none of which were issued during the year.",
        "The Company has 10 million 6% cumulative preference shares.",
        "No preference shares were issued during the year.",
        "The Company and its subsidiaries have 10 million preference shares outstanding.",
        "The Board is authorised to issue ordinary shares and 10 million preference shares are outstanding.")),
    # Behalve bij een andere onderneming, een nulstand of alleen een bevoegdheid.
    *((VOLLEDIG + f"<p>{zin}</p>", "bewezen") for zin in (
        "The subsidiary has 10 million preference shares outstanding.",
        "ABC, a wholly owned subsidiary of the Company, has 10 million preference shares outstanding.",
        "Ownership held in Ordinary shares (99.99%) and Redeemable Preference Shares (0.01%).",
        "No preference shares are outstanding.",
        "The Board may issue preference shares.")),
])
def test_een_klasse_vraagt_een_verklaring_en_bewijs_dat_er_geen_andere_soort_uitstaat(html, stand):
    oordeel = jaarverslag._klassen("reports/verslag.xhtml", html.encode(), jaarverslag._tekst(html.encode()), "2025-12-31")
    assert (oordeel and oordeel.stand) == stand


def test_een_splitsing_buiten_de_opgevraagde_periode_geeft_geen_schijndaling():
    dagen = {d: (Decimal(k), Decimal(50)) for d, k in (("1985-05-01", 100), ("1985-05-02", 50), ("1985-05-03", 50))}
    for vanaf in ("1990-01-01", "1900-01-01"):  # niet opgevraagd, en opgevraagd maar niet gemeld
        reeks = koersreeks.vergelijkbaar(dagen, 1, {"soort": "onbevestigd"}, {"vanaf": vanaf, "tot": "2026-12-22", "lijst": []})
        assert [p[1] for p in reeks["punten"]] == ["50", "50"] and reeks["grenzen"]


@pytest.mark.parametrize("vervanging, eerste", [({"datum": "2022-01-29", "citaat": "Zin."}, "2022-02-07"), (None, "2022-01-28")])
def test_zonder_firds_telt_de_vervanging_uit_het_jaarverslag(vervanging, eerste):
    dagen = ("2022-01-28", "2022-01-31", "2022-02-07", "2022-02-08")
    bronnen = {"koers": bestand([{"date": d, "close": 22, "adjusted_close": 22} for d in dagen]), "splitsingen 1900-01-01": bestand([])}
    reeks = {"model": "onderneming", "per_aandeel": {"winst": {}, "vervanging": vervanging}}
    gegevens = normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "SHELL.AS", "EUR")
    assert gegevens["reeks"]["punten"][0][0] == eerste


@pytest.mark.parametrize("zin, datum", [
    ("On January 29, 2022, the Company completed the assimilation of A and B shares into a single class of share, following the "
     "change in tax residence with effect from December 31, 2021.", "2022-01-29"),
    ("On May 5, 2025, the Company was authorised to effect a conversion of B shares into A shares.", None),
])
def test_alleen_een_voltooide_vervanging_met_datum_telt(zin, datum):
    assert (jaarverslag._vervanging(zin) or {}).get("datum") == datum


def verslag(jaar, bekend, jaren, soort="SEC"):
    """Eén versie van een jaarverslag met de winst per aandeel over opeenvolgende boekjaren."""
    return {"boekjaar": jaar, "eind": f"{jaar}-12-31", "versies": [{
        "valuta": "USD", "voortgezet": False, "referentie": bekend, "soort": soort, "bekend_op": bekend,
        "bekend_soort": "indiening" if soort == "SEC" else "register", "jaren": [
            {"jaar": jaar - n, "eind": f"{jaar - n}-12-31", "bedragen": {"alle": {"waarde": w}}} for n, w in enumerate(jaren)]}]}


def dubbel(verslag, *jaren):
    """Hetzelfde verslag met een tweede versie."""
    versie = verslag["versies"][0]
    ander = [{**j, "bedragen": {"alle": {"waarde": w}}} for j, w in zip(versie["jaren"], jaren)]
    return {**verslag, "versies": [versie, {**versie, "jaren": ander}]}


@pytest.mark.parametrize("verslagen, verwacht", [
    # Walmart: de splitsing viel na het boekjaareinde en zit al in de winst, nog niet in de koers.
    ([verslag(2023, "2024-03-15", ["2.00", "1.00"])], "20.0"),
    # Netflix: het eigen verslag is van vóór de splitsing; een later verslag rekent om en verandert daar niets aan.
    ([verslag(2023, "2024-01-26", ["6.00", "3.00"]), verslag(2024, "2025-01-26", ["2.50", "2.00"])], "20.0"),
    # Bij ESEF bewijst een registratie na de splitsing niets; vergelijkende cijfers wel.
    ([verslag(2023, "2024-03-15", ["2.00", "1.00"], "ESEF")], None),
    ([verslag(2022, "2023-03-15", ["3.00"], "ESEF"), verslag(2023, "2024-03-15", ["2.00", "1.00"], "ESEF")], "20.0"),
    # TotalEnergies: het volgende verslag beslist tussen twee versies en wijst bij één versie een schaalfout aan.
    ([dubbel(verslag(2023, "2024-01-26", ["6.00"]), "0.06"), verslag(2024, "2025-01-26", ["2.50", "2.00"])], "20.0"),
    ([dubbel(verslag(2023, "2024-01-26", ["6.00"]), "0.06")], None),
    ([verslag(2023, "2024-01-26", ["0.06"]), verslag(2024, "2025-01-26", ["2.50", "2.00"])], None),
    # Air Liquide: een kleinere omrekening achteraf vervangt het oorspronkelijke bedrag niet.
    ([verslag(2023, "2024-01-26", ["6.00"]), verslag(2024, "2025-01-26", ["2.50", "1.82"])], "20.0"),
    # Een herzien vergelijkend cijfer dat bij de latere splitsing past, brengt die niet in een ouder verslag.
    ([verslag(2022, "2023-01-26", ["0.03"]), verslag(2023, "2024-01-26", ["6.00", "0.01"])], "20.0"),
    # Een grovere afronding (0,015 naar 0,01) past met en zonder splitsing en bewijst dus geen van beide.
    ([verslag(2022, "2023-03-15", ["0.015"], "ESEF"), verslag(2023, "2024-03-15", ["6.00", "0.01"], "ESEF")], None),
    # Eén cent verschil op dezelfde basis is een tegenspraak; de volgorde van de versies beslist niet.
    ([dubbel(verslag(2023, "2024-03-15", ["0.01"]), "0.02"), verslag(2024, "2025-01-26", ["2.50", "0.02"])], "2000.0"),
    ([dubbel(verslag(2023, "2024-03-15", ["0.02"]), "0.01"), verslag(2024, "2025-01-26", ["2.50", "0.02"])], "2000.0"),
    # Na omrekening voor de splitsing passen beide bedragen binnen de afronding: geen uitsluitsel.
    ([dubbel(verslag(2023, "2024-01-26", ["0.03"]), "0.04"), verslag(2024, "2025-01-26", ["2.50", "0.01"])], None),
    # Nulwinst blijft een bedrag dat Opslag kan bewaren.
    ([verslag(2023, "2024-01-26", ["0.00"])], None),
])
def test_koers_en_winst_van_een_boekjaar_staan_op_dezelfde_aandelenbasis(verslagen, verwacht):
    bronnen = {
        "koers": bestand([{"date": d, "close": k, "adjusted_close": c} for d, k, c in (
            ("2023-12-28", 120, 40), ("2023-12-29", 120, 40), ("2024-02-23", 120, 40), ("2024-02-26", 40, 40), ("2024-02-27", 40, 40))]),
        # De regel van 1 voor 1 is administratief en mag niets veranderen.
        "splitsingen 1900-01-01": bestand([{"date": "2024-02-26", "split": "3/1"}, {"date": "2024-02-27", "split": "1/1"}]),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": {"reden": "Buiten deze proef."}, "verslagen": verslagen}}
    gegevens = json.loads(json.dumps(normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "X.US", "USD")))
    historie = analyse.prijs(reeks, gegevens)["historie"]
    jaar = next(j for j in historie["jaren"] if j["jaar"] == 2023)["zelf"]
    assert jaar.get("waarde") and f"{float(jaar['waarde']):.1f}" == verwacht if verwacht else jaar["reden"] and "waarde" not in jaar


@pytest.mark.parametrize("verslagen, verwacht", [
    # Netflix: de splitsing tussen de twee jaareinden zit in de koers, niet in de winst van het jaar ervoor.
    ([verslag(2023, "2024-01-26", ["6.00"]), verslag(2024, "2025-01-26", ["2.50", "2.00"])], "20.0"),
    # Zit zij al in die winst, dan is er niets om te rekenen.
    ([verslag(2023, "2024-03-15", ["2.00"]), verslag(2024, "2025-01-26", ["2.50", "2.00"])], "20.0"),
    # Bij ESEF is dat zonder vergelijkend cijfer onzeker.
    ([verslag(2023, "2024-03-15", ["2.00"], "ESEF"), verslag(2024, "2025-01-26", ["2.50"], "ESEF")], None),
])
def test_de_winst_van_het_jaar_ervoor_volgt_een_splitsing_die_al_in_de_koers_zit(verslagen, verwacht):
    bronnen = {
        "koers": bestand([{"date": d, "close": k, "adjusted_close": 40} for d, k in (
            ("2024-02-23", 120), ("2024-02-26", 40), ("2024-04-22", 40), ("2024-06-17", 40), ("2024-08-12", 40),
            ("2024-10-07", 40), ("2024-12-02", 40), ("2024-12-31", 40), ("2025-01-27", 40))]),
        "splitsingen 1900-01-01": bestand([{"date": "2024-02-26", "split": "3/1"}]),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": {"reden": "Buiten deze proef."}, "verslagen": verslagen}}
    gegevens = json.loads(json.dumps(normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "X.US", "USD")))
    jaar = analyse.prijs(reeks, gegevens)["historie"]["jaren"][-1]
    assert f"{float(jaar['zelf']['waarde']):.1f}" == "16.0"
    assert f"{float(jaar['ervoor']['waarde']):.1f}" == verwacht if verwacht else jaar["ervoor"]["reden"] and "waarde" not in jaar["ervoor"]


def per_klasse(verslag):
    """Hetzelfde verslag met het bedrag voor het gewone aandeel en een hoger bedrag voor het preferente."""
    return {**verslag, "versies": [{**v, "jaren": [{**j, "bedragen": {"gewoon": j["bedragen"]["alle"], "preferent": {"waarde": "9.99"}}}
                                                   for j in v["jaren"]]} for v in verslag["versies"]]}


@pytest.mark.parametrize("splitsing, verslagen, verwacht", [
    # Netflix: het laatste verslag bevat de splitsing van 26 februari 2024 al, de eerdere niet.
    (True, [verslag(2021, "2022-01-26", ["3.00", "6.00"]), verslag(2022, "2023-01-26", ["9.00", "3.00"]), verslag(2023, "2024-03-15", ["4.00", "3.00"])],
     {2020: "2.00", 2021: "1.00", 2022: "3.00", 2023: "4.00"}),
    # Een splitsing na het laatste verslag zit in geen enkel bedrag.
    (True, [verslag(2022, "2023-01-26", ["9.00", "3.00"]), verslag(2023, "2024-01-26", ["12.00", "9.00"])], {2021: "1.00", 2022: "3.00", 2023: "4.00"}),
    # Air Liquide: een bonusuitgifte buiten de splitsingslijst raakt ook elk jaar ervoor, niet het verslag dat haar bevat.
    (False, [verslag(2021, "2022-01-26", ["5.42", "4.00"]), verslag(2022, "2023-01-26", ["5.00", "4.92"]), verslag(2023, "2024-01-26", ["6.00", "5.00"])],
     {2022: "5.00", 2023: "6.00"}),
    # Splitst het latere verslag de gewone aandelen uit, dan blijft de vergelijking met het totaal ervoor gelden.
    (False, [verslag(2021, "2022-01-26", ["5.42", "4.00"]), per_klasse(verslag(2022, "2023-01-26", ["5.00", "4.92"])),
             per_klasse(verslag(2023, "2024-01-26", ["6.00", "5.00"]))], {2022: "5.00", 2023: "6.00"}),
    # Is alleen het laatste jaar herzien, dan bewijst het jaar ervoor dat de aandelenbasis gelijk bleef.
    (False, [verslag(2022, "2023-01-26", ["5.00", "4.00"]), verslag(2023, "2024-01-26", ["6.00", "5.10", "4.00"])],
     {2021: "4.00", 2022: "5.00", 2023: "6.00"}),
    # Bank of America: elk gedeeld jaar is hooguit 1% herzien. Dat sluit een andere aandelenbasis uit en het eigen bedrag blijft tellen.
    (False, [verslag(2022, "2023-01-26", ["3.21", "3.08"]), verslag(2023, "2024-01-26", ["3.81", "3.19", "3.05"])],
     {2021: "3.08", 2022: "3.21", 2023: "3.81"}),
    # Dezelfde herziening naast een splitsing, ook als bij ESEF alleen die bedragen tonen dat het verslag haar bevat.
    (True, [verslag(2022, "2023-01-26", ["9.63", "9.24"], "ESEF"), verslag(2023, "2024-03-15", ["3.81", "3.19", "3.05"], "ESEF")],
     {2021: "3.08", 2022: "3.21", 2023: "3.81"}),
    # Iberdrola: een jaarlijkse uitgifte van aandelen als dividend geeft 3% verschil. Nordea: door de afronding kan 1% ook 2% zijn.
    (False, [verslag(2022, "2023-01-26", ["0.654"]), verslag(2023, "2024-01-26", ["0.717", "0.636"])], {2023: "0.72"}),
    (False, [verslag(2022, "2023-01-26", ["0.95"]), verslag(2023, "2024-01-26", ["1.37", "0.94"])], {2023: "1.37"}),
    # Een ontbrekend jaar maakt de jaren ervoor niet onzeker.
    (False, [verslag(2021, "2022-01-26", ["3.00", "-2.00"]), verslag(2023, "2024-01-26", ["4.00"])], {2020: "-2.00", 2021: "3.00", 2023: "4.00"}),
])
def test_de_gemelde_winst_per_aandeel_telt_alleen_op_de_aandelenbasis_van_de_koers(splitsing, verslagen, verwacht):
    bronnen = {
        "koers": bestand([{"date": d, "close": k, "adjusted_close": 40} for d, k in (
            ("2024-02-23", 120 if splitsing else 40), ("2024-02-26", 40), ("2024-04-22", 40))]),
        "splitsingen 1900-01-01": bestand([{"date": "2024-02-26", "split": "3/1"}] if splitsing else []),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": {"reden": "Buiten deze proef."}, "verslagen": verslagen}}
    gegevens = json.loads(json.dumps(normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "X.US", "USD")))
    uit = analyse.prijs(reeks, gegevens)["gemiddelde_winst"]
    assert {j["jaar"]: f"{float(j['waarde']):.2f}" for j in uit["jaren"] if "waarde" in j} == verwacht
    assert all(j.get("reden") for j in uit["jaren"] if "waarde" not in j)
    # Zonder aantal aandelen over het laatste boekjaar is er geen gemiddelde.
    assert "waarde" not in uit and uit["reden"]


@pytest.mark.parametrize("statussen, afgeleid, per_aandeel, verschil", [
    (("bewezen", "bewezen", "bewezen"), False, None, None),
    # Een lagere winst in een ander jaar verlaagt het gemiddelde en vergroot de voorsprong van het laatste jaar.
    (("hoogstens", "bewezen", "bewezen"), False, "hoogstens", "minstens"),
    (("bewezen", "bewezen", "hoogstens"), False, "hoogstens", "hoogstens"),
    # Bij een afgeleid aantal werkt een lagere laatste winst ook door de noemer: het gemiddelde stijgt dan juist.
    (("bewezen", "bewezen", "hoogstens"), True, "minstens", "hoogstens"),
    (("hoogstens", "bewezen", "hoogstens"), True, None, None),
])
def test_het_gemiddelde_krijgt_alleen_een_grens_als_elke_winst_dezelfde_kant_op_wijst(statussen, afgeleid, per_aandeel, verschil):
    winsten = {jaar: gemiddeldewinst.Winst(Decimal(w), Decimal(0), s) for jaar, w, s in zip((2023, 2024, 2025), (100, 200, 300), statussen)}
    aantal = gemiddeldewinst.Aantal(Decimal(3 if afgeleid else 100), Decimal(0), afgeleid)
    uit = gemiddeldewinst.per_aandeel(winsten, [2023, 2024, 2025], 2025, aantal)
    zin = gemiddeldewinst.verschil(winsten, [2023, 2024, 2025], 2025)
    assert (Decimal(uit["waarde"]), Decimal(zin["waarde"])) == (2, 50)
    assert (uit.get("grens"), zin.get("grens")) == (per_aandeel, verschil)
    # Zonder richting blijft een bovengrens in de invoer een schatting.
    assert [uit["geschat"], zin["geschat"]] == ["hoogstens" in statussen and g is None for g in (per_aandeel, verschil)]


@pytest.mark.parametrize("statussen, conclusie", [
    (("bewezen", "bewezen"), {"plaats": "gelijk"}),
    (("bewezen", "hoogstens"), {"plaats": "gelijk", "grens": "hoogstens", "ook": "eronder"}),
    (("hoogstens", "bewezen"), {"plaats": "gelijk", "grens": "minstens", "ook": "erboven"}),
])
def test_een_grens_bij_een_klein_verschil_wordt_geen_gelijke_winst(statussen, conclusie):
    """Anders leest de belegger een jaar waarvan de winst veel lager kan zijn als een gewoon jaar."""
    winsten = {jaar: gemiddeldewinst.Winst(Decimal(w), Decimal(0), s) for jaar, w, s in zip(
        range(2021, 2026), (100, 100, 100, 100, "100.05"), ("bewezen",) * 3 + statussen)}
    assert gemiddeldewinst.verschil(winsten, list(winsten), 2025)["conclusie"] == conclusie


@pytest.mark.parametrize("begin, gemeld, vergelijkend, verwacht", [
    # Shell: hetzelfde bedrag na de vervanging, dus dezelfde aandelenbasis.
    ("2021-03-01", True, ["4.00", "2.00"], "20.0"),
    # Een notering die al jaren liep, bewijst dat zonder vergelijkend cijfer niet.
    ("2021-03-01", True, ["4.00"], None),
    # Zonder FIRDS: twee oude aandelen werden één nieuw en de splitsingslijst van de nieuwe notering zwijgt.
    (None, True, ["4.00", "4.00"], None),
    # Zonder melding in het verslag wijst alleen het begin van de notering op een vervanging.
    ("2024-06-03", False, ["4.00"], None),
])
def test_na_een_vervanging_van_aandelen_telt_de_eerdere_winst_alleen_met_bevestiging(begin, gemeld, vergelijkend, verwacht):
    dagen = ("2024-06-10", "2024-07-29", "2024-09-23", "2024-11-18", "2024-12-31", "2025-01-27")
    bronnen = {"koers": bestand([{"date": d, "close": 40, "adjusted_close": 40} for d in dagen]), "splitsingen 1900-01-01": bestand([]),
               "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    if begin:
        bronnen["handel"] = bestand({"response": {"numFound": 1, "docs": [
            {"isin": ISIN, "mic": "XAMS", "gnr_cfi_code": "ESVUFR", "mrkt_trdng_start_date": f"{begin}T00:01:00Z"}]}})
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": {"reden": "Buiten deze proef."},
             "vervanging": {"datum": "2024-06-01", "citaat": "Zin.", "referentie": "verslag"} if gemeld else None,
             "verslagen": [verslag(2023, "2024-03-15", ["2.00"]), verslag(2024, "2025-01-26", vergelijkend)]}}
    gegevens = json.loads(json.dumps(normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "SHELL.AS", "USD")))
    jaar = analyse.prijs(reeks, gegevens)["historie"]["jaren"][-1]
    assert gegevens["begin"]["soort"] == ("beurs" if begin else "verslag")
    assert f"{float(jaar['zelf']['waarde']):.1f}" == "10.0"
    assert f"{float(jaar['ervoor']['waarde']):.1f}" == verwacht if verwacht else "aandelenbasis" in jaar["ervoor"]["reden"] and "waarde" not in jaar["ervoor"]


@pytest.mark.parametrize("splitsing, winst, kw", [
    (None, "4.52", "9.9"),
    ("2026-02-10", "4.52", "9.9"),   # al in alle drie de bedragen
    ("2026-06-08", "3.02", "14.8"),  # wel in het bericht en de koers, niet in de jaarwinst
    ("2026-07-10", "3.02", "14.8"),  # na de verslagperiode, vóór de indiening
    ("2026-07-30", None, None),      # op de dag van de indiening
    ("2026-11-02", "4.52", "19.7"),  # alleen in de koers
])
def test_de_twaalfmaandswinst_en_de_koers_staan_op_de_aandelenbasis_van_het_bericht(splitsing, winst, kw):
    def periode(jaar, waarde):
        return {"start": f"{jaar}-01-01", "eind": f"{jaar}-06-30", "bedragen": {"alle": {"waarde": waarde}}}

    bronnen = {
        "koers": bestand([{"date": "2026-12-21", "close": 44.62}]),
        "splitsingen 1900-01-01": bestand([{"date": splitsing, "split": "2/1"}] if splitsing else []),
        "eenheid": bestand({"response": {"numFound": 1, "docs": [{"isin": ISIN, "gnr_cfi_code": "ESVUFR"}]}})}
    jaarwinst = {"boekjaar": 2025, "eind": "2025-12-31", "valuta": "USD", "voortgezet": False, "controle_vanaf": "2026-03-12",
                 "controle_soort": "publicatie", "bekend_op": "2026-03-12", "jaren": [{"jaar": 2025, "bedragen": {"alle": {"waarde": "3.00"}}}]}
    reeks = {**ONDERNEMING, "per_aandeel": {"winst": jaarwinst, "verslagen": [verslag(2025, "2026-03-12", ["3.00"])], "tussentijds": {
        "stand": "gevonden", "bericht": {"soort": "10-Q", "referentie": "1", "eind": "2026-06-30", "bekend_op": "2026-07-30"},
        "lopend": periode(2026, "2.91"), "vorig": periode(2025, "1.39")}}}
    uit = analyse.prijs(reeks, normalisatie.normaliseer_prijs(bronnen, reeks, ISIN, "X.US", "USD"))["twaalf_maanden"]
    verhouding = uit.get("koers_winst", {}).get("waarde")
    assert (uit.get("waarde") and f"{float(uit['waarde']):.2f}", verhouding and f"{float(verhouding):.1f}") == (winst, kw)
    assert winst or "30 juli 2026" in uit["reden"]


def instantie(*opgaven):
    begrippen = {"per_aandeel": ("DilutedEarningsLossPerShare", "p"), "winst": ("ProfitLoss", "u")}
    return Bronbestand(NU, ("""<x xmlns="http://www.xbrl.org/2003/instance" xmlns:i="http://xbrl.ifrs.org/taxonomy/2025-03-27/ifrs-full"
        xmlns:iso4217="http://www.xbrl.org/2003/iso4217" xmlns:xbrli="http://www.xbrl.org/2003/instance">
        <unit id="u"><measure>iso4217:USD</measure></unit><unit id="p"><divide><unitNumerator><measure>iso4217:USD</measure></unitNumerator>
        <unitDenominator><measure>xbrli:shares</measure></unitDenominator></divide></unit>""" + "".join(
        f"""<context id="c{n}"><entity><identifier scheme="http://www.sec.gov/CIK">0000000001</identifier></entity>
            <period><startDate>{start}</startDate><endDate>{eind}</endDate></period></context>
            <i:{begrippen[wat][0]} contextRef="c{n}" unitRef="{begrippen[wat][1]}" decimals="2">{waarde}</i:{begrippen[wat][0]}>"""
        for n, (wat, start, eind, waarde) in enumerate(opgaven)) + "</x>").encode())


@pytest.mark.parametrize("jaarverslag_sec, stand", [
    ({"per_aandeel": "3.00", "winst": "18119"}, "gevonden"),
    ({"per_aandeel": "3.01", "winst": "18119"}, "koppeling"),
    ({"per_aandeel": "3.00", "winst": "18120"}, "koppeling"),
    ({"per_aandeel": "3.00"}, "koppeling"),  # winst per aandeel alleen kan toeval zijn
    (None, "koppeling"),
])
def test_een_sec_bericht_telt_bij_esef_alleen_na_een_gelijk_jaarverslag(jaarverslag_sec, stand):
    boekjaar = "2025-01-01", "2025-12-31"
    lijst = [("b", "6-K", "2026-07-30", "2026-06-30")] + [("j", "20-F", "2026-03-12", "2025-12-31")] * bool(jaarverslag_sec)
    bestanden = {
        "SEC-indieningen 1": bestand({"filings": {"recent": dict(zip(
            ("accessionNumber", "form", "filingDate", "reportDate", "isXBRL", "primaryDocument", "isInlineXBRL"),
            zip(*((*i, 1, "", 1) for i in lijst))))}}),
        "b_htm.xml": instantie(("per_aandeel", "2026-01-01", "2026-06-30", "2.91"), ("per_aandeel", "2025-01-01", "2025-06-30", "1.39")),
        "j_htm.xml": instantie(*((wat, *boekjaar, waarde) for wat, waarde in (jaarverslag_sec or {}).items()))}
    feit = {"begrip": "ifrs-full:DilutedEarningsLossPerShare", "start": boekjaar[0], "eind": boekjaar[1], "referentie": "esef"}
    winst = {"boekjaar": 2025, "eind": boekjaar[1], "valuta": "USD", "jaren": [{"jaar": 2025, "bedragen": {"alle": {"waarde": "3.00", "feit": feit}}}]}
    vindplaatsen = {"esef": SimpleNamespace(ids={(*boekjaar, "USD", "ifrs-full:ProfitLoss"): (None, "18119")})}
    uit = tussentijds.esef(SimpleNamespace(cik=1), winst, vindplaatsen, bestanden)
    assert (uit["stand"], "lopend" in uit) == (stand, stand == "gevonden"), uit


WINST = {2017: ("1", "10"), 2018: ("2", "20"), 2019: ("3", "30"), 2020: ("4", "40"), 2021: ("5", "50")}


@pytest.fixture
def oudere_jaren(monkeypatch):
    """Haalt SEC-jaarverslagen over 2018, 2019 en 2020 op, met `correctie` ook een 20-F/A over 2020, en weegt ze naast een ESEF-verslag over 2021."""
    velden = ("accessionNumber", "form", "filingDate", "reportDate", "isXBRL", "primaryDocument", "isInlineXBRL")
    nummer = {jaar: f"0000000001-{jaar - 1999}-000001" for jaar in (2018, 2019, 2020, 2021, 2022)} | {"correctie": "0000000001-21-000002"}

    def lijst(*namen):
        return dict(zip(velden, zip(*((nummer[n], "20-F", f"{n + 1}-03-11", f"{n}-12-31", 1, "", 1) if n != "correctie" else
                                      (nummer[n], "20-F/A", "2021-06-01", "2020-12-31", 1, "", 1) for n in namen))))

    def verslag(naam, correctie):
        jaar, winst = (2020, WINST | {2020: correctie}) if naam == "correctie" else (naam, WINST)
        return instantie(*((wat, f"{j}-01-01", f"{j}-12-31", w) for j in (jaar, jaar - 1) for wat, w in zip(("per_aandeel", "winst"), winst[j]))).inhoud

    def haal(correctie=None, vergelijking=WINST[2020], sinds=None, zonder=(), nieuw=()):
        ouder = "CIK0000000001-submissions-001.json"
        recent = [*nieuw, 2021, 2020, *(["correctie"] if correctie else [])]
        bron = {"submissions/CIK0000000001.json": json.dumps({"filings": {"recent": lijst(*recent), "files": [{"name": ouder, "filingTo": "2020-12-31"}]}}).encode(),
                f"submissions/{ouder}": json.dumps(lijst(2019, 2018)).encode()}
        for naam in (*recent, 2019, 2018):
            pad = f"/Archives/edgar/data/1/{nummer[naam].replace('-', '')}/"
            if naam not in zonder:
                bron |= {f"{pad}{nummer[naam]}-index.htm": f'<a href="{pad}x_htm.xml">x</a>'.encode(), f"{pad}x_htm.xml": verslag(naam, correctie)}
        gevraagd = []
        monkeypatch.setattr(sec, "haal", lambda url, *_, **__: gevraagd.append(url) or Antwoord(NU, next((i for naam, i in bron.items() if url.endswith(naam)), None)))
        monkeypatch.setattr(sec.time, "sleep", lambda _: None)
        kenmerken = SimpleNamespace(cik=1, lei="L", fout=None, model="bank")
        bestanden, opgevraagd = {"ESEF-register": bestand({"data": [{"attributes": {"period_end": "2021-12-31"}}]})}, []
        while bronnen := normalisatie.sec_bronnen(kenmerken, bestanden, opgevraagd, sinds):
            for naam, wat in bronnen.items():
                opgevraagd.append(naam)
                bestanden.update(haal_aanvulling(naam, wat))
        winst = WINST | {2020: vergelijking}
        jaren = [{"jaar": j, "eind": f"{j}-12-31", "bedragen": {"alle": {
            "waarde": winst[j][0], "feit": {"begrip": "ifrs-full:DilutedEarningsLossPerShare"}}}} for j in (2021, 2020)]
        esef = [{"boekjaar": 2021, "eind": "2021-12-31", "versies": [
            {"valuta": "USD", "voortgezet": False, "referentie": "esef", "bekend_op": "2022-03-15", "jaren": jaren}]}]
        vindplaatsen = {"esef": SimpleNamespace(ids={(f"{j}-01-01", f"{j}-12-31", "USD", "ifrs-full:ProfitLoss"): (None, winst[j][1]) for j in (2021, 2020)})}
        gevraagd = {n for n, i in nummer.items() if any(i in url for url in gevraagd)}

        def reeks(uur):
            aandeel = {"verslagen": esef, "voor_esef": voor_esef.jaarverslagen(kenmerken, esef, vindplaatsen, levering.bestanden)}
            return json.loads(json.dumps({"publicatiekeuze": normalisatie.PUBLICATIEKEUZE, "bevestigd": True, "opgehaald_op": f"2026-12-20T0{uur}:00:00+00:00",
                                          "per_aandeel": aandeel}))

        levering = SimpleNamespace(bestanden=bestanden, reeks=reeks, gevraagd=gevraagd, nummer=nummer)
        return levering
    return haal


def oudere_winst(*reeksen):
    """Per boekjaar vóór ESEF de winst bij de laatste levering, met de eerdere leveringen als aanvulling, of waarom die openstaat."""
    reeks = normalisatie.prijsreeks(dict(enumerate(reeksen)), len(reeksen) - 1)
    return {j["jaar"]: j.get("reden") or j["bedragen"]["alle"].get("reden") or j["bedragen"]["alle"]["waarde"]
            for j in historie.jaarwinsten(reeks, {}, {"soort": "beurs"}, [], {"lijst": [], "tot": "2026-12-20"}) if j["jaar"] < 2021}


def test_oudere_sec_jaarverslagen_komen_mee_en_een_onleesbaar_jaar_raakt_alleen_zichzelf(oudere_jaren):
    """Van de bronvraag tot de jaren die tellen. Een fout bij de SEC houdt de levering niet tegen en valt daardoor niet op."""
    levering = oudere_jaren()
    heel = levering.reeks(1)
    assert oudere_winst(heel) == {2018: "2", 2019: "3", 2020: "4"}
    levering.bestanden[f"{levering.nummer[2018]}_htm.xml"] = bestand("onleesbaar")
    assert "onleesbaar" in oudere_winst(levering.reeks(2))[2018]
    assert oudere_winst(heel, levering.reeks(2)) == oudere_winst(heel)
    # Een koers vanaf eind 2020 begint met de winst over 2019.
    assert oudere_jaren(sinds="2020-12-24").gevraagd == {2019, 2020}


def test_een_bekend_nieuw_jaarverslag_beeindigt_de_oude_winst_ook_zonder_oudere_bestanden(oudere_jaren):
    def bekend(levering):
        jaren = historie.jaarwinsten(normalisatie.prijsreeks({1: levering.reeks(1)}, 1), {}, {"soort": "beurs"}, [], {"lijst": [], "tot": "2026-12-20"})
        return next(j["bekend"]["op"] for j in jaren if j["jaar"] == 2021)

    kort = oudere_jaren(sinds="2022-03-12")
    assert (kort.gevraagd, bekend(kort)) == ({2021}, "2022-03-11")
    # Een later verslag telt ook mee als het koppelverslag bij het verversen ontbreekt of onleesbaar is, zolang het nog op ESEF aansluit.
    def ververst(onleesbaar=False, **anders):
        later = oudere_jaren(sinds="2022-03-12", nieuw=(2022,), zonder=(2021, 2022), **anders)
        if onleesbaar:
            later.bestanden[f"{later.nummer[2021]}_htm.xml"] = bestand("onleesbaar")
        # Daarna is de SEC onbereikbaar: die levering wordt de gekozen, en de eerste twee bewijzen de dag alleen samen. Ook na opruimen.
        storing = oudere_jaren(sinds="2022-03-12", **anders)
        storing.bestanden = {"ESEF-register": storing.bestanden["ESEF-register"], normalisatie.SEC_ZOEKFOUT: bestand("storing")}
        reeksen = {1: kort.reeks(1), 2: later.reeks(2), 3: storing.reeks(3)}
        assert not voor_esef.bewezen(reeksen[3]["per_aandeel"]["voor_esef"])
        # Mijn aandelen leest alleen de kernen. Die moeten dezelfde herkomst geven, anders verdwijnt koers / winst of staat er een oude.
        kernen = {k: normalisatie.kern(r) for k, r in reeksen.items()}
        assert _herkomst(normalisatie.prijsreeks(kernen, 3), {"notering": None}, 1) == _herkomst(normalisatie.prijsreeks(reeksen, 3), {"notering": None}, 1)
        over = {3: reeksen[3], **{k: reeksen[k] for k, *_ in normalisatie.sec_bewijs(reeksen, 3)}}
        uit = [{b["bekend_op"] for b in historie.bekende_verslagen(normalisatie.prijsreeks(r, max(r))) if b["boekjaar"] == 2022}
               for r in ({1: reeksen[1], 2: reeksen[2]}, reeksen, over)]
        assert uit[0] == uit[1] == uit[2]
        return uit[0]

    assert ververst() == ververst(onleesbaar=True) == {"2023-03-11"}
    assert ververst(vergelijking=("4", "39")) == set()
    # Een andere winst over hetzelfde boekjaar bewijst de onderneming niet; dan telt alleen de dag uit ESEF.
    assert bekend(oudere_jaren(sinds="2022-03-12", vergelijking=("4", "39"))) == "2022-03-15"


def test_een_storing_brengt_een_weersproken_ouder_bedrag_niet_terug(oudere_jaren):
    eerder = oudere_jaren().reeks(1)
    # Het ESEF-verslag meldt nu een andere winst over 2020; van de SEC ontbreken intussen oudere bestanden, of ook dat over 2020 zelf.
    for zonder in ((2018, 2019), (2018, 2019, 2020)):
        assert "meldt een andere winst" in oudere_winst(eerder, oudere_jaren(vergelijking=("4", "39"), zonder=zonder).reeks(2))[2020]
    # Een correctie die het volgende verslag net zo min bevestigt als het eerste bedrag, laat het jaar open; ook als zij later ontbreekt.
    strijdig = {"correctie": ("3.5", "35"), "vergelijking": ("3.9", "40")}
    beide = oudere_jaren(**strijdig).reeks(2)
    assert "Twee versies" in oudere_winst(beide)[2020]
    assert "Twee versies" in oudere_winst(beide, oudere_jaren(**strijdig, zonder=("correctie",)).reeks(3))[2020]


@pytest.mark.parametrize("lijst, delen, stand, eind", [
    (True, ("juni", "september"), "gevonden", "2026-09-30"),
    (False, ("juni",), "mislukt", None),   # NextEra: zonder lijst is niet te zien dat er een nieuwer bericht is
    (True, ("juni",), "mislukt", None),    # Netflix: van het nieuwste bericht heeft Companyfacts alleen het voorblad
])
def test_een_ouder_kwartaal_telt_niet_als_het_nieuwste_bericht_niet_is_gelezen(lijst, delen, stand, eind):
    einden = {"juni": "2026-06-30", "september": "2026-09-30"}
    opgaven = [{"accn": naam, "form": "10-Q", "filed": "2026-10-21", "start": f"{jaar}-01-01", "end": einden[naam].replace("2026", str(jaar)),
                "val": 1} for naam in delen for jaar in (2025, 2026)]
    feiten = {"EarningsPerShareDiluted": {"units": {"USD/shares": opgaven}}}
    indieningen = bestand({"filings": {"recent": {
        "accessionNumber": [*einden], "form": ["10-Q"] * 2, "filingDate": ["2026-07-21", "2026-10-21"], "reportDate": [*einden.values()],
        "isXBRL": [1, 1], "primaryDocument": ["", ""], "isInlineXBRL": [1, 1]}}})
    feit = {"begrip": "us-gaap:EarningsPerShareDiluted", "start": "2025-01-01", "eind": "2025-12-31"}
    winst = {"eind": "2025-12-31", "valuta": "USD", "jaren": [{"jaar": 2025, "bedragen": {"alle": {"waarde": "2", "feit": feit}}}]}
    bestanden = {"SEC": bestand({}), **({"SEC-indieningen": indieningen} if lijst else {})}
    uit = tussentijds.sec(SimpleNamespace(cik=1), winst, feiten, bestanden, Bron())
    assert (uit["stand"], uit.get("bericht", {}).get("eind")) == (stand, eind), uit


@pytest.mark.parametrize("anders", [None, "begrip", "start", "waarde", "winst"])
def test_een_zoekuitkomst_uit_een_andere_levering_telt_alleen_bij_dezelfde_jaarcijfers(anders):
    def basis(afwijking=None):
        feit = {"begrip": "ifrs-full:DilutedEarningsLossPerShareFromContinuingOperations", "start": "2025-01-01", "eind": "2025-12-31",
                "referentie": "esef", **({afwijking: "anders"} if afwijking in ("begrip", "start") else {})}
        winst = {"eind": "2025-12-31", "valuta": "USD", "jaren": [{"jaar": 2025, "bedragen": {
            "alle": {"waarde": "3.05" if afwijking == "waarde" else "3.00", "feit": feit}}}]}
        ids = {(feit["start"], "2025-12-31", "USD", "ifrs-full:ProfitLoss"): (None, "18120" if afwijking == "winst" else "18119")}
        return tussentijds.jaarbasis(winst, {"esef": SimpleNamespace(ids=ids)})

    # Ook een eerdere geslaagde koppeling mag de afwijking in de nieuwste zoekopdracht niet verbergen.
    bevestigd = {"stand": "gevonden", "gezocht_op": "oud", "jaarbasis": basis()}
    nieuwste = {"stand": "gevonden", "gezocht_op": "nieuw", "jaarbasis": basis(anders)}
    for eigen in ({"stand": "niet_gezocht", "jaarbasis": basis()}, bevestigd):
        uit = tussentijds.hergebruik(eigen, [eigen, bevestigd, nieuwste])
        assert (uit["stand"], uit["gezocht_op"]) == ("koppeling" if anders else "gevonden", "nieuw")


def test_koers_en_winst_per_dag_volgen_het_toen_bekende_jaarverslag():
    """De winst wisselt op de dag dat het gekozen bedrag bekend was, op de aandelenbasis van de lijn en met de wisselkoers van die dag."""
    fout, goed = verslag(2022, "2023-03-20", ["0.06"]), verslag(2022, "2023-03-28", ["6.00"])
    verslagen = [{**fout, "versies": fout["versies"] + goed["versies"]}, verslag(2023, "2024-03-15", ["-1.00", "6.00"]),
                 verslag(2024, "2025-03-14", ["2.00", "-0.50", "3.00"])]
    dagen = dict.fromkeys(["2023-03-27", "2023-03-28", "2024-03-15", "2025-03-14"], (Decimal(30), None))
    splitsing = {"datum": "2024-06-03", "nieuw": "2", "oud": "1"}
    jaren = historie.jaarwinsten({"per_aandeel": {"verslagen": verslagen}}, dagen, {"soort": "beurs"}, [], {"lijst": [splitsing], "tot": "2025-12-31"})
    assert [(j["jaar"], (j["bedragen"]["alle"]["bekend"] or j["bekend"])["op"]) for j in jaren] == [(2022, "2023-03-28"), (2023, "2024-03-15"), (2024, "2025-03-14")]

    vakken = [{"jaar": j["jaar"], "vanaf": b["bekend"]["op"], "bekend_soort": "indiening", "gemeld": b["waarde"], "valuta": "USD", "voortgezet": False,
               "waarde": str(Decimal(b["waarde"]) / (2 if b["nu"]["splitsingen"] else 1))} for j in jaren for b in [j["bedragen"]["alle"]]]
    punten = [[dag, koers] for dag, koers in zip(dagen, ("20", "30", "25", "45"))]
    venster = {"begin": punten[1], "eind": punten[3], "verandering": "50"}
    verloop, per = koers_en_winst(vakken, None, punten, {"3": venster, "alles": {**venster, "begin": punten[0]}}, "EUR",
                                  {"USD": dict(zip(dagen, ("1", "1.2", "1", "1.0")))}, {"reden": "geen"})
    assert [(dag, float(w)) for dag, w in verloop["verhoudingen"]] == [("2023-03-28", 12.0), ("2025-03-14", 22.5)]
    assert per["3"]["leeszin"] == {"tekst": "De stijging kwam geheel uit een hogere koers / winst. De winst daalde."}
    assert [float(per["3"][k]["waarde"]) for k in ("winst_in_koersvaluta", "koers_winst")] == [-20.0, 87.5]  # 0,8 × 1,875 = 1,5
    assert "28 maart 2023" in per["alles"]["leeszin"]["reden"]


@pytest.mark.parametrize("volgorde", [1, -1])
def test_een_gemist_verslag_beeindigt_de_oude_winst_op_zijn_eerste_dag(volgorde):
    """De registervolgorde beslist niet, ook niet als maar één pakket ontbreekt. Jaarcijfers van een eerdere versie zonder dag of datumsoort
    laten alleen open wat zij niet bewijzen."""
    gemist = [{"soort": "jaarverslag", "boekjaar": 2024, "eind": "2024-12-31", "bekend_op": dag, "bekend_soort": soort}
              for dag, soort in (("2025-03-31", "publicatie"), ("2025-04-15", "register"))][::volgorde]

    def jaren(verslagen, gemist=(), zonder_winst=(), **_):
        uit = historie.jaarwinsten({"per_aandeel": {"verslagen": verslagen, "zonder_winst": zonder_winst}, "onbereikbaar": gemist}, {}, {"soort": "beurs"}, [], {"lijst": [], "tot": "2026-12-31"})
        return [(v["jaar"], v["vanaf"], v["bekend_soort"], v.get("waarde")) for j in uit for v in _jaarvakken(j, {"datum": "2026-12-31"}, {"soort": "gewoon"})]

    vorig, nieuw = verslag(2023, "2024-04-02", ["8.67"], "ESEF"), verslag(2024, "2025-04-15", ["6.69", "8.67"], "ESEF")
    oud = (2023, "2024-04-02", "register", "8.67")
    assert jaren([vorig], gemist) == [oud, (2024, "2025-03-31", "publicatie", None)]
    assert jaren([vorig, nieuw], gemist[:1] if volgorde > 0 else gemist[1:]) == [
        oud, (2024, "2025-03-31", "publicatie", None), (2024, "2025-04-15", "register", "6.69")]
    del vorig["versies"][0]["bekend_soort"], gemist[0]["bekend_op"]
    assert jaren([vorig], gemist[:1]) == [(2023, "2024-04-02", "bekend", "8.67"), (2024, "2024-12-31", "onbekend", None)]

    # Bij de SEC telt de eerste indiening mee, ook als pas een aanvulling de winst meldt (nagebootst bij Netflix over 2017).
    def feit(nummer, jaar, ingediend, val):
        return {"accn": nummer, "form": "10-K", "filed": ingediend, "start": f"{jaar}-01-01", "end": f"{jaar}-12-31", "val": val}

    winst, netto = ([feit("a", 2016, "2017-01-27", Decimal("0.43")), feit("c", 2017, "2018-02-05", Decimal("1.25"))], [feit("b", 2017, "2018-01-29", 559)])
    feiten = {"EarningsPerShareDiluted": {"units": {"USD/shares": winst[::volgorde]}}, "NetIncomeLoss": {"units": {"USD": netto}}}
    # De lijst met indieningen noemt het verslag over 2018 al, Companyfacts nog niet.
    lijst = bestand({"filings": {"recent": {"accessionNumber": ["d", "q", "z"], "form": ["10-K", "10-Q", "10-K/A"], "filingDate": ["2019-01-29", "2019-04-18", "2019-08-09"],
                                            # Genuine Parts: een aanvulling met de indieningsdag als periode zegt niets over het lopende boekjaar.
                                            "reportDate": ["2018-12-31", "2019-03-31", "2019-08-09"], "isXBRL": [1, 1, 0],
                                            "primaryDocument": [""] * 3, "isInlineXBRL": [0] * 3}}})
    aandeel = per_aandeel.sec(feiten, {"us-gaap": feiten}, {"SEC-indieningen": lijst}, Bron())
    verwacht = [(2016, "2017-01-27", "indiening", "0.43"), (2017, "2018-01-29", "indiening", None), (2017, "2018-02-05", "indiening", "1.25"),
                (2018, "2019-01-29", "indiening", None)]
    assert jaren(**aandeel) == verwacht

    # Kent alleen een andere levering het nieuwe verslag, dan telt dat toch: een verversing die de gekozen levering niet verdringt, of een
    # eerdere levering waarna de lijst met indieningen ontbrak en Companyfacts achterliep.
    def reeks(uur, zonder_winst):
        return {"publicatiekeuze": normalisatie.PUBLICATIEKEUZE, "bevestigd": True, "opgehaald_op": NU.replace(hour=uur).isoformat(),
                "per_aandeel": {"verslagen": aandeel["verslagen"], "zonder_winst": zonder_winst}}

    for uur in (1, 3):
        gekozen = normalisatie.prijsreeks({1: reeks(uur, []), 2: reeks(2, aandeel["zonder_winst"])}, 1)
        assert jaren(**gekozen["per_aandeel"]) == verwacht
        assert _herkomst(gekozen, {"notering": {}}, 1) != _herkomst(reeks(uur, []), {"notering": {}}, 1)


_OMRUIL = "On January 29, 2022, one line of shares was established through assimilation of each A share and each B share into one ordinary share."


@pytest.mark.parametrize("anders, vanaf, reden", [
    ({}, "2005-07-20", None),
    # Atos: 10.000 aandelen werden er één.
    ({"later": "311.72", "eerder": "0.031"}, "2022-01-31", "winst"),
    ({"later": "0.01", "eerder": "0.01"}, "2022-01-31", "afronding"),
    # ASML 2012: gelijke winst per aandeel, maar 100 aandelen werden er 77.
    ({"splitsing": {"datum": "2022-02-02", "nieuw": "77", "oud": "100"}}, "2022-01-31", "splitsing"),
    ({"zin": "On January 29, 2022, each A share and each B share were converted into one ordinary share and €9.18 in cash."}, "2022-01-31", "onbevestigd"),
    # Van B staat dan niet vast wat er gebeurde.
    ({"zin": "On January 29, 2022, each A share was converted into one ordinary share."}, "2022-01-31", "koppeling"),
    # Een latere registerdag alleen bewijst niet dat de jaarrekening de wissel kon verwerken.
    ({"goedgekeurd": None}, "2022-01-31", "geen_verslag"),
    ({"bekend": "2022-02-10"}, "2022-01-31", "geen_verslag"),
    ({"zin": _OMRUIL.replace("one line", "following a capital repayment, one line")}, "2022-01-31", "onbevestigd"),
    ({"soort": "gewoon"}, "2022-01-31", "per_soort"),
    # Wat onvolledig of onbruikbaar is, blijft twijfel: het gelijke bedrag over 2019 maakt die niet goed.
    ({"start": None}, "2022-01-31", "handelsdagen"),
    ({"later": None, "2019": "1.95"}, "2022-01-31", "tegenstrijdig"),
    ({"later": "0", "2019": "1.95"}, "2022-01-31", "winst"),
    ({"zin": "On January 29, 2022, the plan to convert each A share and each B share into one ordinary share was cancelled."}, "2022-01-31", "onbevestigd"),
    ({"zin": "On January 29, 2022, each A share and each B share was converted into one ordinary share at the option of the holder."}, "2022-01-31", "onbevestigd"),
    ({"zin": "On January 29, 2022, each A share and each C share was converted into one ordinary share."}, "2022-01-31", "koppeling"),
    ({"namen": ("", "")}, "2022-01-31", "koppeling"),
    # Alleen B vervalt en de zin gaat over A: de A van de rechtsvorm bewijst geen soort.
    ({"namen": (None, "EXAMPLE CLASS B SA"), "zin": "On January 29, 2022, each A share was converted into one ordinary share."}, "2022-01-31", "koppeling"),
    # Andere handelsplaatsen wijzen de ontbrekende regel aan en bewijzen niets over deze beurs; de verslagen leggen de grens wel uit.
    ({"mic": "XPAR"}, "2022-01-31", "handelsdagen"),
    ({"mic": "XPAR", "later": "311.72", "eerder": "0.031"}, "2022-01-31", "winst"),
])
def test_de_koers_loopt_alleen_door_over_een_bewezen_omruil_van_een_op_een(anders, vanaf, reden):
    def verslag(jaar, bedrag, **extra):
        return {"boekjaar": jaar, "eind": f"{jaar}-12-31", "versies": [{
            "referentie": str(jaar), "soort": "ESEF", "bekend_soort": "register", "valuta": "USD", "voortgezet": False,
            "jaren": [{"jaar": j, "eind": f"{j}-12-31", "bedragen": {anders.get("soort", "alle"): {"waarde": w, "feit": {}}}}
                      for j, w in ((2020, bedrag), (2019, anders.get("2019"))) if j == 2020 or w], **extra}]}

    verslagen = [verslag(2020, anders.get("eerder", "-2.78"), bekend_op=anders.get("bekend", "2021-03-11")),
                 verslag(2021, anders.get("later", "-2.78"), bekend_op="2022-03-15", goedgekeurd=anders.get("goedgekeurd", "2022-03-09"),
                         een_op_een=jaarverslag._een_op_een(anders.get("zin", _OMRUIL)))]
    namen = anders.get("namen", ("ROYAL DUTCH SHELLA", "ROYAL DUTCH SHELLB"))
    regels = [Handel("GB00B03MLX29", "XAMS", "gewoon", date(2018, 1, 2) if "start" in anders else date(2005, 7, 20), date(2022, 1, 28), namen[0]),
              Handel("GB00B03MM408", "XAMS", "gewoon", anders.get("start", date(2005, 7, 20)), date(2022, 1, 28), namen[1])]
    regels = [r._replace(mic=anders.get("mic", r.mic)) for r in regels if r.naam is not None]
    regels.append(Handel(ISIN, "XAMS", "gewoon", date(2022, 1, 31), None))
    splitsingen = {"vanaf": "1900-01-01", "tot": "2026-12-22", "lijst": [s] if (s := anders.get("splitsing")) else []}
    uit = wissel.begin(koersreeks.begin(regels, ISIN, "AS"), regels, ISIN, "AS", {"verslagen": verslagen}, splitsingen)
    assert (uit["vanaf"], uit.get("wissel", {}).get("reden", {}).get("soort")) == (vanaf, reden)
    # Analyse legt elke reden uit, ook zonder winst om te vergelijken.
    assert not reden or "kreeg het aandeel een nieuwe ISIN" in grens({"soort": "beurs", "vanaf": vanaf}, {**uit, "bron": "ESMA FIRDS"}, "EODHD")
