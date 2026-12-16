"""De server van AIMM."""

import hmac
import json
import os
from contextlib import asynccontextmanager
from dataclasses import asdict

import psycopg
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from .koppelingen.eodhd import Eodhd
from .koppelingen.sec import Sec
from .noteringen import ZOEKBEURZEN, Notering, beursnaam, normaliseer
from .opslag import Aandelen, Jaarcijfers
from . import jaarcijfers, verdienkracht
from .toegang import beveilig


def verbinding():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)


@asynccontextmanager
async def levensduur(app: FastAPI):
    with verbinding() as db:
        Aandelen(db).initialiseer()
    yield


app = FastAPI(title="AIMM", lifespan=levensduur)
beveilig(app)


@app.get("/api/gezond")
def gezond() -> dict[str, str]:
    with verbinding() as database:
        database.execute("SELECT 1")
    return {"status": "in orde"}


def met_beursnaam(aandeel: dict) -> dict:
    return {**aandeel, "beursnaam": beursnaam(aandeel["beurs"])}


@app.get("/api/v1/aandelen")
def lijst():
    with verbinding() as db:
        return [met_beursnaam(a) for a in Aandelen(db).lijst()]


def handtekening(n: Notering) -> str:
    # Alleen volledige zoektreffers mogen ongewijzigd terugkomen, zonder nieuwe bronvraag.
    bericht = "notering:" + json.dumps(asdict(n), sort_keys=True)
    return hmac.digest(os.environ["AIMM_API_KEY"].encode(), bericht.encode(), "sha256").hex()


class Keuze(BaseModel):
    notering: Notering
    bewijs: str

    def controleer(self):
        if not hmac.compare_digest(self.bewijs.encode(), handtekening(self.notering).encode()):
            raise HTTPException(422, "Kies een volledige notering uit de zoekresultaten.")
        return self.notering


@app.get("/api/v1/beurzen")
def beurzen():
    """De beurzen waarop je gericht kunt zoeken."""
    return [{"code": code, "naam": beursnaam(code)} for code in ZOEKBEURZEN]


@app.get("/api/v1/aandelen/zoeken")
def zoek(tekst: str | None = Query(None, min_length=1), id: int | None = None, beurs: str | None = None):
    if beurs is not None and beurs not in ZOEKBEURZEN:
        raise HTTPException(422, "Kies een beurs uit de lijst.")
    huidig = None
    if id is not None:
        with verbinding() as db:
            huidig = Aandelen(db).lees(id)
        if not huidig:
            raise HTTPException(404, "Aandeel niet gevonden.")
        tekst = huidig["isin"]

    if not tekst or not tekst.strip():
        raise HTTPException(422, "Vul een zoekterm in.")
    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).zoek(tekst, beurs)
    if antwoord.inhoud is None:
        raise HTTPException(502, "Zoeken mislukt.")
    try:
        groepen = normaliseer(antwoord.inhoud)
    except ValueError:
        raise HTTPException(502, "Zoeken mislukt.") from None

    resultaat = []
    for groep in groepen:
        if huidig and groep.isin and groep.isin != huidig["isin"]:
            continue
        opties = []
        for treffer in groep.treffers:
            n = treffer.notering
            if huidig and n.code == huidig["code"] and not treffer.ontbreekt:
                continue
            opties.append({**asdict(treffer), "beursnaam": beursnaam(n.beurs),
                           "bewijs": None if treffer.ontbreekt else handtekening(n)})
        if opties:
            resultaat.append({"naam": groep.naam, "isin": groep.isin, "opties": opties})
    return resultaat


@app.post("/api/v1/aandelen")
def toevoegen(keuze: Keuze):
    n = keuze.controleer()
    with verbinding() as db:
        aandeel, nieuw = Aandelen(db).voeg_toe(n)
        if not aandeel:
            raise HTTPException(409, "Aandeel inmiddels verwijderd.")
        return {"aandeel": met_beursnaam(aandeel), "nieuw": nieuw}


@app.put("/api/v1/aandelen/{id}")
def wijzigen(id: int, keuze: Keuze):
    n = keuze.controleer()
    with verbinding() as db:
        aandeel = Aandelen(db).wijzig(id, n)
        if not aandeel:
            raise HTTPException(409, "Geen andere notering voor dit aandeel.")
        return {"aandeel": met_beursnaam(aandeel)}


@app.delete("/api/v1/aandelen/{id}", status_code=204)
def verwijderen(id: int) -> None:
    with verbinding() as db:
        if not Aandelen(db).verwijder(id):
            raise HTTPException(404, "Aandeel niet gevonden.")


def normaliseer_levering(inhoud, opgehaald_op, sec=None):
    try:
        return jaarcijfers.normaliseer(inhoud, opgehaald_op.date(), sec)
    except jaarcijfers.GeenBoekjaar as fout:
        raise HTTPException(502, str(fout)) from None
    except ValueError:
        raise HTTPException(502, "Ongeldige levering.") from None


def verwerk(opslag: Jaarcijfers):
    levering = opslag.levering()
    reeks = normaliseer_levering(levering["levering"], levering["opgehaald_op"], levering["sec"])
    opslag.bewaar_reeks(reeks)
    opslag.bewaar_analyse(verdienkracht.analyseer(opslag.reeks()))
    return reeks


@app.post("/api/v1/aandelen/{id}/verdienkracht")
def open_verdienkracht(id: int, code: str, ververs: bool = False):
    def controleer_notering(db):
        aandeel = Aandelen(db).lees(id)
        if not aandeel or aandeel["code"] != code:
            raise HTTPException(409, "De notering is gewijzigd of verwijderd.")

    with verbinding() as db:
        controleer_notering(db)
        opslag = Jaarcijfers(db, id, code)
        if not ververs and (bewaard := opslag.uitkomst()):
            if bewaard["analyse"] is None:
                verwerk(opslag)
            return opslag.uitkomst()

    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).jaarcijfers(code)
    if antwoord.inhoud is None:
        raise HTTPException(502, "EODHD kon geen jaarcijfers leveren.")

    reeks = normaliseer_levering(antwoord.inhoud, antwoord.opgehaald_op)
    sec = None
    if cik := reeks.get("sec_cik"):
        sec = Sec(os.getenv("SEC_CONTACT", "")).cijfers(cik)
        if sec.inhoud is None:
            raise HTTPException(502, sec.fout or "SEC kon geen jaarcijfers leveren.")

    with verbinding() as db:
        controleer_notering(db)
        opslag = Jaarcijfers(db, id, code)
        if ververs and sec is None and ("sec_cik" in reeks or opslag.heeft_sec()):
            raise HTTPException(502, reeks["reden"] or "De nieuwe levering bevat geen SEC-cijfers.")
        if opslag.bewaar_levering(antwoord, ververs, sec):
            verwerkt = verwerk(opslag)
            if ververs and sec and (reden := verwerkt["reden"]):
                # De transactie draait ook de vervanging van de bronleveringen terug.
                raise HTTPException(502, reden)
        return opslag.uitkomst()
