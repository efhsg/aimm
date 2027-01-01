"""De import van een administratieve ISIN-wissel, van broker-export tot en met Opslag, met het bewaarde beursbericht van 9 mei 2025."""

import base64
import json
import os
from dataclasses import asdict
from datetime import UTC, date, datetime
from uuid import uuid4

import psycopg
import pytest

OUD, NIEUW, RECHT = "CA0679011084", "CA06849F1080", "DE000A3CQWS0"
KOP_ING = ("Datum;Naam;Aantal;Type;Waarde valuta;Waarde;Gerealiseerd rendement valuta;Gerealiseerd rendement;Koers valuta;Koers;Wisselkoers;Nummer;Via;Transactiedatum;Valutadatum;Boekdatum;"
           "Afwikkelingsdatum;Orderbedrag valuta;Orderbedrag;ING kosten valuta;ING kosten;Belasting valuta;Belasting;Notabedrag valuta;Notabedrag;Rente methode;Rentedagen;Opgelopen rente valuta;Opgelopen rente\n")
KOP_DEGIRO = "Datum,Tijd,Product,ISIN,Beurs,Uitvoeringsplaats,Aantal,Koers,,Lokale waarde,,Waarde EUR,Wisselkoers,AutoFX Kosten,Transactiekosten en/of kosten van derden EUR,Totaal EUR,Order ID\n"


@pytest.fixture
def app(monkeypatch):
    from aimm import app
    from aimm.ophalen import Bronbestand, eurex

    url, schema = os.environ["AIMM_TEST_DATABASE_URL"], "proef_" + uuid4().hex

    def haal(dag):
        if not (bestand := eurex.bewaard(dag)):
            raise ValueError("Geen bericht.")
        return Bronbestand(datetime.now(UTC), bestand.inhoud)

    monkeypatch.setattr(app, "haal_beursberichten", haal)
    monkeypatch.setattr(app, "_berichtpogingen", {})
    monkeypatch.setattr(app, "verbinding", lambda: psycopg.connect(url, options=f"-c search_path={schema}"))
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"CREATE SCHEMA {schema}")
        try:
            db.execute(f"SET search_path TO {schema}")
            for deel in (app.Aandelen, app.Lijsten, app.Bezit, app.Waarderingen, app.Beslissingen):
                deel(db).initialiseer()
            yield app
        finally:
            db.execute(f"DROP SCHEMA {schema} CASCADE")


def notering(isin, code):
    from aimm.noteringen import Notering
    return Notering(isin=isin, naam=code, ticker=code, beurs="US", valuta="USD")


def volg(app, isin, code):
    with app.verbinding() as db:
        return app.Aandelen(db).voeg_toe(notering(isin, code))[0]["id"]


def ing_handel(*regels):
    """Per regel dag, naam, getekend aantal, type en eventueel de waarde en de nota in euro. Een order heeft een koers van USD 20."""
    def rij(dag, naam, q, soort, waarde="", nota=""):
        order = soort.startswith("Effecten")
        return f"{dag};{naam};{q};{soort};{f'EUR;{-18 * q}' if order else f'EUR;{waarde}' if waarde else ';'};;;{'USD;20' if order else ';'};;;Internet;{dag};{dag};{dag};;{f'USD;{20 * abs(q)};EUR;0' if order else ';;;'};;;{f'EUR;{18 * abs(q)}' if order else f'EUR;{nota}' if nota else ';'};;;;\n"
    return (KOP_ING + "".join(rij(*r) for r in regels)).encode("utf-16")


def ing_stand(dag, *posities):
    return (f"Naam;ISIN;Type;Aantal({dag});Koers({dag});Waarde EUR({dag});\n" + "".join(f"{naam};{isin};{soort};{q};1,00;{q},00;\n" for naam, isin, soort, q in posities)).encode("utf-8-sig")


WISSEL_ING = ("09-05-2025", "Barrick Gold", -10, "Overboeking effecten buiten ING"), ("09-05-2025", "Barrick Mining", 10, "Deponering effecten")
VOOR, NA = ing_stand("31-12-2024", ("Barrick Gold", OUD, "Aandelen", 10)), ing_stand("31-05-2025", ("Barrick Mining", NIEUW, "Aandelen", 10), ("Barrick Mining", "-", "Dividenden en coupons", 10), ("Barrick Mining", "-", "-", 10))


def degiro_handel(*regels):
    def rij(dag, isin, q, order):
        return f'{dag},09:45,Barrick,{isin},{"NSY" if order else ""},{"XNYS" if order else ""},{q},"20,0000",USD,"{-20 * q},00",USD,"{-18 * q},00","1,1111","0,00","","{-18 * q},00",{order}\n'
    return (KOP_DEGIRO + "".join(rij(*r) for r in regels)).encode()


def degiro_stand(isin, q=10):
    return f'Product,Symbool/ISIN,Aantal,Slotkoers,Lokale waarde,,Waarde in EUR\nCASH & CASH FUND & FTX CASH (EUR),,,,EUR,"9,00","9,00"\nBarrick,{isin},{q},"20,00",USD,"{20 * q},00","{18 * q},00"\n'.encode()


def importeer(app, broker, bestanden, keuzes=None, noteringen=(), rekening="Privé", bewaar=True):
    """Controleer en bevestig. `bestanden`: de inhoud, met bij een portefeuilleoverzicht het doel en zo nodig de dag."""
    vraag = {"broker": broker, "rekening": {"broker": broker, "naam": rekening}, "keuzes": {"regels": keuzes or {}, "noteringen": [
        {"notering": asdict(n), "bewijs": app.handtekening(n)} for n in noteringen]},
        "bestanden": [{"naam": f"{n}.csv", "inhoud": base64.b64encode(b[0] if isinstance(b, tuple) else b), "bevestigd": True,
                       **({"doel": b[1], "standdag": b[2] if len(b) > 2 else None} if isinstance(b, tuple) else {})} for n, b in enumerate(bestanden)]}
    uit = app.controleer_import(app.Importvraag(**vraag))
    assert uit["voorstel"], uit
    if bewaar and uit["voorstel"]["wijzigt"]:
        app.bevestig_import(app.Importbevestiging(**vraag, kenmerk=uit["kenmerk"], akkoord=[a["soort"] for a in uit["voorstel"]["akkoord"]]))
    return uit["voorstel"]


def stand(app, id):
    totaal = app.lees_transacties(id)["totaal"]
    return totaal and totaal["exact"]


def test_ing_wissel_van_beginstand_tot_verkoop(app):
    """Zonder kiesbare oude notering, met een gelijknamig recht, een latere verkoop en een herhaling van alles."""
    barrick = [notering(NIEUW, "B")]
    handel = ing_handel(*WISSEL_ING, ("12-08-2025", "Barrick Mining", -10, "Effecten verkoop"))
    bestanden = [(VOOR, "begin"), handel, (NA, "controle"), (ing_stand("31-12-2025", ("Ander", "US02079K3059", "Aandelen", 1)), "controle")]
    # Eerst alleen het bewijs: de opvolger vraagt een notering en staat klaar als kandidaat bij de verkoop.
    eerst = importeer(app, "ING", bestanden, bewaar=False)
    assert {a["isin"] for a in eerst["aandelen"]} == {NIEUW, None}
    assert NIEUW in {a["isin"] for a in eerst["zoeken"]["Barrick Mining"]["aandelen"]} and not any(c["klopt"] for c in eerst["controles"])
    uit = importeer(app, "ING", bestanden, {"1:4": {"isin": NIEUW}}, barrick)
    assert [c["klopt"] for c in uit["controles"]] == [True, False] and [p["isin"] for p in uit["controles"][1]["afwijkingen"]] == ["US02079K3059"]
    rij = next(a for a in uit["aandelen"] if a["isin"] == NIEUW)
    # De export noemt geen ISIN; de koppeling en de status staan er apart bij.
    assert {(r["isin_bron"], r["isin_toen"], r["isin"]) for r in uit["regels"] if r["soort"] == "ISIN-wissel"} == {(None, OUD, NIEUW), (None, NIEUW, NIEUW)}
    assert [w["status"] for a in eerst["aandelen"] for w in a["wissels"]] == ["wacht_op_notering"] and rij["wissels"][0]["status"] == "nieuw"
    assert rij["stand"]["exact"] == "0" and [(w["van"], w["naar"], w["datum"]) for w in rij["wissels"]] == [(OUD, NIEUW, "2025-05-09")]
    id = volg(app, NIEUW, "B")
    nu = app.lees_transacties(id)
    assert [b["soort"] for b in nu["boekingen"]] == ["beginpositie", "verkoop"] and [(p["van"], p["tot"]) for p in nu["perioden"]] == [("2024-12-31", "2025-08-12")] and not nu["perioden"][0]["onzeker"]
    for weer in (bestanden, bestanden[2:]):
        herhaald = importeer(app, "ING", weer, {})
        assert not herhaald["wijzigt"] and [c["klopt"] for c in herhaald["controles"]] == [True, False]
    # Ook later noemt een overzicht van vóór de wissel het oude ISIN.
    toen, = importeer(app, "ING", [(VOOR, "controle")])["controles"]
    assert toen["klopt"] and [(p["isin_toen"], p["aimm"]["exact"]) for p in toen["gelijk"]] == [(OUD, "10")]


def test_ing_bestaand_bezit_gaat_mee_en_een_andere_rekening_niet(app):
    """De aankoop houdt alles wat bekend is. Het oude aandeel houdt zijn lijst, en zonder volledig bewijs wijzigt er niets."""
    oud = volg(app, OUD, "GOLD")
    with app.verbinding() as db:
        lijst = app.Lijsten(db)
        lijst.deel_in(oud, [lijst.alle()["lijsten"][0]["id"]], [])
    koop = ("03-03-2023", "Barrick Gold", 10, "Effecten koop")
    importeer(app, "ING", [ing_handel(koop)], {"0:2": {"isin": OUD}})
    importeer(app, "ING", [ing_handel(("03-03-2023", "Barrick Gold", 3, "Effecten koop"))], {"0:2": {"isin": OUD}}, rekening="Tweede")
    eerder = next(b for b in app.lees_transacties(oud)["boekingen"] if b["rekening"] == 1)
    af, bij = WISSEL_ING
    controles = [(VOOR, "controle"), (NA, "controle")]
    for handel, over in (([af], controles), ([af, (*bij[:2], 9, bij[3])], controles), ([af, bij], controles[:1]), ([af, bij], controles[1:])):
        uit = importeer(app, "ING", [ing_handel(*handel), *over], noteringen=[notering(NIEUW, "B")], bewaar=False)
        assert uit["aantallen"]["controleren"] == len(handel) and not any(a["wissels"] for a in uit["aandelen"]) and not any(c["klopt"] and c["dag"] > "2025-05-09" for c in uit["controles"])
    assert "portefeuilleoverzicht van vóór 9 mei 2025" in str(uit["regels"])
    uit = importeer(app, "ING", [*reversed(controles), ing_handel(*WISSEL_ING)], noteringen=[notering(NIEUW, "B")])
    assert all(c["klopt"] for c in uit["controles"]) and uit["status"]["soort"] != "open"
    nieuw = volg(app, NIEUW, "B")
    nu = app.lees_transacties(nieuw)
    boeking, = nu["boekingen"]
    velden = ("id", "datum", "soort", "aantal", "bedrag", "valuta", "code")
    assert [boeking[v] for v in velden] == [eerder[v] for v in velden] and boeking["bronnen"][0]["bestand"] == eerder["bronnen"][0]["bestand"]
    assert (stand(app, nieuw), stand(app, oud)) == ("10", "3") and nu["voorgangers"][0]["aandeel"]["lijsten"] == ["Kooplijst"] and len(nu["voorgangers"][0]["regels"]) == 2


def test_degiro_wissel_alleen_met_beide_overzichten_en_het_juiste_aandeel(app):
    nieuw = volg(app, NIEUW, "B")
    historie = [("03-03-2023", OUD, 10, "o1")]
    def wissel(naar):
        return [("09-05-2025", OUD, -10, ""), ("09-05-2025", naar, 10, "")]
    def na(isin):
        return degiro_stand(isin), "controle", date(2025, 5, 31)
    voor = degiro_stand(OUD), "controle", date(2024, 12, 31)
    for over in ([na(NIEUW)], [voor]):
        uit = importeer(app, "DEGIRO", [degiro_handel(*historie, *wissel(NIEUW)), *over], bewaar=False)
        assert sum(r["status"] == "controleren" and r["soort"] == "Mutatie in stukken" for r in uit["regels"]) == 2 and not uit["posities"][0]["rekening"]["wordt"]
    uit = importeer(app, "DEGIRO", [degiro_handel(*historie, *wissel(RECHT)), voor, na(RECHT)], bewaar=False)
    assert sum(r["status"] == "controleren" for r in uit["regels"]) >= 2 and not any(a["wissels"] or a["stand"] for a in uit["aandelen"])
    assert not any(c["klopt"] for c in uit["controles"] if c["dag"] == "2025-05-31")
    uit = importeer(app, "DEGIRO", [degiro_handel(*historie, *wissel(NIEUW)), voor, na(NIEUW)])
    assert {(r["isin_bron"], r["isin_toen"]) for r in uit["regels"] if r["soort"] == "ISIN-wissel"} == {(OUD, OUD), (NIEUW, NIEUW)}
    assert all(c["klopt"] for c in uit["controles"]) and not uit["aantallen"]["controleren"]
    assert stand(app, nieuw) == "10" and [b["soort"] for b in app.lees_transacties(nieuw)["boekingen"]] == ["koop"]


def test_geld_een_omgekeerde_keuze_of_een_tegenstrijdig_bericht_houdt_de_wissel_open(app, monkeypatch):
    """Elk van deze gevallen leek eerder een bewezen wissel: het geld verdween of het bezit verhuisde op tegenstrijdig bewijs."""
    from aimm.normalisatie import beursberichten
    from aimm.ophalen import eurex

    volg(app, OUD, "GOLD")
    volg(app, NIEUW, "B")
    af, bij = WISSEL_ING
    over = [(VOOR, "begin"), (NA, "controle")]

    def proef(*regels, keuzes=None, bewaar=False):
        uit = importeer(app, "ING", [ing_handel(*regels), *over], keuzes, bewaar=bewaar)
        return uit, [r for r in uit["regels"] if r["soort"] == "Mutatie in stukken" and r["status"] == "controleren"]

    for anders, bedrag in (((*bij[:3], "Ruil met bijbetaling", "-50"), "-50"), ((*bij, "-50"), "-50")):
        uit, open_ = proef(af, anders)
        assert len(open_) == 2 and not any(a["wissels"] for a in uit["aandelen"]) and [g["bedrag"] for r in open_ for g in r["geld"]] == [bedrag]
    assert "samen blijft over" in open_[0]["reden"]
    uit, open_ = proef((*af, "-200", "200"), (*bij, "200", "250"))
    assert len(open_) == 2 and "Notabedrag" in open_[0]["reden"] and "250" in [g["bedrag"] for r in open_ for g in r["geld"]]
    # Een expliciete nul is iets anders dan een lege cel.
    uit, open_ = proef((*af, "-200", "200"), (*bij, "200", "0,00"))
    assert len(open_) == 2 and "Notabedrag 0,00 EUR" in open_[0]["reden"] and "0.00" in [g["bedrag"] for r in open_ for g in r["geld"]]
    assert not proef((*af, "-200", "0,00"), (*bij, "200", "0,00"))[1] and not proef((*af, "-200", "200"), (*bij, "200", "200"))[1]
    # De belegger koppelde de regels omgekeerd toen de overzichten er nog niet waren.
    importeer(app, "ING", [ing_handel(af, bij)], {"0:2": {"isin": NIEUW}, "0:3": {"isin": OUD}})
    uit, open_ = proef(af, bij)
    assert len(open_) == 2 and not any(a["wissels"] for a in uit["aandelen"]) and f"hoort daar {OUD}" in open_[0]["reden"]
    goed = {"0:2": {"isin": OUD}, "0:3": {"isin": NIEUW}}
    # Het bericht noemt in de tekst het derivaat en in de tabel het aandeel.
    dag = date(2025, 5, 9)
    zin = f"Further, as the ISIN of Barrick Mining Corporation shares has changed to {RECHT} the contracts reference data will change as specified in the following table:"
    fout = eurex.bewaard(dag).inhoud.replace(b"<p>", b"<p>" + zin.encode() + b" ")
    bericht, = beursberichten(dag, fout)
    assert bericht["administratief"] and bericht["wissels"] == [(OUD, NIEUW)]
    with monkeypatch.context() as m:
        m.setattr(app, "_beursberichten", lambda *_, **__: {dag: [bericht]})
        uit, open_ = proef(af, bij, keuzes=goed)
        assert len(open_) == 2 and "spreekt zichzelf tegen" in open_[0]["reden"]
    uit, open_ = proef(af, bij, keuzes=goed, bewaar=True)
    assert not open_ and any(a["wissels"] for a in uit["aandelen"]) and uit["controles"][0]["klopt"]


def ing_geld(dag, omschrijving, bedrag):
    return ("Datum;Omschrijving;Rekeningtype;Valuta;Bedrag;Tegenrekening;Transactienummer;Waarderingsdatum;ING kosten valuta;ING kosten;Belasting valuta;Belasting\n"
            f"{dag};{omschrijving};Beleggen;EUR;{bedrag};;;{dag};;;;\n").encode("utf-16")


@pytest.mark.parametrize("noemt", ["(Barrick Mining)", NIEUW])
@pytest.mark.parametrize("volgorde", ["samen", "geld eerst", "geld laatst"])
def test_geld_bij_de_wissel_blijft_tegenbewijs_in_een_latere_import(app, volgorde, noemt):
    """Een bijbetaling verdwijnt niet doordat de belegger de bestanden in stappen importeert, hoe de export het aandeel ook schrijft."""
    volg(app, OUD, "GOLD")
    volg(app, NIEUW, "B")
    stukken, over, geld = ing_handel(*WISSEL_ING), [(VOOR, "begin"), (NA, "controle")], ing_geld("09-05-2025", f"Ruil met bijbetaling {noemt}", "-50,00")
    assert not any(a["wissels"] for a in importeer(app, "ING", [stukken, geld, *over], bewaar=False)["aandelen"])
    for deel in {"samen": [[stukken, geld]], "geld eerst": [[geld], [stukken]], "geld laatst": [[stukken, *over]]}[volgorde]:
        importeer(app, "ING", deel)
    uit = importeer(app, "ING", [geld] if volgorde == "geld laatst" else over)
    open_ = [r for r in uit["regels"] if r["status"] == "controleren"]
    assert uit["status"]["soort"] == "open" and len(open_) == (1 if volgorde == "geld laatst" else 2)
    assert volgorde == "geld laatst" or "Ruil met bijbetaling" in open_[0]["reden"] and not any(a["wissels"] for a in uit["aandelen"])


@pytest.mark.parametrize("stappen", [False, True])
def test_geld_bij_degiro_telt_ook_op_de_valutadatum(app, stappen):
    """De bijbetaling is op maandag geboekt, met de vrijdag van de wissel als valutadatum."""
    volg(app, NIEUW, "B")
    handel = degiro_handel(("03-03-2023", OUD, 10, "o1"), ("09-05-2025", OUD, -10, ""), ("09-05-2025", NIEUW, 10, ""))
    geld = ("Datum,Tijd,Valutadatum,Product,ISIN,Omschrijving,FX,Mutatie,,Saldo,,Order Id\n"
            f'12-05-2025,09:45,09-05-2025,,,Bijbetaling {NIEUW},,EUR,"-50,00",EUR,"1,00",\n').encode()
    over = [(degiro_stand(OUD), "controle", date(2024, 12, 31)), (degiro_stand(NIEUW), "controle", date(2025, 5, 31))]
    if stappen:
        importeer(app, "DEGIRO", [handel, geld])
    uit = importeer(app, "DEGIRO", over if stappen else [handel, geld, *over])
    open_ = [r for r in uit["regels"] if r["soort"] == "Mutatie in stukken" and r["status"] == "controleren"]
    assert len(open_) == 2 and all("Bijbetaling" in r["reden"] for r in open_) and uit["status"]["soort"] == "open"
    assert not any(a["wissels"] or a["stand"] for a in uit["aandelen"]) and not any(c["klopt"] for c in uit["controles"] if c["dag"] == "2025-05-31")


@pytest.mark.parametrize("stappen", [False, True])
def test_een_onvolledige_geldregel_houdt_haar_leesbare_datums(app, stappen):
    """Zonder transactiedatum telt de valutadatum van de bijbetaling nog."""
    volg(app, OUD, "GOLD")
    volg(app, NIEUW, "B")
    regel = "12-05-2025;Barrick Mining;;Bijbetaling;EUR;-50,00;;;;;;;Internet;;09-05-2025;12-05-2025" + ";" * 13 + "\n"
    handel = (ing_handel(*WISSEL_ING).decode("utf-16") + regel).encode("utf-16")
    over = [(VOOR, "begin"), (NA, "controle")]
    if stappen:
        importeer(app, "ING", [handel])
    uit = importeer(app, "ING", over if stappen else [handel, *over])
    assert sum(r["soort"] == "Mutatie in stukken" and r["status"] == "controleren" and "Bijbetaling" in r["reden"] for r in uit["regels"]) == 2
    assert "De transactiedatum ontbreekt." in next(r["reden"] for r in uit["regels"] if r["soort"] == "Bijbetaling")
    assert not any(a["wissels"] or a["stand"] for a in uit["aandelen"]) and not any(c["klopt"] for c in uit["controles"])


def test_een_aangewezen_aankoop_houdt_het_isin_van_haar_eigen_dag(app):
    volg(app, OUD, "GOLD")
    volg(app, NIEUW, "B")
    koop = "01-12-2024", "Barrick Gold", 10, "Effecten koop"
    bestanden = [ing_handel(koop, *WISSEL_ING), (VOOR, "controle"), (NA, "controle")]
    # Ook bij een herhaalde import, als de keuze uit Opslag komt.
    for keuzes in ({"0:2": {"isin": OUD}}, {}):
        uit = importeer(app, "ING", bestanden, keuzes)
        assert [(r["isin_bron"], r["isin_toen"], r["isin"]) for r in uit["regels"] if r["soort"] == "Koop"] == [(None, OUD, NIEUW)]
        assert all(c["klopt"] for c in uit["controles"])


def test_een_bericht_met_iets_extra_s_is_geen_administratieve_wissel():
    """Een vergoeding, een splitsing of een onvolledige lijst bewijst nooit een wissel zonder gevolg voor het bezit."""
    from aimm.normalisatie import beursberichten
    from aimm.ophalen import eurex

    dag = date(2025, 5, 9)
    echt = eurex.bewaard(dag).inhoud
    bericht, = beursberichten(dag, echt)
    assert bericht["administratief"] and bericht["wissels"] == [(OUD, NIEUW)]
    for zin in ("Shareholders receive USD 1.00 in cash per share.", "The shares were split at a ratio of 2:1."):
        ander, = beursberichten(dag, echt.replace(b"<p>", b"<p>" + zin.encode() + b" "))
        assert not ander["administratief"]
    lijst, *_ = json.loads(echt).items()
    with pytest.raises(ValueError):
        beursberichten(dag, json.dumps(dict([lijst])).encode())
