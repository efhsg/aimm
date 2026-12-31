import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import psycopg

from aimm.noteringen import normaliseer
from aimm.opslag import Aandelen


def test_een_aandeel_met_twee_noteringen():
    groep, = normaliseer(b"""[
        {"ISIN":"NL0011794037","Name":"Voorbeeld","Code":"0VBD","Exchange":"LSE","Currency":"GBX"},
        {"ISIN":"NL0011794037","Name":"Voorbeeld","Code":"VBD","Exchange":"AS","Currency":"EUR","isPrimary":true}
    ]""")
    keuzes = [t.notering for t in groep.treffers if not t.ontbreekt]
    assert {(n.code, n.valuta) for n in keuzes} == {("VBD.AS", "EUR"), ("0VBD.LSE", "GBX")}

    url = os.environ["AIMM_TEST_DATABASE_URL"]
    schema = "proef_" + uuid4().hex
    start = Barrier(2)

    def toevoeging(n):
        with psycopg.connect(url, options=f"-c search_path={schema}") as db:
            start.wait(timeout=10)
            return Aandelen(db).voeg_toe(n)

    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"CREATE SCHEMA {schema}")
        try:
            db.execute(f"SET search_path TO {schema}")
            opslag = Aandelen(db)
            opslag.initialiseer()
            with ThreadPoolExecutor(2) as pool:
                resultaten = list(pool.map(toevoeging, keuzes))
            assert sorted(nieuw for _, nieuw in resultaten) == [False, True]
            winnaar = next(i for i, (_, nieuw) in enumerate(resultaten) if nieuw)
            eerste, = opslag.lijst()
            assert eerste == resultaten[0][0] == resultaten[1][0]
            assert eerste["code"] == keuzes[winnaar].code
            andere = keuzes[1 - winnaar]
            opslag.wijzig(eerste["id"], andere)
            laatste, = opslag.lijst()
            assert laatste["id"] == eerste["id"]
            assert laatste["isin"] == groep.isin
            assert (laatste["code"], laatste["valuta"]) == (andere.code, andere.valuta)
        finally:
            db.execute(f"DROP SCHEMA {schema} CASCADE")


def test_ontbrekend_isin_alleen_na_bewijs(monkeypatch):
    import json
    from datetime import UTC, datetime

    from aimm import app
    from aimm.ophalen.web import Antwoord

    isin, nu = "US6541061031", datetime.now(UTC)
    rijen = [{"ISIN": None, "Name": "Nike", "Code": code, "Exchange": beurs, "Currency": "USD"}
             for code, beurs in (("NKE", "US"), ("NKE", "BA"), ("NKE", "F"), ("NKE", "STU"))]
    monkeypatch.setattr(app, "zoek_noteringen", lambda *_: Antwoord(nu, json.dumps(rijen).encode()))

    monkeypatch.setattr(app, "zoek_cusips", lambda: [])
    monkeypatch.setattr(app, "zoek_kenmerken", lambda code: Antwoord(nu, b'{"data": []}'))

    def kiesbaar(tekst, koppeling):
        monkeypatch.setattr(app, "zoek_koppeling", lambda gevraagd: Antwoord(nu, koppeling))
        groepen = app.zoek(tekst=tekst, id=None, beurs=None)
        assert all(g["isin"] or g["uitleg"] for g in groepen)
        return [(o["notering"]["ticker"], o["notering"]["beurs"], o["notering"]["isin"])
                for g in groepen for o in g["opties"] if o["bewijs"]]

    # Frankfurt ontbreekt in de koppeling, Stuttgart is strijdig en Buenos Aires is een certificaat.
    bewijs = json.dumps({"data": [{"symbol": "NKE.US", "isin": None}, {"symbol": "NKE.BA", "isin": None},
                                  {"symbol": "NKE.STU", "isin": "CA65410W1068"}]}).encode()
    assert kiesbaar(isin, bewijs) == [("NKE", "US", isin)]
    assert kiesbaar("NKE", bewijs) == kiesbaar(isin[:-1], bewijs) == []
    assert kiesbaar(isin, None) == kiesbaar(isin, b'{"data": []}') == kiesbaar(isin, b"[]") == []

    # Noemt het zoeken bij dezelfde notering ook een ander ISIN, dan is geen van beide te kiezen.
    ander = "US3724601055"
    rijen.append({**rijen[0], "ISIN": ander})
    assert kiesbaar(isin, bewijs) == kiesbaar(isin, None) == kiesbaar("NKE", bewijs) == []
    # Ook als alleen ID Mapping het zoeken tegenspreekt.
    del rijen[0]
    assert kiesbaar(isin, bewijs) == []
    # Een afgekort ISIN of een fout controlecijfer uit de bron is geen ISIN.
    for ongeldig in (isin[:-3] + isin[-1], isin[:-1], isin[:-1] + "2"):
        rijen[-1]["ISIN"] = ongeldig
        for tekst in ("NKE", ongeldig, isin):
            assert kiesbaar(tekst, bewijs) == kiesbaar(tekst, None) == []


def test_isin_bij_zoeken_op_naam_houdt_klassen_gescheiden(monkeypatch):
    import json
    from datetime import UTC, datetime
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile

    from aimm import app
    from aimm.noteringen import isins_uit_cusips
    from aimm.ophalen.web import Antwoord

    c, a, nu = "US02079K1079", "US02079K3059", datetime.now(UTC)
    rijen = [{"ISIN": None, "Name": "Alphabet", "Code": code, "Exchange": "US", "Currency": "USD"} for code in ("GOOG", "GOOGL")]
    monkeypatch.setattr(app, "zoek_noteringen", lambda *_: Antwoord(nu, json.dumps(rijen).encode()))

    def sec(*regels):
        bestand = BytesIO()
        with ZipFile(bestand, "w", ZIP_DEFLATED) as pakket:
            pakket.writestr("cnsfails", "\n".join(["SETTLEMENT DATE|CUSIP|SYMBOL", *(f"20261130|{r}" for r in regels)]))
        return bestand.getvalue()

    lei = {}
    monkeypatch.setattr(app, "zoek_kenmerken", lambda code: Antwoord(nu, json.dumps({"data": [{"symbol": code, **lei}]}).encode()))
    monkeypatch.setattr(app, "zoek_isins", lambda leis: Antwoord(nu, json.dumps(
        {"facet_counts": {"facet_fields": {"isin": [c.lower(), 9, a.lower(), 9]}}}).encode()))

    def kiesbaar(bestanden, koppelingen):
        def zoek_cusips():
            for bestand in bestanden:
                if bestand is None:
                    raise ValueError("SEC niet bereikbaar")
                yield bestand
        monkeypatch.setattr(app, "zoek_cusips", zoek_cusips)
        monkeypatch.setattr(app, "zoek_koppeling", lambda isin: Antwoord(nu, None if koppelingen.get(isin) is None else json.dumps(
            {"data": [{"symbol": s} for s in koppelingen[isin]]}).encode()))
        groepen = app.zoek(tekst="GOOG", id=None, beurs="US")
        assert all(g["isin"] or g["uitleg"] for g in groepen)
        return {o["notering"]["ticker"]: o["notering"]["isin"] for g in groepen for o in g["opties"] if o["bewijs"]}

    beide, eigen = [sec("02079K107|GOOG", "02079K305|GOOGL")], {c: ["GOOG.US"], a: ["GOOGL.US"]}
    assert kiesbaar(beide, eigen) == {"GOOG": c, "GOOGL": a}
    # Valt het bewijs voor één klasse weg, bij EODHD of bij de SEC, dan blijft alleen die dicht.
    assert kiesbaar(beide, {**eigen, c: None}) == kiesbaar(beide, {**eigen, c: []}) == {"GOOGL": a}
    assert kiesbaar([sec("02079K305|GOOGL")], eigen) == kiesbaar([sec("02079K107|GOOG", "02079K305|GOOG", "02079K305|GOOGL")], eigen) == {"GOOGL": a}
    # Koppelt EODHD een klasse aan het ISIN van de andere, dan spreken de bronnen elkaar tegen.
    assert kiesbaar(beide, {c: [], a: ["GOOG.US", "GOOGL.US"]}) == {"GOOGL": a}
    # Een onbereikbaar of beschadigd bestand laat staan wat een nieuwer bestand al noemde.
    beschadigd = bytearray(beide[0])
    beschadigd[30 + len("cnsfails")] = 0xFF
    for stuk in (None, b"geen zip", bytes(beschadigd)):
        assert kiesbaar([stuk], eigen) == {}
        assert kiesbaar([sec("02079K305|GOOGL"), stuk], eigen) == {"GOOGL": a}
    # Welk bit ook beschadigd is, het lezen breekt niet af.
    for bit in range(len(beide[0]) * 8):
        stuk = bytearray(beide[0])
        stuk[bit // 8] ^= 1 << bit % 8
        assert isins_uit_cusips([sec("02079K305|GOOGL"), bytes(stuk)], {"GOOG.US", "GOOGL.US"})[0]["GOOGL.US"] == a
    # Zonder SEC geeft FIRDS beide ISIN's van de onderneming. EODHD wijst elke notering haar eigen klasse toe.
    lei["lei"] = "5493006MHB84DD0ZWV18"
    assert kiesbaar([None], eigen) == kiesbaar([bytes(beschadigd)], eigen) == {"GOOG": c, "GOOGL": a}
    assert kiesbaar([None], {**eigen, c: None}) == {"GOOGL": a}
    assert kiesbaar([None], {**eigen, c: ["GOOG.US", "GOOGL.US"]}) == {"GOOG": c}
    # Een afwijkend ISIN bij de vraag op noteringscode is ook tegenspraak.
    lei["isin"] = c
    assert kiesbaar([None], eigen) == {"GOOG": c}
