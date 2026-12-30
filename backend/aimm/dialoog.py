"""De dialoog bij een aandeel over HTTP: onderdeel van de applicatie.

De applicatie leest de opgeslagen uitkomsten, laat Duiding de opdracht opstellen en legt de beurt via Opslag vast. Het
werkproces voert haar uit. Geen route hier vraagt een financiële bron of een model.
"""

import asyncio
import json
from datetime import UTC, datetime
from hashlib import sha256
from typing import Annotated, Literal
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, BeforeValidator, Field

from . import analyse, duiding
from .opslag import Gesprekken

ACTIEF = ("wacht", "bezig")
OPNIEUW = ("gestopt", "mislukt", "onderbroken")
ONLEESBAAR = "Deze versie van AIMM kan de vastgelegde vorm niet lezen. Stap over op de cijfers van nu of begin een nieuw gesprek."


class Kaart(BaseModel):
    id: str = Field(pattern=r"^[a-z-]{1,40}$")
    naam: str = Field(pattern=r"^[^\[\]\n]{1,100}$")
    keuze: str | None = Field(None, pattern=r"^[a-z0-9]{1,10}$")


class Beurt(BaseModel):
    """Wat de belegger verstuurt. `basis` is het kenmerk van de vastgelegde cijfers. Hun tekst en betekenis bepaalt de server zelf."""
    id: UUID
    nummer: int = Field(ge=1)
    rol: str
    inhoud: dict
    kaarten: list[Kaart] = Field(max_length=20)
    basis: str
    periode: Literal[5, 10]
    dienst: Literal[duiding.DIENSTEN]
    model: str | None = Field(pattern=r"^[\w.:/\[\]-]{1,100}$")  # None is het standaardmodel van de dienst
    denktijd: str = Field(pattern=r"^\w{1,20}$")


class Scherm(BaseModel):
    """Wat het scherm toont: de versies van beide uitkomsten en de waarschuwingen erbij, zoals een mislukte koersopvraag.
    Die waarschuwingen staan nergens opgeslagen, maar begrenzen wel wat de belegger uit de cijfers kan concluderen."""
    verdienkracht: str | None
    prijs: str | None
    status: Literal["gereed", "bezig", "onbekend", "mislukt"]
    fout: str = Field(max_length=5000)
    opmerking: str = Field(max_length=5000)
    prijsfout: str = Field(max_length=5000)
    fouten: dict[str, str] = Field(max_length=20)


def rapporteer(basis, periode, antwoorden=None):
    """Het gesprekspakket bij deze vastgelegde cijfers: `pakket` als tekst en de betekenis van elk cijfer in `cijfers`. Bij opgeslagen
    `antwoorden` per id ook `gelezen`, hun tekst zoals het scherm die toont of None als die niet te lezen is. Rapportage maakt het met
    dezelfde definitie als op het scherm; de applicatie geeft haar wat is vastgelegd, nooit iets uit het verzoek."""
    antwoorden = json.dumps(antwoorden or {})
    verzoek = Request("http://web:3000/api/gesprekspakket", f'{{"periode": {periode}, "inhoud": {_tekst(_inhoud(basis))}, "antwoorden": {antwoorden}}}'.encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(verzoek, timeout=60) as antwoord:
            return json.load(antwoord)
    except HTTPError as fout:
        if fout.code != 422:
            raise HTTPException(503, "AIMM kan de cijfers voor dit bericht nu niet opstellen. Er is niets verstuurd.") from None
        raise HTTPException(422, ONLEESBAAR) from None
    except (OSError, ValueError):
        raise HTTPException(503, "AIMM kan de cijfers voor dit bericht nu niet opstellen. Er is niets verstuurd.") from None


def _tekst(waarde):
    return json.dumps(waarde, ensure_ascii=False, sort_keys=True)


def versie(uitkomst):
    """Kenmerk van een uitkomst zoals het scherm haar toont. Hoort daar de stand van het jaarverslag bij, dan verandert het
    ook als de publicatietermijn verstrijkt: de bedragen blijven gelijk, het vertrouwen erin niet."""
    return uitkomst and sha256(_tekst(uitkomst).encode()).hexdigest()


def _inhoud(tekst):
    """De vastgelegde cijfers, met het antwoord van Analyse of de prijs bij de jaarcijfers past. Dat antwoord ligt niet vast: zo geldt het ook
    voor eerdere gesprekken en verandert hun kenmerk niet. Cijfers die Analyse niet meer leesbaar noemt, krijgen nooit een andere betekenis."""
    inhoud = json.loads(tekst)
    if not analyse.leesbaar(inhoud["verdienkracht"], inhoud["prijs"]):
        raise HTTPException(422, ONLEESBAAR)
    return {**inhoud, "prijs_past": analyse.prijs_past(inhoud["prijs"], inhoud["verdienkracht"])}


def _toon_basis(tekst):
    """`kenmerk` wijst precies deze inhoud aan; `versie` vergelijkt haar cijfers met die op het scherm."""
    inhoud = _inhoud(tekst)
    return {"kenmerk": sha256(tekst.encode()).hexdigest(), "inhoud": inhoud,
            "versie": {deel: versie(inhoud[deel]) for deel in ("verdienkracht", "prijs")}}


def _laatste(beurten, voorwaarde):
    return next((b for b in reversed(beurten) if voorwaarde(b)), None)


def open_tegenvraag(beurten):
    """De beurt met de tegenvraag waarop nog geen voltooid antwoord van de specialist volgde, of None."""
    klaar = _laatste(beurten, lambda b: b["status"] == "klaar")
    return klaar if klaar and klaar["tegenvraag"] else None


def verbind(app: FastAPI, verbinding, notering, lees_basis):
    """`notering(db, id, code)` geeft het aandeel, `lees_basis(db, id, code)` wat er nu aan uitkomsten is opgeslagen
    en of daar iets bruikbaars bij zit."""

    def zoek_basis(gesprekken, aandeel, kenmerk):
        """(nummer, tekst) van de vastgelegde cijfers van deze notering met dit kenmerk."""
        nummer = gesprekken.zoek_basis(kenmerk)
        try:
            tekst = nummer and gesprekken.basis(nummer)
        except ValueError as fout:
            raise HTTPException(422, f"{fout} Er is niets verstuurd. Stap over op de cijfers van nu.") from None
        van = tekst and json.loads(tekst)["aandeel"]
        if not van or (van["isin"], van["code"]) != (aandeel["isin"], aandeel["code"]):
            raise HTTPException(409, "De cijfers bij dit bericht zijn niet vastgelegd. Er is niets verstuurd. Begin een nieuw gesprek.")
        return nummer, tekst

    def stel_op(db, id, code, gid, beurt):
        """De opdracht voor deze beurt in dit gesprek, met wat er vastgelegd moet worden. Bewaart niets."""
        gesprekken, aandeel = Gesprekken(db), notering(db, id, code)
        gesprek, beurten = gesprekken.gesprek(gid), gesprekken.beurten(gid)
        if gesprek and (gesprek["isin"], gesprek["code"]) != (aandeel["isin"], code):
            raise HTTPException(409, "Dit gesprek hoort bij een andere notering.")
        basis, inhoud = zoek_basis(gesprekken, aandeel, beurt.basis)
        klaar = [b for b in beurten if b["status"] not in ACTIEF]
        citaten = duiding.geciteerd(beurt.inhoud)
        rapport = rapporteer(inhoud, beurt.periode, {str(b["id"]): b["antwoord"] for b in klaar if str(b["id"]) in citaten})
        # Verslagtekst gaat alleen mee als de belegger over klant en concurrentie praat; het scherm toont haar dan vooraf.
        verslag = any(k.id == "klant" for k in beurt.kaarten) and (json.loads(inhoud).get("verslagtekst") or {"passages": [], "reden": None})
        # Alleen wat de dienst werkelijk ontving, telt als eerdere beurt.
        vorige, vraag = _laatste(beurten, lambda b: b["sessie"]), open_tegenvraag(beurten)
        anders = vorige and (vorige["periode"], vorige["basis"]) != (beurt.periode, basis)
        bronnen = duiding.Bronnen(
            beurten={str(b["id"]): {**{v: b[v] for v in ("nummer", "rol")}, "gelezen": rapport["gelezen"].get(str(b["id"])),
                                    "historie": (b["periode"], b["basis"]) != (beurt.periode, basis)} for b in klaar},
            cijfers={c["id"]: c for c in rapport["cijfers"]}, basis=beurt.basis, periode=beurt.periode)
        try:
            opdracht = duiding.stel_op(
                bedrijf=aandeel["naam"], rol=beurt.rol, cijferpakket=rapport["pakket"], inhoud=beurt.inhoud,
                # De ingang Kwaliteitsoordeel toont zelf geen cijfers en is dus geen kaart om naar te verwijzen.
                kaarten=[k.model_dump() for k in beurt.kaarten if k.id != "kwaliteit"], bronnen=bronnen, verslag=verslag or None,
                oordeel=any(k.id == "kwaliteit" for k in beurt.kaarten),
                eerste=not any(b["status"] == "klaar" and not b["tegenvraag"] for b in beurten),
                vorige_rol=vorige and vorige["rol"], nieuwe_basis=bool(anders), tegenvraag=vraag and vraag["tegenvraag"]["vraag"])
        except duiding.Opdrachtfout as fout:
            raise HTTPException(422, str(fout)) from None
        return aandeel, basis, rapport["pakket"], opdracht, vraag and vraag["id"]

    def lees(db, gid):
        gesprekken = Gesprekken(db)
        gesprekken.onderbreek()
        gesprek = gesprekken.gesprek(gid)
        if not gesprek:
            raise HTTPException(404, "Dit gesprek bestaat niet.")
        beurten = gesprekken.beurten(gid)
        vraag = open_tegenvraag(beurten)
        velden = ("id", "nummer", "poging_van", "antwoord_op", "inhoud", "vraag", "schemaversie", "rol", "kaarten", "basis", "basiskenmerk", "periode",
                  "status", "stoppen", "model", "gevraagd_model", "gevraagde_denktijd", "antwoord", "tegenvraag", "vervolg", "context", "mededeling", "raadpleging", "fout", "gemaakt_op", "gewijzigd_op")
        return {"id": gid, "onderwerp": gesprek["onderwerp"], "dienst": gesprek["dienst"], "sessie_verloren": gesprek["sessie_verloren"],
                "open_tegenvraag": vraag and vraag["id"],
                "nu": datetime.now(UTC),  # zo rekent het scherm de duur van een beurt uit zonder de klok van het apparaat te vertrouwen
                "beurten": [{**{v: b[v] for v in velden}, "lengte": len(b["antwoord"]),
                             **duiding.aangewezen(b["antwoord"], b["verwijzingen"])} for b in beurten]}

    def vrij(gesprek, beurten):
        if gesprek["sessie_verloren"]:
            raise HTTPException(409, f"De sessie bij {gesprek['dienst']} bestaat niet meer. Begin een nieuw gesprek om verder te vragen.")
        if any(b["status"] in ACTIEF for b in beurten):
            raise HTTPException(409, "In dit gesprek loopt al een beurt.")

    @app.post("/api/v1/aandelen/{id}/gespreksbasis")
    def leg_vast(id: int, code: str, scherm: Scherm):
        """Leg de cijfers van het scherm vast voor een gesprek. Is er intussen iets anders opgeslagen, dan weigert dit:
        de specialist krijgt nooit andere cijfers dan de belegger ziet."""
        with verbinding() as db:
            inhoud, bruikbaar = lees_basis(db, id, code)
            if any(versie(inhoud[deel]) != getattr(scherm, deel) for deel in ("verdienkracht", "prijs")):
                raise HTTPException(409, "Het scherm toont andere cijfers of waarschuwingen dan nu gelden.")
            if not bruikbaar:
                raise HTTPException(422, " ".join(filter(None, [
                    "Er zijn nog geen bruikbare cijfers bij deze notering.", scherm.fout or (inhoud["verdienkracht"] or {}).get("reden")])))
            tekst = _tekst({**inhoud, **scherm.model_dump(exclude={"verdienkracht", "prijs"})})
            Gesprekken(db).bewaar_basis(tekst)
            return _toon_basis(tekst)

    @app.get("/api/v1/aandelen/{id}/gespreksbasis")
    def vastgelegd(id: int, code: str, kenmerk: str):
        with verbinding() as db:
            return _toon_basis(zoek_basis(Gesprekken(db), notering(db, id, code), kenmerk)[1])

    @app.get("/api/v1/aandelen/{id}/gesprekspakket")
    def gesprekspakket(id: int, code: str, kenmerk: str, periode: Annotated[Literal[5, 10], BeforeValidator(int)]):
        """Wat er van deze vastgelegde cijfers met een bericht meegaat, om vooraf te zien en uit te kiezen."""
        with verbinding() as db:
            inhoud = zoek_basis(Gesprekken(db), notering(db, id, code), kenmerk)[1]
        return rapporteer(inhoud, periode)

    @app.get("/api/v1/gespreksmodellen")
    def modellen():
        """Waaruit de belegger kiest: elke dienst met haar modellen, zoals het werkproces die ophaalde, en het verbruik dat zij het laatst meldde."""
        with verbinding() as db:
            gesprekken = Gesprekken(db)
            return [{"dienst": dienst, **(gesprekken.modellen(dienst) or {"modellen": None, "fout": "AIMM heeft haar nog niet opgehaald."}),
                     "verbruik": duiding.geldend(gesprekken.verbruik(dienst))}
                    for dienst in duiding.DIENSTEN]

    @app.get("/api/v1/aandelen/{id}/gesprekken")
    def lijst(id: int, code: str):
        with verbinding() as db:
            aandeel, gesprekken = notering(db, id, code), Gesprekken(db)
            gesprekken.onderbreek()
            return gesprekken.lijst(aandeel["isin"], code)

    @app.post("/api/v1/aandelen/{id}/gesprekken/{gid}/opdracht")
    def opdracht(id: int, gid: UUID, code: str, beurt: Beurt):
        """De tekst die deze beurt naar de dienst stuurt en de vraag daarin, zonder iets te bewaren of te versturen."""
        with verbinding() as db:
            opdracht = stel_op(db, id, code, gid, beurt)[3]
            return {"tekst": opdracht.tekst, "vraag": opdracht.vraag}

    @app.post("/api/v1/aandelen/{id}/gesprekken/{gid}/beurten")
    def verstuur(id: int, gid: UUID, code: str, beurt: Beurt):
        def al_verstuurd(beurten):
            """Of dezelfde verzending nogmaals binnenkomt."""
            bekend = next((b for b in beurten if b["id"] == beurt.id), None)
            # Een standaardmodel krijgt pas een naam als de beurt begint.
            if bekend and (bekend["inhoud"], bekend["rol"], bekend["gevraagde_denktijd"], beurt.model and bekend["gevraagd_model"]) != (
                    beurt.inhoud, beurt.rol, beurt.denktijd, beurt.model):
                raise HTTPException(409, "Je vorige bericht is al verstuurd. Dit gewijzigde bericht is nog niet verstuurd.")
            return bekend is not None

        with verbinding() as db:
            gesprekken = Gesprekken(db)
            if al_verstuurd(gesprekken.beurten(gid)):
                return lees(db, gid)
            # Het nummer bewaakt dat de opdracht op alle beurten rust.
            aandeel, basis, pakket, opdracht, tegenvraag = stel_op(db, id, code, gid, beurt)
            naam = beurt.kaarten[0].naam if beurt.kaarten else f"{aandeel['naam']} in het algemeen"
            gesprekken.begin(gid, aandeel["isin"], code, naam, beurt.dienst)
            gesprek = gesprekken.gesprek(gid, vergrendel=True)
            if gesprek["dienst"] != beurt.dienst:
                raise HTTPException(409, f"Dit gesprek loopt met {gesprek['dienst']}. Begin een nieuw gesprek om {beurt.dienst} iets te vragen. Er is niets verstuurd.")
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
                kaarten=[k.model_dump() for k in beurt.kaarten], basis=basis, periode=beurt.periode,
                pakket=pakket, modelinvoer=opdracht.tekst, verwijzingen=opdracht.verwijzingen, gevraagd_model=beurt.model, gevraagde_denktijd=beurt.denktijd)
            return lees(db, gid)

    @app.post("/api/v1/gesprekken/{gid}/beurten/{bid}/opnieuw")
    def opnieuw(gid: UUID, bid: UUID, nieuw: UUID):
        """Een nieuwe poging met dezelfde vraag, cijfers, opdracht, model en denktijd. `nieuw` maakt een herhaald verzoek onschadelijk."""
        with verbinding() as db:
            gesprekken = Gesprekken(db)
            gesprek = gesprekken.gesprek(gid, vergrendel=True)
            beurten = gesprekken.beurten(gid)
            if not beurten or beurten[-1]["id"] != nieuw:
                if not beurten or beurten[-1]["id"] != bid or beurten[-1]["status"] not in OPNIEUW:
                    raise HTTPException(409, "Deze beurt is niet opnieuw te proberen.")
                vrij(gesprek, beurten)
                zelfde = ("antwoord_op", "inhoud", "schemaversie", "vraag", "rol", "instructieversie", "kaarten", "basis", "periode",
                          "pakket", "modelinvoer", "verwijzingen", "gevraagd_model")
                gesprekken.voeg_toe(id=nieuw, gesprek=gid, nummer=len(beurten) + 1, poging_van=bid,
                                    gevraagde_denktijd=beurten[-1]["gevraagde_denktijd"] or duiding.standaarddenktijd(), **{v: beurten[-1][v] for v in zelfde})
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
                basis = tekst and _toon_basis(tekst)
            except HTTPException as reden:
                fout = reden.detail
            except ValueError as reden:
                fout = str(reden)
            return {"basis": basis, "fout": fout, "modelinvoer": beurt["modelinvoer"], "instructieversie": beurt["instructieversie"]}

    @app.get("/api/v1/gesprekken/{gid}/beurten/{bid}/voortgang")
    async def voortgang(gid: UUID, bid: UUID, vanaf: int = 0, last_event_id: Annotated[int | None, Header()] = None):
        """Het antwoord vanaf teken `vanaf` met wat de specialist meldde en raadpleegde, of vanaf de laatst ontvangen gebeurtenis na een verbroken verbinding."""
        def stand(plek):
            with verbinding() as db:
                gesprekken = Gesprekken(db)
                gesprekken.onderbreek()
                return gesprekken.voortgang(bid, plek)

        async def stroom(plek):
            stil, vorige = 0, None
            while (nu := await run_in_threadpool(stand, plek)) is not None:
                stand_nu = {v: nu[v] for v in ("status", "mededeling", "raadpleging")}
                if nu["tekst"] or stand_nu != vorige:
                    gegevens = json.dumps({"vanaf": plek, "tekst": nu["tekst"], **stand_nu})
                    plek, vorige, stil = max(plek, nu["lengte"]), stand_nu, 0
                    soort = "deel" if nu["status"] in ACTIEF else "einde"
                    yield f"id: {plek}\nevent: {soort}\ndata: {gegevens}\n\n"
                    if soort == "einde":
                        return
                elif (stil := stil + 1) % 30 == 0:
                    yield ": \n\n"
                await asyncio.sleep(0.4)

        return StreamingResponse(stroom(vanaf if last_event_id is None else last_event_id), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store, no-transform"})
