"""In de eigen worktree met draaiende db:
docker compose run --rm --no-deps api sh -c 'AIMM_TEST_DATABASE_URL="$DATABASE_URL" .venv/bin/pytest tests/test_aandelen.py'
"""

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
        {"ISIN":"NL0000000001","Name":"Voorbeeld","Code":"0VBD","Exchange":"LSE","Currency":"GBX"},
        {"ISIN":"NL0000000001","Name":"Voorbeeld","Code":"VBD","Exchange":"AS","Currency":"EUR","isPrimary":true}
    ]""")
    keuzes = [t.notering for t in groep.treffers if not t.ontbreekt]
    assert [(n.code, n.valuta) for n in keuzes] == [("VBD.AS", "EUR"), ("0VBD.LSE", "GBX")]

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
