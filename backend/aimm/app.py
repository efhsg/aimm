"""De server van AIMM."""

import hmac
import json
import os
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import datetime
from uuid import UUID

import psycopg
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from .koppelingen import haal_aanvulling, haal_jaarcijfers, zoek_noteringen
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
        overgang(Jaarcijfers(db))
    with ThreadPoolExecutor(max_workers=4) as uitvoerder:
        app.state.uitvoerder = uitvoerder
        app.state.opvragen = {}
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
    antwoord = zoek_noteringen(tekst, beurs)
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


def voorkeur(analyse):
    return analyse["berekend"], bool(analyse["jaren"]), datetime.fromisoformat(analyse["opgehaald_op"])


def bereken(opslag, levering):
    analyse = verdienkracht.analyseer(opslag.reeks(levering))
    opslag.bewaar_analyse(levering, analyse)
    return analyse


def verwerk(opslag, sleutel, levering, kenmerken, *, ververs=False, vorige_sleutel=None):
    reeks = jaarcijfers.normaliseer(opslag.levering(levering), sleutel, kenmerken)
    opslag.bewaar_reeks(levering, reeks)
    analyse = bereken(opslag, levering)
    vorige = opslag.uitkomst(sleutel)
    if ververs:
        bewaard = vorige
        if vorige_sleutel and vorige_sleutel != sleutel and not (vorige and vorige["berekend"]):
            bewaard = opslag.uitkomst(vorige_sleutel) or vorige
        if not analyse["jaren"] or (bewaard and bewaard["berekend"] and not analyse["berekend"]):
            reden = analyse["reden"] or "Voor geen enkel boekjaar is de maat berekenbaar."
            raise ValueError(reden + (" De eerdere cijfers blijven staan." if bewaard else ""))
    if not vorige or voorkeur(analyse) > voorkeur(vorige):
        opslag.kies(sleutel, levering)


def overgang(opslag):
    for (id, isin), codes in opslag.oude_leveringen().items():
        kenmerken = {code: jaarcijfers.identiteit(opslag.oude_levering(id, code), isin, code) for code in codes}
        sleutel, gekoppeld = jaarcijfers.koppelingen(isin, kenmerken)
        opslag.vergrendel(sleutel)
        for code, identiteit in gekoppeld.items():
            levering = opslag.neem_over(sleutel, id, code)
            opslag.koppel(id, sleutel, levering)
            verwerk(opslag, sleutel, levering, identiteit)


def controleer_notering(db, id, code):
    aandeel = Aandelen(db).lees(id, vergrendel=True)
    if not aandeel or aandeel["code"] != code:
        raise HTTPException(409, "De notering is gewijzigd of verwijderd.")
    return aandeel["isin"]


@app.post("/api/v1/aandelen/{id}/verdienkracht")
def open_verdienkracht(id: int, code: str, ververs: bool = False, klik: UUID | None = None):
    # De rijvergrendeling serialiseert ook openen en verversen in de enige API-worker.
    opvragen: dict[tuple[int, str], tuple[Future, set[UUID]]] = app.state.opvragen
    with verbinding() as db:
        isin = controleer_notering(db, id, code)
        opslag = Jaarcijfers(db)
        analyse = opslag.uitkomst(opslag.onderneming(id))
        taak, klikken = opvragen.get((id, code), (None, set()))
        bezig = taak is not None and not taak.done()
        vernieuw = ververs and klik not in klikken
        if not bezig and (vernieuw or (taak is None and analyse is None)):
            taak = app.state.uitvoerder.submit(verzamel, id, code, isin, analyse is not None)
            opvragen[id, code] = taak, klikken
            bezig = True
        # Ook een klik die aansluit bij een lopende taak kan opnieuw binnenkomen.
        if ververs and klik is not None:
            klikken.add(klik)

        fout = taak.result() if taak and not bezig else None
        return {"code": code, "analyse": analyse, "fout": fout,
                "status": "bezig" if bezig else "mislukt" if fout else "gereed"}


def verzamel(id, code, isin, ververs):
    try:
        bestanden = haal_jaarcijfers(code)
        kenmerken = jaarcijfers.identiteit(bestanden, isin, code)
        for bron, identificatie in jaarcijfers.identificatiebronnen(kenmerken, isin).items():
            bestanden.update(haal_aanvulling(bron, identificatie))
            kenmerken = jaarcijfers.identiteit(bestanden, isin, code)
        sleutel = jaarcijfers.onderneming(isin, [kenmerken])
        with verbinding() as db:
            controleer_notering(db, id, code)
            opslag = Jaarcijfers(db)
            jaarcijfers.controleer_koppeling(opslag.onderneming(id), sleutel, kenmerken)
            if not ververs and opslag.uitkomst(sleutel):
                levering = opslag.bewaar_levering(sleutel, bestanden)
                opslag.koppel(id, sleutel, levering)
                return

        for bron, identificatie in jaarcijfers.aanvullende_bronnen(kenmerken).items():
            bestanden.update(haal_aanvulling(bron, identificatie))

        with verbinding() as db:
            controleer_notering(db, id, code)
            opslag = Jaarcijfers(db)
            vorige_sleutel = opslag.onderneming(id)
            jaarcijfers.controleer_koppeling(vorige_sleutel, sleutel, kenmerken)
            opslag.vergrendel(sleutel)
            levering = opslag.bewaar_levering(sleutel, bestanden)
            opslag.koppel(id, sleutel, levering)
            if ververs or not opslag.uitkomst(sleutel):
                verwerk(opslag, sleutel, levering, kenmerken, ververs=ververs, vorige_sleutel=vorige_sleutel)
    except ValueError as fout:
        return str(fout) or "De jaarcijfers konden niet worden verwerkt."
    except HTTPException as fout:
        return fout.detail
    except Exception:
        return "Interne fout bij het ophalen of verwerken van de jaarcijfers."
