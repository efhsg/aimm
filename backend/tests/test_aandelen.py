import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import psycopg
import pytest

from aimm.noteringen import normaliseer
from aimm.opslag import Aandelen


def test_een_aandeel_met_twee_noteringen():
    groep, = normaliseer(b"""[
        {"ISIN":"NL0011794037","Name":"Voorbeeld","Code":"0VBD","Exchange":"LSE","Currency":"GBX"},
        {"ISIN":"NL0011794037","Name":"Voorbeeld","Code":"VBD","Exchange":"AS","Currency":"EUR","isPrimary":true}
    ]""")
    keuzes = [t.notering for t in groep.treffers if not t.ontbreekt]
    assert {(n.code, n.valuta) for n in keuzes} == {("VBD.AS", "EUR"), ("0VBD.LSE", "GBX")}

    url = os.getenv("AIMM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Voor gelijktijdige opslag is AIMM_TEST_DATABASE_URL nodig")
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
