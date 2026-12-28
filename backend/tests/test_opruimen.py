"""Opruimen verwijdert nooit een levering of bestand waarvan de cijfers of de koppeling van een aandeel afhangen."""

import json
import os
from datetime import UTC, datetime
from uuid import uuid4

import psycopg
import pytest

from aimm import normalisatie
from aimm.brondata import Bronbestand
from aimm.normalisatie import PUBLICATIEKEUZE
from aimm.noteringen import Notering
from aimm.opruimen import ruim_op
from aimm.opslag import Aandelen, Broncache, Bronfout, Jaarcijfers, kenmerk

LEI = "LEI:" + "0" * 19 + "1"


def test_alleen_leveringen_zonder_reden_verdwijnen(tmp_path, monkeypatch):
    url = os.getenv("AIMM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Voor het opruimen is AIMM_TEST_DATABASE_URL nodig")
    cache, schema = Broncache(tmp_path, voorlopig=normalisatie.voorlopig), "proef_" + uuid4().hex
    for map_ in ("bronnen", "selecties"):
        (tmp_path / map_).mkdir()

    def bestand(uur, /, **inhoud):
        return Bronbestand(datetime(2026, 12, 21, uur, tzinfo=UTC), json.dumps(inhoud).encode())

    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"CREATE SCHEMA {schema}")
        try:
            db.execute(f"SET search_path TO {schema}")
            Aandelen(db).initialiseer()
            opslag = Jaarcijfers(db, cache)

            def levering(sleutel, uur, jaren, isin="US0000000001", cik=None, registreer=True, verslag=(), sec=None, noemt=()):
                opslag.vergrendel(sleutel)
                bronnen = {"SEC": bestand(uur, sleutel=sleutel, uur=uur), "GEDEELD": bestand(uur, gelijk=sleutel)}
                if cik:  # de identificatie bevestigt de CIK bij de LEI
                    bronnen |= {"EODHD": bestand(uur, General={"CIK": cik, "ISIN": isin, "GicGroup": "Energy", "GicSector": "Energy"}),
                                "GLEIF": bestand(uur, data=[{"attributes": {"lei": sleutel[4:]}}])}
                id_ = opslag.bewaar_levering(sleutel, isin, "A.US", bronnen)
                opslag.bewaar_reeks(id_, {"model": "onderneming", "jaren": [{"jaar": 2025}] * jaren, "bevestigd": True,
                                          "reden": None if jaren else "Onbruikbaar.", "publicatiekeuze": PUBLICATIEKEUZE,
                                          "verversing": {"bronnen": {naam: {"stukken": {}, "reden": None, "bewezen": True} for naam in noemt}},
                                          "per_aandeel": {"zonder_winst": verslag, **({"voor_esef": {"bewijs": sec}} if sec else {})},
                                          "opgehaald_op": datetime(2026, 12, 21, uur, tzinfo=UTC).isoformat()})
                if registreer:
                    cache.registreer(opslag.item(id_))
                return id_

            aandeel = Aandelen(db).voeg_toe(Notering("US0000000001", "Proef", "A", "US", "USD"))[0]["id"]
            oud, gekozen, mislukt, onbruikbaar = (levering("CIK:1", uur, jaren) for uur, jaren in ((1, 1), (2, 1), (3, 0), (4, 0)))
            opslag.koppel(aandeel, "CIK:1", gekozen)
            opslag.kies("CIK:1", gekozen)
            vervallen = levering("CIK:2", 1, 1, "US0000000002", registreer=False)  # niet in de lijst of het register
            opslag.kies("CIK:2", vervallen)
            enig_bewijs = levering(LEI, 1, 1, "GB0000000009", cik=9, registreer=False)
            opslag.bewaar_bevestigt(enig_bewijs, ["CIK:9"])

            with Broncache(tmp_path).bewaren():
                assert ruim_op(db, opslag).gestopt
            # Een onleesbaar register is geen leeg register.
            (tmp_path / "register").chmod(0o300)
            with pytest.raises(Bronfout, match="Geen toegang"):
                ruim_op(db, opslag)
            (tmp_path / "register").chmod(0o700)
            assert len(opslag.overzicht()) == 6 and len(list((tmp_path / "bronnen").glob("*/*"))) == 11

            oordeel = ruim_op(db, opslag)
            assert set(oordeel.weg) == {oud, mislukt, vervallen} and oordeel.als_bewijs == [enig_bewijs]
            assert oordeel.bestanden
            assert opslag.actuele_levering("CIK:1") == gekozen
            for id_ in (gekozen, onbruikbaar, enig_bewijs):
                assert not opslag.gebreken(id_) and opslag.levering(id_).bestanden
            assert len(cache.register()) == 2
            assert not ruim_op(db, opslag).weg

            # Een andere omgeving bewaarde nieuwere leveringen, die alleen het register kent. De keuze uit het register
            # blijft naast die van de database; alleen wat geen van beide nodig heeft, verdwijnt.
            tussen, nieuwste = levering("CIK:1", 5, 1), levering("CIK:1", 6, 1)
            keuze = kenmerk(opslag.item(nieuwste))
            opslag.kies("CIK:1", gekozen)
            opslag.verwijder([tussen, nieuwste])
            monkeypatch.setattr(normalisatie, "normaliseer", lambda levering: {
                "model": "onderneming", "jaren": [{"jaar": 2025}], "bevestigd": True, "reden": None, "publicatiekeuze": PUBLICATIEKEUZE,
                "verversing": {"bronnen": {}}, "opgehaald_op": levering.bestanden["SEC"].opgehaald_op.isoformat()})
            oordeel = ruim_op(db, opslag)
            assert not oordeel.weg and len(oordeel.uit_register) == 1
            assert keuze in {kenmerk(v.item) for v in cache.register()} and len(cache.register()) == 3
            for v in cache.register():
                cache.levering(v.item)

            # Een oudere levering blijft zolang alleen zij een jaarverslag aantoont, en verdwijnt zodra de gekozen levering het kent.
            verslag = [{"boekjaar": 2025, "eind": "2025-12-31", "bekend_op": "2026-01-23", "bekend_soort": "indiening"}]
            kent, achter = (levering("CIK:3", uur, 1, "US0000000003", registreer=False, verslag=v) for uur, v in ((1, verslag), (2, ())))
            opslag.koppel(Aandelen(db).voeg_toe(Notering("US0000000003", "Proef", "C", "US", "USD"))[0]["id"], "CIK:3", achter)
            opslag.kies("CIK:3", achter)
            ruim_op(db, opslag, "CIK:3")
            assert list(opslag.reeksen("CIK:3")) == [kent, achter]
            opslag.kies("CIK:3", hersteld := levering("CIK:3", 3, 1, "US0000000003", registreer=False, verslag=verslag))
            assert kent in ruim_op(db, opslag, "CIK:3").weg and hersteld in opslag.reeksen("CIK:3")

            # Mist de gekozen levering een SEC-bestand, dan blijft de levering die het las.
            las, mist = (levering("CIK:4", uur, 1, "US0000000004", registreer=False, sec={"onvolledig": bool(mis), "eerste": "2021-12-31", "kandidaten": [
                {"cik": 4, "indieningen": [{"referentie": "20-F", "eind": "2020-12-31", "winst": [], **mis}]}]}) for uur, mis in ((1, {}), (2, {"ontbreekt": True})))
            opslag.koppel(Aandelen(db).voeg_toe(Notering("US0000000004", "Proef", "D", "US", "USD"))[0]["id"], "CIK:4", mist)
            opslag.kies("CIK:4", mist)
            ruim_op(db, opslag, "CIK:4")
            assert normalisatie.sec_bewijs(opslag.reeksen("CIK:4"), mist) [0][0] == las and opslag.levering(las).bestanden

            # Verdwijnt een bewezen SEC-lijst, dan blijft de laatste levering die haar noemt: anders vergeet een volgende verversing haar.
            _, laatste, kwijt = (levering("CIK:5", uur, 1, "US0000000005", registreer=False, noemt=b) for uur, b in ((1, ["SEC"]), (2, ["SEC"]), (3, [])))
            opslag.koppel(Aandelen(db).voeg_toe(Notering("US0000000005", "Proef", "E", "US", "USD"))[0]["id"], "CIK:5", kwijt)
            opslag.kies("CIK:5", kwijt)
            ruim_op(db, opslag, "CIK:5")
            assert list(opslag.reeksen("CIK:5")) == [laatste, kwijt]
        finally:
            db.execute(f"DROP SCHEMA {schema} CASCADE")
