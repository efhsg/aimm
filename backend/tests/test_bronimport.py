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


def test_een_portefeuilleoverzicht_geeft_een_beginstand_en_nooit_een_dubbele_of_onterechte():
    """Alleen wat de boekingen niet al bewijzen, wordt een beginpositie. Een onduidelijk aantal is geen nul en vervangt niets."""
    def voorstel(aantal, boekingen, handel="", eerder=(), waarde=None):
        waarde = waarde or f"{30 * int(aantal)},00" if aantal.isdigit() else "150,00"
        tekst = f'Product,Symbool/ISIN,Aantal,Slotkoers,Lokale waarde,,Waarde in EUR\nCASH & CASH FUND & FTX CASH (EUR),,,,EUR,"9,00","9,00"\nShell,{ISIN},{aantal},"30,00",EUR,"{waarde}","{waarde}"\n'
        bestanden = [{"naam": "p.csv", **lees_overzicht("DEGIRO", tekst.encode()), "opgegeven": date(2024, 12, 31), "doel": "begin"}]
        if handel:
            bestanden.append({"naam": "t.csv", **lees_overzicht("DEGIRO", (KOP + handel).encode())})
        uit, plan = importvoorstel(bestanden, list(eerder), {ISIN: {"naam": "Shell", "code": "X"}}, {ISIN: {"boekingen": boekingen, "bronregels": stukregels(eerder)}}, REKENINGEN, 1, {"regels": {}, "begin": {}}, date(2026, 12, 31), date(2026, 12, 31))
        return uit["aandelen"][0], plan["boekingen"].get(ISIN, boekingen), plan["regels"], uit

    verkoop, koop = regel(-2, "62,00"), regel(5, "-155,00").replace("06-01-2026", "01-03-2024")
    rij, na, regels, _ = voorstel("5", [], verkoop)
    assert (rij["stand"]["exact"], [b["soort"] for b in na], len(regels)) == ("3", ["beginpositie", "verkoop"], 2)
    # De stand aan het einde van de peildag volgt uit een eigen aankoop, een eerdere beginpositie of een aankoop in dezelfde import.
    for eigen, handel in (([{**boeking(100, "koop", "2024-03-01", 5), "bedrag": Decimal(31), "valuta": "EUR", "code": "X"}], ""), ([boeking(100, "beginpositie", "2024-12-31", 5)], ""), ([], koop)):
        rij, na, _, _ = voorstel("5", eigen, handel)
        assert (rij["beginstand"]["soort"], rij["stand"]["exact"], len(na)) == ("sluit_aan", "5", 1)
    rij, na, regels, _ = voorstel("6", [boeking(100, "beginpositie", "2024-12-31", 5)])
    assert (rij["stand"]["exact"], len(na), regels) == ("5", 1, []) and "6 st." in rij["punten"][0]["tekst"] and "toen 5." in rij["punten"][0]["tekst"]
    # Zonder leesbare beginstand staat ook na een latere aankoop geen aantal vast.
    for handel in ("", regel(3, "-93,00")):
        rij, na, _, uit = voorstel("vijf", [], handel)
        assert rij["stand"] is None and na == [] and uit["status"]["soort"] == "open"
    # Een al geboekte latere koop bewijst niet dat er eerder geen stukken waren. Een aantal dat de waarde van de positie tegenspreekt, telt evenmin.
    later = [{**boeking(100, "koop", "2025-03-01", 4), "bedrag": Decimal(31), "valuta": "EUR", "code": "X"}]
    for aantal, waarde in (("vijf", None), ("50", "150,00")):
        rij, na, _, _ = voorstel(aantal, later, waarde=waarde)
        assert rij["stand"] is None and rij["begin"] and na == later
    # Met een onverklaarde afboeking vóór de peildag is een gelijk aantal geen bevestiging; de historie blijft staan.
    eigen = [{**later[0], "datum": date(2024, 3, 1), "aantal": Decimal(5)}]
    _, _, eerder = importeer(eigen, [KOP + regel(-2, "62,00", "").replace("06-01-2026", "01-06-2024")])
    rij, na, _, uit = voorstel("5", eigen, eerder=eerder)
    assert rij["stand"] is None and rij["beginstand"] is None and na == eigen and uit["status"]["soort"] == "open"
    # Ook een latere bronregel telt, als haar gekoppelde splitsing naar vóór de peildag is verplaatst en zij elkaar nu tegenspreken.
    splits, koppel = {**boeking(101, "splitsing", "2026-01-06", 2)}, {"soort": "koppel", "boeking": 101}
    _, na, eerder = importeer([*eigen, splits], [KOP + regel(-5, "155,00", "") + regel(10, "-310,00", "")], {"0:2": koppel, "0:3": koppel})
    assert voorstel("5", na, eerder=eerder)[0]["beginstand"]["soort"] == "sluit_aan"
    verplaatst = [{**b, "datum": date(2024, 12, 24)} if b["id"] == 101 else b for b in na]
    for aantal in ("5", "10"):
        rij, na, _, _ = voorstel(aantal, verplaatst, eerder=eerder)
        assert rij["stand"] is None and rij["beginstand"] is None and na == verplaatst


def test_ing_portefeuille_telt_een_recht_niet_mee():
    """De tabel staat onder persoonlijke gegevens. Een gelijknamige regel zonder ISIN verdubbelt het aantal niet, en niets uit de inleiding gaat mee."""
    tekst = "Rekeningnummer;GEHEIM\n" + "\n" * 15 + f"Naam;ISIN;Type;Aantal(31-12-2024);Koers(31-12-2024);Waarde EUR(31-12-2024);\nAlphabet;{A};Aandelen;1.250;100,00;125.000,00;\nAlphabet;-;-;1.250;;;\n\nAan dit \"overzicht kunt u niets ontlenen\n"
    uit = lees_overzicht("ING", tekst.encode("utf-8-sig"))
    assert uit["datum"] == "2024-12-31" and [(r["isin"], r["aantal"], r["betekenis"], r["van"]) for r in uit["regels"]] == [(A, "1250", "positie", 18), (None, None, "recht", 19)]
    assert "GEHEIM" not in str(uit)


def test_een_eindcontrole_boekt_niets_en_noemt_onzekerheid_nooit_akkoord():
    """Elke dag telt tot en met haar einde, ook met ongewijzigde posities. Een verschil, een onleesbare regel en een open regel zonder ISIN sluiten nooit aan."""
    def overzicht(doel, dag, *regels):
        tekst = "Product,Symbool/ISIN,Aantal,Slotkoers,Lokale waarde,,Waarde in EUR\n" + "".join(f"{i or 'Fonds'},{i},{q},,,,\n" for i, q in regels)
        return {"naam": f"{doel} {dag}", **lees_overzicht("DEGIRO", tekst.encode()), "opgegeven": date.fromisoformat(dag), "doel": doel}

    def controle(bestanden, registraties, opgeslagen=(), broker="DEGIRO"):
        return importvoorstel(bestanden, list(opgeslagen), {i: {"naam": i, "code": i} for i in (ISIN, NIEUW, A, C)}, {i: {"boekingen": b, "bronregels": []} for i, b in registraties.items()},
                              {1: {"broker": broker, "naam": "Privé"}}, 1, {"regels": {}, "begin": {}}, None, date(2026, 12, 31))

    def uitkomst(c):
        return c["klopt"], [(p["isin"], p["soort"], p["verschil"] and p["verschil"]["teken"] + p["verschil"]["exact"]) for p in c["afwijkingen"]], [p["isin"] for p in c["gelijk"]]

    eind = overzicht("controle", "2026-12-31", (ISIN, 4), (NIEUW, 3)), overzicht("controle", "2025-12-31", (NIEUW, 3), (ISIN, 6))
    handel = {"naam": "t", **lees_overzicht("DEGIRO", (KOP + regel(2, "-62,00").replace("06-01-2026", "31-12-2025") + regel(-3, "93,00", "o2")).encode())}
    voorstel, plan = controle([eind[0], handel, overzicht("begin", "2024-12-31", (ISIN, 5), (NIEUW, 3)), eind[1]], {})
    verwacht = [(False, [(ISIN, "verschil", "+1")], [NIEUW]), (True, [], [ISIN, NIEUW])]
    assert [uitkomst(c) for c in voorstel["controles"]] == verwacht and {len(plan["boekingen"][i]) for i in (ISIN, NIEUW)} == {3, 1}
    na = {i: [{**b, "id": -b["id"]} for b in rij] for i, rij in plan["boekingen"].items()}
    voorstel, plan = controle(eind, na)
    assert [uitkomst(c) for c in voorstel["controles"]] == verwacht and not voorstel["wijzigt"] and not plan["boekingen"]
    for regels, soort in ((((ISIN, 4), (ISIN, 4)), "onbekend"), (((ISIN, "vier"),), "onbekend"), ((("", 4),), "onbekend"), ((), "alleen_aimm")):
        c = controle([overzicht("controle", "2026-12-31", (A, 2), *regels)], {ISIN: na[ISIN]})[0]["controles"][0]
        assert {p["isin"]: p["soort"] for p in c["afwijkingen"]}.items() >= {(ISIN, soort), (A, "alleen_broker")}
    # Nul is alleen een bewezen stand na een eigen boeking, ook als de regel van de broker niet te lezen is.
    leeg = [*na[ISIN], {**na[ISIN][-1], "id": 99, "datum": date(2026, 3, 1), "soort": "verkoop", "aantal": Decimal(4)}]
    for boekingen, nul in (({}, None), ({ISIN: leeg}, "0")):
        for regels in (((ISIN, ""),), ((ISIN, 4), (ISIN, 4))):
            p, = controle([overzicht("controle", "2026-12-31", *regels)], boekingen)[0]["controles"][0]["afwijkingen"]
            assert (p["soort"], p["aimm"] and p["aimm"]["exact"], "niets in stukken geboekt" in p["tekst"]) == ("onbekend", nul, nul is None)
    # Zonder ISIN is de aankoop nergens te tellen, ook niet als de stand in de boekingen al op het overzicht uitkomt.
    _, boekingen, bewaard = ing([("06", 1)])
    c = controle([overzicht("controle", "2026-12-31", (ISIN, 4))], {**boekingen, ISIN: na[ISIN]}, bewaard, "ING")[0]["controles"][0]
    assert uitkomst(c) == (False, [(None, "onbekend", None)], [ISIN])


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
    # Vervallen de kosten in een gewijzigde bronregel, dan blijft er na het verwijderen van de koop geen koppeling over en wel een voorstel.
    rest = [b for b in na if b["soort"] == "kosten"]
    voorstel, weer, _ = importeer(rest, [KOP + regel(2, "-62,00")], {"0:2": {"versie": "gewijzigd"}}, bewaard)
    assert weer == rest and voorstel["regels"][0]["status"] == "verwerkt"


def test_kostenverschil_volgt_de_koppelingen_die_na_de_import_gelden():
    """Een eigen kostenboeking voor twee kopen: het verschil klopt direct en bij herimport, ook als het plan de gewijzigde versie niet bewaart."""
    def koop(n, kosten, order):
        return regel(n, f"{-31 * n},00", order, kosten=kosten)
    def kosten(voorstel):
        return [w["tekst"] for w in voorstel["aandelen"][0]["nieuwe_waarschuwingen"] if "osten volgens" in w["tekst"]]
    eigen = {**boeking(100, "kosten", "2026-01-06", 0), "aantal": None, "bedrag": Decimal(5), "valuta": "EUR"}
    csv = [KOP + koop(5, "-2,00", "o1") + koop(2, "-3,00", "o2")]
    _, na, bewaard = importeer([eigen], csv, {k: {"kosten": {1: 100}} for k in ("0:2", "0:3")})
    eerste = next(b["id"] for b in na if b["aantal"] == 5)
    for o in bewaard:
        o["koppelingen"] = [{**k, "boeking": None if k["boeking"] == eerste else k["boeking"]} for k in o["koppelingen"]]
    na = [{**b, "bedrag": Decimal(4)} if b["id"] == 100 else b for b in na if b["id"] != eerste]
    for nieuw, samen, tekort in (("", 5, 1), ("-3,00", 6, 2)):
        anders, keuze = [KOP + koop(5, nieuw, "o1") + koop(2, "-3,00", "o2")], {"0:2": {"versie": "gewijzigd"}}
        tekst = [f"Transactiekosten volgens de gekoppelde bronregels: {samen},00 EUR. Door jou geboekt op 6 januari 2026: 4,00 EUR. Dat is {tekort},00 EUR te weinig."]
        voorstel, weer, daarna = importeer(na, anders, keuze, bewaard)
        assert kosten(voorstel) == tekst and weer == na
        voorstel, weer, _ = importeer(na, anders, keuze, daarna)
        assert kosten(voorstel) == tekst and weer == na
        hersteld = [{**b, "bedrag": Decimal(samen)} if b["id"] == 100 else b for b in na]
        assert not kosten(importeer(hersteld, anders, keuze, daarna)[0])
    # Blijven de kopen staan en vervallen alleen de eerste kosten, dan hangt de boeking nog aan de tweede regel. Die is hier niet aangeboden.
    _, na, bewaard = importeer([eigen], csv, {k: {"kosten": {1: 100}} for k in ("0:2", "0:3")})
    anders, keuze = [KOP + koop(5, "", "o1")], {"0:2": {"versie": "gewijzigd"}}
    for geboekt, tekort in ((2, True), (3, False)):
        nu = [{**b, "bedrag": Decimal(geboekt)} if b["id"] == 100 else b for b in na]
        voorstel, weer, daarna = importeer(nu, anders, keuze, bewaard)
        for v in (voorstel, importeer(nu, anders, None, daarna)[0]):
            assert [t.endswith("3,00 EUR. Door jou geboekt op 6 januari 2026: 2,00 EUR. Dat is 1,00 EUR te weinig.") for t in kosten(v)] == [True] * tekort and weer == nu
    # Twee gelijke verschillen: de ene aangeboden regel blijft te openen, ook als de andere boeking er geen heeft.
    o1, o2 = koop(5, "-2,00", "o1"), koop(2, "-2,00", "o2")
    _, nu, oud = importeer([], [KOP + o1 + o2])
    nu = [{**b, "bedrag": Decimal(1)} if b["soort"] == "kosten" else b for b in nu]
    for tekst, key in ((o1, "0:2"), (o2, "0:2"), (koop(3, "", "o3"), None)):
        meldingen = importeer(nu, [KOP + tekst], None, oud)[0]["aandelen"][0]["nieuwe_waarschuwingen"]
        assert [(w["key"], w["aantal"]) for w in meldingen if "osten volgens" in w["tekst"]] == [(key, 2)]
    # Het verschil zelf is hier 1E-8: de waarde bepaalt de weergave, niet de schrijfwijze.
    nu = [{**b, "bedrag": Decimal("4.99999999")} if b["id"] == 100 else b for b in na]
    assert [t.endswith("4,99999999 EUR. Dat is 0,00000001 EUR te weinig.") for t in kosten(importeer(nu, csv, None, bewaard)[0])] == [True]


A, C = "US02079K3059", "US02079K1079"
KOP_ING = ("Datum;Naam;Aantal;Type;Waarde valuta;Waarde;Gerealiseerd rendement valuta;Gerealiseerd rendement;Koers valuta;Koers;Wisselkoers;Nummer;Via;Transactiedatum;Valutadatum;Boekdatum;"
           "Afwikkelingsdatum;Orderbedrag valuta;Orderbedrag;ING kosten valuta;ING kosten;Belasting valuta;Belasting;Notabedrag valuta;Notabedrag;Rente methode;Rentedagen;Opgelopen rente valuta;Opgelopen rente\n")
KOP_GELD = "Datum;Omschrijving;Rekeningtype;Valuta;Bedrag;Tegenrekening;Transactienummer;Waarderingsdatum;ING kosten valuta;ING kosten;Belasting valuta;Belasting\n"


def ing(rijen, keuzes=None, boekingen=None, opgeslagen=(), aandelen=(A, C), geld=(), gezocht=True):
    """Een ING-import zonder nummers. `rijen`: per regel de dag en het getekende aantal Alphabet, met € 2 kosten. Geeft ook de boekingen per aandeel en de bewaarde bronregels."""
    csv = KOP_ING + "".join(f"{dag}-01-2026;Alphabet;{q};Effecten {'koop' if q > 0 else 'verkoop'};EUR;{-90 * q};;;USD;100;;;Internet;{dag}-01-2026;{dag}-01-2026;{dag}-01-2026;;USD;100;EUR;2;;;EUR;90;;;;\n" for dag, q in rijen)
    gelezen = [{"naam": "b.csv", **lees_overzicht("ING", csv.encode("utf-16"))}] if rijen else []
    if geld:
        tekst = KOP_GELD + "".join(f"{dag}-01-2026;Effecten koop Alphabet;Beleggen;EUR;-90;;;{dag}-01-2026;EUR;2;;\n" for dag in geld)
        gelezen.append({"naam": "g.csv", **lees_overzicht("ING", tekst.encode("utf-16"))})
    kandidaten = {"Alphabet": [{"tekst": "Alphabet", "aandelen": [{"isin": i, "naam": i, "code": i, "beurs": "US", "valuta": "USD"} for i in (A, C)], "volledig": True}]}
    registraties = {i: {"boekingen": b, "bronregels": []} for i, b in (boekingen or {}).items()}
    voorstel, plan = importvoorstel(gelezen, list(opgeslagen), {i: {"naam": i, "code": i} for i in aandelen}, registraties, {1: {"broker": "ING", "naam": "Beleggen"}}, 1,
                                    {"regels": keuzes or {}, "begin": {}, "kandidaten": kandidaten if gezocht else {}}, None, date(2026, 12, 31))
    nummer = {b["id"]: n for n, b in enumerate((b for rij in plan["boekingen"].values() for b in rij if b["id"] < 0), 1 + max([0, *(b["id"] for rij in (boekingen or {}).values() for b in rij)]))}
    na = {**(boekingen or {}), **{i: [{**b, "id": nummer.get(b["id"], b["id"])} for b in rij] for i, rij in plan["boekingen"].items()}}
    bewaard = {o["id"]: o for o in opgeslagen} | {(id := r["id"] or 1000 + len(opgeslagen) + n): {**r, "id": id, "rekening": 1, "koppelingen": [{**k, "boeking": nummer.get(k["boeking"], k["boeking"])} for k in r["koppelingen"]]}
                                                  for n, r in enumerate(plan["regels"])}
    return voorstel, na, list(bewaard.values())


def test_zonder_isin_beslist_alleen_de_belegger_bij_welk_aandeel_een_regel_hoort():
    """Een open regel maakt elke kandidaat onzeker. Een deel van gelijke regels bij verschillende aandelen boekt niets."""
    rijen = [("06", 1), ("06", 1)]
    voorstel, _, _ = ing(rijen, {"0:3": {"isin": A}})
    assert {p["isin"]: (p["samen"]["wordt"]["totaal"], p["samen"]["wordt"]["bekend"]["exact"]) for p in voorstel["posities"]} == {A: (None, "1"), C: (None, "0")}
    _, na, bewaard = ing(rijen, {"0:3": {"isin": A}, "0:2": {"isin": C}})
    for deel in (rijen, rijen[:1]):
        voorstel, weer, zelfde = ing(deel, boekingen=na, opgeslagen=bewaard)
        assert weer == na and zelfde == bewaard and not voorstel["wijzigt"]
    assert voorstel["aantallen"]["controleren"] == 1 and not voorstel["posities"]
    # De kaart opent de aangeboden koop en past de keuze daarop toe, niet op een eerdere open koop met dezelfde naam.
    _, _, open_ = ing([("02", 1)])
    for deel, key in (([("03", 2)], "0:2"), ([], f"s{open_[0]['id']}")):
        kaart = next(a for a in ing(deel, opgeslagen=open_)[0]["aandelen"] if a["isin"] is None)
        assert kaart["regel"] == kaart["punten"][0]["key"] == key and kaart["punten"][0]["aantal"] == len(deel) + 1


def test_een_herziene_aandeelkeuze_verhuist_alles_of_niets():
    """Koop, kosten en verkoop gaan samen naar het andere aandeel. Alleen de koop verplaatsen zou een tekort geven en wijzigt dus niets."""
    rijen = [("06", 1), ("08", -1)]
    _, na, bewaard = ing(rijen, {"0:2": {"isin": A}, "0:3": {"isin": A}})
    voorstel, weer, zelfde = ing(rijen, {"0:2": {"isin": C}}, na, bewaard)
    assert weer == na and zelfde == bewaard and voorstel["regels"][0]["status"] == "controleren"
    _, weer, zelfde = ing(rijen, {"0:2": {"isin": C}, "0:3": {"isin": C}}, na, bewaard)
    assert weer[A] == [] and sorted(b["id"] for b in weer[C]) == sorted(b["id"] for b in na[A]) and len(na[A]) == 4
    assert not ing(rijen, boekingen=weer, opgeslagen=zelfde)[0]["wijzigt"]


def test_een_antwoord_geldt_alleen_voor_wat_de_belegger_toen_zag():
    """Koop en open verkoop op één dag laten geen bewezen stuk over. Een ander aandeel vraagt een nieuwe vergelijking met eigen invoer, en een
    afrekening met een ander aandeel dan haar koop houdt beide open."""
    for rijen in ([("06", 1), ("06", -1)], [("06", -1), ("06", 1)]):
        koop = next(n for n, (_, q) in enumerate(rijen, 2) if q > 0)
        voorstel, _, _ = ing(rijen, {f"0:{koop}": {"isin": A}})
        assert next(p for p in voorstel["posities"] if p["isin"] == A)["samen"]["wordt"] == {"totaal": None, "bekend": {"waarde": "0", "exact": "0"}}

    eigen = {**boeking(100, "koop", "2026-01-06", 1), "bedrag": Decimal(100), "valuta": "USD", "code": "X"}
    apart = {"soort": "apart", "voor": A}
    assert ing([("06", 1)], {"0:2": {"isin": A, **apart}}, {A: [eigen]})[0]["aantallen"]["nieuw"] == 1
    voorstel, na, _ = ing([("06", 1)], {"0:2": {"isin": C, **apart}}, {C: [eigen]})
    assert na == {C: [eigen]} and voorstel["regels"][0]["acties"][:2] == ["koppel", "apart"]
    _, na, bewaard = ing([("06", 1)], {"0:2": {"isin": A}}, {C: [eigen]})
    assert ing([("06", 1)], {"0:2": {"isin": C}}, na, bewaard)[1] == na

    _, na, bewaard = ing([], {"0:2": {"isin": A}}, geld=["06"])
    voorstel, na, bewaard = ing([("06", 1)], {"0:2": {"isin": C}}, na, bewaard)
    assert voorstel["aantallen"]["controleren"] == 2 and not any(na.values())
    voorstel, na, _ = ing([], {f"s{bewaard[0]['id']}": {"isin": C}}, na, bewaard)
    assert voorstel["aantallen"]["controleren"] == 0 and len(na[C]) == 2


def test_wat_zeker_heet_houdt_rekening_met_alles_wat_bekend_is():
    """Een latere regel met dezelfde omschrijving krijgt de kandidaten die al bekend zijn, een open verkoop telt rond een splitsing in de hoogste eenheid, en
    elke open regel telt, niet alleen de eerste."""
    eigen = {**boeking(100, "koop", "2026-01-02", 1), "bedrag": Decimal(100), "valuta": "USD", "code": "X"}
    _, na, bewaard = ing([("09", 1)], boekingen={C: [eigen]})
    voorstel, _, bewaard = ing([("06", -1)], boekingen=na, opgeslagen=bewaard, gezocht=False)
    assert [p["samen"]["wordt"]["bekend"]["exact"] for p in voorstel["posities"] if p["isin"] == C] == ["0"]
    assert [o["kandidaten"] for o in bewaard] == [bewaard[0]["kandidaten"]] * 2

    def zeker(boekingen, *punten):
        """`punten`: per open regel zonder ISIN de dag en haar aantal of geldregel."""
        regels = [{"id": n, "rekening": 1, "datum": date(2026, 1, dag), "regel": wat if isinstance(wat, dict) else {"isin": None, "aantal": wat},
                   "tekst": "Open.", "boeking": None} for n, (dag, wat) in enumerate(punten, 1)]
        return bezit(boekingen, {1: REKENINGEN[1], 2: {"broker": "ING", "naam": "Beleggen"}}, regels)["bekend"]["exact"]

    def gesplitst(stuks, op, deler):
        return [boeking(1, "beginpositie", "2026-01-02", stuks), boeking(2, "splitsing", "2026-01-06", op, deler)]
    assert [zeker(gesplitst(*geval), (6, "-1")) for geval in ((10, 1, 10), (1, 10, 1), (100, 1, 10))] == ["0", "0", "9"]

    def geld(soort, bedrag):
        tekst = KOP_GELD + f"08-01-2026;Effecten {soort} Alphabet;Beleggen;EUR;{bedrag};;;08-01-2026;EUR;2;;\n"
        return 8, lees_overzicht("ING", tekst.encode("utf-16"))["regels"][0]

    # Een verkoop zonder aantal kan alles betreffen, ook na een eerdere open regel en als de kosten hoger zijn dan de opbrengst. Een koop haalt niets
    # weg, tenzij er geld voor binnenkomt. Wat later is gekocht of elders staat, blijft.
    koop, verkoop = (5, "1"), geld("verkoop", "90")
    eerst, later, elders = eigen, {**eigen, "id": 101, "datum": date(2026, 1, 9)}, {**eigen, "id": 102, "rekening": 2}
    assert [zeker([eerst], *punten) for punten in ((koop,), (koop, verkoop), (verkoop, koop), (koop, geld("verkoop", "-1")), (koop, geld("koop", "-90")), (koop, geld("koop", "90")))] == ["1", "0", "0", "0", "1", "0"]
    assert [zeker([eerst, b], koop, verkoop) for b in (later, elders)] == ["1", "1"]


def test_alleen_een_eenduidige_tegenboeking_vervalt():
    """Ook bij eerder open regels zonder bestanden. Een gelijk dividend telt eenmaal; een cent verschil of een derde mogelijke partner houdt de vraag open."""
    def geld(tijd, bedrag, tekst="Kapitaalsuitkering", isin=ISIN, valutadag="05-01-2026"):
        return f'06-01-2026,{tijd},{valutadag},Shell,{isin},{tekst},,USD,"{bedrag}",USD,"1,00",\n'

    def open_(voorstel):
        return sorted(r["bedrag"] for r in voorstel["regels"] if r["status"] == "controleren")

    bij, af, dividend = geld("07:22", "9,50"), geld("07:42", "-9,50"), geld("07:22", "9,50", "Dividend")
    begin = [boeking(100, "beginpositie", "2026-01-02", 10)]
    voorstel, na, bewaard = importeer(begin, [KOP_REKENING + bij + af + dividend])
    assert (open_(voorstel), voorstel["status"]["soort"], [b["soort"] for b in na]) == ([], "let_op", ["beginpositie", "dividend"])
    assert len(bewaard) == 3 and not any(o["open"] for o in bewaard)
    # Zoals Opslag het paar vóór deze regel bewaarde.
    oud = [{**o, "open": None if o["koppelingen"] else "onbekend"} for o in bewaard]
    voorstel, weer, hersteld = importeer(na, [], opgeslagen=oud)
    assert voorstel["wijzigt"] and weer == na and open_(voorstel) == [] and not any(o["open"] for o in hersteld)
    for teksten in ([], [KOP_REKENING + dividend + af + bij], [KOP_REKENING + af]):
        voorstel, weer, _ = importeer(na, teksten, opgeslagen=hersteld)
        assert not voorstel["wijzigt"] and weer == na and sum("Tegenboeking" in (r["reden"] or "") for r in voorstel["regels"]) == 2
    # Een later bestand met een derde mogelijke partner neemt de zekerheid weg, ook als haar valutadag niet te lezen is.
    for valutadag in ("05-01-2026", "?"):
        voorstel, weer, heropend = importeer(na, [KOP_REKENING + geld("08:00", "9,50", valutadag=valutadag)], opgeslagen=hersteld)
        assert open_(voorstel) == ["-9.50", "9.50", "9.50"] and weer == na and sum(bool(o["open"]) for o in heropend) == 3
    ander = geld("09:00", "-3,00", "Iets anders", NIEUW) + geld("09:30", "3,00", "Iets anders", NIEUW)
    voorstel, na, _ = importeer(begin, [KOP_REKENING + bij + geld("07:42", "-9,49") + ander])
    assert open_(voorstel) == ["-9.49", "9.50"] and na == begin
    # Twee lege omschrijvingen bewijzen geen gelijkheid.
    assert open_(importeer(begin, [KOP_REKENING + geld("07:22", "9,50", "") + geld("07:42", "-9,50", "")])[0]) == ["-9.50", "9.50"]


def test_zonder_isin_vervalt_een_tegenboeking_alleen_met_volledig_bewijs():
    """Dezelfde gekozen klasse en per beleggingsregel precies één geldregel. Elk ontbrekend of tegenstrijdig bewijsstuk houdt de mutaties open, ook na bevestiging."""
    def controle(belegging=(), geld=(), keuzes=None, opgeslagen=(), belasting=";", nota="12", naam="Alphabet 1.25 USD"):
        teksten = [KOP_ING + "".join(f"06-01-2026;Alphabet;;Kapitaalsuitkering;EUR;{q};;;;;;{n};;06-01-2026;05-01-2026;06-01-2026;;EUR;{nota};;;{belasting};EUR;{nota};;;;\n" for n, q in belegging),
                   KOP_GELD + "".join(f"06-01-2026;Kapitaalsuitkering : {naam};Beleggen;EUR;{q};;{n};05-01-2026;;;{belasting}\n" for n, q in geld)]
        gelezen = [{"naam": f"{n}.csv", **lees_overzicht("ING", tekst.encode("utf-16"))} for n, tekst in enumerate(teksten)]
        voorstel, plan = importvoorstel(gelezen, list(opgeslagen), {i: {"naam": i, "code": i} for i in (A, C)}, {}, {1: {"broker": "ING", "naam": "Beleggen"}}, 1,
                                        {"regels": {k: {"isin": i} for k, i in (keuzes or {}).items()}, "begin": {}}, None, date(2026, 12, 31))
        assert not plan["boekingen"]
        # Een paar dat elkaar opheft, wijst niet op bezit: ook bij een gevolgd aandeel zonder stukken volgt geen vraag om een beginpositie.
        assert voorstel["aantallen"]["controleren"] or voorstel["status"]["soort"] != "open" and not any(a["begin"] for a in voorstel["aandelen"])
        bewaard = {o["id"]: o for o in opgeslagen} | {(id := r["id"] or 1000 + len(opgeslagen) + n): {**r, "id": id, "rekening": 1} for n, r in enumerate(plan["regels"])}
        return [voorstel["aantallen"][s] for s in ("verwerkt", "controleren", "geld")], voorstel["wijzigt"], list(bewaard.values())

    paar, zelfde = [(1, 12), (2, -12)], {"0:2": A, "0:3": A}
    assert controle(paar, paar, zelfde)[0] == [4, 0, 0]
    assert controle(paar, paar)[0] == controle(paar, paar, {"0:2": A, "0:3": C})[0] == controle(paar, paar, zelfde, belasting="EUR;1,80")[0] == controle(paar, paar, zelfde, nota="-12")[0] == controle(paar, paar, zelfde, naam="Alphabet C 1.25 USD")[0] == [0, 4, 0]
    stand, _, half = controle(paar, paar[:1], zelfde)
    assert stand == [0, 3, 0]
    stand, _, bewaard = controle(geld=paar[1:], opgeslagen=half)
    assert stand == [4, 0, 0] and controle(paar[::-1], paar[::-1], opgeslagen=bewaard)[:2] == ([4, 0, 0], False)
    assert controle(geld=[(3, -12)], opgeslagen=bewaard)[0] == [0, 5, 0]
    regel = next(o["id"] for o in bewaard if o["regel"]["overzicht"] == "beleggingen")
    stand, _, herzien = controle(keuzes={f"s{regel}": C}, opgeslagen=bewaard)
    assert stand == controle(paar, paar, opgeslagen=herzien)[0] == [0, 4, 0]


def test_dividend_zonder_boeking_in_stukken_is_geen_bewezen_nul():
    """Ook met bezit elders en als het dividend al is verwerkt. Een aankoop telt vanaf haar dag, en een herhaalde import houdt haar eindstand."""
    dividend = KOP_REKENING + f'06-01-2026,09:45,06-01-2026,Shell,{ISIN},Dividend,,EUR,"5,00",EUR,"5,00",\n'
    elders = {**boeking(100, "koop", "2026-01-02", 3), "rekening": 2, "bedrag": Decimal(31), "valuta": "EUR", "code": "X"}
    REKENINGEN[2] = {"broker": "ING", "naam": "Beleggen"}
    try:
        voorstel, na, bewaard = importeer([elders], [dividend])
        weer = importeer(na, [dividend], opgeslagen=bewaard)[0]
    finally:
        del REKENINGEN[2]
    for v in (voorstel, weer):
        assert [(a["stand"], "beginstand ontbreekt" in a["reden"], a["begin"]) for a in v["aandelen"]] == [(None, True, True)]
    koop = KOP + regel(3, "-93,00")
    voorstel, na, bewaard = importeer([], [koop, dividend])
    assert [(a["stand"]["exact"], a["aanname"]) for a in voorstel["aandelen"]] == [("3", "2026-01-06")]
    weer = importeer(na, [koop, dividend], opgeslagen=bewaard)[0]
    assert not weer["wijzigt"] and [(a["stand"]["exact"], a["aanname"]) for a in weer["aandelen"]] == [("3", None)]
    assert voorstel["aandelen"][0]["waarschuwingen"] == [] and voorstel["status"]["soort"] == "klaar" and voorstel["dekking_onbekend"]
    # Een eerder dividend spreekt de aanname van nul stukken vooraf tegen.
    eerder = importeer([], [koop, dividend.replace("06-01-2026", "02-01-2026")])[0]
    assert eerder["aandelen"][0]["waarschuwingen"][0]["tekst"].startswith("Vóór de eerste boeking in stukken") and eerder["status"]["soort"] == "let_op"


def test_een_gelijke_stand_zonder_nieuwe_boeking_verbergt_geen_nieuws():
    """Een gewijzigde koopprijs, een deels verklaarde verkoop en een verhuizing blijven in beeld. Een herhaling toont alleen wat dan nog van de bron afwijkt."""
    def beeld(voorstel, isin=ISIN):
        a = next(a for a in voorstel["aandelen"] if a["isin"] == isin)
        return a["bij_te_werken"], bool(a["nieuwe_waarschuwingen"]), bool(a["eerdere_waarschuwingen"])
    _, na, bewaard = importeer([boeking(100, "beginpositie", "2026-01-02", 1)], [KOP + regel(10, "-310,00")])
    anders = [KOP + regel(10, "-320,00", koers="32,0000")]
    voorstel, na, bewaard = importeer(na, anders, {"0:2": {"versie": "gewijzigd"}}, bewaard)
    assert beeld(voorstel) == (True, True, False) and not voorstel["aandelen"][0]["nieuw"] and not voorstel["aandelen"][0]["gewijzigd"]
    voorstel, _, _ = importeer(na, anders, None, bewaard)
    assert beeld(voorstel) == (True, True, False) and not voorstel["wijzigt"]
    hersteld = [{**b, "bedrag": Decimal(32)} if b["soort"] == "koop" else b for b in na]
    assert beeld(importeer(hersteld, anders, None, bewaard)[0]) == (False, False, False)

    eigen = [boeking(100, "beginpositie", "2026-01-02", 100), boeking(101, "verkoop", "2026-01-06", 50)]
    deel = [KOP + regel(-20, "620,00")]
    voorstel, na, bewaard = importeer(eigen, deel, {"0:2": {"soort": "koppel", "boeking": 101}})
    assert na == eigen and beeld(voorstel) == (True, True, False)
    assert not beeld(importeer(na, deel, None, bewaard)[0])[0]
    # Deeluitvoeringen tellen samen, ook als maar één ervan opnieuw is aangeboden. Een eigen prijs mag afwijken, een andere rekening niet.
    o1, o2 = regel(-20, "620,00"), regel(-30, "930,00", "o2")
    _, na, bewaard = importeer(eigen, [KOP + o1 + o2], {k: {"soort": "koppel", "boeking": 101} for k in ("0:2", "0:3")})
    for wijziging, afwijkend in (({}, False), ({"bedrag": Decimal(30)}, False), ({"aantal": Decimal(35)}, True), ({"rekening": 2}, True)):
        nu = [na[0], {**na[1], **wijziging}]
        for csv in (KOP + o1 + o2, KOP + o1):
            voorstel, weer, _ = importeer(nu, [csv], None, bewaard)
            assert beeld(voorstel) == (afwijkend, afwijkend, False) and weer == nu and not voorstel["wijzigt"]

    rijen = [("06", 1), ("08", -1)]
    _, na, bewaard = ing(rijen, {"0:2": {"isin": A}, "0:3": {"isin": A}})
    voorstel, na, bewaard = ing(rijen, {"0:2": {"isin": C}, "0:3": {"isin": C}}, na, bewaard)
    assert voorstel["aantallen"]["verhuisd"] == 4 and not any(a["nieuw"] or a["gewijzigd"] for a in voorstel["aandelen"])
    assert {a["isin"]: a["wijzigingen"] for a in voorstel["aandelen"] if a["bij_te_werken"]} == {A: [f"4 boekingen verhuizen naar {C}."], C: [f"4 boekingen verhuizen hierheen van {A}."]}
    assert not any(a["bij_te_werken"] for a in ing(rijen, None, na, bewaard)[0]["aandelen"])
