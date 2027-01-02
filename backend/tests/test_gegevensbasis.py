import json
import os
import re
from collections import Counter
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import psycopg

from aimm import analyse, app, normalisatie
from aimm.app import melding, opmerking
from aimm.brondata import Bronbestand, Levering
from aimm.normalisatie import PUBLICATIEKEUZE, gegevensbasis, voorbehoud
from aimm.noteringen import Notering
from aimm.opslag import Aandelen, Beslissingen, Bronfout, Jaarcijfers, Ophaalacties, Waarderingen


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
    """Toets wat herstel vraagt: soort fout, bron, bestand, verzoek en publicatie. De zinsbouw is vrij."""
    def woorden(tekst):
        return Counter(re.findall(r"\w+", tekst.casefold()))

    VERZOEK = "bevestig", "nl0011540547", "abn.as"

    def herstelplekken(tekst):
        """Elk bestand met de levering en wat het verzoek van de bevestiging aanwijst. De plek mag voor of na haar bestanden
        staan: ervoor telt de laatst genoemde levering, erna de eerste."""
        delen = re.split(r"\b([a-f]{12})\b", tekst.casefold())

        def lees(delen, welke):
            plek, uit = None, []
            for i, deel in enumerate(delen):
                if i % 2:
                    uit.append((deel[0], plek))
                elif nummers := re.findall(r"levering\D{0,9}\b(\d+)\b", deel):
                    plek = nummers[welke], *(w for w in VERZOEK if w in deel)
            return Counter(uit)
        return lees(delen, -1), lees(delen[::-1], 0)

    def tijd(uur):
        return uur and datetime(2026, 12, 1, uur, tzinfo=UTC)

    def nu(tijden, onleesbaar=None, gebreken=None, onbereikbaar=()):
        """Levering 1 is gekozen en volledig; elke andere heeft alleen een ophaaltijd. De oude opvraag begon om 3 uur."""
        opslag = SimpleNamespace(gebreken=lambda id: (gebreken or {}).get(id, []), opgehaald_op=lambda id: tijd(tijden[id]))
        reeksen = {id: None for id in tijden} | {1: {**reeks(1), "onbereikbaar": onbereikbaar}}
        return melding(opslag, reeksen, 1, "Oude fout", tijd(3), onleesbaar), opmerking(opslag, reeksen, 1, onleesbaar)

    def dicht(plek, bron, digest):
        return Bronfout(plek, PermissionError(13, "Permission denied"), digest * 64, bron)

    # Alleen een aantoonbaar latere levering laat de opvraagfout vervallen, ook als zij nog geen reeks heeft.
    hoofd = dicht("levering 2", "GLEIF", "a")
    for uur, vervallen in ((2, False), (3, False), (None, False), (4, True)):
        tekst, _ = nu({1: 1, 2: uur}, {2: hoofd})
        assert ("Oude fout" not in tekst) == vervallen and "toegang" in woorden(tekst)
    # Het voorbehoud bij de getoonde cijfers blijft naast de opvraagfout en de leesfout staan.
    tekst, _ = nu({1: 1, 2: 2}, {2: hoofd}, onbereikbaar=[{"soort": "jaarverslag", "boekjaar": 2025, "landen": ["GB"]}])
    assert "Oude fout" in tekst and {"2025", "gb", "2", "gleif", "a" * 12, "toegang"} <= woorden(tekst).keys()
    # Een leesfout bij alleen een oudere levering maakt volledige cijfers niet mislukt.
    tekst, naast = nu({1: 4, 2: 2}, {2: hoofd})
    assert tekst is None and "toegang" in woorden(naast)
    # Lezen stopt bij de eerste fout; de controle vindt de rest. Hetzelfde GLEIF-bestand is op twee plekken onbereikbaar.
    verzoek = "bevestiging NL0011540547 ABN.AS van levering 2"
    gebreken = [hoofd, *(dicht("levering 2", f"verslag-{d}", d) for d in "cde"), dicht(verzoek, "EODHD", "b"), dicht(verzoek, "GLEIF", "a")]
    verwacht = Counter([(d, ("2",)) for d in "acde"] + [(d, ("2", *VERZOEK)) for d in "ab"])
    beschadigd = Bronfout("levering 2", ValueError("Beschadigd bronbestand."), "f" * 64, "rapport.zip")
    for eerste, extra in ((hoofd, []), (beschadigd, [("f", ("2",))])):
        tekst, _ = nu({1: 1, 2: 4}, {2: eerste}, {2: gebreken})
        assert verwacht + Counter(extra) in herstelplekken(tekst)
        aantal = woorden(tekst)
        assert [aantal[w] for w in ("gleif", "eodhd", "verslag")] == [2, 1, 3]
        assert "toegang" in aantal
    # Als enige fout bij de gekozen levering noemt alleen de regel zelf de levering; geen andere kop kan dat verhullen.
    _, naast = nu({1: 1}, gebreken={1: [Bronfout("levering 1", ValueError("Beschadigd bronbestand."), "f" * 64, "rapport.zip")]})
    assert Counter([("f", ("1",))]) in herstelplekken(naast) and {"rapport", "beschadigd"} <= woorden(naast).keys()
    # Twee verslagen over hetzelfde boekjaar zijn twee publicaties.
    brits, nederlands = ({"soort": "jaarverslag", "boekjaar": 2021, "landen": [land]} for land in ("GB", "NL"))
    reeksen = {1: {**reeks(1), "onbereikbaar": [brits]}, 2: {**reeks(2), "onbereikbaar": [brits, nederlands]}}
    assert {"gb", "nl"} <= woorden(voorbehoud(reeksen, 1)).keys()
    # Een keuze die door een opslagfout nog openstaat, is geen afkeuring van de nieuwste levering, ook niet bij gelijke ophaaltijd.
    assert voorbehoud({1: reeks(1), 2: reeks(2), 3: reeks(2)}, 1) is None


def test_een_leesfout_heet_alleen_zonder_gevolg_als_prijs_geen_bewijs_mist():
    def met(uur, *bekend, **anders):
        return {**reeks(uur, **anders), "per_aandeel": {"zonder_winst": [{"boekjaar": j, "bekend_op": f"{j + 1}-01-23"} for j in bekend]}}

    oud = {"versie": PUBLICATIEKEUZE - 1}
    for reeksen, onleesbaar, raakt in (
            ({1: met(1, 2024, 2025, **oud), 2: met(2, 2024)}, {1}, True),
            ({1: met(1, 2024, **oud), 2: met(2, 2024)}, {1}, False),
            ({1: None, 2: met(2, 2024)}, {1}, True),
            # Een reeks van een versie die minder bewijs vastlegde, toont niet dat er geen is.
            ({1: met(1, 2024, versie=normalisatie.BEWIJS_SINDS - 1), 2: met(2, 2024)}, {1}, True),
            ({0: {**met(0, versie=1), "per_aandeel": {"tussentijds": {}}}, 1: met(1, 2024, **oud), 2: met(2, 2024)}, {1}, True),
            # Een andere leesbare levering bewijst hetzelfde.
            ({0: met(0, 2025), 1: met(1, 2025, **oud), 2: met(2, 2024)}, {1}, False),
            # Een onleesbare gekozen reeks krijgt ook uit leesbare leveringen geen aanvulling.
            ({1: met(1, 2024, 2025), 2: met(2, 2024, **oud)}, {2}, True)):
        assert normalisatie.raakt_prijs(reeksen, 2, onleesbaar) == raakt


def test_alleen_een_bewezen_gelijke_uitkomst_wordt_overgenomen(monkeypatch):
    toen, nu = datetime(2026, 12, 20, tzinfo=UTC), datetime(2026, 12, 27, tzinfo=UTC)

    def levering(dag, aantal, winst, *indieningen):
        velden = ("accessionNumber", "form", "filingDate", "reportDate", "isXBRL", "primaryDocument", "isInlineXBRL")
        rijen = [("10-k", "10-K", "2026-02-01", "2025-12-31", 1, "", 0), *indieningen]
        feit = {"accn": "10-q", "form": "10-Q", "filed": "2026-08-01", "end": "2026-06-30", "val": winst}
        inhoud = {"EODHD": {"General": {"ISIN": "US0000000001", "CIK": 1, "GicGroup": "Energy"}},
                  "AFM": {"vindplaats": "", "gezocht": ["US0000000001"], "vermeldingen": [f"<vermelding><datumontstaanmelding>12/01/2026 00:00:00</datumontstaanmelding><NieuweMeldingen><Melding><ISIN>US0000000001</ISIN>"
                                                             f"<AantalGeplaatst>{aantal}</AantalGeplaatst></Melding></NieuweMeldingen></vermelding>"]},
                  "SEC": {"cik": 1, "facts": {"us-gaap": {"EarningsPerShareDiluted": {"units": {"USD/shares": [feit]}}}}},
                  "SEC-indieningen": {"filings": {"recent": dict(zip(velden, zip(*rijen)))}}}
        return Levering("CIK:1", "US0000000001", "A.US", {naam: Bronbestand(dag, json.dumps(i).encode()) for naam, i in inhoud.items()})

    def verwerk(bestanden, *_):
        verwerkt.append(bestanden)
        aandeel = {"verslagen": [{"eind": "2025-12-31", "versies": [{"referentie": "10-k"}]}], "tussentijds": {"stand": "geen", "gezocht_op": toen.isoformat()}}
        aandeel["aantal"] = normalisatie.per_aandeel.actueel_aantal({"bron": "AFM"}, bestanden)
        return {"model": "onderneming", "bron": "SEC", "jaren": [{}], "reden": None, "opgehaald_op": toen.isoformat(), "per_aandeel": aandeel}

    verwerkt = []
    monkeypatch.setattr(normalisatie, "_normaliseer", verwerk)
    eerder = normalisatie.normaliseer(levering(toen, 100, 1))
    over = normalisatie.normaliseer(levering(nu, 90, 1, ("4", "4", "2026-12-22", "", 0, "", 0)), [eerder])
    assert len(verwerkt) == 1
    # Het aantal en de datums komen altijd uit de nieuwe levering.
    assert over["per_aandeel"]["aantal"]["meldingen"][0]["soorten"][0]["waarde"] == "90"
    assert {over["opgehaald_op"], over["per_aandeel"]["aantal"]["opgehaald_op"], over["per_aandeel"]["tussentijds"]["gezocht_op"]} == {nu.isoformat()}
    # Een gewijzigd cijferbericht en een 10-Q die alleen de lijst noemt, vragen volledige verwerking.
    for nieuw in (levering(nu, 90, 2), levering(nu, 90, 1, ("10-q2", "10-Q", "2026-11-01", "2026-09-30", 1, "", 0))):
        verwerkt.clear()
        normalisatie.normaliseer(nieuw, [eerder])
        assert len(verwerkt) == 1


def test_een_aanvulling_die_alleen_bij_de_sec_staat_telt_ook_bij_jaarcijfers_uit_esef(monkeypatch):
    lei, dag = "0" * 20, datetime(2026, 12, 27, tzinfo=UTC)

    def verwerk(*indieningen, bewezen=True, naam="Proef"):
        velden = ("accessionNumber", "form", "filingDate", "reportDate", "isXBRL", "primaryDocument", "isInlineXBRL")
        rijen = [("20-f", "20-F", "2026-03-01", "2025-12-31", 1, "", 0), *indieningen]
        inhoud = {"EODHD": {"General": {"ISIN": "NL0000000001", "Name": "Proef", "GicGroup": "Energy"}},
                  "GLEIF": {"data": [{"id": lei, "attributes": {"lei": lei}}]},
                  "ESEF-register": {"data": [{"attributes": {"period_end": "2025-12-31", "date_added": "2026-03-01", "json_url": "/a.json"}}]},
                  "/a.json": {}, "SEC-namen": {"0": {"cik_str": 1, "ticker": "P", "title": naam}},
                  "SEC-indieningen 1": {"filings": {"recent": dict(zip(velden, zip(*rijen)))}}}
        aandeel = {"voor_esef": {"verslagen": [], "bekend": [{"referentie": "20-f"}] if bewezen else []}}
        monkeypatch.setattr(normalisatie, "_normaliseer", lambda *_: {"model": "onderneming", "jaren": [{}], "reden": None, "opgehaald_op": dag.isoformat(), "per_aandeel": aandeel})
        return normalisatie.normaliseer(Levering(f"LEI:{lei}", "NL0000000001", "P.AS", {
            naam: Bronbestand(dag, json.dumps(i).encode()) for naam, i in inhoud.items()}))

    aanvulling = ("20-f/a", "20-F/A", "2026-07-02", "2025-12-31", 0, "", 0)
    kwartaal = ("6-k", "6-K", "2026-08-01", "2026-06-30", 1, "", 0)
    def bericht(*reeksen):
        return normalisatie.verslagbericht(dict(enumerate(reeksen)), len(reeksen) - 2, len(reeksen) - 1, True)

    assert bericht(verwerk(), verwerk(kwartaal)) == "Geen nieuw of gewijzigd jaarverslag."
    assert bericht(verwerk(), verwerk(aanvulling)) == "Nieuw of gewijzigd jaarverslag verwerkt."
    # Een naam bewijst de onderneming niet.
    assert "niet bewezen" in bericht(verwerk(bewezen=False), verwerk(aanvulling, bewezen=False))
    # Een bewezen SEC-bron die door een andere naam verdwijnt, blijft gemist, ook bij elke volgende verversing.
    kwijt = verwerk(aanvulling, bewezen=False, naam="Anders")
    assert "niet terug" in bericht(verwerk(), kwijt) and "niet terug" in bericht(verwerk(), kwijt, kwijt)


def test_een_opslagfout_houdt_de_vorige_analyse_met_waarschuwing_en_mengt_geen_versies(monkeypatch):
    """Anders toont Prijs zonder enig teken cijfers uit een andere verwerking dan Verdienkracht, of lijkt een oude stand actueel."""
    url, schema = os.environ["AIMM_TEST_DATABASE_URL"], "proef_" + uuid4().hex

    def normaliseer(*_):
        return json.loads(json.dumps(reeks(1, reden="Proef", versie=normalisatie.PUBLICATIEKEUZE), default=str))

    def onleesbaar(*_):
        raise Bronfout("Proef", "niet te lezen")

    def stand():
        with app.verbinding() as db:
            gelezen, basis = app._opgeslagen_verdienkracht(db, id, "A.US"), app._prijsbasis(db, id)[0]
        return gelezen["analyse"] and gelezen["analyse"]["publicatiekeuze"], bool(gelezen["fout"]), basis and basis["publicatiekeuze"]

    def open_met(fout=None):
        with monkeypatch.context() as m:
            if fout:
                m.setattr(Jaarcijfers, fout, lambda self, *a: self.db.execute("SELECT 1 / 0"))
            geopend = app.open_verdienkracht(id, "A.US")
        assert (geopend["status"], bool(geopend["fout"])) == (("mislukt", True) if fout else ("gereed", False))
        return stand()

    monkeypatch.setattr(app, "verbinding", lambda: psycopg.connect(url, options=f"-c search_path={schema}"))
    monkeypatch.setattr(normalisatie, "normaliseer", normaliseer)
    monkeypatch.setattr(Jaarcijfers, "levering", lambda *_: None)
    monkeypatch.setattr(Jaarcijfers, "gebreken", lambda *_: [])
    with psycopg.connect(url, autocommit=True) as beheer:
        beheer.execute(f"CREATE SCHEMA {schema}")
        try:
            with app.verbinding() as db:
                for tabel in (Aandelen(db), Waarderingen(db), Beslissingen(db), Ophaalacties(db)):
                    tabel.initialiseer()
                id = Aandelen(db).voeg_toe(Notering("US0000000001", "Proef", "A", "US", "USD"))[0]["id"]
                opslag = Jaarcijfers(db)
                opslag.vergrendel("CIK:1")
                opslag.koppel(id, "CIK:1", opslag.nieuwe_levering("CIK:1", "US0000000001", "A.US"))
            nu = PUBLICATIEKEUZE
            assert open_met("bewaar_reeks") == (None, True, None)        # de eerste verwerking: geen bronvraag, wel de reden
            assert open_met() == (nu, False, nu)
            monkeypatch.setattr(normalisatie, "PUBLICATIEKEUZE", nu + 1)
            assert open_met("bewaar_reeks") == (nu, True, nu)
            with monkeypatch.context() as m:                             # een leesfout slaat het mislukte werk over
                m.setattr(Jaarcijfers, "levering", onleesbaar)
                app.open_verdienkracht(id, "A.US")
            assert stand() == (nu, True, nu)                             # weer leesbaar, nog niet verwerkt
            with app.verbinding() as db:                                 # een opvraag die nog loopt, herstelt niets
                Ophaalacties(db).begin(id, "A.US")
                assert app._opgeslagen_verdienkracht(db, id, "A.US")["fout"]
                db.rollback()
            assert open_met("bewaar_uitkomst") == (nu, True, None)       # de jaarcijfers lopen voor op de analyse
            assert open_met() == (nu + 1, False, nu + 1)
            monkeypatch.setattr(analyse, "ANALYSEVERSIE", analyse.ANALYSEVERSIE + 1)
            monkeypatch.setitem(analyse._LEESBAAR_VANAF, "prijs", analyse.ANALYSEVERSIE)
            assert open_met("bewaar_uitkomst") == (nu + 1, True, nu + 1)  # een nieuwe vorm van Prijs laat Verdienkracht en haar jaarcijfers gelden
            monkeypatch.setitem(analyse._LEESBAAR_VANAF, "verdienkracht", analyse.ANALYSEVERSIE)
            assert open_met("bewaar_uitkomst") == (None, True, None)     # een analyse van vóór de leesbaarheidsgrens
        finally:
            beheer.execute(f"DROP SCHEMA {schema} CASCADE")
