from datetime import date
from decimal import Decimal

from aimm.analyse import bezit, importvoorstel
from aimm.normalisatie import lees_overzicht

ISIN, NIEUW = "GB00B03MLX29", "GB00BP6MXD84"
REKENINGEN = {1: {"broker": "DEGIRO", "naam": "Privé"}}
KOP = "Datum,Tijd,Product,ISIN,Beurs,Uitvoeringsplaats,Aantal,Koers,,Lokale waarde,,Waarde EUR,Wisselkoers,AutoFX Kosten,Transactiekosten en/of kosten van derden EUR,Totaal EUR,Order ID\n"
KOP_REKENING = "Datum,Tijd,Valutadatum,Product,ISIN,Omschrijving,FX,Mutatie,,Saldo,,Order Id\n"


def boeking(id, soort, dag, aantal, deler=1):
    return {"id": id, "soort": soort, "datum": date.fromisoformat(dag), "volgorde": None, "rekening": None if soort == "splitsing" else 1, "naar": None, "aantal": Decimal(aantal),
            "deler": Decimal(deler), "bedrag": Decimal(31) if soort == "verkoop" else None, "valuta": "EUR" if soort == "verkoop" else None, "code": "X" if soort == "verkoop" else None}


def regel(aantal, waarde, order="o1", isin=ISIN):
    return f'06-01-2026,09:45,Shell,{isin},EAM,{"XAMS" if order else ""},{aantal},"31,0000",EUR,"{waarde}",EUR,"{waarde}",,"0,00",,"{waarde}",{order}\n'


def importeer(boekingen, teksten, keuzes=None, opgeslagen=()):
    """Het voorstel, de boekingen erna en de bronregels zoals Opslag ze teruggeeft."""
    gelezen = [{"naam": f"{n}.csv", **lees_overzicht("DEGIRO", tekst.encode())} for n, tekst in enumerate(teksten)]
    aandelen = {i: {"naam": i, "code": i} for i in (ISIN, NIEUW)}
    voorstel, plan = importvoorstel(gelezen, list(opgeslagen), aandelen, {ISIN: {"boekingen": boekingen, "open": []}}, REKENINGEN, 1,
                                    {"regels": keuzes or {}, "begin": {}}, None, date(2026, 12, 31))
    na = [{**b, "id": abs(b["id"])} for b in plan["boekingen"].get(ISIN, boekingen)]
    bewaard = [{**r, "id": n, "rekening": 1, "koppelingen": [{**k, "boeking": abs(k["boeking"])} for k in r["koppelingen"]]} for n, r in enumerate(plan["regels"], 1)]
    return voorstel, na, bewaard


def stand(boekingen):
    return bezit(boekingen, REKENINGEN)["totaal"]["exact"]


def test_gelijke_deeluitvoeringen_en_eigen_invoer_tellen_eenmaal():
    """Twee gelijke uitvoeringen zijn er twee, eigen invoer verklaart er één en een herhaling voegt niets toe."""
    eigen = [boeking(100, "beginpositie", "2026-01-02", 100), boeking(101, "verkoop", "2026-01-06", 50)]
    csv = KOP + regel(-50, "1550,00") * 2
    voorstel, na, _ = importeer(eigen, [csv])
    assert na == eigen and voorstel["aantallen"]["controleren"] == 2
    voorstel, na, bewaard = importeer(eigen, [csv], {"0:2": {"soort": "koppel", "boeking": 101}})
    assert (voorstel["aantallen"]["boekingen"], stand(na)) == (1, "0")
    # De afrekening in het rekeningoverzicht is positief bij een verkoop en wijzigt geen stukken.
    rekening = KOP_REKENING + f'06-01-2026,09:45,06-01-2026,Shell,{ISIN},"Verkoop 50 @ 31,00 EUR",,EUR,"1550,00",EUR,"1,00",o1\n' * 2
    voorstel, weer, _ = importeer(na, [rekening, csv, csv], opgeslagen=bewaard)
    assert weer == na and not voorstel["aantallen"]["boekingen"] and not voorstel["aantallen"]["controleren"]


def test_stukken_zonder_order_zijn_geen_handel():
    """Een mogelijke ISIN-wissel blijft open. Een splitsing verklaart alleen de regels die er precies op uitkomen."""
    begin = [boeking(100, "beginpositie", "2026-01-02", 1)]
    voorstel, na, _ = importeer(begin, [KOP + regel(-1, "31,00", "") + regel(1, "-31,00", "", NIEUW)])
    assert na == begin and [r["status"] for r in voorstel["regels"]] == ["controleren"] * 2
    assert voorstel["posities"][0]["samen"]["wordt"]["totaal"] is None
    gesplitst = [*begin, boeking(101, "splitsing", "2026-01-06", 10)]
    csv, koppel = KOP + regel(-1, "31,00", "") + regel(10, "-310,00", ""), {"soort": "koppel", "boeking": 101}
    assert all(r["acties"] == ["koppel"] and len(r["samen"]) == 1 for r in importeer(gesplitst, [csv])[0]["regels"])
    assert importeer(gesplitst, [csv], {"0:2": koppel})[0]["aantallen"]["controleren"] == 2
    voorstel, na, _ = importeer(gesplitst, [csv], {"0:2": koppel, "0:3": koppel})
    assert voorstel["aantallen"]["verwerkt"] == 2 and stand(na) == "10"
