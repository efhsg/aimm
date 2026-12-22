"""De server van AIMM."""

import hmac
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from dataclasses import asdict
from uuid import UUID

import psycopg
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from .bronlevering import lever
from .ophalen import zoek_noteringen
from .noteringen import ZOEKBEURZEN, Notering, beursnaam, normaliseer
from .opslag import BRONCACHE, Aandelen, Broncache, Jaarcijfers, Ontbreekt
from . import analyse, normalisatie
from .toegang import beveilig


def verbinding():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)


@asynccontextmanager
async def levensduur(app: FastAPI):
    with verbinding() as db:
        Aandelen(db).initialiseer()
        overgang(db)
        db.execute("""
            CREATE TABLE IF NOT EXISTS opvragen (
                aandeel bigint, code text, bezig boolean NOT NULL, fout text,
                klikken uuid[] NOT NULL DEFAULT '{}',
                begonnen_op timestamptz,
                PRIMARY KEY (aandeel, code)
            )
        """)
        db.execute("ALTER TABLE opvragen ADD COLUMN IF NOT EXISTS begonnen_op timestamptz")
        # De enige API-worker is vervangen. Zijn onafgeronde taken bestaan niet meer.
        db.execute("""
            UPDATE opvragen SET bezig = false,
                fout = 'Ophalen onderbroken. Kies Opnieuw ophalen om het nogmaals te proberen.'
            WHERE bezig
        """)
    with ThreadPoolExecutor(max_workers=4) as uitvoerder:
        app.state.uitvoerder = uitvoerder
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
        db.execute("DELETE FROM opvragen WHERE aandeel = %s", (id,))


# Elke analyse rekent met één opgeslagen reeks en bewaart haar eigen uitkomst.
ANALYSES = {"verdienkracht": analyse}


def werk_bij(db, sleutel):
    """Maak ontbrekend of verouderd werk van één onderneming af, zonder bronvraag.

    Eén route voor import, verversen, overgang en openen. Elke stap legt haar resultaat
    vast onder de vergrendeling van de onderneming en is herhaalbaar met dezelfde uitkomst.
    """
    db.commit()
    opslag = Jaarcijfers(db)
    for levering in opslag.leveringen(sleutel):
        opslag.vergrendel(sleutel)
        if normalisatie.verouderd(opslag.reeks(levering)):
            opslag.bewaar_reeks(levering, normalisatie.normaliseer(opslag.levering(levering)))
        db.commit()
    # De gegevensbasis wisselt pas samen met haar uitkomsten.
    opslag.vergrendel(sleutel)
    reeksen = opslag.reeksen(sleutel)
    actueel = normalisatie.gegevensbasis(reeksen)
    if actueel:
        for naam, module in ANALYSES.items():
            if module.verouderd(opslag.uitkomst(actueel, naam), reeksen[actueel]):
                opslag.bewaar_uitkomst(actueel, naam, module.analyseer(reeksen[actueel]))
    if actueel != opslag.actuele_levering(sleutel):
        opslag.kies(sleutel, actueel)
    db.commit()
    return reeksen, actueel


def overgang(db):
    opslag = Jaarcijfers(db)
    for (id, isin), codes in opslag.oude_leveringen().items():
        kenmerken = {code: normalisatie.identiteit(opslag.oude_levering(id, code), isin, code) for code in codes}
        sleutel, gekoppeld = normalisatie.koppelingen(isin, kenmerken)
        opslag.vergrendel(sleutel)
        for code in gekoppeld:
            opslag.koppel(id, sleutel, opslag.neem_over(sleutel, id, code, isin))
        werk_bij(db, sleutel)


def controleer_notering(db, id, code):
    aandeel = Aandelen(db).lees(id, vergrendel=True)
    if not aandeel or aandeel["code"] != code:
        raise HTTPException(409, "De notering is gewijzigd of verwijderd.")
    return aandeel["isin"]


def opvraagstatus(bezig, fout, seconden=None):
    if bezig:
        # Verstreken tijd in plaats van een starttijd: de klok van de browser kan afwijken.
        return {"status": "bezig", "seconden": seconden}
    if fout:
        return {"status": "mislukt", "fout": fout}
    return {"status": "gereed"}


@app.get("/api/v1/aandelen/{id}/verdienkracht/status")
def status_verdienkracht(id: int, code: str):
    with verbinding() as db:
        opvraag = db.execute("""
            SELECT bezig, fout, extract(epoch FROM now() - begonnen_op)::float
            FROM opvragen WHERE aandeel = %s AND code = %s
        """, (id, code)).fetchone()
    if not opvraag:
        raise HTTPException(409, "De opvraag is niet meer beschikbaar.")
    return opvraagstatus(*opvraag)


@app.post("/api/v1/aandelen/{id}/verdienkracht")
def open_verdienkracht(id: int, code: str, ververs: bool = False, klik: UUID | None = None):
    with verbinding() as db:
        opslag = Jaarcijfers(db)
        analyse = None
        if not ververs and (sleutel := opslag.onderneming(id)):
            # Bij openen wordt onderbroken of verouderd werk ingehaald.
            _, actueel = werk_bij(db, sleutel)
            analyse = opslag.uitkomst(actueel, "verdienkracht")
        # Dezelfde rijvergrendeling serialiseert openen, klikken en afronden.
        isin = controleer_notering(db, id, code)
        opvraag = db.execute("""
            SELECT bezig, fout, extract(epoch FROM now() - begonnen_op)::float, %s::uuid = ANY(klikken)
            FROM opvragen WHERE aandeel = %s AND code = %s
        """, (klik, id, code)).fetchone()
        bezig, fout, seconden, bekend = opvraag or (False, None, None, False)
        nieuw = ververs and not bekend
        starten = not bezig and (nieuw or (opvraag is None and analyse is None))
        if starten:
            eerdere = ververs and opslag.actuele_levering(opslag.onderneming(id)) is not None
            db.execute("""
                INSERT INTO opvragen (aandeel, code, bezig, begonnen_op) VALUES (%s, %s, true, now())
                ON CONFLICT (aandeel, code) DO UPDATE SET bezig = true, fout = NULL, begonnen_op = now()
            """, (id, code))
            bezig, fout, seconden = True, None, 0
        # Ook een klik die aansluit bij een lopende taak kan opnieuw binnenkomen.
        if nieuw and klik is not None:
            db.execute("""
                UPDATE opvragen SET klikken = array_append(klikken, %s)
                WHERE aandeel = %s AND code = %s
            """, (klik, id, code))

    # Eerst de opvraag en klik vastleggen, pas daarna werk starten.
    if starten:
        app.state.uitvoerder.submit(verzamel, id, code, isin, eerdere)
    if ververs:
        return opvraagstatus(bezig, fout, seconden)
    return {"code": code, "analyse": analyse, "fout": fout, **opvraagstatus(bezig, fout, seconden)}


def rond_af(db, id, code, fout=None):
    db.execute("""
        UPDATE opvragen SET bezig = false, fout = %s WHERE aandeel = %s AND code = %s
    """, (fout, id, code))


class Verdienkracht:
    """De database van Verdienkracht als opslag van `lever` voor één aandeel.

    Houd tijdens het ophalen geen databasetransactie open. Elke stap controleert onder de
    vergrendeling van het aandeel opnieuw de notering en de koppeling.
    """

    def __init__(self, id):
        self.id = id

    @staticmethod
    def _gecontroleerd(opslag, levering):
        """De levering pas na controle van elk bestand bij het lezen; een ontbrekend of beschadigd bestand stopt."""
        if levering is not None:
            try:
                opslag.levering(levering)
            except (OSError, ValueError) as fout:
                raise ValueError(f"De bronbestanden van levering {levering} zijn onleesbaar of beschadigd: {fout}") from fout
        return levering

    def beschikbaar(self, isin, code):
        with verbinding() as db:
            opslag = Jaarcijfers(db)
            sleutel = opslag.onderneming(self.id)
            return sleutel, self._gecontroleerd(opslag, opslag.actuele_levering(sleutel) if sleutel else None)

    @staticmethod
    def onderneming(sleutel, vervangt):
        # Verdienkracht registreert per aandeel; deel en bewaar toetsen die registratie zelf.
        return None

    @staticmethod
    def _bevestigingen(opslag):
        """Alle eerdere bevestigingen, uit het oorspronkelijke bewijs van elke levering, hoe oud ook."""
        for levering in opslag.onbeoordeeld():
            opslag.bewaar_bevestigt(levering, normalisatie.bevestigt(opslag.identificatie(levering)))
        return opslag.bevestigingen()

    def bevestigingen(self):
        with verbinding() as db:
            return self._bevestigingen(Jaarcijfers(db))

    @staticmethod
    def bevestiging(levering):
        with verbinding() as db:
            return Jaarcijfers(db).identificatie(levering)

    def _toets(self, opslag, sleutel, kenmerken):
        """Dezelfde koppelingstoets als vóór het ophalen, nu onder de vergrendeling van elke betrokken sleutel."""
        normalisatie.controleer_koppeling(opslag.onderneming(self.id), sleutel, kenmerken)
        for betrokken in sorted({sleutel} | normalisatie.voorgangers(kenmerken)):
            opslag.vergrendel(betrokken)
        if normalisatie.bevestigde_koppeling(self._bevestigingen(opslag), kenmerken) is not None:
            raise ValueError("De onderneming kreeg tijdens het ophalen een bevestigde LEI. Haal opnieuw op.")

    def deel(self, sleutel, isin, code, bestanden, kenmerken, bevestiging=None):
        with verbinding() as db:
            controleer_notering(db, self.id, code)
            opslag = Jaarcijfers(db)
            self._toets(opslag, sleutel, kenmerken)
            # De eerste identificatie van een nieuw aandeel ververst de gegevensbasis niet.
            if not self._gecontroleerd(opslag, opslag.actuele_levering(sleutel)):
                return None
            levering = opslag.bewaar_levering(sleutel, isin, code, bestanden, volledig=False, bevestiging=bevestiging)
            opslag.koppel(self.id, sleutel, levering)
            opslag.leg_overgang_vast(sleutel, normalisatie.voorgangers(kenmerken))
            return levering

    bewaar_bestand = staticmethod(Jaarcijfers.bewaar_bestand)

    def bewaar(self, sleutel, isin, code, bestanden, bijlagen, kenmerken, bevestiging=None):
        with verbinding() as db:
            controleer_notering(db, self.id, code)
            opslag = Jaarcijfers(db)
            self._toets(opslag, sleutel, kenmerken)
            # De levering staat vast in een eigen transactie. Wat volgt, haalt een volgende doorloop in.
            levering = opslag.bewaar_levering(sleutel, isin, code, bestanden, bijlagen=bijlagen, bevestiging=bevestiging)
            opslag.koppel(self.id, sleutel, levering)
            # In dezelfde transactie volgen alle aandelen van een bevestigde vorige sleutel. Hun vorige
            # leveringen blijven in de gegevensbasis, zodat een onbruikbare nieuwe levering niets verdringt.
            opslag.leg_overgang_vast(sleutel, normalisatie.voorgangers(kenmerken))
        return levering


def verzamel(id, code, isin, ververs):
    try:
        uitkomst = lever(Verdienkracht(id), isin, code, ververs=ververs)
        with verbinding() as db:
            fout = None
            if uitkomst.soort == "opgehaald":
                reeksen, actueel = werk_bij(db, uitkomst.sleutel)
                if ververs and actueel != uitkomst.levering:
                    fout = ((normalisatie.reden(reeksen[uitkomst.levering])
                             or "De nieuwe levering bevat geen bruikbare jaarcijfers.")
                            + " De eerdere cijfers blijven staan.")
            controleer_notering(db, id, code)
            rond_af(db, id, code, fout)
        return
    except ValueError as fout:
        reden = str(fout) or "De jaarcijfers konden niet worden verwerkt."
    except HTTPException as fout:
        reden = fout.detail
    except Exception:
        reden = "Interne fout bij het ophalen of verwerken van de jaarcijfers."
    with verbinding() as db:
        rond_af(db, id, code, reden)


def zet_klaar(lijst, verwacht, *codes):
    """Zet in een testomgeving leveringen uit de gekoppelde broncache klaar, zonder bronvraag.

    Per noteringscode uit de lijst: het aandeel van het oorspronkelijke verzoek in de aandelenlijst, de
    levering met verwijzingen naar haar bestanden en daarna dezelfde route als na het ophalen (`werk_bij`).
    Alleen de eigen testomgeving van een worktree koppelt de cache (scripts/klaarzetten.sh). Zonder koppeling,
    of bij een ontbrekend of beschadigd bestand of een onzekere koppeling, stopt het vóór de eerste schrijfactie
    voor die levering. Status 0 als alles is klaargezet.
    """
    cache = Broncache(BRONCACHE)
    try:
        leveringen = {item["code"]: item for item in cache.selectie(lijst, verwacht)}
    except (Ontbreekt, OSError, ValueError) as fout:
        print(f"Geweigerd: lijst {lijst} is niet bruikbaar in de gekoppelde broncache {BRONCACHE}: {fout} "
              "Er is niets gewijzigd.")
        return 1
    if onbekend := [code for code in codes if code not in leveringen]:
        print(f"Geweigerd: lijst {lijst} bevat {', '.join(onbekend)} niet. Er is niets gewijzigd.")
        return 1
    for code in codes:
        try:
            print(_zet_klaar(cache, lijst, leveringen[code]), flush=True)
        except Exception as fout:  # noqa: BLE001 - ook een fout bij het opslaan moet hier zichtbaar worden
            print(f"Gestopt bij {code}: {type(fout).__name__}: {fout}")
            return 1
    return 0


def _zet_klaar(cache, lijst, item):
    levering = cache.levering(item)  # elk bestand gelezen en tegen zijn SHA-256 gecontroleerd
    isin, code = levering.isin, levering.code
    # Dezelfde identificatie en koppelingscontrole als bij het ophalen, op de bestanden van de levering.
    kenmerken = normalisatie.identiteit(levering.bestanden, isin, code)
    sleutel = normalisatie.onderneming(isin, [kenmerken])
    if sleutel != levering.onderneming:
        raise ValueError(f"De identificatie geeft {sleutel}; de levering noemt {levering.onderneming}.")
    if reden := normalisatie.zonder_jaarstukken(kenmerken):
        raise ValueError(reden)
    naam, valuta = normalisatie.notering(levering.bestanden)
    ticker, _, beurs = code.rpartition(".")
    with verbinding() as db:
        aandeel, nieuw = Aandelen(db).voeg_toe(Notering(isin, naam, ticker, beurs, valuta))
        if not nieuw:
            db.rollback()
            raise ValueError(f"{isin} staat al in de aandelenlijst; er is niets gewijzigd.")
        opslag = Jaarcijfers(db)
        Verdienkracht(aandeel["id"])._toets(opslag, sleutel, kenmerken)
        id_ = opslag.bewaar_levering(sleutel, isin, code, {}, bijlagen=cache.verwijs(item))
        opslag.koppel(aandeel["id"], sleutel, id_)
        opslag.leg_overgang_vast(sleutel, normalisatie.voorgangers(kenmerken))
        # Vanaf hier dezelfde route als na het ophalen; werk_bij legt eerst het bovenstaande vast.
        reeksen, actueel = werk_bij(db, sleutel)
        uitkomst = opslag.uitkomst(actueel, "verdienkracht") if actueel else None
    tijden = sorted(b["opgehaald_op"] for b in item["bestanden"])
    stand = ("geen bruikbare jaarcijfers: " + (normalisatie.reden(reeksen[id_]) or "onbekend") if actueel != id_
             else f"{len(uitkomst['jaren'])} boekjaren in de analyse")
    return (f"Klaargezet: {naam} · {isin} {code} · {sleutel} · aandeel {aandeel['id']}, levering {id_} "
            f"uit {lijst} #{item['id']} · {len(tijden)} bestanden opgehaald {tijden[0]} t/m "
            f"{tijden[-1]} · {stand}")
