"""Na een bevestigde overgang van CIK naar LEI tonen alle aandelen van de onderneming dezelfde reeks.

Een nieuwe levering zonder bruikbare jaarcijfers verdringt de vorige bruikbare reeks niet, en een
tweede LEI bij dezelfde CIK is tegenstrijdig.
"""

import os
from datetime import UTC, datetime
from uuid import uuid4

import psycopg
import pytest

from aimm.noteringen import Notering
from aimm.normalisatie import PUBLICATIEKEUZE, controleer_voorgangers, gegevensbasis
from aimm.normalisatie.identificatie import Identificatie
from aimm.opslag import Aandelen, Jaarcijfers


def reeks(uur, bruikbaar):
    return {"model": "onderneming", "jaren": [{"jaar": 2025}] if bruikbaar else [], "bevestigd": True,
            "reden": None if bruikbaar else "Geen bruikbare jaarcijfers.", "publicatiekeuze": PUBLICATIEKEUZE,
            "opgehaald_op": datetime(2026, 12, 21, uur, tzinfo=UTC).isoformat()}


def test_alle_aandelen_volgen_de_bevestigde_overgang():
    url = os.getenv("AIMM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Voor de opslag van een overgang is AIMM_TEST_DATABASE_URL nodig")
    schema = "proef_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"CREATE SCHEMA {schema}")
        try:
            db.execute(f"SET search_path TO {schema}")
            Aandelen(db).initialiseer()
            a, b = (Aandelen(db).voeg_toe(Notering(isin, "Proef", isin[:4], "US", "USD"))[0]["id"]
                    for isin in ("US0000000001", "GB0000000002"))
            opslag = Jaarcijfers(db)

            def levering(sleutel, uur, bruikbaar, *aandelen):
                opslag.vergrendel(sleutel)
                id_ = opslag.bewaar_levering(sleutel, None, None, {})
                opslag.bewaar_reeks(id_, reeks(uur, bruikbaar))
                for aandeel in aandelen:
                    opslag.koppel(aandeel, sleutel, id_)
                return id_

            oud = levering("CIK:1", 1, True, a, b)
            nieuw = levering("LEI:X", 2, False, b)
            opslag.leg_overgang_vast("LEI:X", ["CIK:1"], nieuw)
            assert opslag.onderneming(a) == opslag.onderneming(b) == "LEI:X"
            assert opslag.bevestiging("CIK:1") == nieuw
            assert gegevensbasis(opslag.reeksen("LEI:X")) == oud
            later = levering("LEI:X", 3, True)
            assert gegevensbasis(opslag.reeksen("LEI:X")) == later
            assert opslag.huidige_onderneming("CIK:1", ()) == "LEI:X"
            with pytest.raises(ValueError):
                opslag.huidige_onderneming("LEI:Y", ["CIK:1"])
            # Dezelfde LEI met een andere CIK trekt geen andere onderneming mee.
            controleer_voorgangers(opslag.voorgangers("LEI:X"), Identificatie("Energy", 1, lei="X"))
            with pytest.raises(ValueError):
                controleer_voorgangers(opslag.voorgangers("LEI:X"), Identificatie("Energy", 2, lei="X"))
        finally:
            db.execute(f"DROP SCHEMA {schema} CASCADE")
