"""De sector van een aandeel staat vast na de identificatie: mislukte jaarstukken en opruimen nemen haar niet weg.

De route van de belegger met een echte database en broncache; alleen de ingangen van Ophalen zijn vervangen.
"""

import json
import os
from datetime import UTC, datetime
from uuid import uuid4

import psycopg
import pytest

from aimm import bronlevering, normalisatie
from aimm.brondata import Bronbestand
from aimm.noteringen import Notering
from aimm.opslag import Aandelen, Broncache, Jaarcijfers

EIGEN, ANDER, LOS = "NL0000000001", "NL0000000002", "NL0000000003"
LEI = "0" * 19 + "1"


def test_de_sector_blijft_zonder_jaarstukken(tmp_path, monkeypatch):
    url = os.getenv("AIMM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Voor de route van de belegger is AIMM_TEST_DATABASE_URL nodig")
    from aimm import app

    monkeypatch.setattr("aimm.opslag.BRONCACHE", tmp_path)
    monkeypatch.delenv("AIMM_EIGEN_OPSLAG", raising=False)
    for map_ in ("bronnen", "selecties"):
        (tmp_path / map_).mkdir()

    def bron(inhoud):
        return Bronbestand(datetime.now(UTC), json.dumps(inhoud).encode())

    algemeen, storing = {}, []

    def aanvulling(naam, isin, *_):
        if naam != "GLEIF" or "fout" in storing:
            raise ValueError("Het register antwoordt niet.")
        # Zonder LEI en CIK bevestigt alleen het ISIN het aandeel.
        return {"GLEIF": bron({"data": [] if isin == LOS or storing else [{"id": LEI, "attributes": {"lei": LEI}}]})}

    monkeypatch.setattr(bronlevering, "haal_jaarcijfers", lambda code: {"EODHD": bron({"General": algemeen})})
    monkeypatch.setattr(bronlevering, "haal_aanvulling", aanvulling)
    schema = "proef_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as beheer:
        beheer.execute(f"CREATE SCHEMA {schema}")
        try:
            monkeypatch.setattr(app, "verbinding", lambda: psycopg.connect(url, options=f"-c search_path={schema}"))
            with app.verbinding() as db:
                Aandelen(db).initialiseer()
                db.execute("""CREATE TABLE opvragen (aandeel bigint, code text, bezig boolean NOT NULL, fout text,
                              klikken uuid[] NOT NULL DEFAULT '{}', begonnen_op timestamptz, verslagbericht text, PRIMARY KEY (aandeel, code))""")
                ids = {isin: Aandelen(db).voeg_toe(Notering(isin, "Proef", isin[-1], "AS", "EUR"))[0]["id"] for isin in (EIGEN, ANDER, LOS)}

            def vraag_op(isin, bij_eodhd=None, **velden):
                algemeen.clear()
                algemeen.update({"ISIN": bij_eodhd or isin, "GicGroup": "Energy", "GicSector": "Energy"} | velden)
                code = f"{isin[-1]}.AS"
                with app.verbinding() as db:
                    db.execute("""INSERT INTO opvragen (aandeel, code, bezig, begonnen_op) VALUES (%s, %s, true, now())
                                  ON CONFLICT (aandeel, code) DO UPDATE SET bezig = true, fout = NULL, begonnen_op = now()""", (ids[isin], code))
                app.verzamel(ids[isin], code, isin, True)

            def stand(isin):
                i, = (a["indeling"] for a in app.lijst() if a["isin"] == isin)
                return i["sector"], i["stand"], i["reden"]

            assert stand(EIGEN) == (None, "nieuw", None)
            vraag_op(EIGEN, bij_eodhd=ANDER)
            assert stand(EIGEN) == (None, "mislukt", "Het ISIN bij EODHD wijkt af van de registratie.")
            # Sector en industriegroep spreken elkaar tegen: geen rekenmodel, wel de sector van de bron.
            vraag_op(EIGEN, GicSector="Industrials", GicGroup="Banks")
            assert stand(EIGEN) == ("Industrials", "bekend", None)
            vraag_op(LOS)
            assert stand(LOS) == ("Energy", "bekend", None)
            # De andere notering van dezelfde onderneming krijgt haar nieuwere sector, en geen van beide een registratie.
            vraag_op(ANDER, GicSector="Utilities")
            assert stand(EIGEN) == stand(ANDER) == ("Utilities", "bekend", None)
            vraag_op(EIGEN, GicSector=None)
            assert stand(ANDER) == (None, "onbekend", "EODHD noemt geen sector.")
            with app.verbinding() as db:
                opslag = Jaarcijfers(db, Broncache(tmp_path, voorlopig=normalisatie.voorlopig))
                assert not any(opslag.onderneming(id_) for id_ in ids.values()) and not opslag.leveringen(f"LEI:{LEI}")
                assert app.ruim_op(db, opslag).weg
            assert stand(ANDER) == (None, "onbekend", "EODHD noemt geen sector.") and stand(LOS)[0] == "Energy"

            # Het exacte ISIN volstaat voor dit aandeel, niet voor de andere notering: ook als GLEIF niets kent en de
            # koppeling voor de jaarcijfers wordt geweigerd, en bij een storing.
            with app.verbinding() as db:
                Jaarcijfers(db).vergrendel(f"LEI:{LEI}")
                Jaarcijfers(db).koppel(ids[EIGEN], f"LEI:{LEI}", None)
            storing.append("leeg")
            vraag_op(EIGEN, GicSector="Financials")
            assert stand(EIGEN)[0] == "Financials" and stand(ANDER)[0] is None
            with app.verbinding() as db:
                assert "bevestigt de eerder vastgestelde" in db.execute("SELECT fout FROM opvragen WHERE aandeel = %s", (ids[EIGEN],)).fetchone()[0]
            storing[:] = ["fout"]
            vraag_op(EIGEN, GicSector="Materials")
            assert stand(EIGEN)[0] == "Materials" and stand(ANDER)[0] is None
            storing.clear()
            # De beheeropdracht schrijft alleen in het register. Haar nieuwere levering telt zonder opvraag, tot haar bestand ontbreekt.
            cache = Broncache(tmp_path, voorlopig=normalisatie.voorlopig)
            nieuw = {"EODHD": bron({"General": {"ISIN": ANDER, "GicGroup": "Energy", "GicSector": "Health Care"}}), **aanvulling("GLEIF", ANDER)}
            cache.registreer({"onderneming": f"LEI:{LEI}", "isin": ANDER, "code": "2.AS",
                              "bestanden": [cache.bewaar_bestand(naam, b) for naam, b in nieuw.items()]})
            assert stand(EIGEN) == stand(ANDER) == ("Health Care", "bekend", None)
            with app.verbinding() as db:
                assert not Jaarcijfers(db).leveringen(f"LEI:{LEI}")
            # Zonder het GLEIF-bestand bewijst het EODHD-bestand alleen nog het eigen ISIN.
            gleif = tmp_path / "bronnen" / nieuw["GLEIF"].digest[:2] / nieuw["GLEIF"].digest
            weg = gleif.rename(tmp_path / "weg")
            assert stand(ANDER)[0] == "Health Care" and stand(EIGEN)[0] == "Materials"
            weg.rename(gleif)
            assert stand(EIGEN)[0] == "Health Care"
            (tmp_path / "bronnen" / nieuw["EODHD"].digest[:2] / nieuw["EODHD"].digest).unlink()
            eigen, ander, _ = (a["indeling"] for a in app.lijst())
            assert eigen["sector"] == "Materials" and "ontbreekt" in eigen["opmerking"] and ander["sector"] is None
        finally:
            beheer.execute(f"DROP SCHEMA {schema} CASCADE")
