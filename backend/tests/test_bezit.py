from datetime import date
from decimal import Decimal

from aimm.analyse import bezit, wijzig_bezit

DEGIRO, ING = 1, 2
REKENINGEN = {DEGIRO: {"broker": "DEGIRO", "naam": "Privé"}, ING: {"broker": "ING", "naam": "Beleggen"}}


def boek(reeks, soort, dag, rekening=None, aantal=1, naar=None, bedrag=None):
    """De reeks met één boeking erbij, of ongewijzigd als Analyse haar weigert."""
    boeking = {"soort": soort, "datum": date.fromisoformat(dag), "volgorde": None, "rekening": rekening, "naar": naar,
               "aantal": Decimal(aantal), "deler": Decimal(1), "bedrag": bedrag and Decimal(bedrag), "valuta": "EUR", "code": "X.AS"}
    na, gevolg = wijzig_bezit(reeks, REKENINGEN, boeking, None, None, date(2026, 12, 31))
    return reeks if gevolg["fouten"] else [{**b, "id": b["id"] or len(na)} for b in na]


def standen(uitkomst):
    return {r["broker"]: r["aantal"]["exact"] for r in uitkomst["rekeningen"]}


def test_elk_stuk_telt_eenmaal():
    """Een splitsing, een overboeking en een beginpositie tellen een stuk nooit dubbel, en niemand boekt naar zichzelf over of meer dan hij heeft."""
    reeks = boek(boek([], "beginpositie", "2025-11-10", ING), "koop", "2025-11-17", ING, 5, bedrag=100)
    reeks = boek(reeks, "splitsing", "2025-11-17", aantal=10)
    reeks = boek(reeks, "overboeking", "2025-11-18", ING, 4, naar=DEGIRO)
    assert standen(bezit(reeks, REKENINGEN)) == {"DEGIRO": "4", "ING": "11"}
    # De vier ontvangen stukken zitten nu in de beginpositie; in één van twee stuks passen zij niet.
    assert standen(bezit(boek(reeks, "beginpositie", "2025-11-20", DEGIRO, 14), REKENINGEN)) == {"DEGIRO": "14", "ING": "11"}
    assert boek(reeks, "beginpositie", "2025-11-20", DEGIRO, 2) is reeks
    assert boek(reeks, "overboeking", "2025-11-19", ING, 1, naar=ING) is reeks
    assert boek(reeks, "verkoop", "2025-11-19", ING, 12, bedrag=100) is reeks


def test_onbekende_stand_sluit_geen_periode():
    reeks = boek(boek([], "koop", "2026-01-05", ING, 50, bedrag=30), "verkoop", "2026-01-08", ING, 50, bedrag=31)
    assert bezit(reeks, REKENINGEN)["status"] == "gesloten"
    uit = bezit(boek(reeks, "beginpositie", "2026-01-10", DEGIRO, 100), REKENINGEN)
    assert [b["totaal"] and b["totaal"]["exact"] for b in uit["boekingen"]] == [None, None, "100"]
    assert [(p["tot"], p["onzeker"]) for p in uit["perioden"]] == [(None, [{"van": "2026-01-08", "tot": "2026-01-10"}])]
    # Een onleesbare boeking bewijst geen verkoop; wat elders vaststaat, blijft zichtbaar.
    uit = bezit([{**b, "aantal": None} if b["soort"] == "verkoop" else b for b in boek(reeks, "beginpositie", "2026-01-10", DEGIRO, 100)], REKENINGEN)
    assert (uit["status"], uit["totaal"], uit["bekend"]["exact"]) == ("onbekend", None, "100")
