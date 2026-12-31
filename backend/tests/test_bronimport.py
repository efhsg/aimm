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


def regel(aantal, waarde, order="o1", isin=ISIN, koers="31,0000", kosten=""):
    totaal = f"{Decimal(waarde.replace(',', '.')) + Decimal(kosten.replace(',', '.') or 0)}".replace(".", ",")
    return f'06-01-2026,09:45,Shell,{isin},EAM,{"XAMS" if order else ""},{aantal},"{koers}",EUR,"{waarde}",EUR,"{waarde}",,"0,00","{kosten}","{totaal}",{order}\n'


def importeer(boekingen, teksten, keuzes=None, opgeslagen=()):
    """Het voorstel, de boekingen erna en de bronregels zoals Opslag ze daarna teruggeeft."""
    gelezen = [{"naam": f"{n}.csv", **lees_overzicht("DEGIRO", tekst.encode())} for n, tekst in enumerate(teksten)]
    aandelen = {i: {"naam": i, "code": i} for i in (ISIN, NIEUW)}
    voorstel, plan = importvoorstel(gelezen, list(opgeslagen), aandelen, {ISIN: {"boekingen": boekingen, "bronregels": stukregels(opgeslagen)}}, REKENINGEN, 1,
                                    {"regels": keuzes or {}, "begin": {}}, None, date(2026, 12, 31))
    hoogste = max([0, *(b["id"] for b in boekingen)])
    def nummer(id):
        return id if id > 0 else hoogste - id
    na = [{**b, "id": nummer(b["id"])} for b in plan["boekingen"].get(ISIN, boekingen)]
    nieuw = {r["id"] or 1000 + len(opgeslagen) + n: r for n, r in enumerate(plan["regels"])}
    bewaard = {o["id"]: o for o in opgeslagen if o["id"] not in plan["weg"]} | {
        id: {**r, "id": id, "rekening": 1, "koppelingen": [{**k, "boeking": nummer(k["boeking"])} for k in r["koppelingen"]]} for id, r in nieuw.items()}
    return voorstel, na, list(bewaard.values())


def stukregels(opgeslagen):
    return [{"id": o["id"], "rekening": 1, "datum": date.fromisoformat(o["regel"]["datum"]), "regel": o["regel"], "tekst": o["open"],
             "boeking": next((k["boeking"] for k in o["koppelingen"]), None)} for o in opgeslagen if o["onzeker"] and o["regel"]["isin"] == ISIN]


def bevestigd(boekingen, opgeslagen):
    return bezit(boekingen, REKENINGEN, stukregels(opgeslagen))["rekeningen"][0]["laatst_bevestigd"]


def stand(boekingen, opgeslagen=()):
    totaal = bezit(boekingen, REKENINGEN, stukregels(opgeslagen))["totaal"]
    return totaal and totaal["exact"]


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
    voorstel, na, bewaard = importeer(gesplitst, [csv], {"0:2": koppel, "0:3": koppel})
    assert voorstel["aantallen"]["verwerkt"] == 2 and stand(na, bewaard) == "10"
    # Wijzigt de belegger de splitsing daarna, dan verklaart zij de bronregels niet meer.
    # Ook met een eerdere open regel, en als de splitsing weg is, is dan geen stand bevestigd.
    anders = [*begin, boeking(101, "splitsing", "2026-01-06", 5)]
    eerder = {**bewaard[0], "id": 1, "open": "Open.", "koppelingen": [], "regel": {**bewaard[0]["regel"], "datum": "2026-01-05"}}
    assert stand(anders, bewaard) is None and bevestigd(gesplitst, [eerder]) and not bevestigd(anders, [eerder, *bewaard])
    # Een splitsing die na de beginpositie schuift, vermenigvuldigt niet stil de stand waar de bronregels al in zitten.
    later = [boeking(100, "beginpositie", "2026-01-06", 10), boeking(101, "splitsing", "2026-01-07", 10)]
    assert stand([later[0], gesplitst[1]], bewaard) == "10" and stand(later, bewaard) is None
    assert stand(later, importeer(later, [csv], {"0:2": koppel, "0:3": koppel})[2]) is None
    # Ook "Stand daarna" bevestigt dan niets, en een latere verkoop wacht tot de splitsing weer klopt.
    assert bezit(later, REKENINGEN, stukregels(bewaard))["boekingen"][-1]["totaal"] is None
    verkoop = KOP + regel(-5, "155,00").replace("06-01-2026", "08-01-2026")
    assert importeer(later, [verkoop], opgeslagen=bewaard)[1] == later and stand(*importeer([later[0], gesplitst[1]], [verkoop], opgeslagen=bewaard)[1:]) == "5"
    assert not bevestigd(begin, [{**o, "koppelingen": [{**k, "boeking": None} for k in o["koppelingen"]]} for o in bewaard])


def test_een_open_of_verklaarde_regel_telt_niet_alsnog_mee():
    """Een gewijzigde regel blijft bij hervatten open. Een tweede afrekening van dezelfde uitvoering wijst op een ontbrekende transactie, ook later."""
    _, na, bewaard = importeer([], [KOP + regel(2, "-62,00")])
    voorstel, na, bewaard = importeer(na, [KOP + regel(2, "-64,00", koers="32,0000")], opgeslagen=bewaard)
    assert voorstel["aantallen"]["controleren"] == 1
    voorstel, weer, _ = importeer(na, [], opgeslagen=bewaard)
    assert weer == na and voorstel["regels"][0]["acties"] == ["gewijzigd", "andere"]

    def afrekening(tijd):
        return f'06-01-2026,{tijd},06-01-2026,Shell,{ISIN},"Koop 2 @ 31,00 EUR",,EUR,"-62,00",EUR,"1,00",o1\n'
    _, na, bewaard = importeer([], [KOP + regel(2, "-62,00"), KOP_REKENING + afrekening("09:45") + afrekening("09:46")])
    assert stand(na, bewaard) is None
    assert importeer(na, [], opgeslagen=bewaard)[0]["aantallen"]["controleren"] == 1
    # Een eigen aankoop of een uitvoering tegen een andere koers verklaart een afrekening niet vanzelf.
    eigen = {**boeking(100, "koop", "2026-01-06", 2), "bedrag": Decimal(31), "valuta": "EUR", "code": "X"}
    for csv in (KOP + regel(3, "-93,00"), KOP + regel(2, "-64,00", koers="32,0000")):
        _, na, bewaard = importeer([eigen], [csv, KOP_REKENING + afrekening("09:45")], {"0:2": {"soort": "apart"}})
        assert stand(na, bewaard) is None


def test_kosten_houden_hun_eigen_koppeling():
    """Een transactie en haar kosten zijn aparte boekingen: de telling, een keuze en terugzetten gelden per post."""
    csv, eigen = KOP + regel(2, "-62,00", kosten="-3,00"), {**boeking(100, "koop", "2026-01-06", 2), "bedrag": Decimal(31), "valuta": "EUR", "code": "X"}
    koppel = {"0:2": {"soort": "koppel", "boeking": 100}}
    voorstel, na, _ = importeer([eigen], [csv], koppel)
    assert voorstel["aantallen"]["boekingen"] == len(na) - 1 == 1
    andere = {**eigen, "id": 101, "soort": "kosten", "aantal": None, "bedrag": Decimal(5), "code": None}
    voorstel, na, _ = importeer([eigen, andere], [csv], koppel)
    assert na == [eigen, andere] and voorstel["regels"][0]["kandidaten"][0]["post"] == 1
    voorstel, na, _ = importeer([eigen, andere], [csv], {"0:2": {"soort": "apart"}})
    assert na == [eigen, andere] and voorstel["regels"][0]["kandidaten"][0]["post"] == 1
    _, na, bewaard = importeer([], [csv])
    weg = next(b for b in na if b["soort"] == "koop")
    bewaard[0]["koppelingen"][0]["boeking"] = None
    _, na, _ = importeer([b for b in na if b != weg], [csv], {"0:2": {"soort": "opnieuw"}}, bewaard)
    assert sorted(b["soort"] for b in na) == ["koop", "kosten"]
