"""Eén CIK hoort bij één LEI, ook volgens leveringen van vóór de vastlegging van overgangen.

Strijdig bewijs trekt nooit de aandelen van een andere onderneming mee. Een notering met alleen de
bevestigde CIK volgt de LEI, en een onbruikbare nieuwe levering verdringt de bruikbare reeks niet.
"""

import json
import os
from datetime import UTC, datetime
from uuid import uuid4

import psycopg
import pytest

from aimm.brondata import Bronbestand
from aimm.normalisatie import PUBLICATIEKEUZE, bevestigde_koppeling, gegevensbasis, identiteit
from aimm.noteringen import Notering
from aimm.opslag import Aandelen, Jaarcijfers

LEI = "0" * 19 + "1"
A, B = ("US0000000001", "A.US"), ("GB0000000002", "B.LSE")


def bestanden(cik, code, lei=None):
    """Zonder ISIN bij EODHD: de hoofdticker bevestigt de notering en FIRDS geeft de LEI bij het ISIN."""
    def bron(inhoud):
        return Bronbestand(datetime(2026, 12, 21, tzinfo=UTC), json.dumps(inhoud).encode())
    eodhd = {"EODHD": bron({"General": {"CIK": cik, "PrimaryTicker": code, "Code": code.split(".")[0],
                                         "GicGroup": "Energy", "GicSector": "Energy"}})}
    return eodhd if not lei else {**eodhd, "GLEIF": bron({"data": []}), "FIRDS": bron(
        {"response": {"numFound": 1, "docs": [{"isin": B[0], "lei": lei}]}})}


def reeks(uur, bruikbaar):
    return {"model": "onderneming", "jaren": [{"jaar": 2025}] if bruikbaar else [], "bevestigd": True,
            "reden": None if bruikbaar else "Geen bruikbare jaarcijfers.", "publicatiekeuze": PUBLICATIEKEUZE,
            "opgehaald_op": datetime(2026, 12, 21, uur, tzinfo=UTC).isoformat()}


def test_eerder_bewijs_beslist_over_elke_nieuwe_koppeling(tmp_path, monkeypatch):
    url = os.getenv("AIMM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Voor de opslag van een overgang is AIMM_TEST_DATABASE_URL nodig")
    from aimm.app import Verdienkracht  # vraagt de instellingen van de API, die er zonder database niet zijn

    for map_ in ("bronnen", "selecties"):
        (tmp_path / map_).mkdir()
    monkeypatch.setattr("aimm.opslag.BRONCACHE", tmp_path)
    monkeypatch.delenv("AIMM_EIGEN_OPSLAG", raising=False)
    schema = "proef_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"CREATE SCHEMA {schema}")
        try:
            db.execute(f"SET search_path TO {schema}")
            Aandelen(db).initialiseer()
            a, b, c = (Aandelen(db).voeg_toe(Notering(isin, "Proef", isin[:4], "US", "USD"))[0]["id"]
                       for isin in (A[0], B[0], "US0000000003"))
            opslag = Jaarcijfers(db)

            def levering(sleutel, uur, bruikbaar, bronnen, verzoek, aandeel):
                opslag.vergrendel(sleutel)
                id_ = opslag.bewaar_levering(sleutel, *verzoek, bronnen)
                opslag.bewaar_reeks(id_, reeks(uur, bruikbaar))
                opslag.koppel(aandeel, sleutel, id_)
                return id_

            # Zoals een database van vóór de upgrade: B staat onder de LEI, zonder vastgelegde overgang.
            oud = levering("CIK:1", 1, True, bestanden(1, "A.US"), A, a)
            levering("CIK:2", 1, True, bestanden(2, "C.US"), ("US0000000003", "C.US"), c)
            nieuw = levering(f"LEI:{LEI}", 2, False, bestanden(1, "B.LSE", LEI), B, b)

            for cik in (2, 999):
                strijdig = identiteit(bestanden(cik, "B.LSE", LEI), *B)
                assert strijdig.onderneming == f"LEI:{LEI}"
                with pytest.raises(ValueError, match="strijdig"):
                    Verdienkracht(b)._toets(opslag, strijdig.onderneming, strijdig)
            assert opslag.onderneming(c) == "CIK:2"

            Verdienkracht(b)._toets(opslag, f"LEI:{LEI}", identiteit(bestanden(1, "B.LSE", LEI), *B))
            alleen_cik = identiteit(bestanden(1, "A.US"), *A)
            verwijzing = bevestigde_koppeling(opslag.bevestigingen(), alleen_cik)
            assert verwijzing == nieuw
            assert identiteit(bestanden(1, "A.US"), *A, opslag.identificatie(verwijzing)).lei == LEI

            opslag.leg_overgang_vast(f"LEI:{LEI}", ["CIK:1"])
            assert opslag.onderneming(a) == opslag.onderneming(b) == f"LEI:{LEI}"
            assert gegevensbasis(opslag.reeksen(f"LEI:{LEI}")) == oud
        finally:
            db.execute(f"DROP SCHEMA {schema} CASCADE")
