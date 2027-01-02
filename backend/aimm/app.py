"""De server van AIMM."""

import hmac
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, suppress
from dataclasses import asdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID
from zoneinfo import ZoneInfo

import psycopg
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from pydantic import Base64Bytes, BaseModel, ConfigDict, Field, field_validator

from .bronlevering import bevestigingen, lever
from .ophalen import haal_beursberichten, haal_prijsbron, zoek_cusips, zoek_isins, zoek_kenmerken, zoek_koppeling, zoek_noteringen
from .noteringen import ZOEKBEURZEN, Notering, beursnaam, gekoppeld, geldig_isin, isins_uit_cusips, isins_uit_firds, kenmerken, lees_bron, normaliseer
from .opslag import (Aandelen, Beslissingen, Bezit, Bronfout, Gesprekken, Jaarcijfers, Leesfout, Lijsten, Ontbreekt, Ophaalacties, Ophaalstand, Prijzen, Renten, Waarderingen,
                     bereikbaar, broncache as _broncache, vul_kernen)
from .opruimen import ruim_op
from . import analyse, dialoog, normalisatie
from .toegang import beveilig


def verbinding():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)


def broncache():
    """De broncache van deze omgeving, met wat Normalisatie over een sleutel beslist."""
    return _broncache(normalisatie.voorlopig)


@asynccontextmanager
async def levensduur(app: FastAPI):
    with verbinding() as db:
        Aandelen(db).initialiseer()
        Lijsten(db).initialiseer()
        Bezit(db).initialiseer()
        Gesprekken(db).initialiseer()
        Waarderingen(db).initialiseer()
        Beslissingen(db).initialiseer()
        Ophaalacties(db).initialiseer()
        # De enige API-worker is vervangen. Zijn onafgeronde taken bestaan niet meer.
        Ophaalacties(db).onderbreek("Ophalen onderbroken. Kies Opnieuw ophalen om het nogmaals te proberen.")
        # Elke schrijfactie geeft de kern zelf mee; dit herstelt wat een eerdere versie of een teruggezette back-up achterliet.
        for wat, fout in vul_kernen(db, reeks=normalisatie.kern, uitkomst=lambda naam, uitkomst: ANALYSES[naam].kern(uitkomst),
                                    gegevens=analyse.gegevenskern, prijs=analyse.prijskern, bron=normalisatie.bronkern):
            print(f"{wat}: geen kern voor Mijn aandelen: {fout!r}", flush=True)
        opslag = Jaarcijfers(db)
        for aandeel in Aandelen(db).lijst():
            sleutel = opslag.onderneming(aandeel["id"])
            for regel in sleutel and bronmeldingen(opslag, opslag.actuele_levering(sleutel)) or ():
                print(f"{aandeel['naam']}: {regel}", flush=True)
    with ThreadPoolExecutor(max_workers=4) as uitvoerder, ThreadPoolExecutor(max_workers=2) as firds:
        app.state.uitvoerder, app.state.firds = uitvoerder, firds
        uitvoerder.submit(werk_alles_bij)
        yield


app = FastAPI(title="AIMM", lifespan=levensduur)
beveilig(app)


@app.get("/api/gezond")
def gezond() -> dict[str, str]:
    with verbinding() as database:
        bereikbaar(database)
    return {"status": "in orde"}


def met_beursnaam(aandeel: dict) -> dict:
    return {**aandeel, "beursnaam": beursnaam(aandeel["beurs"])}


def werk_indelingen_bij(db):
    """Leg de indeling vast van elke levering in database en register die nog niet is beoordeeld, zonder bronvraag.

    Geeft wat nu afwijkt: per levering met onleesbaar bewijs de indeling die nog geldt, de reden per levering, en waarom het
    register niet te lezen is of None. Is alleen GLEIF of FIRDS onleesbaar, dan geldt wat de bestanden zonder die registers
    bewijzen; anders geldt niets. Dat wordt niet bewaard, zodat herstel van het bestand vanzelf doorwerkt."""
    opslag, nu, onleesbaar, registerfout = Jaarcijfers(db), {}, {}, None
    try:
        opslag.neem_register_op()
    except (Ontbreekt, ValueError) as fout:
        registerfout = str(fout)
    for levering, beoordeeld in opslag.met_koppeling():
        try:
            bron = opslag.identificatie(levering)
        except Bronfout as fout:
            onleesbaar[levering] = str(fout)
            try:
                nu[levering] = normalisatie.indeling(opslag.zonder_register(levering, *normalisatie.REGISTERS))
            except Bronfout as fout:
                nu[levering], onleesbaar[levering] = None, str(fout)
        else:
            if not beoordeeld:
                opslag.bewaar_indeling(levering, normalisatie.indeling(bron))
                opslag.bewaar_bevestigt(levering, normalisatie.bevestigt(bron))
    db.commit()
    return nu, onleesbaar, registerfout


def met_indeling(db, *aandelen):
    """De aandelen zoals Mijn aandelen ze toont, met de sector en industrie van hun onderneming, zonder bronvraag.
    Zonder sector zegt `stand` waarom: `nieuw` (nog niet opgevraagd), `bezig`, `mislukt` of `onbekend`, met de reden."""
    nu, onleesbaar, registerfout = werk_indelingen_bij(db)
    leveringen, uit = Jaarcijfers(db).indelingen(nu), []
    ophaalstanden = Ophaalacties(db).standen()
    for a in aandelen:
        van = leveringen.get(a["id"], ())
        keuze = normalisatie.kies_indeling(van) or dict.fromkeys(("id", "gekoppeld_op", "bevestigd", "bron", "opgehaald_op", "sector", "industrie", "waarschuwing", "reden"))
        opvraag = ophaalstanden.get((a["id"], a["code"]), Ophaalstand())
        stand, reden = "bekend", None
        if not keuze["sector"]:
            # Een bevestigd of nu onleesbaar bestand van na het begin van de opvraag zegt meer over de sector dan haar latere fout.
            leesfout = None if keuze["bevestigd"] else onleesbaar.get(keuze["id"])
            moment = keuze["gekoppeld_op"] if keuze["bevestigd"] or leesfout else None
            if opvraag.bezig:
                stand = "bezig"
            elif opvraag.fout and not (moment and opvraag.begonnen_op and moment >= opvraag.begonnen_op):
                stand, reden = "mislukt", opvraag.fout
            elif van or registerfout:
                stand, reden = "onbekend", leesfout or keuze["reden"] or registerfout
            else:
                stand = "nieuw"
        # Een nieuwer bestand of een register dat niet te lezen is, kan een andere indeling noemen.
        nieuwer = [keuze["waarschuwing"], *(onleesbaar[v["id"]] for v in van
                   if keuze["bevestigd"] and v["id"] in onleesbaar and v["opgehaald_op"] > keuze["gekoppeld_op"]), registerfout]
        uit.append({**met_beursnaam(a), "indeling": {
            **{k: keuze[k] for k in ("sector", "industrie", "bron", "opgehaald_op")},
            "stand": stand, "reden": reden, "opmerking": " ".join(filter(None, nieuwer)) or None}})
    return uit


@app.get("/api/v1/aandelen")
def lijst():
    with verbinding() as db:
        return met_indeling(db, *Aandelen(db).lijst())


def handtekening(n: Notering) -> str:
    # Alleen volledige zoektreffers mogen ongewijzigd terugkomen, zonder nieuwe bronvraag.
    return _onderteken("notering", asdict(n))


def _onderteken(soort, inhoud):
    bericht = f"{soort}:" + json.dumps(inhoud, sort_keys=True)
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


def lees_antwoord(antwoord, lees):
    """Het gelezen antwoord. ValueError als de bron niet of onleesbaar antwoordt."""
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout)
    return lees_bron(lees, antwoord.inhoud)


def zoek_koppelingen(codes: set[str]) -> tuple[dict[str, set[str]], bool]:
    """De ISIN's die EODHD aan deze noteringscodes koppelt, en of elke bron antwoordde.

    Andere bronnen leveren alleen kandidaten: de SEC het ISIN uit de CUSIP bij een Amerikaanse ticker, en voor wat dan nog
    open is ESMA FIRDS alle ISIN's van de onderneming waarvan EODHD bij die notering de LEI noemt. Alleen ID Mapping,
    gevraagd per ISIN, bewijst welke notering bij welk ISIN hoort."""
    koppeling, getoetst = {}, set()
    amerikaans = {code for code in codes if code.endswith(".US")}
    sec, volledig = isins_uit_cusips(zoek_cusips(), amerikaans) if amerikaans else ({}, True)

    def probeer(vraag):
        nonlocal volledig
        try:
            return vraag()
        except ValueError:
            volledig = False

    def alle(vraag, waarden):
        return [a for taak in [uitvoerder.submit(vraag, w) for w in waarden] if (a := probeer(taak.result))]

    def toets(isins):
        for antwoord in alle(lambda isin: lees_antwoord(zoek_koppeling(isin), lambda inhoud: gekoppeld(inhoud, isin)), isins - getoetst):
            for code, genoemd in antwoord.items():
                koppeling.setdefault(code, set()).update(genoemd)
        getoetst.update(isins)

    with ThreadPoolExecutor(max_workers=16) as uitvoerder:
        toets(set(sec.values()))
        genoemd_bij = alle(lambda code: (code, *lees_antwoord(zoek_kenmerken(code), kenmerken)), codes - koppeling.keys())
        leis = set().union(*(leis for _, leis, _ in genoemd_bij))
        toets(leis and probeer(lambda: lees_antwoord(zoek_isins(leis), isins_uit_firds)) or set())
    # Noemt de SEC bij de ticker een andere CUSIP dan in het gekoppelde ISIN zit, dan spreken de bronnen elkaar tegen.
    for code, isin in sec.items():
        if any(genoemd[2:11] != isin[2:11] for genoemd in koppeling.get(code, ())):
            koppeling[code].add(isin)
    # Ook een ISIN dat EODHD bij de notering zelf noemt, telt mee: wijkt het af, dan is de koppeling niet eenduidig.
    for code, _, isins in genoemd_bij:
        if code in koppeling:
            koppeling[code] |= isins
    return koppeling, volledig


def bewijs_isin(inhoud: bytes, tekst: str):
    """De treffers, en waarom een treffer zonder ISIN niet te kiezen is. Een ontbrekend ISIN komt uit de zoekterm als die een
    volledig ISIN is, en anders uit `zoek_koppelingen`; het telt alleen als EODHD de notering daaraan koppelt.
    Noemt het zoeken bij een gezocht ISIN een ander ISIN, dan toetst dezelfde koppeling ook die treffer."""
    groepen = normaliseer(inhoud)
    isin = geldig_isin(tekst)
    if all(groep.isin and isin in (None, groep.isin) for groep in groepen):
        return groepen, None
    if isin:
        try:
            koppeling = lees_antwoord(zoek_koppeling(isin), lambda inhoud: gekoppeld(inhoud, isin))
        except ValueError:
            return groepen, f"AIMM kon niet controleren of {isin} bij deze notering hoort. Probeer het later opnieuw."
        return normaliseer(inhoud, koppeling), f"Niet eenduidig bevestigd dat {isin} bij deze notering hoort. Kies een andere notering of controleer het ISIN."
    koppeling, volledig = zoek_koppelingen({t.notering.code for groep in groepen if not groep.isin for t in groep.treffers
                                            if t.notering.ticker and beursnaam(t.notering.beurs)})
    return normaliseer(inhoud, koppeling), (
        "AIMM vond geen eenduidig bevestigd ISIN bij deze notering. Zoek op het volledige ISIN van het aandeel om haar te kunnen kiezen." if volledig else
        "AIMM kon een ontbrekend ISIN nu niet opzoeken of controleren. Probeer het later opnieuw of zoek op het volledige ISIN van het aandeel.")


def _zoek_groepen(tekst, beurs=None):
    antwoord = zoek_noteringen(tekst, beurs)
    if antwoord.inhoud is None:
        raise HTTPException(502, "Zoeken mislukt.")
    try:
        return bewijs_isin(antwoord.inhoud, tekst)
    except ValueError:
        raise HTTPException(502, "Zoeken mislukt.") from None


def _voorgesteld(groep):
    """De notering die AIMM bij een aandeel voorstelt: de primaire, en anders de eerste in de volgorde van het zoeken. Alleen een bevestigde telt."""
    return next((t for t in groep.treffers if not t.ontbreekt), None)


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
    groepen, uitleg = _zoek_groepen(tekst, beurs)
    resultaat = []
    for groep in groepen:
        if huidig and groep.isin and groep.isin != huidig["isin"]:
            continue
        opties, voorstel = [], _voorgesteld(groep)
        for treffer in groep.treffers:
            n = treffer.notering
            if huidig and n.code == huidig["code"] and not treffer.ontbreekt:
                continue
            opties.append({**asdict(treffer), "beursnaam": beursnaam(n.beurs),
                           "voorstel": treffer is voorstel,
                           "bewijs": None if treffer.ontbreekt else handtekening(n)})
        if opties:
            resultaat.append({"naam": groep.naam, "isin": groep.isin, "opties": opties,
                              "uitleg": None if groep.isin else uitleg})
    return resultaat


class Toevoeging(Keuze):
    met_positie: bool = False


@app.post("/api/v1/aandelen")
def toevoegen(keuze: Toevoeging):
    n = keuze.controleer()
    with verbinding() as db:
        aandeel, nieuw = Aandelen(db).voeg_toe(n)
        if not aandeel:
            raise HTTPException(409, "Aandeel inmiddels verwijderd.")
        # Een verkocht aandeel kan uit het overzicht zijn verdwenen. Wie het opnieuw toevoegt, wil het weer volgen; een aankoop haalt het vanzelf terug.
        if not nieuw and not keuze.met_positie and Bezit(db).vergrendel(aandeel["id"]) is not None and _bezit(db, aandeel["id"])["status"] == "gesloten":
            Bezit(db).volg(aandeel["id"], True)
        return {"aandeel": met_indeling(db, aandeel)[0], "nieuw": nieuw}


@app.put("/api/v1/aandelen/{id}")
def wijzigen(id: int, keuze: Keuze):
    n = keuze.controleer()
    with verbinding() as db:
        aandeel = Aandelen(db).wijzig(id, n)
        if not aandeel:
            raise HTTPException(409, "Geen andere notering voor dit aandeel.")
        # Het besluit van deze notering stond stil zolang een andere notering in de lijst stond.
        opslag = Jaarcijfers(db)
        if sleutel := opslag.onderneming(id):
            opslag.vergrendel(sleutel)
            volg_besluiten(db, sleutel, _bewaarde_analyse(opslag, opslag.actuele_levering(sleutel))[0])
        return {"aandeel": met_indeling(db, aandeel)[0]}


@app.delete("/api/v1/aandelen/{id}", status_code=204)
def verwijderen(id: int) -> None:
    with verbinding() as db:
        if Bezit(db).alle(id).get(id, {}).get("boekingen"):
            raise HTTPException(409, "Van dit aandeel zijn boekingen vastgelegd. Die blijven bewaard, dus verwijderen kan niet.")
        if not Aandelen(db).verwijder(id):
            raise HTTPException(404, "Aandeel niet gevonden.")
        Ophaalacties(db).vergeet(id)


class Lijstnaam(BaseModel):
    naam: str


class Lijstkeuze(BaseModel):
    """Alleen wat de belegger wijzigt, zodat een keuze uit een ander venster blijft staan."""
    op: list[int] = []
    af: list[int] = []


@app.get("/api/v1/lijsten")
def lijsten():
    """De persoonlijke lijsten, los van de aandelen: zijn zij niet te lezen, dan blijft Mijn aandelen bruikbaar."""
    with verbinding() as db:
        return Lijsten(db).alle()


def _wijzig_lijsten(doe):
    """Voer één wijziging uit en geef alle lijsten zoals zij daarna zijn."""
    with verbinding() as db:
        opslag = Lijsten(db)
        try:
            gelukt = doe(opslag)
        except ValueError as fout:
            raise HTTPException(422, str(fout)) from None
        if not gelukt:
            raise HTTPException(404, "Deze lijst bestaat niet meer.")
        return opslag.alle()


@app.post("/api/v1/lijsten")
def lijst_maken(invoer: Lijstnaam):
    return _wijzig_lijsten(lambda opslag: opslag.maak(invoer.naam))


@app.put("/api/v1/lijsten/{id}")
def lijst_hernoemen(id: int, invoer: Lijstnaam):
    return _wijzig_lijsten(lambda opslag: opslag.hernoem(id, invoer.naam))


@app.delete("/api/v1/lijsten/{id}")
def lijst_verwijderen(id: int):
    return _wijzig_lijsten(lambda opslag: opslag.verwijder(id))


@app.put("/api/v1/aandelen/{id}/lijsten")
def indelen(id: int, keuze: Lijstkeuze):
    with verbinding() as db:
        if not Aandelen(db).lees(id):
            raise HTTPException(404, "Dit aandeel staat niet meer in Mijn aandelen.")
        if not Lijsten(db).deel_in(id, keuze.op, keuze.af):
            raise HTTPException(404, "Een gekozen lijst bestaat niet meer.")
        return Lijsten(db).alle()


# Getallen blijven tekst tot zij een Decimal zijn: zo rekent en bewaart AIMM precies wat de belegger invulde. Of het bedrag kan, beslist Analyse.
Hoeveelheid = Annotated[Decimal, Field(max_digits=60, decimal_places=20, allow_inf_nan=False)]


class Rekeningkeuze(BaseModel):
    """Een bestaande rekening met haar nummer, of een nieuwe met broker en naam."""
    id: int | None = None
    broker: str = ""
    naam: Annotated[str, Field(max_length=40)] = ""


class Boeking(BaseModel):
    soort: Literal[*analyse.BOEKINGSOORTEN]
    datum: date
    rekening: Rekeningkeuze | None = None
    naar: Rekeningkeuze | None = None
    aantal: Hoeveelheid | None = None
    deler: Hoeveelheid = Decimal(1)
    bedrag: Hoeveelheid | None = None
    valuta: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] | None = None
    code: Annotated[str, Field(min_length=1, max_length=40)] | None = None


class Bezitswijziging(BaseModel):
    """Eén boeking erbij, anders of weg. `versie`: de registratie die de belegger voor zich had."""
    versie: int
    boeking: Boeking | None = None
    vervangt: int | None = None
    plaats: Annotated[int, Field(ge=1)] | None = None
    volgen: bool | None = None


class Volgkeuze(BaseModel):
    volgen: bool


def _registraties(db, id=None):
    """Per aandeel de registratie met haar vastgelegde uitkomst. Alleen wat na een wijziging of met een oudere rekenregel ontbreekt, bepaalt
    Analyse eenmaal; lezen rekent niet. Lukt dat niet, dan ontbreekt de uitkomst en blijven de andere aandelen bruikbaar."""
    opslag = Bezit(db)
    registraties = opslag.alle(id)
    for n in [n for n, r in registraties.items() if analyse.bezit_verouderd(r["uitkomst"])]:
        registraties[n]["uitkomst"] = None
        try:
            with db.transaction():
                opslag.vergrendel(n)
                nu = opslag.alle(n)[n]
                nu["uitkomst"] = analyse.bezit(nu["boekingen"], opslag.rekeningen(), nu["bronregels"])
                opslag.leg_uitkomst_vast(n, nu["boekingen"], nu["bronregels"], nu["uitkomst"])
            registraties[n] = nu
        except Exception as fout:  # noqa: BLE001 - één onleesbare registratie houdt de andere aandelen niet tegen
            print(f"aandeel {n}: bezit niet te bepalen: {fout!r}", flush=True)
    return registraties


def _bezit(db, id):
    opslag = Bezit(db)
    if not (registratie := _registraties(db, id).get(id)):
        raise HTTPException(404, "Dit aandeel staat niet meer in Mijn aandelen.")
    if not registratie["uitkomst"]:
        raise HTTPException(500, "AIMM kon de boekingen niet lezen.")
    # Alleen een rekening waarop iets staat, is te kiezen: een vergissing in een naam verdwijnt zo met haar laatste boeking.
    rekeningen, gebruikt, herkomst = opslag.rekeningen(), opslag.gebruikte_rekeningen(), opslag.herkomst(id)
    eigen = {b["id"]: b for b in registratie["boekingen"]}
    return {**registratie["uitkomst"], "boekingen": [{**b, "bronnen": analyse.bronvermelding(eigen[b["id"]], herkomst.get(b["id"], []))} for b in registratie["uitkomst"]["boekingen"]], "volgen": registratie["volgen"], "versie": registratie["versie"], "geboekt": len(registratie["boekingen"]),
            "op_lijst": any(id in lijst["aandelen"] for lijst in Lijsten(db).alle()["lijsten"]),
            "te_kiezen": [{"id": r, **wat} for r, wat in rekeningen.items() if r in gebruikt], "te_kiezen_brokers": opslag.BROKERS, **_isinwissels(db, id, rekeningen)}


def _isinwissels(db, id, rekeningen):
    """De administratieve wissels waardoor bezit bij dit aandeel uitkwam (`voorgangers`) of ervan wegging (`opvolgers`), met het andere aandeel zoals het in Mijn aandelen staat."""
    opslag = Bezit(db)
    if not (wissels := opslag.isinwissels()):
        return {"voorgangers": [], "opvolgers": []}
    aandelen = {a["isin"]: a for a in Aandelen(db).lijst()}
    isin = next(a["isin"] for a in aandelen.values() if a["id"] == id)

    def toon(w, ander, rol):
        a = aandelen.get(w[ander])
        return {**{k: w[k] for k in ("datum", "van", "naar", "bron", "titel")}, "gevolg": analyse.WISSELGEVOLG[rol], "rekening": "{broker} · {naam}".format(**rekeningen[w["rekening"]]),
                "regels": analyse.wisselbronnen(w, opslag.bronregels_op(w["rekening"], w["datum"])),
                "aandeel": a and {"id": a["id"], "naam": a["naam"], "code": a["code"], "besluit": bool(Beslissingen(db).actief(a["isin"], a["code"])),
                                  "lijsten": [lijst["naam"] for lijst in Lijsten(db).alle()["lijsten"] if a["id"] in lijst["aandelen"]]}}

    return {"voorgangers": [toon(w, "van", "voorganger") for w in analyse.wisselketen(wissels, isin)], "opvolgers": [toon(w, "naar", "opvolger") for w in wissels if w["van"] == isin]}


@app.get("/api/v1/bezit")
def lees_bezit():
    """Per aandeel wat de belegger volgens zijn boekingen bezit, los van de aandelen: is dit niet te lezen, dan blijft Mijn aandelen bruikbaar."""
    onbekend = {"status": "onbekend", "bekend": {"waarde": "0", "exact": "0"}, "totaal": None, "brokers": [], "verkocht_op": None,
                "redenen": ["AIMM kon de boekingen niet lezen."]}
    with verbinding() as db:
        registraties, opslag = _registraties(db), Bezit(db)
        heropend = [n for r in registraties.values() if r["uitkomst"] for n in r["uitkomst"]["heropend"]]
        heropend += [p["id"] for p in analyse.open_punten([], {}, opslag.losse_bronregels())]
        kandidaten, gebruikt = analyse.open_kandidaten(opslag.regels_zonder_aandeel()), opslag.gebruikte_rekeningen()
        open_ = [{**r, "kandidaten": kandidaten.get(r["id"], [])} for r in opslag.open_rekeningen(heropend)]
        rekeningen = [{"id": r, **wat} for r, wat in opslag.rekeningen().items() if r in gebruikt]
        perioden = opslag.exportperioden()
        gaten = [{**r, "teksten": teksten} for r in rekeningen if (teksten := analyse.gaten(perioden.get(r["id"], [])))]
    return {"brokers": Bezit.BROKERS, "rekeningen": rekeningen, "open": open_, "gaten": gaten, "aandelen": {id: {"volgen": r["volgen"], "geboekt": len(r["boekingen"]), **(analyse.bezitskern(r["uitkomst"]) if r["uitkomst"] else onbekend)}
                                                   for id, r in registraties.items()}}


@app.get("/api/v1/aandelen/{id}/bezit")
def lees_transacties(id: int):
    with verbinding() as db:
        return _bezit(db, id)


def _wijzig_bezit(db, id, wijziging):
    """Voer één wijziging uit onder de vergrendeling van de registratie en geef de gevolgen. Kan zij niet, dan is er niets gewijzigd."""
    opslag = Bezit(db)
    versie = opslag.vergrendel(id)
    if versie is None:
        raise HTTPException(404, "Dit aandeel staat niet meer in Mijn aandelen.")
    registratie = opslag.alle(id)[id]
    if versie != wijziging.versie or wijziging.vervangt is not None and all(b["id"] != wijziging.vervangt for b in registratie["boekingen"]):
        raise HTTPException(409, "De boekingen zijn intussen gewijzigd.")
    if not wijziging.boeking and wijziging.vervangt is None:
        raise HTTPException(422, "Kies een boeking.")

    def nummer(keuze):
        if keuze is None or keuze.id is not None:
            return keuze and keuze.id
        try:
            return opslag.rekening(keuze.broker, keuze.naam)
        except ValueError as fout:
            raise HTTPException(422, str(fout)) from None

    boeking = wijziging.boeking and {**wijziging.boeking.model_dump(), "volgorde": None, "rekening": nummer(wijziging.boeking.rekening), "naar": nummer(wijziging.boeking.naar)}
    na, gevolg = analyse.wijzig_bezit(registratie["boekingen"], opslag.rekeningen(), boeking, wijziging.vervangt, wijziging.plaats, datetime.now(TIJDZONE).date(), registratie["bronregels"])
    if not gevolg["fouten"]:
        opslag.bewaar(id, na, wijziging.volgen)
    return gevolg


@app.post("/api/v1/aandelen/{id}/bezit/toets")
def toets_bezit(id: int, wijziging: Bezitswijziging):
    """Wat een wijziging zou veranderen: dezelfde route als bewaren, daarna teruggedraaid."""
    with verbinding() as db:
        try:
            return _wijzig_bezit(db, id, wijziging)
        finally:
            db.rollback()


@app.post("/api/v1/aandelen/{id}/bezit")
def bewaar_bezit(id: int, wijziging: Bezitswijziging):
    with verbinding() as db:
        if fouten := _wijzig_bezit(db, id, wijziging)["fouten"]:
            raise HTTPException(422, " ".join(fouten))
        return _bezit(db, id)


class Importbestand(BaseModel):
    naam: Annotated[str, Field(min_length=1, max_length=200)]
    inhoud: Annotated[Base64Bytes, Field(max_length=10_000_000)]
    # Of de belegger bevestigt dat dit bestand bij de gekozen rekening hoort.
    bevestigd: bool = False
    # De periode van de export, als de belegger die opgeeft. Het bestand zelf noemt haar niet.
    van: date | None = None
    tot: date | None = None
    # De dag van de stand in een portefeuilleoverzicht, als het bestand die zelf niet noemt.
    standdag: date | None = None
    # Of een portefeuilleoverzicht de beginstand levert of alleen een eindstand controleert. Alleen de belegger kiest dat.
    doel: Literal["begin", "controle"] | None = None


class Regelkeuze(BaseModel):
    """Elk veld beantwoordt één vraag. Een antwoord op de ene zegt niets over de andere."""
    soort: Literal["koppel", "los", "apart", "opnieuw"] | None = None
    boeking: int | None = None
    # Per kostenpost van een transactie de eigen boeking die haar verklaart, of 0 als het andere kosten zijn.
    kosten: dict[int, int] = {}
    # Bij een regel die op een eerdere lijkt: dezelfde, nu gewijzigd, of een andere.
    versie: Literal["gewijzigd", "andere"] | None = None
    # Het aandeel bij een regel die geen ISIN noemt, en of een uitkering zonder inhouding een dividend is.
    isin: str | None = None
    aard: Literal["dividend"] | None = None
    # Bij welk aandeel de belegger de vraag over zijn eigen invoer (`soort`, `boeking`, `kosten`) beantwoordde.
    voor: str | None = None

    @field_validator("isin")
    @classmethod
    def _geldig(cls, waarde):
        if waarde is not None and not geldig_isin(waarde):
            raise ValueError("Dit ISIN klopt niet.")
        return waarde and geldig_isin(waarde)


class Kandidaat(BaseModel):
    isin: str
    naam: str
    code: str
    beurs: str
    valuta: str


class Zoekuitkomst(BaseModel):
    """Wat de applicatie bij een zoekterm vond: per bevestigd ISIN één notering, en of elke gevonden notering een ISIN kreeg.
    Het scherm stuurt haar ongewijzigd mee; `bewijs` stelt dat vast zonder nieuwe bronvraag."""
    tekst: str
    aandelen: list[Kandidaat]
    volledig: bool
    bewijs: str = ""

    def handtekening(self):
        return _onderteken("zoeken", self.model_dump(exclude={"bewijs"}))

    def controleer(self):
        if not hmac.compare_digest(self.bewijs.encode(), self.handtekening().encode()):
            raise HTTPException(422, "Zoek de kandidaten opnieuw.")
        return self.model_dump(exclude={"bewijs"})


class Beginstand(BaseModel):
    datum: date
    aantal: Hoeveelheid


class Importkeuzes(BaseModel):
    """Per bronregel wat de belegger besliste, de gekozen noteringen van nieuwe aandelen en per ISIN een beginpositie."""
    regels: dict[str, Regelkeuze] = {}
    noteringen: list[Keuze] = []
    begin: dict[str, Beginstand] = {}
    # Per omschrijving zonder ISIN alles wat daarbij is gezocht, ook met een eigen zoekterm.
    zoekacties: dict[str, list[Zoekuitkomst]] = {}


class Importvraag(BaseModel):
    broker: str
    rekening: Rekeningkeuze
    peildatum: date | None = None
    bestanden: Annotated[list[Importbestand], Field(max_length=20)] = []
    keuzes: Importkeuzes = Importkeuzes()
    # Toon ook de eerder verwerkte regels bij dit aandeel, om de keuze van het aandeel te herzien.
    herzien: str | None = None


class Importbevestiging(Importvraag):
    """`kenmerk`: het voorstel dat de belegger zag. `akkoord`: wat hij daarbij uitdrukkelijk bevestigde."""
    kenmerk: str
    akkoord: list[str] = []


@app.get("/api/v1/import/kandidaten")
def zoek_kandidaten(tekst: str = Query(min_length=1)):
    """De aandelen die een omschrijving zonder ISIN kan bedoelen. Een primaire notering gaat voor."""
    if not tekst.strip():
        raise HTTPException(422, "Vul een zoekterm in.")
    groepen, _ = _zoek_groepen(tekst)
    bewezen = [(g, t.notering) for g in groepen if g.isin and (t := _voorgesteld(g))]
    uit = Zoekuitkomst(tekst=tekst, aandelen=[{**_kandidaat(n), "naam": g.naam} for g, n in bewezen],
                       volledig=not any(not g.isin and any(beursnaam(t.notering.beurs) for t in g.treffers) for g in groepen))
    return {**uit.model_dump(), "bewijs": uit.handtekening()}


def _kandidaat(n):
    return {"isin": n.isin, "naam": n.naam, "code": n.code, "beurs": beursnaam(n.beurs) or n.beurs, "valuta": n.valuta}


# Zo lang geldt een opgehaald bestand met beursberichten, en zo lang wacht een nieuwe poging na de vorige.
BERICHTEN_GELDIG, BERICHTEN_WACHT = timedelta(days=1), timedelta(minutes=10)
_berichtpogingen: dict[date, datetime] = {}


def _beursberichten(db, dagen, haal):
    """Per dag de gelezen beursberichten uit Opslag. Met `haal` komt eerst binnen wat ontbreekt of verouderd is; de opvraag noemt alleen de dag.
    Mislukt zij, dan blijft het vorige bestand staan. Een dag zonder leesbaar bestand ontbreekt."""
    opslag, nu = Bezit(db), datetime.now(TIJDZONE)

    def lees(dag, bestand):
        try:
            return normalisatie.beursberichten(dag, bestand.inhoud)
        except ValueError as fout:
            print(f"beursberichten {dag}: {fout}", flush=True)
            return None

    bewaard = opslag.beursberichten(dagen)
    nodig = [dag for dag in dagen if haal and (dag not in bewaard or nu - bewaard[dag].opgehaald_op > BERICHTEN_GELDIG) and nu - _berichtpogingen.get(dag, nu - timedelta(days=1)) > BERICHTEN_WACHT]
    if nodig:
        db.commit()     # geen open transactie tijdens de opvraag
        _berichtpogingen.update(dict.fromkeys(nodig, nu))

        def vraag_op(dag):
            try:
                return haal_beursberichten(dag)
            except ValueError as fout:
                print(f"beursberichten {dag}: {fout}", flush=True)

        with ThreadPoolExecutor(max_workers=4) as tegelijk:
            for dag, bestand in zip(nodig, tegelijk.map(vraag_op, nodig)):
                if bestand and lees(dag, bestand) is not None:
                    opslag.bewaar_beursberichten(dag, bestand)
        db.commit()
        bewaard = opslag.beursberichten(dagen)
    return {dag: gelezen for dag, bestand in bewaard.items() if (gelezen := lees(dag, bestand)) is not None}


def _importvoorstel(db, vraag, haal=False):
    """Het voorstel voor de belegger en wat Opslag daarvoor bewaart. Een nieuwe rekening heeft nog nummer 0. Met `haal` komen ontbrekende
    beursberichten eerst binnen; verder leest dit alleen."""
    opslag = Bezit(db)
    rekeningen, naam = opslag.rekeningen(), " ".join(vraag.rekening.naam.split())
    if vraag.rekening.id is None and (vraag.broker not in opslag.BROKERS or not naam):
        raise HTTPException(422, "Kies een broker en geef de rekening een herkenbare naam.")
    rekening = vraag.rekening.id if vraag.rekening.id is not None else opslag.zoek_rekening(vraag.broker, naam) or 0
    if not rekening:
        rekeningen[0] = {"broker": vraag.broker, "naam": naam}
    if rekeningen.get(rekening, {}).get("broker") != vraag.broker:
        raise HTTPException(422, "Deze rekening bestaat niet bij deze broker.")

    aandelen = {a["isin"]: {**a, "beurs": beursnaam(a["beurs"]) or a["beurs"]} for a in Aandelen(db).lijst()}
    alle = _registraties(db)
    registraties = {isin: alle[a["id"]] for isin, a in aandelen.items()}
    noteringen = {n.isin: n for n in (k.controleer() for k in vraag.keuzes.noteringen) if n.isin not in aandelen}
    aandelen |= {isin: _kandidaat(n) for isin, n in noteringen.items()}
    opgeslagen = opslag.bronregels(vraag.broker)

    bestanden, gelezen = [], []
    for b in vraag.bestanden:
        wat = {"naam": b.naam, "overzicht": None, "fout": None, "regels": 0, "van": None, "tot": None, "bevestigen": True, "elders": [], "herhaalt": None, "stand": None}
        bestanden.append(wat)
        try:
            overzicht = normalisatie.lees_overzicht(vraag.broker, b.inhoud)
        except ValueError as fout:
            wat["fout"] = str(fout)
            continue
        dagen = analyse.boekingsdagen(overzicht)
        gelezen.append({"naam": b.naam, "van": b.van, "tot": b.tot, "opgegeven": b.standdag, "doel": b.doel, **overzicht})
        wat |= {"overzicht": analyse.OVERZICHT[overzicht["overzicht"]], "regels": len(overzicht["regels"]), "van": dagen[0] if dagen else None, "tot": dagen[-1] if dagen else None,
                "stand": analyse.standdag(gelezen[-1]),
                "elders": analyse.elders(overzicht["regels"], opgeslagen, registraties, rekeningen, rekening)}
    te_bevestigen, tegenspraak = analyse.rekeningcontrole(gelezen, rekening, opslag.rekeningkenmerken(vraag.broker), {r: wat["naam"] for r, wat in rekeningen.items()})
    leesbaar = [(b, wat) for b, wat in zip(vraag.bestanden, bestanden) if not wat["fout"]]
    for (_, wat), zelf, eerder in zip(leesbaar, te_bevestigen, analyse.herhaald(gelezen)):
        wat |= {"bevestigen": zelf, "herhaalt": eerder}
    uit = {"broker": vraag.broker, "rekening": rekeningen[rekening]["naam"], "bestanden": bestanden, "tegenspraak": tegenspraak, "standvragen": analyse.standvragen(gelezen, vraag.peildatum, vandaag := datetime.now(TIJDZONE).date()), "voorstel": None}
    klaar = not tegenspraak and not uit["standvragen"] and len(leesbaar) == len(bestanden) and all(b.bevestigd or not wat["bevestigen"] for b, wat in leesbaar)
    plan = None
    if klaar and (bestanden or rekening):
        keuzes = {"regels": {k: r.model_dump() for k, r in vraag.keuzes.regels.items()}, "begin": {isin: b.model_dump() for isin, b in vraag.keuzes.begin.items()}, "herzien": vraag.herzien,
                  "kandidaten": {tekst: [z.controleer() for z in acties] for tekst, acties in vraag.keuzes.zoekacties.items()}}
        berichten = _beursberichten(db, analyse.wisseldagen(gelezen, opgeslagen, rekening, vandaag), haal)
        uit["voorstel"], plan = analyse.importvoorstel(gelezen, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, vraag.peildatum, vandaag,
                                                         opslag.exportperioden().get(rekening, []), berichten, opslag.isinwissels(rekening))
        plan |= {"rekening": rekening, "aandelen": aandelen, "noteringen": noteringen, "kenmerken": {b["kenmerk"] for b in gelezen if b["kenmerk"]}}
    # Wat de belegger bevestigt, is precies dit antwoord. Is er intussen iets gewijzigd, dan is ook het kenmerk anders.
    return {**uit, "kenmerk": sha256(json.dumps(uit, sort_keys=True, default=str).encode()).hexdigest()}, plan


def _bewaar_import(db, vraag, plan):
    """Leg het plan van `_importvoorstel` vast, onder `vergrendel_alles`. Geeft het nummer van de rekening."""
    opslag = Bezit(db)
    rekening = plan["rekening"] or opslag.rekening(vraag.broker, vraag.rekening.naam)
    nummers, doelen = {}, {}
    for isin in plan["boekingen"]:
        nieuw = isin in plan["noteringen"]
        doelen[isin] = (Aandelen(db).voeg_toe(plan["noteringen"][isin])[0] if nieuw else plan["aandelen"][isin]), nieuw
        opslag.vergrendel(doelen[isin][0]["id"])
    for boeking, isin in plan["verplaatst"].items():
        opslag.verplaats(boeking, doelen[isin][0]["id"])
    for isin, boekingen in plan["boekingen"].items():
        aandeel, nieuw = doelen[isin]
        eigen = [{**b, "rekening": rekening if b["rekening"] == 0 else b["rekening"]} for b in boekingen]
        # Zoals bij een positie die de belegger zelf begint: een nieuw aandeel blijft na verkoop alleen in beeld als hij dat kiest.
        nummers |= opslag.bewaar(aandeel["id"], eigen, False if nieuw else None)
    for r in plan["regels"]:
        for k in r["koppelingen"]:
            k["boeking"] = nummers.get(k["boeking"], k["boeking"])
    opslag.bewaar_bronregels(rekening, plan["regels"], plan["weg"])
    for wissel in plan["wissels"]:
        opslag.bewaar_isinwissel(rekening, wissel)
    for periode in plan["perioden"]:
        opslag.bewaar_periode(rekening, **periode)
    for kenmerk in plan["kenmerken"]:
        opslag.koppel_kenmerk(vraag.broker, kenmerk, rekening)
    return rekening


@app.post("/api/v1/import/controle")
def controleer_import(vraag: Importvraag):
    """Wat deze bestanden zouden wijzigen. Van de belegger wordt niets bewaard, ook geen rekening of aandeel; alleen openbare beursberichten."""
    with verbinding() as db:
        return _importvoorstel(db, vraag, haal=True)[0]


@app.post("/api/v1/import")
def bevestig_import(vraag: Importbevestiging):
    """Bewaar precies het voorstel dat de belegger zag, in één keer of helemaal niet."""
    with verbinding() as db:
        opslag = Bezit(db)
        opslag.vergrendel_alles()
        antwoord, plan = _importvoorstel(db, vraag)
        if antwoord["kenmerk"] != vraag.kenmerk:
            raise HTTPException(409, "Je boekingen of de bestanden zijn intussen gewijzigd. Bekijk eerst het nieuwe voorstel.")
        voorstel = antwoord["voorstel"]
        if not voorstel or not voorstel["wijzigt"]:
            raise HTTPException(422, "Er is niets om op te slaan.")
        if missend := [a["tekst"] for a in voorstel["akkoord"] if a["soort"] not in vraag.akkoord]:
            raise HTTPException(422, "Bevestig eerst: " + " ".join(missend))
        rekening = _bewaar_import(db, vraag, plan)
        return {"rekening": {"id": rekening, "broker": vraag.broker, "naam": antwoord["rekening"]}, "aantallen": voorstel["aantallen"]}


class Brokerkeuze(BaseModel):
    """Wat de belegger bij de bestanden van één broker koos. Wat ontbreekt, krijgt een voorstel. `bevestigd`: het kenmerk van de groep die hij bevestigde."""
    rekening: int | None = None
    van: date | None = None
    tot: date | None = None
    standdag: date | None = None
    bevestigd: str | None = None
    keuzes: Importkeuzes = Importkeuzes()
    akkoord: list[str] = []


class Bijwerkbestand(BaseModel):
    naam: Annotated[str, Field(min_length=1, max_length=200)]
    inhoud: Annotated[Base64Bytes, Field(max_length=10_000_000)]


class Bijwerkvraag(BaseModel):
    bestanden: Annotated[list[Bijwerkbestand], Field(max_length=20)] = []
    brokers: dict[str, Brokerkeuze] = {}


class Bijwerkbevestiging(Bijwerkvraag):
    """`kenmerk`: het hele voorstel dat de belegger zag."""
    kenmerk: str


def _bijwerkgroepen(db, vraag):
    """Elk bestand met de broker en het soort dat Normalisatie herkent, per broker de status van elke verwachte export,
    en per broker met bestanden de groep met de importvraag die daaruit volgt."""
    opslag, vandaag = Bezit(db), datetime.now(TIJDZONE).date()
    bestanden, per, inhoud = [], {}, {}
    for b in vraag.bestanden:
        wat = {"naam": b.naam, "broker": None, "soort": None, "fout": None, "regels": 0, "van": None, "tot": None}
        bestanden.append(wat)
        try:
            gelezen = normalisatie.herken_overzicht(b.inhoud)
        except ValueError as fout:
            wat["fout"] = str(fout)
            continue
        dagen = analyse.boekingsdagen(gelezen)
        wat |= {"broker": gelezen["broker"], "soort": gelezen["overzicht"], "regels": len(gelezen["regels"]), "van": dagen[0] if dagen else None, "tot": dagen[-1] if dagen else None}
        per.setdefault(gelezen["broker"], []).append({"naam": b.naam, **gelezen})
        inhoud[b.naam] = b.inhoud
    if len(inhoud) < sum(map(len, per.values())):
        raise HTTPException(422, "Geef elk bestand een eigen naam.")
    gebruikt, rekeningen, groepen = opslag.gebruikte_rekeningen(), opslag.rekeningen(), []
    for broker in (b for b in opslag.BROKERS if b in per):
        keuze = vraag.brokers.get(broker, Brokerkeuze())
        groep = analyse.importgroep(broker, per[broker], [r for r, wat in rekeningen.items() if r in gebruikt and wat["broker"] == broker], keuze.rekening, (keuze.van, keuze.tot), keuze.standdag, vandaag)
        namen = [b["naam"] for b in groep["bestanden"]]
        # Een andere rekening, periode, standdag of inhoud geeft een ander kenmerk. De eerdere bevestiging geldt dan niet meer.
        wat = {k: groep[k] for k in ("rekening", "van", "tot", "stand")}
        kenmerk = sha256(json.dumps([broker, wat, [(naam, sha256(inhoud[naam]).hexdigest()) for naam in namen]], default=str).encode()).hexdigest()
        bevestigd = keuze.bevestigd == kenmerk and not groep["vragen"]
        importvraag = None if groep["rekening"] is None else Importvraag.model_construct(
            broker=broker, rekening=Rekeningkeuze(id=groep["rekening"]), peildatum=groep["tot"], keuzes=keuze.keuzes,
            bestanden=[Importbestand.model_construct(naam=b["naam"], inhoud=inhoud[b["naam"]], bevestigd=bevestigd, van=b.get("van"), tot=b.get("tot"), standdag=b.get("opgegeven"), doel=b.get("doel")) for b in groep["bestanden"]])
        groepen.append(({"broker": broker, **wat, "aanname": groep["aanname"], "vragen": groep["vragen"], "bestanden": namen, "kenmerk": kenmerk, "bevestigd": bevestigd}, importvraag, keuze.akkoord))
    return bestanden, [{"broker": broker, "bestanden": analyse.verwachte_bestanden(broker, per.get(broker, []))} for broker in opslag.BROKERS], groepen


def _werk_portefeuille_bij(db, vraag, haal=False):
    """Het voorstel voor alle rekeningen samen, uitgevoerd in de open transactie. De aanroeper legt dat vast of draait het terug.

    De rekeningen gaan na elkaar: houden zij hetzelfde aandeel, dan rekent de tweede met wat de eerste boekt. Zolang één bestand of groep
    niet klopt of niet is bevestigd, is er geen voorstel en wordt er niets geschreven. Geeft ook per rekening het akkoord dat nog ontbreekt."""
    bestanden, verwacht, groepen = _bijwerkgroepen(db, vraag)
    klaar = bool(groepen) and all(g["bevestigd"] for g, _, _ in groepen) and not any(b["fout"] for b in bestanden)
    if klaar and haal:
        # Ontbrekende beursberichten komen binnen en worden bewaard vóór er iets in deze transactie staat.
        for _, importvraag, _ in groepen:
            _importvoorstel(db, importvraag, haal=True)
    if klaar:
        Bezit(db).vergrendel_alles()
    controles, missend = [], []
    for groep, importvraag, akkoord in groepen:
        if importvraag and not klaar:
            # Nog geen voorstel, wel of de bestanden bij deze rekening kunnen horen.
            importvraag.bestanden = [b.model_copy(update={"bevestigd": False}) for b in importvraag.bestanden]
        antwoord, plan = _importvoorstel(db, importvraag) if importvraag else (None, None)
        if antwoord and antwoord["voorstel"]:
            missend += [a["tekst"] for a in antwoord["voorstel"]["akkoord"] if a["soort"] not in akkoord]
            if antwoord["voorstel"]["wijzigt"]:
                _bewaar_import(db, importvraag, plan)
        controles.append(antwoord)
    if klaar := klaar and all(c["voorstel"] for c in controles):
        for c, voorstel in zip(controles, analyse.bijgewerkt([c["voorstel"] for c in controles])):
            c["voorstel"] = voorstel
    uit = {"bestanden": bestanden, "verwacht": verwacht, "groepen": [{**groep, "controle": controle} for (groep, _, _), controle in zip(groepen, controles)],
           "klaar": klaar, "wijzigt": klaar and any(c["voorstel"]["wijzigt"] for c in controles)}
    return {**uit, "kenmerk": sha256(json.dumps(uit, sort_keys=True, default=str).encode()).hexdigest()}, missend


@app.post("/api/v1/portefeuille/controle")
def controleer_portefeuille(vraag: Bijwerkvraag):
    """Wat de exports van alle brokers samen zouden wijzigen: dezelfde route als bewaren, daarna teruggedraaid."""
    with verbinding() as db:
        try:
            return _werk_portefeuille_bij(db, vraag, haal=True)[0]
        finally:
            db.rollback()


@app.post("/api/v1/portefeuille")
def bevestig_portefeuille(vraag: Bijwerkbevestiging):
    """Bewaar precies het voorstel dat de belegger zag, voor alle rekeningen in één keer of helemaal niet."""
    with verbinding() as db:
        antwoord, missend = _werk_portefeuille_bij(db, vraag)
        # Elke weigering hieronder draait de hele transactie terug.
        if antwoord["kenmerk"] != vraag.kenmerk:
            raise HTTPException(409, "Je boekingen of de bestanden zijn intussen gewijzigd. Bekijk eerst het nieuwe voorstel.")
        if not antwoord["wijzigt"]:
            raise HTTPException(422, "Er is niets om op te slaan.")
        if missend:
            raise HTTPException(422, "Bevestig eerst: " + " ".join(missend))
        return {"bewaard": True}


@app.put("/api/v1/aandelen/{id}/volgen")
def kies_volgen(id: int, keuze: Volgkeuze):
    with verbinding() as db:
        if Bezit(db).vergrendel(id) is None:
            raise HTTPException(404, "Dit aandeel staat niet meer in Mijn aandelen.")
        Bezit(db).volg(id, keuze.volgen)
        return _bezit(db, id)


@app.post("/api/v1/aandelen/{id}/stoppen")
def stop_volgen(id: int):
    """Stop met een verkocht aandeel: het gaat van alle lijsten, de boekingen blijven."""
    with verbinding() as db:
        if Bezit(db).vergrendel(id) is None:
            raise HTTPException(404, "Dit aandeel staat niet meer in Mijn aandelen.")
        if _bezit(db, id)["status"] != "gesloten":
            raise HTTPException(409, "Stoppen kan pas als vaststaat dat alle stukken zijn verkocht.")
        Bezit(db).volg(id, False)
        Lijsten(db).haal_af(id)
        return _bezit(db, id)


# Vandaag en de ophaaldatum gelden in Nederlandse tijd; het scherm toont dezelfde (ophaaldatum in notatie.ts).
TIJDZONE = ZoneInfo("Europe/Amsterdam")

# Elke analyse rekent met één opgeslagen reeks en bewaart haar eigen uitkomst.
ANALYSES = {"verdienkracht": analyse}


def _openstaand(opslag, sleutel, onleesbaar=(), kern=False):
    """Wanneer `werk_bij` iets te doen heeft: (reeksen, gekozen levering, eerstvolgende te normaliseren levering, te berekenen analyses,
    of de keuze wisselt). De analyses volgen pas als er niets meer te normaliseren is. Met `kern` alleen uit de kernen."""
    reeksen, vorige = opslag.reeksen(sleutel, kern=kern), opslag.actuele_levering(sleutel)
    levering = next((n for n, reeks in reeksen.items() if n not in onleesbaar and normalisatie.verouderd(reeks)), None)
    actueel = normalisatie.gegevensbasis(reeksen, vorige, onleesbaar)
    # Een onleesbare levering houdt ook haar uitkomsten: een nieuwe zou op verouderde jaarcijfers rusten.
    analyses = [naam for naam, module in ANALYSES.items() if module.verouderd(opslag.uitkomst(actueel, naam, kern=kern), reeksen[actueel])
                ] if levering is None and actueel and actueel not in onleesbaar else []
    return reeksen, actueel, levering, analyses, actueel != vorige


def _is_bij(opslag, sleutel):
    """Of `werk_bij` niets te doen heeft. Leest alleen de kernen."""
    _, _, levering, analyses, wisselt = _openstaand(opslag, sleutel, kern=True)
    return levering is None and not analyses and not wisselt


class Bijwerkfout(Exception):
    """Het bijwerken van de opgeslagen jaarcijfers of analyses van één onderneming is mislukt. Wat eerder is bewaard, staat er nog."""


def werk_bij(db, sleutel):
    """Maak ontbrekend of verouderd werk van één onderneming af, zonder bronvraag.

    Eén route voor import, verversen, overgang en openen. Elke stap legt haar resultaat
    vast onder de vergrendeling van de onderneming en is herhaalbaar met dezelfde uitkomst.
    Is een bronbestand onleesbaar, dan blijven de opgeslagen cijfers van die levering staan. Geeft de reeksen, de
    gekozen levering en per onleesbare levering de Bronfout.

    Mislukt een stap, dan vervalt alleen zij. Dat ligt vast tot het bijwerken weer slaagt zonder iets over te slaan dat ertoe doet, zodat ook wie alleen leest het
    ziet, en de aanroeper krijgt een `Bijwerkfout`.
    """
    db.commit()
    opslag, onleesbaar, klaar = Jaarcijfers(db), {}, None
    while klaar is None:
        opslag.vergrendel(sleutel)
        try:
            with db.transaction():
                klaar = _werk_stap_bij(db, opslag, sleutel, onleesbaar)
        except Exception as fout:
            # Onder dezelfde vergrendeling, zodat dit nooit een latere geslaagde poging overschrijft.
            opslag.meld_bijwerken(sleutel, mislukt=True)
            db.commit()
            print(f"{sleutel}: bijwerken mislukt: {fout!r}", flush=True)
            raise Bijwerkfout(f"Bijwerken mislukt: {fout!r}") from fout
        db.commit()
    return *klaar, onleesbaar


def _werk_stap_bij(db, opslag, sleutel, onleesbaar):
    """Eén stap van `werk_bij`: normaliseer één levering (None), of bereken en kies als dat niet meer nodig is (de reeksen en de gekozen levering)."""
    reeksen, actueel, levering, analyses, wisselt = _openstaand(opslag, sleutel, onleesbaar)
    if levering is not None:
        try:
            bron = opslag.levering(levering)
        except Bronfout as fout:
            onleesbaar[levering] = fout
        else:
            reeks = normalisatie.normaliseer(bron, reeksen.values())
            opslag.bewaar_reeks(levering, reeks, normalisatie.kern(reeks))
        return None
    # De gegevensbasis wisselt pas samen met haar uitkomsten.
    for naam in analyses:
        uitkomst = ANALYSES[naam].analyseer(reeksen[actueel])
        opslag.bewaar_uitkomst(actueel, naam, uitkomst, ANALYSES[naam].kern(uitkomst))
    if wisselt:
        opslag.kies(sleutel, actueel)
    volg_besluiten(db, sleutel, opslag.uitkomst(actueel, "verdienkracht") if actueel else None)
    # Een leesfout kan juist het mislukte werk overslaan. Zolang zij de cijfers of Prijs raakt, blijft een eerdere mislukking staan.
    if not (_raakt_jaarcijfers(opslag, reeksen, actueel, onleesbaar) or normalisatie.raakt_prijs(reeksen, actueel, onleesbaar)):
        opslag.meld_bijwerken(sleutel, mislukt=False)
    return reeksen, actueel


def _bewaarde_analyse(opslag, actueel, kern=False):
    """(de bewaarde uitkomst van Verdienkracht, of er een is die Analyse niet meer leesbaar noemt). Zo'n uitkomst is None: haar cijfers
    kunnen nu iets anders betekenen. Elke route die toont wat is opgeslagen, leest haar hier."""
    uitkomst = opslag.uitkomst(actueel, "verdienkracht", kern=kern) if actueel else None
    return (uitkomst, False) if analyse.leesbaar(uitkomst, None) else (None, True)


def volg_besluiten(db, sleutel, uitkomst):
    """Leg bij het actieve besluit van elke notering van deze onderneming vast wat de jaarcijfers van nu zeggen, onder haar vergrendeling.
    Zo blijft ook een jaar bewaard dat later uit het venster schuift of wordt herzien."""
    besluiten, cijfers = Beslissingen(db), analyse.toetscijfers(uitkomst)
    for isin, code in Jaarcijfers(db).noteringen(sleutel):
        if rij := besluiten.actief(isin, code):
            verloop = analyse.beslissing.volg(rij["besluit"], rij["verloop"], cijfers)
            if verloop != rij["verloop"]:
                besluiten.bewaar_verloop(rij["id"], verloop)


def werk_alles_bij():
    """Reken na een start alles bij wat een nieuwe versie anders berekent, zodat openen daar niet op wacht. Zonder bronvraag."""
    with verbinding() as db:
        aandelen = Aandelen(db).lijst()
    for aandeel in aandelen:
        id, code = aandeel["id"], aandeel["code"]
        try:
            with verbinding() as db:
                if sleutel := Jaarcijfers(db).onderneming(id):
                    for reden in werk_bij(db, sleutel)[2].values():
                        print(f"{aandeel['naam']}: niet bijgewerkt. {reden}", flush=True)
                notering = lees_notering(db, id, code)
                if Prijzen(db).uitkomst(id, code):
                    _bereken_prijs(db, id, notering["isin"], code, notering["valuta"])
        except Exception as fout:
            # Eén aandeel houdt de rest niet tegen; bij het openen volgt een nieuwe poging met de fout op het scherm.
            print(f"{aandeel['naam']}: bijwerken na de start mislukt: {fout!r}", flush=True)


PRIJSVOORBEHOUD = "Bij Prijs kunnen hierdoor cijfers ontbreken of op een ouder jaarverslag berusten."


def bronmeldingen(opslag, actueel, onleesbaar=None):
    """Wat er nu mis is met de bronbestanden van de leveringen die `werk_bij` niet kon bijwerken (`onleesbaar`) en van de
    gekozen levering. Per herstelplek en oorzaak elk bestand op een eigen regel: een bevestiging is een andere plek dan
    haar hoofdlevering."""
    onleesbaar, uit = onleesbaar or {}, []
    for levering in dict.fromkeys([*onleesbaar, *([] if actueel is None else [actueel])]):
        plekken = {}
        # Lezen stopt bij de eerste fout; de controle van elk bestand vult de overige plekken aan.
        for fout in [*filter(None, [onleesbaar.get(levering)]), *opslag.gebreken(levering)]:
            plekken.setdefault((fout.plek, fout.oorzaak), {})[fout.bestand] = None
        uit += ["\n- ".join([f"{plek}: {oorzaak}", *bestanden]) for (plek, oorzaak), bestanden in plekken.items()]
        if levering in onleesbaar:
            uit.append(f"Daardoor is levering {levering} niet bijgewerkt.")
    return uit


def _opgehaald_na(opslag, levering, moment):
    """Of vaststaat dat de levering na dit moment is opgehaald, ook als zij nog geen reeks heeft."""
    opgehaald_op = opslag.opgehaald_op(levering)
    return None not in (opgehaald_op, moment) and opgehaald_op > moment


def _raakt_jaarcijfers(opslag, reeksen, actueel, onleesbaar):
    return bool(onleesbaar) and normalisatie.raakt_jaarcijfers(
        reeksen, actueel, onleesbaar, {k: opslag.opgehaald_op(k) for k in (actueel, *onleesbaar)})


def opmerking(opslag, reeksen, actueel, onleesbaar=None):
    """Wat er aan bronbestanden of de indeling mankeert terwijl de getoonde jaarcijfers volledig en bijgewerkt zijn (geen `melding`), of None."""
    waarschuwing = normalisatie.indelingswaarschuwing(reeksen.get(actueel))
    if not (bronnen := bronmeldingen(opslag, actueel, onleesbaar)):
        return waarschuwing
    gevolg = (f"De jaarcijfers veranderen hierdoor niet. {PRIJSVOORBEHOUD}" if normalisatie.raakt_prijs(reeksen, actueel, onleesbaar)
              else "De getoonde cijfers veranderen hierdoor niet.")
    return "\n".join(filter(None, [gevolg, *bronnen, waarschuwing]))


def _verwerkingsmelding(opslag, id, uitkomst, verouderd):
    """Dat de getoonde stand van `_bewaarde_analyse` achterloopt op de opgeslagen leveringen, of None."""
    mislukt = opslag.bijwerken_mislukt(opslag.onderneming(id))
    if not mislukt and not verouderd:
        return None
    return " ".join(filter(None, [
        mislukt and "AIMM kon de opgeslagen jaarcijfers niet verwerken en bewaren.",
        "De laatst bewaarde analyse blijft gelden." if uitkomst
        else "De bewaarde analyse komt uit een oudere versie van AIMM en is niet meer betrouwbaar te lezen. De bedragen blijven daarom open." if verouderd
        else "Er is nog geen bewaarde analyse. De bedragen blijven daarom open.",
        "Bij opnieuw openen probeert AIMM het nog eens, zonder nieuwe bronopvraag."]))


def melding(opslag, reeksen, actueel, fout=None, begonnen_op=None, onleesbaar=None, verwerking=None):
    """Wat er mis is met de getoonde jaarcijfers of hun verversing, of None: eerst de mislukte `verwerking`, het voorbehoud bij de getoonde cijfers,
    dan de mislukte opvraag en wat er nu aan de bronbestanden mankeert. Mankeert alleen dat laatste en raakt het de
    jaarcijfers niet, dan is er niets mislukt en volgt het als `opmerking`. Beide noemen het gevolg voor Prijs.

    De vastgelegde fout van een opvraag geldt tot er een levering is opgehaald na het begin van die opvraag. Daarna
    vervalt zij. Zij staat er als geschiedenis met haar tijdstip: haar oorzaak kan intussen zijn hersteld of gewijzigd.
    De rest volgt steeds uit de opgeslagen reeksen en de broncache, dus ook na een nieuwe berekening of een verversing
    via een ander aandeel.
    """
    if fout and begonnen_op and any(_opgehaald_na(opslag, levering, begonnen_op) for levering in reeksen):
        fout = None
    # Wat niet is bijgewerkt, draagt net zomin bij aan Prijs als wat niet te lezen is.
    niet_bijgewerkt = {k for k, reeks in reeksen.items() if normalisatie.verouderd(reeks)} if verwerking else onleesbaar
    voor_prijs = normalisatie.raakt_prijs(reeksen, actueel, niet_bijgewerkt) and PRIJSVOORBEHOUD
    delen = [verwerking, verwerking and voor_prijs, normalisatie.voorbehoud(reeksen, actueel)]
    if fout:
        moment = f"De opvraag van {begonnen_op.astimezone(TIJDZONE):%d-%m-%Y om %H.%M} uur" if begonnen_op else "De laatste opvraag"
        delen.append(f"{moment} is mislukt: {fout}")
    if not any(delen) and not _raakt_jaarcijfers(opslag, reeksen, actueel, onleesbaar):
        return None
    if bronnen := bronmeldingen(opslag, actueel, onleesbaar):
        if normalisatie.heeft_jaarcijfers(reeksen.get(actueel)):
            delen.append("De opgeslagen cijfers blijven staan.")
        if not verwerking:
            delen.append(voor_prijs)
        delen += ["Op dit moment:", *bronnen] if fout else bronnen
    return "\n".join(filter(None, delen)) or None


def lees_notering(db, id, code):
    aandeel = Aandelen(db).lees(id, vergrendel=True)
    if not aandeel or aandeel["code"] != code:
        raise HTTPException(409, "De notering is gewijzigd of verwijderd.")
    return aandeel


def controleer_notering(db, id, code):
    return lees_notering(db, id, code)["isin"]


def opvraagstatus(stand):
    if stand.bezig:
        # Verstreken tijd in plaats van een starttijd: de klok van de browser kan afwijken.
        return {"status": "bezig", "seconden": stand.seconden}
    if stand.fout:
        return {"status": "mislukt", "fout": stand.fout}
    return {"status": "gereed"}


@app.get("/api/v1/aandelen/{id}/verdienkracht/status")
def status_verdienkracht(id: int, code: str):
    with verbinding() as db:
        opvraag = Ophaalacties(db).lees(id, code)
    if not opvraag:
        raise HTTPException(409, "De opvraag is niet meer beschikbaar.")
    return opvraagstatus(opvraag)


@app.get("/api/v1/aandelen/{id}/verdienkracht")
def lees_verdienkracht(id: int, code: str):
    """Wat nu is opgeslagen, met dezelfde meldingen als bij openen. Leest alleen: zonder bronvraag, normalisatie of
    berekening, zodat een gesprek het scherm kan bijwerken."""
    with verbinding() as db:
        controleer_notering(db, id, code)
        return _opgeslagen_verdienkracht(db, id, code)


def _opgeslagen_verdienkracht(db, id, code):
    opslag, *rest = _opgeslagen_opvraag(db, id, code)
    return _verdienkracht(opslag, id, code, *rest)


def _opgeslagen_opvraag(db, id, code, kern=False):
    """Opslag, de reeksen (met `kern` alleen hun kern), de gekozen levering, wat nu niet te lezen is en de stand van de opvraag."""
    opslag = Jaarcijfers(db)
    sleutel = opslag.onderneming(id)
    return opslag, *_opgeslagen_reeksen(opslag, sleutel, kern), Ophaalacties(db).lees(id, code) or Ophaalstand()


def _opgeslagen_reeksen(opslag, sleutel, kern=False):
    """Als `werk_bij`, met wat nu is opgeslagen."""
    reeksen, actueel = (opslag.reeksen(sleutel, kern=kern), opslag.actuele_levering(sleutel)) if sleutel else ({}, None)
    onleesbaar = {}
    for levering, reeks in reeksen.items():
        if normalisatie.verouderd(reeks):
            try:
                opslag.levering(levering)
            except Bronfout as fout:
                onleesbaar[levering] = fout
    return reeksen, actueel, onleesbaar


def _met_melding(opslag, reeksen, actueel, onleesbaar, stand, verwerking):
    """De stand met als fout wat er nu mis is met de getoonde jaarcijfers of hun verversing (`melding`).
    Een lopende opvraag vervangt de vorige, maar niet de mislukte `verwerking` van wat er nog staat."""
    return stand._replace(fout=verwerking) if stand.bezig else stand._replace(fout=melding(opslag, reeksen, actueel, stand.fout, stand.begonnen_op, onleesbaar, verwerking))


def _verdienkracht(opslag, id, code, reeksen, actueel, onleesbaar, stand):
    """De opgeslagen uitkomst voor het scherm, met de stand van de opvraag en wat er aan de cijfers mankeert."""
    bewaard, naast = _bewaarde_analyse(opslag, actueel), None
    uitkomst = _met_verwachting(bewaard[0])
    stand = _met_melding(opslag, reeksen, actueel, onleesbaar, stand, _verwerkingsmelding(opslag, id, *bewaard))
    if not (stand.bezig or stand.fout):
        naast = opmerking(opslag, reeksen, actueel, onleesbaar)
    return {"code": code, "analyse": uitkomst, "versie": dialoog.versie(uitkomst), "kenmerk": analyse.jaarcijferkenmerk(uitkomst), "fout": stand.fout, "opmerking": naast,
            "verslagbericht": None if stand.bezig else stand.verslagbericht, **opvraagstatus(stand)}


@app.post("/api/v1/aandelen/{id}/verdienkracht")
def open_verdienkracht(id: int, code: str, ververs: bool = False, klik: UUID | None = None, bron: bool = True):
    """`bron=false`: een scherm dat alleen met opgeslagen jaarcijfers werkt, start ook zonder cijfers geen opvraag."""
    with verbinding() as db:
        opslag = Jaarcijfers(db)
        reeksen, actueel, onleesbaar, mislukt = {}, None, {}, False
        if not ververs and (sleutel := opslag.onderneming(id)):
            # Bij openen wordt onderbroken of verouderd werk ingehaald.
            try:
                reeksen, actueel, onleesbaar = werk_bij(db, sleutel)
            except Bijwerkfout:
                mislukt = True
                reeksen, actueel, onleesbaar = _opgeslagen_reeksen(opslag, sleutel)
        # Dezelfde rijvergrendeling serialiseert openen, klikken en afronden.
        isin = controleer_notering(db, id, code)
        ophaalacties = Ophaalacties(db)
        opvraag = ophaalacties.lees(id, code)
        stand = opvraag or Ophaalstand()
        nieuw = ververs and klik not in stand.klikken
        # Een levering die nu niet te lezen of te verwerken is, is er wel: openen vraagt haar niet opnieuw op.
        starten = not stand.bezig and (nieuw or (bron and opvraag is None and actueel is None and not onleesbaar and not mislukt))
        if starten:
            eerdere = ververs and opslag.actuele_levering(opslag.onderneming(id)) is not None
            ophaalacties.begin(id, code)
            stand = Ophaalstand(bezig=True, seconden=0)
        # Ook een klik die aansluit bij een lopende taak kan opnieuw binnenkomen.
        if nieuw and klik is not None:
            ophaalacties.voeg_klik_toe(id, code, klik)
        if ververs:
            bewaard = _bewaarde_analyse(opslag, opslag.actuele_levering(opslag.onderneming(id)), kern=True)
            antwoord = {"fout": _verwerkingsmelding(opslag, id, *bewaard), **opvraagstatus(stand)}
        else:
            antwoord = _verdienkracht(opslag, id, code, reeksen, actueel, onleesbaar, stand)

    # Eerst de opvraag en klik vastleggen, pas daarna werk starten.
    if starten:
        app.state.uitvoerder.submit(verzamel, id, code, isin, eerdere)
    return antwoord


def _met_verwachting(uitkomst):
    """De uitkomst met het verwachte jaarverslag. Dat hangt af van vandaag, dus het hoort niet bij de opgeslagen uitkomst."""
    return uitkomst and {**uitkomst, "jaarverslag": ANALYSES["verdienkracht"].jaarverslag(uitkomst, datetime.now(TIJDZONE))}


def _opgeslagen_prijs(db, id, code, kern=False):
    """De uitkomst van Prijs, met `kern` alleen haar kern, of None als zij ontbreekt of niet meer bij de opgeslagen gegevens past."""
    prijzen, (reeks, verdienkracht) = Prijzen(db), _prijsbasis(db, id, kern)
    uitkomst, gegevens = prijzen.uitkomst(id, code, kern=kern), prijzen.gegevens(id, code, kern=kern)
    past = gegevens and not analyse.prijs_verouderd(uitkomst, reeks, gegevens) or _hoort_bij_analyse(uitkomst, reeks, verdienkracht)
    return uitkomst if past else None


def _hoort_bij_analyse(uitkomst, reeks, verdienkracht):
    """Of deze prijs blijft gelden omdat hij rust op de jaarcijfers van de getoonde analyse, terwijl die er zelf niet meer zijn."""
    return reeks is None and bool(verdienkracht) and bool(analyse.prijs_past_bij(uitkomst)) and analyse.prijs_past(uitkomst, verdienkracht) and analyse.leesbaar(verdienkracht, uitkomst)


@app.get("/api/v1/aandelen/{id}/prijs")
def lees_prijs(id: int, code: str):
    """De opgeslagen uitkomst van Prijs, zonder ophalen, normalisatie of berekening. Openen maakt haar zo nodig opnieuw."""
    with verbinding() as db:
        controleer_notering(db, id, code)
        uitkomst = _opgeslagen_prijs(db, id, code)
    return _toon_prijs(code, uitkomst, {})


def _toon_prijs(code, uitkomst, fouten):
    """`past_bij`: het `kenmerk` van de jaarcijfers bij Verdienkracht waarop deze prijs rust. Dat blijft gelden als het scherm later andere toont."""
    return {"code": code, "analyse": uitkomst, "versie": dialoog.versie(uitkomst), "fouten": fouten,
            "past_bij": analyse.prijs_past_bij(uitkomst)}


def lees_gespreksbasis(db, id, code):
    """De opgeslagen uitkomsten van nu, en of daar een bruikbaar cijfer bij zit. Leest alleen: zonder bronvraag,
    normalisatie of berekening."""
    opslag = Jaarcijfers(db)
    sleutel = opslag.onderneming(id)
    actueel = opslag.actuele_levering(sleutel) if sleutel else None
    verdienkracht, prijs = _bewaarde_analyse(opslag, actueel)[0], _opgeslagen_prijs(db, id, code)
    reeks = opslag.reeks(actueel) if actueel else None
    # Verslagtekst hoort bij dezelfde verwerking van de levering als de analyse.
    verslagtekst = (reeks or {}).get("verslagtekst") if _zelfde_jaarcijfers(verdienkracht, reeks) else {
        "passages": [], "reden": "De tekst uit het jaarverslag hoort bij een andere verwerking dan de getoonde analyse."}
    # Rapportage toont een prijs alleen bij de jaarcijfers waarop zij rust.
    bruikbaar = verdienkracht and normalisatie.heeft_jaarcijfers(verdienkracht) or analyse.prijs_past(prijs, verdienkracht) and prijs["koers"].get("waarde")
    return {"aandeel": met_beursnaam(lees_notering(db, id, code)), "verdienkracht": _met_verwachting(verdienkracht),
            "prijs": prijs, "verslagtekst": verslagtekst}, bool(bruikbaar)


dialoog.verbind(app, verbinding, lees_notering, lees_gespreksbasis)


@app.post("/api/v1/aandelen/{id}/prijs")
def open_prijs(id: int, code: str):
    """Werk de prijs van de notering bij. Haalt alleen de kleine bronnen bij de notering en de rente op, nooit jaarstukken."""
    return _toon_prijs(code, *_werk_prijs_bij(id, code))


@app.post("/api/v1/aandelen/{id}/koers")
def werk_koers_bij(id: int, code: str, daarna: BackgroundTasks):
    """Werk voor Mijn aandelen de koers van de notering bij, met dezelfde ophaalregel en uitkomst als Prijs. De andere bronnen van Prijs
    volgen daarna, zodat de koers niet op hen wacht. Tot zij klaar zijn, noemt `lees_standen` de notering `aanvullen`."""
    kern, fouten = _werk_prijskern_bij(id, code, lambda bron: bron == normalisatie.KOERS)
    daarna.add_task(_vul_prijs_aan, id, code, lambda bron: bron not in (normalisatie.KOERS, *_FIRDS))
    taak = id, code, object()
    _aanvullend.add(taak)
    daarna.add_task(_vul_firds_aan, taak)
    return {"koers": _korte_koers(kern["koers"]), "prijs": analyse.prijsindicator(kern), "fout": fouten.get(normalisatie.KOERS)}


_FIRDS = normalisatie.HANDEL, normalisatie.EENHEID
_firdsrij = set()
# De lopende aanvullingen, elk met een eigen kenmerk: een notering kan er na heropenen meer hebben.
_aanvullend = set()


def _vul_firds_aan(taak):
    """ESMA FIRDS antwoordt soms pas na tientallen seconden. Een eigen, kleine rij ontziet haar en laat de splitsingen niet wachten.
    Een notering staat er één keer in, ook als de belegger de lijst intussen opnieuw opent. Hiermee is de aanvulling klaar."""
    id, code, _ = taak
    if (id, code) in _firdsrij:
        return _aanvullend.discard(taak)
    _firdsrij.add((id, code))

    def klaar(_):
        _firdsrij.discard((id, code))
        _aanvullend.discard(taak)

    app.state.firds.submit(_vul_prijs_aan, id, code, lambda bron: bron in _FIRDS).add_done_callback(klaar)


def _vul_prijs_aan(id, code, kies):
    try:
        _werk_prijskern_bij(id, code, kies)
    except Exception as fout:  # noqa: BLE001 - de koers staat al vast; Prijs meldt bij het openen wat er mis is
        print(f"{code}: prijs aanvullen mislukt: {fout!r}", flush=True)


def _werk_prijskern_bij(id, code, kies):
    """Als `_werk_prijs_bij`, met alleen de kern van de uitkomst. Is er niets te doen, dan blijkt dat al uit de kernen. Elke opening van de
    lijst vraagt dit voor elk aandeel; met de hele bestanden en jaarcijfers zou dat werk het lezen van de lijst zelf ophouden."""
    with verbinding() as db:
        if kern := _bijgewerkte_prijskern(db, lees_notering(db, id, code), kies):
            return kern, {}
    uitkomst, fouten = _werk_prijs_bij(id, code, kies)
    return analyse.prijskern(uitkomst), fouten


def _bijgewerkte_prijskern(db, aandeel, kies):
    """De kern van Prijs als `werk_bij` niets te doen heeft, geen gekozen bron aan de beurt is en de uitkomst op het bewaarde koersbestand rust,
    anders None."""
    id, isin, code, nu, opslag = aandeel["id"], aandeel["isin"], aandeel["code"], datetime.now(TIJDZONE), Jaarcijfers(db)
    try:
        if (sleutel := opslag.onderneming(id)) and not _is_bij(opslag, sleutel):
            return None
        reeks, bestanden = _prijsbasis(db, id, kern=True)[0], Prijzen(db).bronstanden(id, code) | Renten(db).bronnen()
        bronnen = normalisatie.prijsbronnen(reeks, isin, code, aandeel["valuta"]) | normalisatie.rentebron(reeks, nu.date())
        if any(kies(bron) and _aan_de_beurt(bron, bestanden, nu) for bron in bronnen):
            return None
        kern, koers = _opgeslagen_prijs(db, id, code, kern=True), bestanden.get(normalisatie.KOERS)
    except Leesfout:
        return None  # een ontbrekende kern: de gewone route leest het origineel
    return kern if kern and analyse.prijs_op_koersbestand(kern, koers and koers.opgehaald_op) else None


def _werk_prijs_bij(id, code, kies=None):
    """(uitkomst van Prijs, reden per mislukte bron). Met `kies` alleen de bronnen die daaraan voldoen; is daarvan niets nieuw, dan blijft een uitkomst staan die bij de opgeslagen gegevens past. Elke stap rekent met wat de vorige heeft opgeslagen."""
    with verbinding() as db:
        aandeel = lees_notering(db, id, code)
        opslag = Jaarcijfers(db)
        # Mislukt dit, of mislukte het al, dan rekent Prijs met wat bij de getoonde analyse hoort. Alleen openen probeert het opnieuw:
        # verwerken kan minuten duren.
        if (sleutel := opslag.onderneming(id)) and not opslag.bijwerken_mislukt(sleutel):
            with suppress(Bijwerkfout):
                werk_bij(db, sleutel)
        reeks, bestanden = _prijsbasis(db, id)[0], Prijzen(db).bronnen(id, code) | Renten(db).bronnen()
    notering = aandeel["isin"], code, aandeel["valuta"]
    # Zonder open transactie: een trage bron houdt geen vergrendeling vast.
    rente = normalisatie.rentebron(reeks, datetime.now(TIJDZONE).date())
    bronnen = normalisatie.prijsbronnen(reeks, *notering) | rente
    nieuw, fouten = _haal_prijsbronnen({b: i for b, i in bronnen.items() if not kies or kies(b)}, bestanden, *notering)
    with verbinding() as db:
        controleer_notering(db, id, code)
        prijzen = Prijzen(db)
        for bron, bestand in nieuw.items():
            if bron in rente:
                Renten(db).bewaar(bron, bestand)
            else:
                prijzen.bewaar_bron(id, code, bron, bestand, normalisatie.bronkern(bron, bestand))
        if kies and not nieuw and (uitkomst := _opgeslagen_prijs(db, id, code)):
            # Verdienkracht bewaart alleen het koersbestand; dan loopt de uitkomst daarop achter.
            koers = prijzen.bronnen(id, code).get(normalisatie.KOERS)
            if analyse.prijs_op_koersbestand(uitkomst, koers and koers.opgehaald_op):
                return uitkomst, fouten
        # Tijdens het ophalen kunnen de jaarcijfers zijn ververst.
        return _bereken_prijs(db, id, *notering), fouten


# ------------------------------------------------------------ de economische waarde, de prijsgrenzen en de positiegrootte bij aannames van de belegger

# Getallen blijven tekst: zo rekent en bewaart AIMM precies wat de belegger invulde. Of het bedrag kan, beslist Analyse.
Getal = Annotated[str, Field(pattern=r"^-?\d{1,15}(\.\d{1,20})?$")]
Tekst = Annotated[str, Field(max_length=5000)]
Pad = Literal[*analyse.PADEN]


class Invoerdeel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Startstand(Invoerdeel):
    koers: Getal | None
    koersdatum: date | None
    wisselkoers: Getal | None
    wisseldatum: date | None
    aandelen: Getal | None
    omzet: Getal | None
    kas: Getal | None
    schuld: Getal | None
    toelichting: Tekst


class Bronaanname(Invoerdeel):
    waarde: Getal | None
    bron: Tekst
    datum: Tekst
    motivering: Tekst


class Kapitaalkosten(Invoerdeel):
    rente: Bronaanname
    premie: Bronaanname
    beta: Bronaanname
    verhouding: Bronaanname
    opslag: Bronaanname
    voordeel: Bronaanname


class Onderbouwing(Invoerdeel):
    waarneming: Tekst
    mechanisme: Tekst
    bereik: Tekst
    timing: Tekst
    tegenbewijs: Tekst
    toetsmoment: Tekst


class Oordeel(Invoerdeel):
    label: Literal[*analyse.OORDELEN] | None
    voorkeur: Pad | None
    motivering: Tekst
    alternatief: Pad | None
    tegenargument: Tekst
    omslag: Tekst
    bij: Annotated[str, Field(max_length=64)] | None


class Zoekinterval(Invoerdeel):
    van: Getal | None
    tot: Getal | None


class Schuldvariant(Invoerdeel):
    schuld: Getal | None
    verhouding: Getal | None


class Moment(Invoerdeel):
    """Bij welke horizon en padversie de belegger een aanname onderbouwde."""
    horizon: int
    versie: Annotated[str, Field(max_length=64)]


class Onderbouwd(Invoerdeel):
    motivering: Tekst
    bij: Moment | None


class Gewichten(Onderbouwd):
    waarden: dict[Pad, Getal | None]


class Verkoopprijs(Onderbouwd):
    prijs: Getal | None


class Verkoopaanname(Invoerdeel):
    """De gekozen wijze, en per wijze wat de belegger daarbij invulde en bevestigde."""
    wijze: Literal[*analyse.VERKOOPWIJZEN] | None
    keuzes: dict[Literal[*analyse.VERKOOPWIJZEN], Verkoopprijs]


class Kredietvoorwaarde(Invoerdeel):
    definitie: Tekst
    soort: Literal["hoogstens", "minstens"]
    grens: Getal | None
    uitkomst: Getal | None
    moment: Tekst


class Kredietbewijs(Onderbouwd):
    voorwaarden: Annotated[list[Kredietvoorwaarde], Field(max_length=20)]


class Krediettoets(Invoerdeel):
    stand: Literal["geen", "getoetst"] | None
    keuzes: dict[Literal["geen", "getoetst"], Kredietbewijs]


class Peilkoers(Invoerdeel):
    koers: Getal | None
    koersdatum: date | None
    wisselkoers: Getal | None
    wisseldatum: date | None


Onafgerond = Annotated[str, Field(pattern=r"^\d+(\.\d+)?$", max_length=100)]


class Stressmoment(Moment):
    """Bij welke aannames, uitkeringen en verkoop de belegger het stresspad koos, zoals de analyse ze gaf."""
    wijze: Literal[*analyse.VERKOOPWIJZEN] | None
    verkoop: Onafgerond | None
    uitkeringen: Onafgerond | None
    grondslag: dict[Annotated[str, Field(max_length=40)], Annotated[list[Annotated[str, Field(max_length=100)] | None], Field(max_length=15)]]


class Stresskeuze(Invoerdeel):
    motivering: Tekst
    bij: Stressmoment | None


class Positie(Invoerdeel):
    """Het gekozen stresspad, en per pad waarom het een passende stress is. De normen en het belang zijn percentages van de portefeuille."""
    pad: Pad | None
    keuzes: dict[Pad, Stresskeuze]
    budget: Getal | None
    concentratie: Getal | None
    belang: Getal | None
    normmotivering: Tekst


class Persoonlijk(Invoerdeel):
    horizon: Annotated[int, Field(ge=1, le=15)] | None
    koopnorm: Getal | None
    houdnorm: Getal | None
    houdnorm_uit: bool
    normmotivering: Tekst
    gewichten: Gewichten
    ontvangst: Onderbouwd
    verkoop: dict[Literal["alle", *analyse.PADEN], Verkoopaanname]
    realisatie: Getal | None
    peil: Peilkoers
    krediet: dict[Literal["alle", *analyse.PADEN], Krediettoets]
    positie: Positie


class Waarderingsinvoer(Invoerdeel):
    naam: Annotated[str, Field(max_length=100)]
    soort: Literal[*analyse.SOORTEN]
    jaren: int = Field(ge=1, le=15)
    aanspraken: Literal["geen", "wel"] | None
    vergelijkingsgroep: Tekst
    start: Startstand
    kapitaal: Kapitaalkosten
    zoek: Zoekinterval
    variant: Schuldvariant
    paden: dict[Literal["alle", *analyse.PADEN], dict[Literal[*analyse.WAARDERINGSVELDEN], list[Getal | None]]]
    onderbouwing: dict[Pad, Onderbouwing]
    oordeel: Oordeel
    persoonlijk: Persoonlijk

    @field_validator("paden", "onderbouwing")
    @classmethod
    def volledig(cls, waarde, info):
        if missend := {*analyse.PADEN, *(["alle"] if info.field_name == "paden" else [])} - waarde.keys():
            raise ValueError(f"Deze paden ontbreken: {', '.join(sorted(missend))}")
        return waarde


class Grondslag(BaseModel):
    """De grondslag zoals de server haar gaf, met het bewijs dat zij ongewijzigd terugkomt."""
    tekst: str
    bewijs: str


class Waardering(BaseModel):
    invoer: Waarderingsinvoer
    basis: Grondslag

    def reken(self, aandeel):
        """(tekst van de grondslag, invoer, uitkomst) voor precies deze notering."""
        basis = json.loads(self.basis.tekst) if hmac.compare_digest(self.basis.bewijs.encode(), _grondslagbewijs(self.basis.tekst).encode()) else {}
        if (basis.get("notering") or {}).get("code") != aandeel["code"] or basis["notering"]["isin"] != aandeel["isin"]:
            raise HTTPException(409, "Deze grondslag hoort niet bij deze notering. Er is niets bewaard.")
        invoer = self.invoer.model_dump(mode="json")
        return self.basis.tekst, invoer, analyse.met_keuzes(self.basis.tekst, invoer, analyse.waardeer(invoer, basis))


def _grondslagbewijs(tekst):
    return hmac.digest(os.environ["AIMM_API_KEY"].encode(), b"grondslag:" + tekst.encode(), "sha256").hex()


def _grondslag(tekst):
    return {"tekst": tekst, "bewijs": _grondslagbewijs(tekst)}


@app.get("/api/v1/aandelen/{id}/waardering")
def lees_waardering(id: int, code: str):
    """De grondslag van nu, met het `kenmerk` van de jaarcijfers waarop zij rust, en de bewaarde berekeningen. Leest alleen."""
    with verbinding() as db:
        uitkomsten = lees_gespreksbasis(db, id, code)[0]
        aandeel, verdienkracht, prijs = (uitkomsten[k] for k in ("aandeel", "verdienkracht", "prijs"))
        basis = analyse.waarderingsbasis(prijs if analyse.prijs_past(prijs, verdienkracht) else None, verdienkracht)
        return {"kenmerk": analyse.jaarcijferkenmerk(verdienkracht), "reden": basis.get("reden"), "bewaard": _bewaarde_berekeningen(db, aandeel["isin"], code),
                "basis": None if "reden" in basis else _grondslag(json.dumps(basis, ensure_ascii=False, sort_keys=True))}


@app.get("/api/v1/aandelen/{id}/waardering/{nummer}")
def heropen_waardering(id: int, nummer: int, code: str):
    """Een bewaarde berekening met haar eigen grondslag en de uitkomst van toen. Is zij van vóór de prijsgrenzen of de positiegrootte,
    dan komen die er op de bewaarde paden bij; de waarden van toen blijven staan."""
    with verbinding() as db:
        rij = Waarderingen(db).lees(nummer, controleer_notering(db, id, code), code)
    if not rij:
        raise HTTPException(404, "Deze berekening bestaat niet bij deze notering.")
    try:
        return {**{k: rij[k] for k in ("id", "bewaard_op", "invoer")}, "uitkomst": analyse.met_keuzes(rij["basis"], rij["invoer"], rij["uitkomst"]),
                "basis": _grondslag(rij["basis"]), "kenmerk": analyse.grondslagkenmerk(json.loads(rij["basis"]))}
    except Exception as fout:  # noqa: BLE001 - elk gebrek in een bewaarde rij geldt hier hetzelfde
        print(f"Berekening {rij['id']}: niet te openen: {fout!r}", flush=True)
        raise HTTPException(500, "Deze bewaarde berekening is niet te lezen. Zij is niet gewijzigd.") from None


def _bewaarde_berekeningen(db, isin, code):
    """De nieuwste eerst, met alleen waaraan de belegger haar herkent. `ontbreekt` noemt wat daarvan niet te lezen is."""
    uit = []
    for nummer, bewaard_op, (velden, gebreken) in Waarderingen(db).lijst(isin, code, analyse.samenvatting):
        uit.append({"id": nummer, "bewaard_op": bewaard_op, **velden, "ontbreekt": _meld_gebreken(nummer, gebreken)})
    return uit


def _meld_gebreken(nummer, gebreken):
    """Zet in het log waarom iets van deze berekening niet te lezen is, en geef de namen voor het scherm."""
    for wat, fout in gebreken.items():
        print(f"Berekening {nummer}: {wat} niet te lezen: {fout!r}", flush=True)
    return list(gebreken)


@app.post("/api/v1/aandelen/{id}/waardering/reken")
def reken_waardering(id: int, code: str, waardering: Waardering):
    with verbinding() as db:
        aandeel = lees_notering(db, id, code)
    return waardering.reken(aandeel)[2]


@app.post("/api/v1/aandelen/{id}/waardering")
def bewaar_waardering(id: int, code: str, waardering: Waardering):
    with verbinding() as db:
        aandeel = lees_notering(db, id, code)
        basis, invoer, uitkomst = waardering.reken(aandeel)
        nummer = Waarderingen(db).bewaar(aandeel["isin"], code, basis, invoer, uitkomst)
        return {"id": nummer, "uitkomst": uitkomst, "bewaard": _bewaarde_berekeningen(db, aandeel["isin"], code)}


# ------------------------------------------------------------ het besluit van de belegger en de jaarcijfers die het kunnen tegenspreken

class Toets(Invoerdeel):
    maat: Annotated[str, Field(max_length=40)]
    richting: Literal[*analyse.beslissing.RICHTINGEN] | None
    grens: Getal | None


Toetsen = Annotated[list[Toets], Field(min_length=1, max_length=2)]


class Toetsing(Invoerdeel):
    """De gekozen jaarcijfers met hun grens, bij de jaarcijfers die de belegger zag (`versie`)."""
    versie: str
    toetsen: Toetsen

    def leg_vast(self, uitkomst):
        cijfers = analyse.toetscijfers(uitkomst)
        if not cijfers or dialoog.versie(uitkomst) != self.versie:
            raise HTTPException(409, "De jaarcijfers zijn intussen veranderd. Bekijk eerst de nieuwe cijfers naast je grens. Er is niets vastgelegd.")
        maten = [t.maat for t in self.toetsen]
        if len(set(maten)) < len(maten) or not set(maten) <= cijfers["maten"].keys():
            raise HTTPException(422, "Kies één of twee verschillende jaarcijfers van deze onderneming.")
        return analyse.beslissing.leg_vast(cijfers, [t.model_dump() for t in self.toetsen]), cijfers


class Besluit(Toetsing):
    keuze: Literal[*analyse.beslissing.KEUZES]
    reden: Annotated[str, Field(min_length=1, max_length=5000, pattern=r"\S")]
    waardering: int | None
    # Het actieve besluit dat de belegger zag. Zo legt een herhaalde verzending niets dubbel vast.
    vorige: int | None


def _opgeslagen_uitkomst(db, id):
    opslag = Jaarcijfers(db)
    sleutel = opslag.onderneming(id)
    actueel = opslag.actuele_levering(sleutel) if sleutel else None
    return _bewaarde_analyse(opslag, actueel)[0]


def _toon_besluit(db, rij, bewaard, cijfers=None):
    """Een besluit met zijn stand en, als die is gekozen, de berekening van toen met haar modelzone."""
    besluit = analyse.beslissing.beoordeel(rij["besluit"], rij["verloop"], cijfers and cijfers["vertrekjaar"])
    gekoppeld = None
    if rij["waardering"] is not None:
        berekening, samenvatting = Waarderingen(db).lees(rij["waardering"], rij["isin"], rij["code"]), bewaard[rij["waardering"]]
        model, gebreken = analyse.beslissing.tegenover_model(besluit["keuze"], *(berekening[k] for k in ("basis", "invoer", "uitkomst")))
        gekoppeld = {**samenvatting, **model, "ontbreekt": samenvatting["ontbreekt"] + _meld_gebreken(rij["waardering"], gebreken)}
    return {"id": rij["id"], "bewaard_op": rij["bewaard_op"], **besluit, "waardering": gekoppeld}


def _beslissing(db, aandeel):
    uitkomst = _opgeslagen_uitkomst(db, aandeel["id"])
    cijfers, berekeningen = analyse.toetscijfers(uitkomst), _bewaarde_berekeningen(db, aandeel["isin"], aandeel["code"])
    bewaard = {b["id"]: b for b in berekeningen}
    rijen = [_toon_besluit(db, rij, bewaard, cijfers) for rij in Beslissingen(db).lijst(aandeel["isin"], aandeel["code"])]
    return {"versie": dialoog.versie(uitkomst) if cijfers else None, "vertrekjaar": cijfers and cijfers["vertrekjaar"], "berekeningen": berekeningen,
            "maten": [{"maat": maat, "naam": c["naam"]} for maat, c in cijfers["maten"].items()] if cijfers else [], "besluiten": rijen}


@app.get("/api/v1/aandelen/standen")
def lees_standen():
    """Per aandeel in de lijst zijn notering van nu met de opgeslagen koers en of die aan een opvraag toe is, de indicatoren voor
    kwaliteit en prijs, of de prijs nog wordt aangevuld en de korte stand van het actieve besluit. Zo herkent het scherm een lijst die inmiddels is gewijzigd. Leest
    alleen, en van bestanden en uitkomsten alleen de bewaarde kern, zodat de lijst niet wacht op koershistorie of jaarcijfers die zij niet toont. Elk veld staat op zichzelf: `fouten` noemt wat niet te lezen was."""
    with verbinding() as db:
        standen = {a["id"]: _stand(db, a) for a in Aandelen(db).lijst(op_naam=True)}
    # Welke maat de gewone is, blijkt pas uit de hele lijst.
    kwaliteit = {id: k for id, s in standen.items() if (k := s["kwaliteit"]) and k["cijfer"]}
    for id, cijfer in analyse.vergelijk_maten({id: k["cijfer"] for id, k in kwaliteit.items()}).items():
        kwaliteit[id]["cijfer"] = cijfer
    return standen


def _korte_koers(koers):
    return koers and {k: koers[k] for k in ("waarde", "valuta", "datum", "opgehaald_op", "reden") if k in koers}


def _stand(db, aandeel):
    id, isin, code = (aandeel[k] for k in ("id", "isin", "code"))
    # Eerst dit, dan de uitkomst: wat na de aanvulling is gelezen, is volledig.
    fouten, aanvullen = [], any(taak[:2] == (id, code) for taak in tuple(_aanvullend))

    def lees(veld, wat):
        try:
            with db.transaction():
                return wat()
        except Exception as fout:  # noqa: BLE001 - een onleesbaar veld houdt de andere velden en aandelen niet tegen
            print(f"{aandeel['naam']}: {veld} niet te lezen: {fout!r}", flush=True)
            fouten.append(veld)

    def kwaliteit():
        opslag, reeksen, actueel, onleesbaar, opvraag = _opgeslagen_opvraag(db, id, code, kern=True)
        bewaard = _bewaarde_analyse(opslag, actueel, kern=True)
        nu = _met_verwachting(bewaard[0])
        if nu and "kwaliteitsfout" in nu:
            raise Leesfout(nu["kwaliteitsfout"])
        opvraag = _met_melding(opslag, reeksen, actueel, onleesbaar, opvraag, _verwerkingsmelding(opslag, id, *bewaard))
        return {"status": opvraagstatus(opvraag)["status"], "fout": opvraag.fout, "jaarverslag": (nu or {}).get("jaarverslag"),
                "cijfer": nu and nu["kwaliteit"]}, nu

    def besluit():
        if not (rij := Beslissingen(db).actief(isin, code)):
            return None
        # Zijn de jaarcijfers niet te lezen, dan blijft de laatst bekende stand staan, met het signaal dat vernieuwen mislukte.
        stand = analyse.beslissing.beoordeel(rij["besluit"], rij["verloop"], analyse.laatste_boekjaar(uitkomst))
        return {**{k: stand[k] for k in ("keuze", "stand", "laatste", "bijgewerkt_met", "achter")},
                "op_rij": max(t["op_rij"] for t in stand["toetsen"]), "mislukt": indicator is None or bool(indicator["fout"]),
                "jaarverslag": indicator and indicator["jaarverslag"]}

    indicator, uitkomst = lees("kwaliteit", kwaliteit) or (None, None)
    return {"isin": isin, "code": code, "koers": lees("koers", lambda: _korte_koers((Prijzen(db).uitkomst(id, code, kern=True) or {}).get("koers"))),
            "koersopvraag": bool(lees("koers", lambda: _aan_de_beurt(normalisatie.KOERS, Prijzen(db).bronstanden(id, code), datetime.now(TIJDZONE)))),
            "prijs": lees("prijs", lambda: analyse.prijsindicator(_opgeslagen_prijs(db, id, code, kern=True))), "aanvullen": aanvullen,
            "kwaliteit": indicator, "besluit": lees("besluit", besluit), "fouten": fouten}


@app.get("/api/v1/aandelen/{id}/beslissing")
def lees_beslissing(id: int, code: str):
    """De besluiten bij deze notering, de nieuwste eerst, en waaruit een nieuw besluit kan kiezen. Leest alleen."""
    with verbinding() as db:
        return _beslissing(db, lees_notering(db, id, code))


@app.post("/api/v1/aandelen/{id}/beslissing/toets")
def toets_beslissing(id: int, code: str, toetsing: Toetsing):
    """De laatste boekjaren naast de grens van de belegger, vóór het bewaren."""
    with verbinding() as db:
        lees_notering(db, id, code)
        return analyse.beslissing.beoordeel(toetsing.leg_vast(_opgeslagen_uitkomst(db, id))[0], None)


@app.post("/api/v1/aandelen/{id}/beslissing")
def bewaar_beslissing(id: int, code: str, besluit: Besluit):
    with verbinding() as db:
        aandeel = lees_notering(db, id, code)
        besluiten, opslag = Beslissingen(db), Jaarcijfers(db)
        if sleutel := opslag.onderneming(id):
            # Vanaf hier wisselen de jaarcijfers niet meer.
            opslag.vergrendel(sleutel)
        if any(t.richting is None or t.grens is None for t in besluit.toetsen):
            raise HTTPException(422, "Kies bij elk jaarcijfer minstens of hoogstens en vul je grens in.")
        if ((actief := besluiten.actief(aandeel["isin"], code)) and actief["id"]) != besluit.vorige:
            raise HTTPException(409, "Er is intussen een ander besluit vastgelegd. Bekijk dat eerst. Er is niets extra vastgelegd.")
        if besluit.waardering is not None and not Waarderingen(db).lees(besluit.waardering, aandeel["isin"], code):
            raise HTTPException(422, "Deze berekening hoort niet bij deze notering.")
        vast, cijfers = besluit.leg_vast(_opgeslagen_uitkomst(db, id))
        vast |= {"keuze": besluit.keuze, "reden": besluit.reden.strip()}
        besluiten.bewaar(aandeel["isin"], code, vast, analyse.beslissing.volg(vast, None, cijfers), besluit.waardering)
        return _beslissing(db, aandeel)


def _bereken_prijs(db, id, isin, code, valuta):
    """Bereken en bewaar Prijs uit de opgeslagen bestanden en jaarcijfers, zonder bronvraag. Zijn de jaarcijfers van de getoonde analyse er niet
    meer, dan blijft de prijs die daarop rust staan tot er een nieuwer koersbestand is. Daarna geldt de koers, zonder wat op jaarcijfers rust."""
    prijzen, (reeks, verdienkracht) = Prijzen(db), _prijsbasis(db, id)
    bestanden, bewaard = prijzen.bronnen(id, code), prijzen.uitkomst(id, code)
    koers = bestanden.get(normalisatie.KOERS)
    if _hoort_bij_analyse(bewaard, reeks, verdienkracht) and analyse.prijs_op_koersbestand(bewaard, koers and koers.opgehaald_op):
        return bewaard
    gegevens = normalisatie.normaliseer_prijs(bestanden | Renten(db).bronnen(), reeks, isin, code, valuta)
    prijzen.bewaar_gegevens(id, code, gegevens, analyse.gegevenskern(gegevens))
    uitkomst = analyse.prijs(reeks, prijzen.gegevens(id, code))
    prijzen.bewaar_uitkomst(id, code, uitkomst, analyse.prijskern(uitkomst))
    return prijzen.uitkomst(id, code)


def _zelfde_jaarcijfers(verdienkracht, reeks):
    return analyse.jaarcijferkenmerk(verdienkracht) == analyse.jaarcijferkenmerk(reeks)


def _prijsbasis(db, id, kern=False):
    """(de jaarcijfers voor Prijs, de getoonde analyse). De jaarcijfers zijn None zolang de analyse op een andere versie ervan rust: `werk_bij`
    bewaart hen vóór haar, en Prijs mag niet op andere jaarcijfers rekenen dan de belegger bij Verdienkracht ziet."""
    opslag = Jaarcijfers(db)
    sleutel = opslag.onderneming(id)
    actueel = opslag.actuele_levering(sleutel)
    reeks = normalisatie.prijsreeks(opslag.reeksen(sleutel, kern=kern), actueel) if actueel is not None else None
    verdienkracht, _ = _bewaarde_analyse(opslag, actueel, kern)
    return reeks if _zelfde_jaarcijfers(verdienkracht, reeks) else None, verdienkracht


def _haal_rente(identificaties, vorige):
    """Het eerste bestand met een geldige rente die niet ouder is dan de bewaarde. Een storing stopt de opvraag."""
    fouten = []
    for identificatie in identificaties:
        bestand = haal_prijsbron("rente", identificatie)
        try:
            normalisatie.controleer_rente(bestand, identificatie[0], vorige)
            return bestand
        except ValueError as fout:
            fouten.append(fout)
    raise fouten[0]


def _aan_de_beurt(bron, bestanden, nu):
    """De ophaalregel van Prijs. Een bestand van vandaag blijft staan, behalve een slotkoers of wisselkoers waarin de nieuwste dag
    nog ontbreekt: de bron levert die dag later, dus die vraagt AIMM na een uur opnieuw. Een splitsings- of dividendreeks die achterloopt op
    de koers wacht niet: tot zij er is, staat de aandelenbasis niet vast."""
    if bron not in bestanden:
        return True
    opgehaald_op = bestanden[bron].opgehaald_op.astimezone(TIJDZONE)
    return (opgehaald_op.date() != nu.date() or normalisatie.loopt_achter(bron, bestanden)
            or nu - opgehaald_op >= timedelta(hours=1) and normalisatie.prijsbron_onvolledig(bron, bestanden, nu.date()))


def _haal_prijsbronnen(bronnen, bestanden, isin, code, valuta):
    """(nieuwe bestanden, reden per mislukte bron) van de bronnen die aan de beurt zijn. Na een mislukte opvraag geldt het vorige bestand.
    De koers gaat voor: een nieuwe koers brengt splitsingen en dividend aan de beurt, en alleen wat daarna is opgevraagd bevestigt haar.
    Daarna volgen de splitsingen: Normalisatie toetst een herziene dividendreeks aan de koers en de splitsingen die dan gelden."""
    nu = datetime.now(TIJDZONE)

    def haal(bron):
        soort, identificatie = bronnen[bron]
        try:
            if soort == "rente":
                return bron, _haal_rente(identificatie, bestanden.get(bron)), None
            bestand = haal_prijsbron(soort, identificatie)
            normalisatie.controleer_prijsbron(soort, bestand, bestanden.get(bron), isin, code, valuta, bestanden)
            return bron, bestand, None
        except (KeyError, TypeError, ValueError) as fout:
            return bron, None, str(fout) if type(fout) is ValueError else "De bron gaf een onleesbaar antwoord."

    nieuw, fouten = {}, {}
    eerst = normalisatie.KOERS, normalisatie.SPLITSINGEN
    with ThreadPoolExecutor(max_workers=4) as uitvoerder:
        for ronde in (*([b] for b in eerst if b in bronnen), [b for b in bronnen if b not in eerst]):
            uitkomsten = list(uitvoerder.map(haal, [b for b in ronde if _aan_de_beurt(b, bestanden, nu)]))
            nieuw |= {bron: bestand for bron, bestand, _ in uitkomsten if bestand}
            fouten |= {bron: fout for bron, _, fout in uitkomsten if fout}
            bestanden = bestanden | nieuw
    return nieuw, fouten


class Verdienkracht:
    """De database van Verdienkracht en de broncache als opslag van `lever` voor één aandeel.

    De keuze in de database gaat voor. Alleen zonder die keuze komen de leveringen erbij die een andere omgeving
    in de broncache bewaarde; daaruit kiest Normalisatie de gegevensbasis (`werk_bij`). Verversen voegt alleen de
    zelf opgehaalde levering toe, zodat een mislukte verversing ook later de getoonde cijfers niet wijzigt.
    Houd tijdens het ophalen geen databasetransactie open. Elke stap controleert onder de
    vergrendeling van het aandeel opnieuw de notering en de koppeling.
    """

    def __init__(self, id):
        self.id, self.cache = id, broncache()

    def beschikbaar(self, isin, code):
        with verbinding() as db:
            opslag = Jaarcijfers(db, self.cache)
            registratie = opslag.onderneming(self.id)
            actueel = opslag.leesbare_levering(registratie) if registratie else None
            # Ook met een eigen keuze: een tegenstrijdige koppeling in de broncache stopt vóór elke opvraag.
            sleutel, vermeldingen = self.cache.beschikbaar(
                isin, registratie=registratie, vorige=opslag.voorgangers(registratie))
            if actueel is not None or not vermeldingen:
                return registratie, actueel
            controleer_notering(db, self.id, code)
            gedeeld = self.neem_op(opslag, sleutel, vermeldingen)
            if gedeeld is None:
                return registratie, None
            opslag.koppel(self.id, sleutel, gedeeld)
            return sleutel, gedeeld

    def neem_op(self, opslag, sleutel, vermeldingen):
        """Leg leveringen uit de broncache vast in de database, met hun eigen verzoek en ophaaltijden.

        Elk bestand wordt gelezen en de identificatie opnieuw getoetst, zoals na het ophalen. Leveringen onder een
        vorige sleutel volgen alleen als die identificatie de overgang bevestigt. Een levering uit een vaste lijst komt
        daarbij in het register, zodat de bouwcontrole haar toetst. Geeft de eerste levering of None.
        """
        eerste, voorgangers = None, set()
        for v in sorted(vermeldingen, key=lambda v: v.item["onderneming"] != sleutel):
            if v.item["onderneming"] not in {sleutel} | voorgangers:
                continue
            levering = self.cache.levering(v.item)
            kenmerken = normalisatie.identiteit(levering.bestanden, levering.isin, levering.code, levering.bevestiging)
            if (nu := normalisatie.onderneming(levering.isin, [kenmerken])) != levering.onderneming:
                raise ValueError(f"De identificatie geeft {nu}; de levering in de broncache noemt {levering.onderneming}.")
            if levering.onderneming == sleutel:
                self._toets(opslag, sleutel, kenmerken)
                voorgangers |= normalisatie.voorgangers(kenmerken)
            if v.lijst is not None:
                self.cache.registreer(v.item)
            id_ = opslag.neem_op(v.item)
            eerste = eerste or id_
        opslag.leg_overgang_vast(sleutel, voorgangers)
        return eerste

    @staticmethod
    def onderneming(sleutel, vervangt):
        # Verdienkracht registreert per aandeel; deel en bewaar toetsen die registratie zelf.
        return None

    def eerdere(self, sleutels):
        with verbinding() as db:
            opslag = Jaarcijfers(db, self.cache)
            return self.cache.eerdere(sleutels, ook=[opslag.item(i) for s in sleutels for i in opslag.leveringen(s)])

    def laatste_indeling(self, isin, sleutels):
        """De levering waaruit Normalisatie de laatst bevestigde indeling kiest, uit hetzelfde bewijs als voor Mijn aandelen, of None."""
        with verbinding() as db:
            opslag, (nu, *_) = Jaarcijfers(db, self.cache), werk_indelingen_bij(db)
            keuze = normalisatie.kies_indeling(opslag.indelingen_van(isin, sleutels, nu))
            return keuze and opslag.identificatie(keuze["id"])

    def koersbegin(self, sleutels):
        """De eerste koersdag van alle noteringen van deze onderneming, of None als die van een ervan niet bekend is. De koers van dit aandeel
        komt zo nodig nu binnen; Prijs gebruikt daarna hetzelfde bestand."""
        with verbinding() as db:
            aandelen = {a["id"]: a for a in Aandelen(db).lijst()}
            eigen, opslag = aandelen[self.id], Jaarcijfers(db)
            groep = [a for a in aandelen.values() if a["id"] == self.id or opslag.onderneming(a["id"]) in sleutels]
            bronnen = {a["id"]: Prijzen(db).bronnen(a["id"], a["code"]) for a in groep}
        koers = {b: i for b, i in normalisatie.prijsbronnen(None, eigen["isin"], eigen["code"], eigen["valuta"]).items() if b == normalisatie.KOERS}
        nieuw, _ = _haal_prijsbronnen(koers, bronnen[self.id], eigen["isin"], eigen["code"], eigen["valuta"])
        if nieuw:
            with verbinding() as db:
                controleer_notering(db, self.id, eigen["code"])
                for bron, bestand in nieuw.items():
                    Prijzen(db).bewaar_bron(self.id, eigen["code"], bron, bestand, normalisatie.bronkern(bron, bestand))
            bronnen[self.id] |= nieuw
        begin = [normalisatie.koersbegin(b) for b in bronnen.values()]
        return None if None in begin else min(begin)

    def lees(self, verwijzingen):
        return self.cache.lees(verwijzingen)

    def _bevestigingen(self, opslag):
        """Alle eerdere bevestigingen, uit het oorspronkelijke bewijs van elke levering, hoe oud ook."""
        for levering, onderneming in opslag.onbeoordeeld():
            if normalisatie.kan_bevestigen(onderneming):
                opslag.bewaar_bevestigt(levering, normalisatie.bevestigt(opslag.identificatie(levering)))
        return opslag.bevestigingen() + bevestigingen(self.cache)

    def bevestigingen(self):
        with verbinding() as db:
            return self._bevestigingen(Jaarcijfers(db, self.cache))

    def bevestiging(self, verwijzing):
        """Een levering in de database, of een vermelding in de broncache."""
        if not isinstance(verwijzing, int):
            return self.cache.levering(verwijzing.item)
        with verbinding() as db:
            return Jaarcijfers(db, self.cache).identificatie(verwijzing)

    @staticmethod
    def _vastgelegd(opslag, verwijzing):
        return verwijzing if verwijzing is None or isinstance(verwijzing, int) else opslag.neem_op(verwijzing.item)

    def _toets(self, opslag, sleutel, kenmerken):
        """Dezelfde koppelingstoets als vóór het ophalen, nu onder de vergrendeling van elke betrokken sleutel."""
        normalisatie.controleer_koppeling(opslag.onderneming(self.id), sleutel, kenmerken)
        for betrokken in sorted({sleutel} | normalisatie.voorgangers(kenmerken)):
            opslag.vergrendel(betrokken)
        if normalisatie.bevestigde_koppeling(self._bevestigingen(opslag), kenmerken) is not None:
            raise ValueError("De onderneming kreeg tijdens het ophalen een bevestigde LEI. Haal opnieuw op.")

    def bewaar_isin(self, levering):
        """Alleen voor de indeling van dit aandeel: onder zijn eigen ISIN-sleutel, zonder koppeling aan een onderneming."""
        with verbinding() as db:
            controleer_notering(db, self.id, levering.code)
            return Jaarcijfers(db, self.cache).bewaar_levering(levering.onderneming, levering.isin, levering.code, levering.bestanden, volledig=False)

    def bewaar_identificatie(self, sleutel, isin, code, bestanden, kenmerken, bevestiging, eigen):
        """Leg de getoetste identificatie vast vóór de jaarstukken, bij het bewijs voor het `eigen` ISIN als dat er is. Zij draagt de indeling, ook als er geen jaarstukken
        volgen, en wijzigt geen registratie, overgang of gekozen levering."""
        with verbinding() as db:
            controleer_notering(db, self.id, code)
            opslag = Jaarcijfers(db, self.cache)
            self._toets(opslag, sleutel, kenmerken)
            bevestiging = self._vastgelegd(opslag, bevestiging)
            if eigen is None:
                return opslag.bewaar_levering(sleutel, isin, code, bestanden, volledig=False, bevestiging=bevestiging)
            opslag.koppel_levering(eigen, sleutel, bestanden, bevestiging)
            return eigen

    def deel(self, sleutel, code, kenmerken, identificatie):
        with verbinding() as db:
            controleer_notering(db, self.id, code)
            opslag = Jaarcijfers(db, self.cache)
            self._toets(opslag, sleutel, kenmerken)
            # De eerste identificatie van een nieuw aandeel ververst de gegevensbasis niet.
            if opslag.leesbare_levering(sleutel) is None:
                vorige = normalisatie.voorgangers(kenmerken)
                if self.neem_op(opslag, sleutel, self.cache.van(sleutel, vorige=vorige)) is None:
                    return None
            opslag.koppel(self.id, sleutel, identificatie)
            opslag.leg_overgang_vast(sleutel, normalisatie.voorgangers(kenmerken))
            return identificatie

    def bewaar_bestand(self, naam, bestand):
        return self.cache.bewaar_bestand(naam, bestand)

    def bewaar(self, sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging, identificatie):
        with verbinding() as db:
            controleer_notering(db, self.id, code)
            opslag = Jaarcijfers(db, self.cache)
            self._toets(opslag, sleutel, kenmerken)
            registratie = opslag.onderneming(self.id)
            # De levering staat vast in een eigen transactie. Wat volgt, haalt een volgende doorloop in.
            opslag.maak_volledig(identificatie, bestanden, bijlagen)
            opslag.koppel(self.id, sleutel, identificatie)
            # In dezelfde transactie volgen alle aandelen van een bevestigde vorige sleutel. Hun vorige
            # leveringen blijven in de gegevensbasis, zodat een onbruikbare nieuwe levering niets verdringt.
            opslag.leg_overgang_vast(sleutel, normalisatie.voorgangers(kenmerken))
            # Eerst de bestanden, dan het register, dan de database. Na een onderbreking hiertussen vindt de
            # volgende verversing de levering in het register.
            self.cache.registreer(opslag.item(identificatie),
                                  {*opslag.voorgangers(sleutel), registratie} - {None, sleutel})
        return identificatie


def verzamel(id, code, isin, ververs):
    opslag = Verdienkracht(id)
    try:
        # Zolang deze taak bewaart, ruimt geen andere op. Is de broncache onbereikbaar, dan volgt geen opvraag.
        with opslag.cache.bewaren():
            with verbinding() as db:
                cijfers = Jaarcijfers(db)
                vorige = ververs and cijfers.actuele_levering(cijfers.onderneming(id))
            uitkomst = lever(opslag, isin, code, ververs=ververs)
            print(f"{code} {uitkomst.sleutel}: {uitkomst.soort}, opgevraagd: "
                  f"{', '.join(uitkomst.opgevraagd) or 'geen'}", flush=True)
            with verbinding() as db:
                # Waarom een nieuwe levering niet is gekozen, volgt bij het openen uit de reeksen (`melding`).
                reeksen, actueel, _ = werk_bij(db, uitkomst.sleutel)
                controleer_notering(db, id, code)
                nieuw = uitkomst.levering
                Ophaalacties(db).rond_af(id, code, verslagbericht=normalisatie.verslagbericht(reeksen, vorige, nieuw, actueel == nieuw) if ververs else None)
    except Bijwerkfout:
        # Het ophalen zelf is gelukt en de levering staat vast. Dat verwerken mislukte, meldt de stand van de onderneming tot dat weer slaagt.
        with verbinding() as db:
            Ophaalacties(db).rond_af(id, code)
        return
    except (ValueError, Ontbreekt) as fout:
        reden = str(fout) or "De jaarcijfers konden niet worden verwerkt."
    except HTTPException as fout:
        reden = fout.detail
    except Exception:
        reden = "Interne fout bij het ophalen of verwerken van de jaarcijfers."
    else:
        if ververs and actueel == uitkomst.levering and not opslag.cache.eigen:
            _ruim_onderneming_op(uitkomst.sleutel)
        return
    with verbinding() as db:
        Ophaalacties(db).rond_af(id, code, fout=reden)


def _ruim_onderneming_op(sleutel):
    """De nieuwe levering is gekozen en vastgelegd; een fout bij het opruimen raakt haar niet meer."""
    try:
        with verbinding() as db:
            werk_indelingen_bij(db)
            oordeel = ruim_op(db, Jaarcijfers(db, broncache()), sleutel)
        print(f"{sleutel}: niets opgeruimd. {oordeel.gestopt}" if oordeel.gestopt else
              f"{sleutel}: {len(oordeel.weg)} oude leveringen en {len(oordeel.bestanden)} bestanden opgeruimd.", flush=True)
    except Exception as fout:  # noqa: BLE001 - alleen melden; een volgende verversing ruimt alsnog op
        print(f"{sleutel}: opruimen mislukt: {fout!r}", flush=True)


def zet_klaar(lijst, verwacht, *codes):
    """Zet in een testomgeving leveringen uit de gekoppelde broncache klaar, zonder bronvraag.

    Per noteringscode uit de lijst: het aandeel van het oorspronkelijke verzoek in de aandelenlijst, de
    levering uit de lijst en daarna dezelfde route als na het ophalen (`werk_bij`). Alleen de eigen testomgeving
    van een worktree gebruikt dit (scripts/klaarzetten.sh). Zonder koppeling, of bij een ontbrekend of
    beschadigd bestand of een onzekere koppeling, stopt het vóór de eerste schrijfactie voor die levering.
    Status 0 als alles is klaargezet.
    """
    cache = broncache()
    try:
        leveringen = {v.item["code"]: v for v in cache.lijsten() if v.lijst == lijst}
        cache.selectie(lijst, verwacht)
    except (Ontbreekt, OSError, ValueError) as fout:
        print(f"Geweigerd: lijst {lijst} is niet bruikbaar in de gekoppelde broncache {cache.map}: {fout} "
              "Er is niets gewijzigd.")
        return 1
    if onbekend := [code for code in codes if code not in leveringen]:
        print(f"Geweigerd: lijst {lijst} bevat {', '.join(onbekend)} niet. Er is niets gewijzigd.")
        return 1
    for code in codes:
        try:
            with cache.bewaren():
                print(_zet_klaar(cache, leveringen[code]), flush=True)
        except Exception as fout:  # noqa: BLE001 - ook een fout bij het opslaan moet hier zichtbaar worden
            print(f"Gestopt bij {code}: {type(fout).__name__}: {fout}")
            return 1
    return 0


def _zet_klaar(cache, vermelding):
    item = vermelding.item
    isin, code, sleutel = item["isin"], item["code"], item["onderneming"]
    naam, valuta = normalisatie.notering(cache.identificatie(item).bestanden, item["code"])
    ticker, _, beurs = code.rpartition(".")
    with verbinding() as db:
        aandeel, nieuw = Aandelen(db).voeg_toe(Notering(isin, naam, ticker, beurs, valuta))
        if not nieuw:
            db.rollback()
            raise ValueError(f"{isin} staat al in de aandelenlijst; er is niets gewijzigd.")
        opslag = Jaarcijfers(db, cache)
        id_ = Verdienkracht(aandeel["id"]).neem_op(opslag, sleutel, [vermelding])
        opslag.koppel(aandeel["id"], sleutel, id_)
        # Vanaf hier dezelfde route als na het ophalen; werk_bij legt eerst het bovenstaande vast.
        reeksen, actueel, _ = werk_bij(db, sleutel)
        uitkomst = opslag.uitkomst(actueel, "verdienkracht") if actueel else None
    tijden = sorted(b["opgehaald_op"] for b in item["bestanden"])
    stand = ("geen bruikbare jaarcijfers: " + (normalisatie.reden(reeksen[id_]) or "onbekend") if actueel != id_
             else f"{len(uitkomst['jaren'])} boekjaren in de analyse")
    return (f"Klaargezet: {naam} · {isin} {code} · {sleutel} · aandeel {aandeel['id']}, levering {id_} "
            f"uit {vermelding.kenmerk} · {len(tijden)} bestanden opgehaald {tijden[0]} t/m "
            f"{tijden[-1]} · {stand}")
