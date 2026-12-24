"""De dialoog bij een aandeel over HTTP: onderdeel van de applicatie.

De applicatie leest de opgeslagen uitkomsten, laat Duiding de opdracht opstellen en legt de beurt via Opslag vast. Het
werkproces voert haar uit. Geen route hier vraagt een financiële bron of een model.
"""

import asyncio
import json
from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import duiding
from .opslag import Gesprekken

ACTIEF = ("wacht", "bezig")
OPNIEUW = ("gestopt", "mislukt", "onderbroken")


class Kaart(BaseModel):
    id: str = Field(pattern=r"^[a-z-]{1,40}$")
    naam: str = Field(pattern=r"^[^\[\]\n]{1,100}$")


class Beurt(BaseModel):
    """Wat de belegger verstuurt. `basis` is het kenmerk van de getoonde cijfers, `pakket` hun tekst volgens Rapportage."""
    id: UUID
    nummer: int = Field(ge=1)
    rol: str
    inhoud: dict
    kaarten: list[Kaart] = Field(max_length=20)
    basis: str
    periode: Literal[5, 10]
    pakket: str = Field(min_length=1)


def _digest(waarde):
    return sha256(json.dumps(waarde, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _tekst(inhoud):
    return json.dumps(inhoud, ensure_ascii=False, sort_keys=True)


def _toon_basis(tekst, inhoud):
    """`kenmerk` wijst precies deze inhoud aan. `versie` verandert alleen met de cijfers, niet met de verwachting van
    een volgend jaarverslag of een melding over een bronbestand."""
    verdienkracht = {k: v for k, v in (inhoud["verdienkracht"] or {}).items() if k != "jaarverslag"}
    return {"kenmerk": sha256(tekst.encode()).hexdigest(), "inhoud": inhoud,
            "versie": {"verdienkracht": _digest(verdienkracht), "prijs": _digest(inhoud["prijs"])}}


def _laatste(beurten, voorwaarde):
    return next((b for b in reversed(beurten) if voorwaarde(b)), None)


def open_tegenvraag(beurten):
    """De beurt met de tegenvraag waarop nog geen voltooid antwoord van de specialist volgde, of None."""
    klaar = _laatste(beurten, lambda b: b["status"] == "klaar")
    return klaar if klaar and klaar["tegenvraag"] else None


def verbind(app: FastAPI, verbinding, notering, lees_basis):
    """`notering(db, id, code)` geeft het aandeel, `lees_basis(db, id, code)` wat er nu aan cijfers is opgeslagen en
    waarom daar niets bruikbaars bij zit."""

    def huidige_basis(db, id, code):
        inhoud, reden = lees_basis(db, id, code)
        # Via JSON, zodat de getoonde inhoud gelijk is aan de later vastgelegde.
        tekst = _tekst(inhoud)
        return tekst, {**_toon_basis(tekst, json.loads(tekst)), "reden": reden}

    def stel_op(db, id, code, gid, beurt):
        """De opdracht voor deze beurt in dit gesprek, met wat er vastgelegd moet worden. Bewaart niets."""
        gesprekken, aandeel = Gesprekken(db), notering(db, id, code)
        gesprek, beurten = gesprekken.gesprek(gid), gesprekken.beurten(gid)
        if gesprek and (gesprek["isin"], gesprek["code"]) != (aandeel["isin"], code):
            raise HTTPException(409, "Dit gesprek hoort bij een andere notering.")
        basis = None
        for id_ in {b["basis"] for b in beurten}:
            if (tekst := gesprekken.basis(id_)) and sha256(tekst.encode()).hexdigest() == beurt.basis:
                basis = tekst
        if basis is None:
            basis, huidig = huidige_basis(db, id, code)
            if huidig["kenmerk"] != beurt.basis:
                raise HTTPException(409, "De cijfers zijn intussen gewijzigd. Er is niets verstuurd. Bekijk wat je nu meestuurt en verstuur opnieuw.")
            if huidig["reden"]:
                raise HTTPException(422, huidig["reden"])
        # Alleen wat Codex werkelijk ontving, telt als eerdere beurt.
        vorige, vraag = _laatste(beurten, lambda b: b["sessie"]), open_tegenvraag(beurten)
        anders = vorige and (vorige["periode"] != beurt.periode or gesprekken.basis(vorige["basis"]) != basis)
        try:
            opdracht = duiding.stel_op(
                bedrijf=aandeel["naam"], rol=beurt.rol, cijferpakket=beurt.pakket, inhoud=beurt.inhoud,
                kaarten=[k.model_dump() for k in beurt.kaarten],
                eerste=not any(b["status"] == "klaar" and not b["tegenvraag"] for b in beurten),
                vorige_rol=vorige and vorige["rol"], nieuwe_basis=bool(anders), tegenvraag=vraag and vraag["tegenvraag"]["vraag"])
        except duiding.Opdrachtfout as fout:
            raise HTTPException(422, str(fout)) from None
        return aandeel, basis, opdracht, vraag and vraag["id"]

    def lees(db, gid):
        gesprekken = Gesprekken(db)
        gesprekken.onderbreek()
        gesprek = gesprekken.gesprek(gid)
        if not gesprek:
            raise HTTPException(404, "Dit gesprek bestaat niet.")
        beurten = gesprekken.beurten(gid)
        vraag = open_tegenvraag(beurten)
        velden = ("id", "nummer", "poging_van", "antwoord_op", "inhoud", "schemaversie", "rol", "kaarten", "basis", "periode",
                  "status", "stoppen", "model", "antwoord", "tegenvraag", "fout", "gemaakt_op", "gewijzigd_op")
        return {"id": gid, "onderwerp": gesprek["onderwerp"], "dienst": gesprek["dienst"], "sessie_verloren": gesprek["sessie_verloren"],
                "open_tegenvraag": vraag and vraag["id"],
                "beurten": [{**{v: b[v] for v in velden}, "lengte": len(b["antwoord"])} for b in beurten]}

    def vrij(gesprek, beurten):
        if gesprek["sessie_verloren"]:
            raise HTTPException(409, "De sessie bij Codex bestaat niet meer. Begin een nieuw gesprek om verder te vragen.")
        if any(b["status"] in ACTIEF for b in beurten):
            raise HTTPException(409, "In dit gesprek loopt al een beurt.")

    @app.get("/api/v1/aandelen/{id}/gespreksbasis")
    def gespreksbasis(id: int, code: str):
        with verbinding() as db:
            return huidige_basis(db, id, code)[1]

    @app.get("/api/v1/aandelen/{id}/gesprekken")
    def lijst(id: int, code: str):
        with verbinding() as db:
            aandeel, gesprekken = notering(db, id, code), Gesprekken(db)
            gesprekken.onderbreek()
            return gesprekken.lijst(aandeel["isin"], code)

    @app.post("/api/v1/aandelen/{id}/gesprekken/{gid}/opdracht")
    def opdracht(id: int, gid: UUID, code: str, beurt: Beurt):
        """De tekst die deze beurt naar Codex stuurt, zonder iets te bewaren of te versturen."""
        with verbinding() as db:
            return {"tekst": stel_op(db, id, code, gid, beurt)[2].tekst}

    @app.post("/api/v1/aandelen/{id}/gesprekken/{gid}/beurten")
    def verstuur(id: int, gid: UUID, code: str, beurt: Beurt):
        def al_verstuurd(beurten):
            """Of dezelfde verzending nogmaals binnenkomt."""
            bekend = next((b for b in beurten if b["id"] == beurt.id), None)
            if bekend and (bekend["inhoud"], bekend["rol"]) != (beurt.inhoud, beurt.rol):
                raise HTTPException(409, "Je vorige bericht is al verstuurd. Deze gewijzigde tekst is nog niet verstuurd.")
            return bekend is not None

        with verbinding() as db:
            gesprekken = Gesprekken(db)
            if al_verstuurd(gesprekken.beurten(gid)):
                return lees(db, gid)
            # Het bijwerken van opgeslagen cijfers legt tussentijds vast. Vergrendel dus pas daarna; het nummer bewaakt
            # dat de opdracht op alle beurten rust.
            aandeel, basis, opdracht, tegenvraag = stel_op(db, id, code, gid, beurt)
            naam = beurt.kaarten[0].naam if beurt.kaarten else f"{aandeel['naam']} in het algemeen"
            gesprekken.begin(gid, aandeel["isin"], code, naam, duiding.DIENST)
            gesprek = gesprekken.gesprek(gid, vergrendel=True)
            gesprekken.onderbreek()
            beurten = gesprekken.beurten(gid)
            if al_verstuurd(beurten):
                return lees(db, gid)
            vrij(gesprek, beurten)
            if beurt.nummer != len(beurten) + 1:
                raise HTTPException(409, "Dit gesprek is in een ander venster verdergegaan. Lees eerst wat erbij is gekomen.")
            gesprekken.voeg_toe(
                id=beurt.id, gesprek=gid, nummer=beurt.nummer, antwoord_op=tegenvraag, inhoud=beurt.inhoud,
                schemaversie=duiding.SCHEMAVERSIE, vraag=opdracht.vraag, rol=beurt.rol, instructieversie=opdracht.instructieversie,
                kaarten=[k.model_dump() for k in beurt.kaarten], basis=gesprekken.bewaar_basis(basis), periode=beurt.periode,
                pakket=beurt.pakket, modelinvoer=opdracht.tekst)
            return lees(db, gid)

    @app.post("/api/v1/gesprekken/{gid}/beurten/{bid}/opnieuw")
    def opnieuw(gid: UUID, bid: UUID, nieuw: UUID):
        """Een nieuwe poging met dezelfde vraag, cijfers en opdracht. `nieuw` maakt een herhaald verzoek onschadelijk."""
        with verbinding() as db:
            gesprekken = Gesprekken(db)
            gesprek = gesprekken.gesprek(gid, vergrendel=True)
            beurten = gesprekken.beurten(gid)
            if not beurten or beurten[-1]["id"] != nieuw:
                if not beurten or beurten[-1]["id"] != bid or beurten[-1]["status"] not in OPNIEUW:
                    raise HTTPException(409, "Deze beurt is niet opnieuw te proberen.")
                vrij(gesprek, beurten)
                zelfde = ("antwoord_op", "inhoud", "schemaversie", "vraag", "rol", "instructieversie", "kaarten", "basis", "periode",
                          "pakket", "modelinvoer")
                gesprekken.voeg_toe(id=nieuw, gesprek=gid, nummer=len(beurten) + 1, poging_van=bid, **{v: beurten[-1][v] for v in zelfde})
            return lees(db, gid)

    @app.post("/api/v1/gesprekken/{gid}/beurten/{bid}/stop")
    def stop(gid: UUID, bid: UUID):
        with verbinding() as db:
            Gesprekken(db).vraag_stop(bid)
            return lees(db, gid)

    @app.get("/api/v1/gesprekken/{gid}")
    def gesprek(gid: UUID):
        with verbinding() as db:
            return lees(db, gid)

    @app.get("/api/v1/gesprekken/{gid}/beurten/{bid}")
    def meegestuurd(gid: UUID, bid: UUID):
        """De vastgelegde cijfers en de letterlijke modelinvoer van één beurt."""
        with verbinding() as db:
            gesprekken = Gesprekken(db)
            beurt = next((b for b in gesprekken.beurten(gid) if b["id"] == bid), None)
            if not beurt:
                raise HTTPException(404, "Deze beurt bestaat niet.")
            basis, fout = None, None
            try:
                tekst = gesprekken.basis(beurt["basis"])
                basis = tekst and _toon_basis(tekst, json.loads(tekst))
            except ValueError as reden:
                fout = str(reden)
            return {"basis": basis, "fout": fout, "modelinvoer": beurt["modelinvoer"], "instructieversie": beurt["instructieversie"]}

    @app.get("/api/v1/gesprekken/{gid}/beurten/{bid}/voortgang")
    async def voortgang(gid: UUID, bid: UUID, vanaf: int = 0, last_event_id: Annotated[int | None, Header()] = None):
        """Het antwoord vanaf teken `vanaf`, of vanaf de laatst ontvangen gebeurtenis na een verbroken verbinding."""
        def stand(plek):
            with verbinding() as db:
                gesprekken = Gesprekken(db)
                gesprekken.onderbreek()
                return gesprekken.voortgang(bid, plek)

        async def stroom(plek):
            stil, vorige = 0, None
            while (nu := await run_in_threadpool(stand, plek)) is not None:
                if nu["tekst"] or nu["status"] != vorige:
                    gegevens = json.dumps({"vanaf": plek, "tekst": nu["tekst"], "status": nu["status"]})
                    plek, vorige, stil = max(plek, nu["lengte"]), nu["status"], 0
                    soort = "deel" if vorige in ACTIEF else "einde"
                    yield f"id: {plek}\nevent: {soort}\ndata: {gegevens}\n\n"
                    if soort == "einde":
                        return
                elif (stil := stil + 1) % 30 == 0:
                    yield ": \n\n"
                await asyncio.sleep(0.4)

        return StreamingResponse(stroom(vanaf if last_event_id is None else last_event_id), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store, no-transform"})
