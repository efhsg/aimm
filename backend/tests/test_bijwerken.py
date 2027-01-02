"""Twee brokers in één bevestiging: hetzelfde aandeel op twee rekeningen mag geen boeking verliezen of dubbel tellen, en half opslaan bestaat niet."""

import base64

import pytest
from fastapi import HTTPException
from test_isinwissel import KOP_DEGIRO, app as app, degiro_handel, degiro_stand, importeer, ing_handel, ing_stand, volg

ISIN = "CA06849F1080"
KOP_REKENING = b"Datum,Tijd,Valutadatum,Product,ISIN,Omschrijving,FX,Mutatie,,Saldo,,Order Id\n"
KOP_GELD = "Datum;Omschrijving;Rekeningtype;Valuta;Bedrag;Tegenrekening;Transactienummer;Waarderingsdatum;ING kosten valuta;ING kosten;Belasting valuta;Belasting\n".encode("utf-16")


def boekingen(app, id):
    return sorted((b["rekening"], b["soort"], str(b["aantal"])) for b in app.lees_transacties(id)["boekingen"])


def test_twee_brokers_met_hetzelfde_aandeel_slagen_samen_of_geen_van_beide(app):
    id = volg(app, ISIN, "B")
    importeer(app, "DEGIRO", [degiro_handel(("05-01-2026", ISIN, 3, "o1"))])
    importeer(app, "ING", [(ing_stand("31-12-2025", ("Barrick", ISIN, "Aandelen", 4)), "begin")])
    vooraf = boekingen(app, id)
    # De transactiedag valt in 2025; ING plaatst de regel in de export van 2026. Dat spreekt de periode niet tegen.
    handel = ing_handel(("05-02-2026", "Barrick", 1, "Effecten koop")).decode("utf-16").replace("Internet;05-02-2026", "Internet;31-12-2025").encode("utf-16")
    inhoud = [ing_stand("31-12-2026", ("Barrick", ISIN, "Aandelen", 5)), KOP_REKENING, handel, degiro_stand(ISIN, 5), KOP_GELD,
              degiro_handel(("05-01-2026", ISIN, 3, "o1"), ("06-02-2026", ISIN, 2, "o2"))]

    def vraag(bestanden=inhoud, **brokers):
        return {"bestanden": [{"naam": f"{n}.csv", "inhoud": base64.b64encode(b)} for n, b in enumerate(bestanden)], "brokers": brokers}

    def controle(**v):
        return app.controleer_portefeuille(app.Bijwerkvraag(**v))

    eerst = controle(**vraag())
    assert {(str(g["van"]), str(g["tot"]), g["aanname"]) for g in eerst["groepen"]} == {("2026-01-01", "2026-12-31", True)}
    assert not eerst["klaar"] and [(g["broker"], g["vragen"]) for g in eerst["groepen"]] == [("DEGIRO", []), ("ING", [])]
    keuze = {g["broker"]: {"bevestigd": g["kenmerk"]} for g in eerst["groepen"]}
    keuze["ING"]["keuzes"] = {"regels": {"0:2": {"isin": ISIN}}}
    goed = vraag(**keuze)
    uit = controle(**goed)
    assert uit["klaar"] and boekingen(app, id) == vooraf
    akkoord = {g["broker"]: {**keuze[g["broker"]], "akkoord": [a["soort"] for a in g["controle"]["voorstel"]["akkoord"]]} for g in uit["groepen"]}
    with pytest.raises(HTTPException, match="intussen gewijzigd"):
        app.bevestig_portefeuille(app.Bijwerkbevestiging(**vraag(**akkoord), kenmerk="oud"))
    # Zonder de geldexport van ING gaat ook DEGIRO niet door.
    zonder = vraag([b for b in inhoud if b is not KOP_GELD], **keuze)
    assert not controle(**zonder)["klaar"] and boekingen(app, id) == vooraf
    app.bevestig_portefeuille(app.Bijwerkbevestiging(**vraag(**akkoord), kenmerk=uit["kenmerk"]))
    na = boekingen(app, id)
    assert len(na) == 4 and {r: [s for q, s, _ in na if q == r] for r, _, _ in na} == {1: ["koop", "koop"], 2: ["beginpositie", "koop"]}
    weer = controle(**goed)
    assert weer["klaar"] and not weer["wijzigt"] and boekingen(app, id) == na


def test_de_uitleg_noemt_per_rekening_wat_bevestigen_opslaat(app):
    """Een oudere geldregel aanvullen wijzigt geen boeking. Zonder uitleg zou de belegger iets bevestigen dat hij niet ziet."""
    id = volg(app, ISIN, "B")
    handel = degiro_handel(("05-01-2026", ISIN, 3, "o1"))
    geld = KOP_GELD + "06-01-2026;Effecten koop Barrick;Beleggen;EUR;-18;;;06-01-2026;EUR;0;;\n".encode("utf-16-le")
    dividend = KOP_REKENING + f'07-01-2026,09:45,07-01-2026,Barrick,{ISIN},Dividend,,USD,"5,00",USD,"5,00",\n'.encode()

    def vraag(rekening):
        v = {"bestanden": [{"naam": f"{n}.csv", "inhoud": base64.b64encode(b)} for n, b in enumerate((handel, rekening, ing_handel(("06-01-2026", "Barrick", 1, "Effecten koop")), geld))]}
        groepen = app.controleer_portefeuille(app.Bijwerkvraag(**v, brokers={}))["groepen"]
        return {**v, "brokers": {g["broker"]: {"bevestigd": g["kenmerk"], "akkoord": ["historie"], **({"keuzes": {"regels": {"0:2": {"isin": ISIN}, "1:2": {"isin": ISIN}}}} if g["broker"] == "ING" else {})} for g in groepen}}

    def controle(v):
        uit = app.controleer_portefeuille(app.Bijwerkvraag(**v))
        return uit, {g["broker"]: g["controle"]["voorstel"]["opslag"] for g in uit["groepen"]}

    importeer(app, "DEGIRO", [handel])
    importeer(app, "ING", [(ing_stand("31-12-2025", ("Barrick", ISIN, "Aandelen", 4)), "begin")])
    eerst = vraag(KOP_REKENING)
    app.bevestig_portefeuille(app.Bijwerkbevestiging(**eerst, kenmerk=controle(eerst)[0]["kenmerk"]))
    with app.verbinding() as db:
        assert db.execute("UPDATE bronregels SET regel = regel - 'type_en_naam' - 'boekingsdag' WHERE regel->>'overzicht' = 'geld'").rowcount == 1
    na = boekingen(app, id)
    aanvulling = ["1 bestaande bronregel wordt aangevuld met de boekingsdag en de omschrijving.", "Geen nieuwe boeking. Je boekingen en aantallen blijven gelijk."]
    assert controle(eerst)[1] == {"DEGIRO": [], "ING": aanvulling}
    samen = vraag(dividend)
    uit, uitleg = controle(samen)
    assert uitleg == {"DEGIRO": ["1 nieuwe boeking.", "1 nieuwe bronregel wordt bewaard."], "ING": aanvulling}
    app.bevestig_portefeuille(app.Bijwerkbevestiging(**samen, kenmerk=uit["kenmerk"]))
    weer, uitleg = controle(samen)
    assert not weer["wijzigt"] and uitleg == {"DEGIRO": [], "ING": []} and len(boekingen(app, id)) == len(na) + 1
