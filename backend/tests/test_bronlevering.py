"""De centrale opvraag van financiële bronleveringen: eerst Opslag, dan pas Ophalen.

De route van de belegger, met een eigen databaseschema, een echte Broncache in een tijdelijke map en de echte
identificatie. Alleen de ingangen van Ophalen zijn vervangen; zij noteren elke opvraag.
"""

import json
import os
from datetime import UTC, datetime
from hashlib import sha256
from uuid import uuid4

import psycopg
import pytest

from aimm import bronlevering, normalisatie
from aimm.brondata import Bronbestand
from aimm.noteringen import Notering
from aimm.opslag import Aandelen, Broncache, Jaarcijfers

NL, ANDER = "NL0000000001", "NL0000000002"
LEI_A, LEI_C = "0" * 19 + "1", "0" * 19 + "2"
A, C = f"LEI:{LEI_A}", f"LEI:{LEI_C}"
CODE = {NL: "A.AS", ANDER: "A.PA"}


def bron(inhoud):
    return Bronbestand(datetime(2026, 12, 20, tzinfo=UTC), json.dumps(inhoud).encode())


def eodhd(isin, cik=None):
    return {"EODHD": bron({"General": {"ISIN": isin, "CIK": cik, "GicGroup": "Energy", "GicSector": "Energy"}})}


def koppeling(isin):
    return {"EODHD-koppeling": bron({"data": [{"symbol": CODE[NL], "isin": isin, "lei": None, "cik": None}]})}


def financedatabase(isin, *groepen, industrie="Proef"):
    """De regels die Ophalen bij dit ISIN vindt, één per bedrijfsgroep."""
    return {"FinanceDatabase": bron({"vindplaats": "", "gezocht": {"isin": isin, "lei": None, "cik": None}, "kop": "isin,lei,cik,sector,industry_group,industry\n",
                                     "regels": [f'{isin},,,Proef,"{groep}",{industrie}\n' for groep in groepen]})}


def gleif(lei):
    return {"GLEIF": bron({"data": [{"id": lei, "attributes": {"lei": lei}}]})}


def bestanden(sleutel, isin, *vervangt):
    soort, _, nummer = sleutel.partition(":")
    return {**eodhd(isin, 1 if "CIK:1" in (sleutel, *vervangt) else None), **(gleif(nummer) if soort == "LEI" else {})}


def lijst(cache, naam, leveringen):
    """Publiceer een lijst zoals de beheeropdracht dat doet, met haar controlebestand."""
    items = [{"id": i, "onderneming": sleutel, "isin": isin, "code": CODE[isin], "volledig": True, "vervangt": vervangt,
              "bestanden": [cache.bewaar_bestand(n, b) for n, b in bestanden(sleutel, isin, *vervangt).items()]}
             for i, (sleutel, isin, *vervangt) in enumerate(leveringen, 1)]
    inhoud = json.dumps({"leveringen": items}).encode()
    (cache.map / "selecties").mkdir(exist_ok=True)
    (cache.map / "selecties" / f"{naam}.json").write_bytes(inhoud)
    digest = sha256(inhoud).hexdigest()
    (cache.map / "selecties" / f"{naam}.sha256").write_text(f"{digest}  selecties/{naam}.json\n")
    return digest


# geval: (sleutel van de eigen keuze, die van een ander aandeel, broncache, verversen, ISIN bij EODHD, opvragen, soort of melding, en anders dan
# gewoonlijk de bedrijfsgroepen bij FinanceDatabase; None als zij en de AFM niet antwoorden)
# De zoekopdracht naar tussentijdse berichten komt na de jaarstukken en mislukt hier steeds.
GEKOPPELD = ["EODHD-koppeling", "EODHD-zoeken"]
HERKEND = [*GEKOPPELD, "FinanceDatabase", "GLEIF"]
STUKKEN = ["ESEF-register", "AFM", "ESEF", "SEC-namen"]
ALLES = [*HERKEND, *STUKKEN]
BESCHADIGD = r"(?i)(?=.*rapport\.zip)(?=.*beschadigd)"  # bestand en soort fout bepalen het herstel
GEVALLEN = {
    "eigen keuze": (A, None, [], False, NL, [], "hergebruikt"),
    "alleen in de broncache": (None, None, [(A, NL)], False, NL, [], "hergebruikt"),
    "broncache noemt een overgang bij een andere notering": (
        None, None, [("CIK:1", NL), (A, ANDER, "CIK:1")], False, NL, [], "hergebruikt"),
    "bevestigd ontbrekend": (None, None, [(C, ANDER)], False, NL, ALLES, "opgehaald"),
    "onderneming al bekend bij een ander aandeel": (None, A, [], False, NL, HERKEND, "gedeeld"),
    "verversen": (A, None, [], True, NL, ALLES, "opgehaald"),
    "verversen met een ISIN:-sleutel": (f"ISIN:{NL}", None, [], True, NL, ALLES, "opgehaald"),
    "verversen, beschadigd bestand": (A, None, [], True, NL, [], BESCHADIGD),
    "ander aandeel, beschadigd bestand": (None, A, [], False, NL, HERKEND, BESCHADIGD),
    "verversen, tegenstrijdige koppeling in Opslag": (A, None, [(C, NL)], True, NL, [], "verschillende ondernemingen"),
    "verversen, bron bevestigt de registratie niet": (C, None, [], True, NL, HERKEND, "bevestigt de eerder vastgestelde"),
    "EODHD noemt een ander ISIN": (None, None, [], False, ANDER, GEKOPPELD, "wijkt af van de registratie"),
    # Zonder bedrijfsgroep zoekt FinanceDatabase nog eens op de LEI van GLEIF; daarna geldt alleen de indeling uit een eerdere levering.
    "verversen, geen bedrijfsgroep": (A, None, [], True, NL, [*HERKEND, "FinanceDatabase", *STUKKEN], "opgehaald", ()),
    "geen bedrijfsgroep en geen eerdere indeling": (None, None, [], False, NL, [*HERKEND, "FinanceDatabase"], "geen rekenmodel kiezen", ()),
    "verversen, FinanceDatabase en AFM antwoorden niet": (A, None, [], True, NL, ALLES, "opgehaald", None),
    # De laatst bevestigde indeling telt, ook uit een verversing die daarna mislukte.
    "verversen, geen bedrijfsgroep na een mislukte verversing": (A, None, [], True, NL, [*HERKEND, "FinanceDatabase", *STUKKEN], "opgehaald", ()),
    # Zonder rekenmodel deelt een aandeel ook geen bestaande levering. Banks is een groep van GICS, niet van FinanceDatabase.
    "onderneming al bekend, geen rekenmodel voor de groep": (None, A, [], False, NL, HERKEND, "Geen passend rekenmodel", ("Banks",)),
    "verversen, tegenstrijdige rekenmodellen": (A, None, [], True, NL, HERKEND, "verschillende rekenmodellen", ("Banking", "Retail")),
}


@pytest.mark.parametrize("groep, industrie, model", [
    ("Investing, Lending & Payments", "Payments & Specialty Finance", "onderneming"),
    ("Investing, Lending & Payments", "Proef", None),
    ("Banking", "Payments & Specialty Finance", "bank"),
    ("Onbekend", "Payments & Specialty Finance", None),
    ("Retail", "Conglomerates", None),
])
def test_een_regel_op_industrie_geldt_alleen_binnen_haar_eigen_groep(groep, industrie, model):
    """Anders krijgt een bank of een onbekende groep ongemerkt het rekenmodel van een gewone onderneming."""
    assert normalisatie.identiteit({**koppeling(NL), "EODHD-zoeken": bron([]), **financedatabase(NL, groep, industrie=industrie)}, NL, CODE[NL]).model == model


@pytest.mark.parametrize("geval", GEVALLEN, ids=list(GEVALLEN))
def test_opslag_gaat_voor_elke_opvraag_en_bepaalt_wat_er_wordt_opgehaald(geval, tmp_path, monkeypatch):
    url = os.environ["AIMM_TEST_DATABASE_URL"]
    from aimm import app  # vraagt de instellingen van de API, die er zonder database niet zijn

    eigen, ander, in_cache, ververs, gemeld, verwacht, uitkomst, *groepen = GEVALLEN[geval]
    groepen, = groepen or [("Retail",)]
    monkeypatch.setattr("aimm.opslag.BRONCACHE", tmp_path)
    monkeypatch.delenv("AIMM_EIGEN_OPSLAG", raising=False)
    cache, log = Broncache(tmp_path, voorlopig=normalisatie.voorlopig), []
    for map_ in ("bronnen", "selecties"):
        (tmp_path / map_).mkdir()
    if in_cache:
        lijst(cache, "basis", in_cache)

    class Route(app.Verdienkracht):
        def beschikbaar(self, *verzoek):
            log.append("opslag")
            return super().beschikbaar(*verzoek)

    def ophalen(naam, inhoud):
        log.append(naam)
        if inhoud is None:
            raise ValueError("De bron antwoordt niet.")
        return inhoud

    monkeypatch.setattr(bronlevering, "haal_aanvulling", lambda naam, *_, **__: ophalen(naam, {
        "EODHD-koppeling": koppeling(gemeld), "EODHD-zoeken": {"EODHD-zoeken": bron([])},
        "FinanceDatabase": None if groepen is None else financedatabase(NL, *groepen),
        "AFM": None if groepen is None else {"AFM": bron({"vindplaats": "", "gezocht": [], "vermeldingen": []})},
        "GLEIF": gleif(LEI_A), "ESEF-register": {"ESEF-register": bron({"data": [{"attributes": {"period_end": "2025-12-31"}}]})},
        "ESEF": [("rapport.zip", bron("rapport"))], "SEC-namen": None}[naam]))

    monkeypatch.setattr(app, "haal_prijsbron", lambda soort, _: bron([{"date": "2026-01-05", "close": 10}]))

    schema = "proef_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as beheer:
        beheer.execute(f"CREATE SCHEMA {schema}")
        try:
            monkeypatch.setattr(app, "verbinding", lambda: psycopg.connect(url, options=f"-c search_path={schema}"))
            with app.verbinding() as db:
                Aandelen(db).initialiseer()
                ids = [Aandelen(db).voeg_toe(Notering(isin, "Proef", *CODE[isin].split("."), "EUR"))[0]["id"] for isin in (NL, ANDER)]
                opslag = Jaarcijfers(db)
                for aandeel, isin, sleutel in zip(ids, (NL, ANDER), (eigen, ander)):
                    if sleutel:
                        opslag.vergrendel(sleutel)
                        levering = opslag.bewaar_levering(sleutel, isin, CODE[isin], {**bestanden(sleutel, isin), "rapport.zip": bron("rapport")})
                        opslag.koppel(aandeel, sleutel, levering)
                        opslag.kies(sleutel, levering)
                if "mislukte verversing" in geval:
                    opslag.bewaar_levering(A, NL, CODE[NL], {**koppeling(NL), **financedatabase(NL, "Retail"), **gleif(LEI_A)}, volledig=False)
            if "beschadigd" in geval:
                # De identificatie blijft heel; alleen de leescontrole van de hele levering ziet dit.
                pad = tmp_path / "bronnen" / bron("rapport").digest[:2] / bron("rapport").digest
                pad.unlink()
                pad.write_bytes(b"beschadigd")

            def vraag():
                return bronlevering.lever(Route(ids[0]), NL, CODE[NL], ververs=ververs)

            if uitkomst in ("hergebruikt", "gedeeld", "opgehaald"):
                levering = vraag()
                assert (levering.soort, levering.sleutel) == (uitkomst, A)
                if groepen == ():
                    with app.verbinding() as db:
                        eerder = {n for n in Jaarcijfers(db).levering(levering.levering).bestanden if n.endswith("eerder")}
                    assert eerder == {"FinanceDatabase eerder" if "mislukte verversing" in geval else "EODHD eerder"}
            else:
                with pytest.raises(ValueError, match=uitkomst):
                    vraag()
            assert log == ["opslag", *verwacht]
            with app.verbinding() as db:
                # Een gestopte opvraag laat de registratie staan zoals zij was.
                assert Jaarcijfers(db).onderneming(ids[0]) == (A if uitkomst in ("hergebruikt", "gedeeld", "opgehaald") else eigen)
        finally:
            beheer.execute(f"DROP SCHEMA {schema} CASCADE")


def test_de_beheeropdracht_hergebruikt_een_levering_uit_de_lokale_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(bronlevering, "haal_aanvulling", lambda *_, **__: pytest.fail("ongeoorloofde opvraag"))
    cache, lokaal = Broncache(tmp_path / "cache", voorlopig=normalisatie.voorlopig), Broncache(tmp_path / "lokaal")
    lijst(lokaal, "export", [(A, NL)])
    levering = bronlevering.lever(bronlevering.Gedeeld(cache, "basis", lijst(cache, "basis", [(C, ANDER)]), lokaal), NL, CODE[NL])
    assert (levering.soort, levering.sleutel, levering.levering.cache) == ("hergebruikt", A, lokaal)
