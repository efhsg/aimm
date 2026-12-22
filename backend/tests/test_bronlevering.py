"""De centrale opvraag van financiële bronleveringen: eerst Opslag, dan pas Ophalen.

Zonder netwerk en zonder database: een echte Broncache in een tijdelijke map en vervangen ingangen
van Ophalen die elke voortijdige of ongeoorloofde aanroep direct laten falen.
"""

import json
from datetime import UTC, datetime
from hashlib import sha256

import pytest

from aimm import bronlevering
from aimm.brondata import Bronbestand
from aimm.normalisatie.identificatie import Identificatie
from aimm.opslag import Broncache

TOEN = datetime(2026, 12, 20, 21, 0, tzinfo=UTC)
NU = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
NL, ANDER = "NL0000000001", "NL0000000002"


def lijst(cache, naam, leveringen):
    """Publiceer een lijst zoals de beheeropdracht dat doet, met haar controlebestand."""
    items = []
    for i, (sleutel, isin, code, *vervangt) in enumerate(leveringen, 1):
        bestand = cache.bewaar_bestand("EODHD", Bronbestand(TOEN, f"{sleutel} {isin} {code}".encode()))
        items.append({"id": i, "onderneming": sleutel, "isin": isin, "code": code, "volledig": True,
                      "bestanden": [bestand], **({"vervangt": vervangt} if vervangt else {})})
    inhoud = json.dumps({"leveringen": items}).encode()
    (cache.map / "selecties").mkdir(exist_ok=True)
    (cache.map / "selecties" / f"{naam}.json").write_bytes(inhoud)
    digest = sha256(inhoud).hexdigest()
    (cache.map / "selecties" / f"{naam}.sha256").write_text(f"{digest}  selecties/{naam}.json\n")
    return digest


class Opslag:
    """De broncache als opslag van `lever`; het logboek noteert alleen het raadplegen van Opslag."""

    def __init__(self, cache, lijst, verwacht, lokaal, log):
        self.cache, self.lijst, self.verwacht, self.lokaal, self.log = cache, lijst, verwacht, lokaal, log

    def beschikbaar(self, isin, code):
        self.log.append("opslag")
        return self.cache.beschikbaar(isin, code, self.lijst, self.verwacht, self.lokaal)

    def onderneming(self, sleutel, vervangt):
        return self.cache.onderneming(sleutel, vervangt, self.lijst, self.verwacht, self.lokaal)

    def bevestigingen(self):
        return self.cache.bevestigingen(self.lijst, self.verwacht, self.lokaal)

    @staticmethod
    def bevestiging(kenmerk):
        # Een lijst legt alleen de overgang vast, niet het verzoek dat haar bevestigde.
        raise ValueError(f"Deze notering levert alleen een CIK op. Ververs de notering van {kenmerk}.")

    def deel(self, sleutel, isin, code, bestanden, kenmerken, bevestiging):
        return self.cache.van(sleutel, self.lijst, self.verwacht, self.lokaal)

    def bewaar_bestand(self, naam, bestand):
        return self.cache.bewaar_bestand(naam, bestand)

    def bewaar(self, sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging):
        return {"onderneming": sleutel, "bestanden": [self.cache.bewaar_bestand(n, b) for n, b in bestanden.items()]
                + bijlagen}


def beschadig(cache, naam):
    """Vervang één bestand door een zelfstandig tijdelijk bestand met andere inhoud."""
    item = json.loads((cache.map / "selecties" / f"{naam}.json").read_bytes())["leveringen"][0]
    pad = cache.map / "bronnen" / item["bestanden"][0]["sha256"][:2] / item["bestanden"][0]["sha256"]
    pad.unlink()
    pad.write_bytes(b"beschadigd")


# geval: (gekozen lijst, andere lijst, lokale lijst, verversen, identificatie, verwachte vragen, uitkomst)
# Identificatie: een LEI, None (geen opvraag toegestaan), "fout" (EODHD noemt een ander ISIN) of
# "leeg" (EODHD levert geen kenmerken, zoals bij het antwoord {}).
ALLES = ["opslag", "EODHD", "GLEIF", "ESEF-register", "ESEF"]
GEVALLEN = {
    "aanvullen, al aanwezig": (
        [("LEI:A", NL, "A.AS")], [], None, False, None, ["opslag"], "hergebruikt"),
    "aanvullen, alleen lokaal beschikbaar": (
        [("LEI:B", ANDER, "B.AS")], [], [("LEI:A", NL, "A.AS")], False, None, ["opslag"], "lokaal"),
    "aanvullen, bevestigd ontbrekend": (
        [("LEI:B", ANDER, "B.AS")], [], None, False, "A", ALLES, "opgehaald"),
    "nieuw aandeel van een onderneming met levering": (
        [("LEI:A", ANDER, "A.PA")], [], None, False, "A", ["opslag", "EODHD", "GLEIF"], "gedeeld"),
    "nieuw aandeel, EODHD noemt een ander ISIN": (
        [("LEI:B", ANDER, "B.AS")], [], None, False, "fout", ["opslag", "EODHD"], "fout"),
    "nieuw aandeel, leeg EODHD-antwoord": (
        [("LEI:B", ANDER, "B.AS")], [], None, False, "leeg", ["opslag", "EODHD", "GLEIF"], "fout"),
    "verversen": (
        [("LEI:A", NL, "A.AS")], [], None, True, "A", ALLES, "opgehaald"),
    "verversen met een ISIN:-sleutel": (
        [(f"ISIN:{NL}", NL, "A.AS")], [], None, True, "A", ALLES, "opgehaald"),
    "aanvullen na verversen van een ISIN:-sleutel": (
        [("LEI:A", NL, "A.AS")], [(f"ISIN:{NL}", NL, "A.AS")], None, False, None, ["opslag"], "hergebruikt"),
    "aanvullen na een bevestigde overgang van CIK naar LEI": (
        [("LEI:A", NL, "A.AS", "CIK:1")], [("CIK:1", NL, "A.AS")], None, False, None, ["opslag"], "hergebruikt"),
    "aanvullen na een overgang die alleen bij een andere notering staat": (
        [("CIK:1", NL, "A.AS")], [("LEI:A", ANDER, "A.PA", "CIK:1")], None, False, None, ["opslag"], "hergebruikt"),
    "verversen, beschadigd bestand": (
        [("LEI:A", NL, "A.AS")], [], None, True, "A", ["opslag"], "fout"),
    "verversen, tegenstrijdige registratie in Opslag": (
        [("LEI:A", NL, "A.AS")], [("LEI:C", NL, "C.AS")], None, True, "A", ["opslag"], "fout"),
    "verversen, identificatie bevestigt registratie niet": (
        [("LEI:C", NL, "A.AS")], [], None, True, "A", ["opslag", "EODHD", "GLEIF"], "fout"),
}


@pytest.mark.parametrize("geval", GEVALLEN, ids=list(GEVALLEN))
def test_opslag_gaat_voor_elke_opvraag_en_bepaalt_wat_er_wordt_opgehaald(geval, tmp_path, monkeypatch):
    gekozen, andere, lokaal_lijst, ververs, lei, verwacht, uitkomst = GEVALLEN[geval]
    cache, log = Broncache(tmp_path / "cache"), []
    digest = lijst(cache, "basis", gekozen)
    if andere:
        lijst(cache, "andere", andere)
    lokaal = None
    if lokaal_lijst:
        lokaal = Broncache(tmp_path / "lokaal")
        lijst(lokaal, "export", lokaal_lijst)
    if "beschadigd" in geval:
        beschadig(cache, "basis")

    def ophalen(bron, inhoud):
        assert "opslag" in log, f"{bron} opgevraagd voordat Opslag is geraadpleegd"
        assert lei is not None, f"ongeoorloofde opvraag bij {bron}"
        log.append(bron)
        return inhoud

    monkeypatch.setattr(bronlevering, "haal_jaarcijfers", lambda code: ophalen("EODHD", {"EODHD": Bronbestand(NU, b"e")}))
    monkeypatch.setattr(bronlevering, "haal_aanvulling", lambda bron, _: ophalen(bron, {
        "GLEIF": {"GLEIF": Bronbestand(NU, b"g")}, "ESEF-register": {"ESEF-register": Bronbestand(NU, b"r")},
        "ESEF": [("rapport.zip", Bronbestand(NU, b"r"))]}[bron]))
    monkeypatch.setattr(bronlevering.normalisatie, "identiteit", lambda bestanden, isin, code: (
        Identificatie("Energy", None, "Het ISIN bij EODHD wijkt af van de registratie.") if lei == "fout"
        else Identificatie("", None) if lei == "leeg"
        else Identificatie("Energy", None, lei=lei if "GLEIF" in bestanden else None)))

    opslag = Opslag(cache, "basis", digest, lokaal, log)
    if uitkomst == "fout":
        with pytest.raises(ValueError):
            bronlevering.lever(opslag, NL, "A.AS", ververs=ververs)
    else:
        levering = bronlevering.lever(opslag, NL, "A.AS", ververs=ververs)
        assert levering.soort == {"lokaal": "hergebruikt"}.get(uitkomst, uitkomst)
        if uitkomst == "lokaal":
            assert levering.levering.cache is lokaal
        assert levering.sleutel == "LEI:A"
    assert log == verwacht
