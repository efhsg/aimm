import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from aimm import normalisatie
from aimm.brondata import Bronbestand, Levering
from aimm.normalisatie.lezers.sec import _beste_feit
from aimm.analyse import analyseer


def normaliseer(bestanden):
    return normalisatie.normaliseer(Levering(None, None, None, bestanden))


def test_dubbele_xbrl_bedragen():
    precies = (37_020_000, 500)
    afgerond = (37_000_000, 500_000)
    assert _beste_feit([afgerond, precies]) == _beste_feit([precies, afgerond]) == precies
    assert _beste_feit([precies, (38_000_000, 500_000)]) == (None, None)
    assert _beste_feit([afgerond, precies, (37_021_000, 500)]) == (None, None)


def test_geen_marge_uit_eodhd():
    bron = json.loads(Path(__file__).with_name("AD.AS-2026-12-14.json").read_bytes())
    bron["General"] = {"GicGroup": "Consumer Staples Distribution & Retail"}

    levering = Bronbestand(datetime(2026, 12, 14, tzinfo=UTC), json.dumps(bron).encode())
    analyse = analyseer(normaliseer({"EODHD": levering}))
    assert not analyse["jaren"] and "XBRL" in analyse["reden"]


def test_operationele_marge():
    reeks = {"model": "onderneming", "reden": None, "jaren": [
        {"valuta": "USD", "omzet": "26013", "resultaat": "11560", "kostprijs": "7119", "brutowinst": "13992"},
        {"valuta": "EUR", "omzet": "86984", "resultaat": "3768", "kostprijs": None, "brutowinst": None},
        {"valuta": "EUR", "omzet": "89357", "resultaat": "0", "kostprijs": None, "brutowinst": None},
        {"valuta": "EUR", "omzet": "92352", "resultaat": None},
    ]}
    for rij in reeks["jaren"]:
        rij["bronnen"] = {"omzet": ["jaar"], "resultaat": ["jaar"]}
    altria, geen_kosten, nul, ontbreekt = analyseer(reeks)["jaren"]
    assert {naam: round(Decimal(deel), 1) for naam, deel in altria["verdeling"].items()} == {
        "kostprijs": Decimal("27.4"), "overig": Decimal("9.3"), "verschil": Decimal("18.8")}
    assert geen_kosten["verdeling"] is None and round(Decimal(geen_kosten["marge"]), 1) == Decimal("4.3")
    assert Decimal(nul["marge"]) == 0
    assert "marge" not in ontbreekt and ontbreekt["reden"] == "Bedrijfsresultaat ontbreekt"


def bank_of_america():
    posten = ("InterestIncomeExpenseNet", "NoninterestIncome", "NoninterestExpense")
    feiten = {post: {"units": {"USD": []}} for post in posten}
    for jaar, verslag, rente, overig, kosten in [
        (2021, 2023, 42934, 46179, 59731),
        (2022, 2024, 52462, 42488, 61438),
        (2023, 2025, 56931, 45838, 65845),
        (2024, 2025, 56060, 49796, 66812),
        (2024, 2024, 56060, 45827, 66812),
        (2025, 2025, 60096, 53001, 69727),
        (2022, 2023, 52462, 42488, 61438),
        (2023, 2024, 56931, 41650, 65845),
    ]:
        for post, bedrag in zip(posten, (rente, overig, kosten)):
            feiten[post]["units"]["USD"].append({
                "form": "10-K", "accn": str(verslag), "filed": f"{verslag + 1}-02-28",
                "start": f"{jaar}-01-01", "end": f"{jaar}-12-31", "val": bedrag * 10**6,
            })
    return json.dumps({"cik": 70858, "facts": {"us-gaap": feiten}}).encode()


def test_kostenratio_met_herziening():
    bron = b'{"General":{"GicGroup":"Banks","CIK":"0000070858"}}'
    nu = datetime(2026, 12, 16, tzinfo=UTC)

    def uit_levering(sec):
        return normaliseer({"EODHD": Bronbestand(nu, bron), "SEC": Bronbestand(nu, sec)})

    reeks = uit_levering(bank_of_america())
    assert reeks["jaren"][-1]["inkomsten"] == "113097000000"
    assert reeks["jaren"][-1]["schaal"] == 1
    assert reeks["jaren"][-1]["bronposten"]["inkomsten"] == [
        "us-gaap:InterestIncomeExpenseNet", "us-gaap:NoninterestIncome"]
    jaren = analyseer(reeks)["jaren"]
    assert [f'{Decimal(r["ratio"]):.2f}' for r in jaren] == ["67.03", "64.71", "64.07", "63.12", "61.65"]
    assert [r["jaar"] for r in jaren if "breuk" in r] == [2023]
    assert "van 64,71% naar 66,79%" in jaren[2]["breuk"]["uitleg"]

    # Een gedeeltelijke opening mag het vorige groepsslot niet lenen.
    sec = json.loads(bank_of_america())
    feiten = sec["facts"]["us-gaap"]
    slot = {"form": "10-K", "accn": "2024", "filed": "2025-02-28", "end": "2024-12-31", "val": 113097000000}
    eind = {**slot, "accn": "2025", "filed": "2026-02-28", "end": "2025-12-31"}
    totaal = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    feiten[totaal] = {"units": {"USD": [slot, eind]}}

    def laatste_jaar():
        reeks = uit_levering(json.dumps(sec).encode())
        analyse = analyseer(json.loads(json.dumps(reeks)))
        return json.loads(json.dumps(analyse))["jaren"][-1]

    def omloop():
        return laatste_jaar()["kapitaal"]["omloop"]

    assert Decimal(omloop()["waarde"]) == 100
    opening = {**eind, "end": slot["end"], "val": 120000000000}
    for munt in ("USD", "EUR"):
        feiten["StockholdersEquity"] = {"units": {munt: [opening]}}
        assert "reden" in omloop()
    del feiten["StockholdersEquity"]
    feiten[totaal]["units"]["EUR"] = [opening]
    assert "reden" in omloop()

    # Dezelfde gedeeltelijke opening blokkeert ook zonder herhaling van de inkomsten.
    del feiten[totaal]["units"]["EUR"]
    later = {**eind, "form": "10-K/A", "accn": "later", "filed": "2026-03-01"}
    kosten = feiten["NoninterestExpense"]["units"]["USD"]
    kosten.append({**later, "start": "2025-01-01", "val": 69727000000})
    for herhaling in (False, True):
        if herhaling:
            for tag, waarde in (("InterestIncomeExpenseNet", 60096000000), ("NoninterestIncome", 53001000000)):
                feiten[tag]["units"]["USD"].append({**later, "start": "2025-01-01", "val": waarde})
        for munt in ("USD", "EUR"):
            feiten["StockholdersEquity"] = {"units": {munt: [{**later, "end": slot["end"], "val": opening["val"]}]}}
            rij = laatste_jaar()
            assert "SEC-verslag van 2026-03-01" in rij["kapitaal"]["omloop"]["reden"] and "begin" not in rij["bronnen"]

    # De kostenratio en het rendement hebben elk een eigen, volledige valutabasis.
    sec = json.loads(bank_of_america())
    feiten = sec["facts"]["us-gaap"]
    feiten[totaal] = {"units": {"USD": [slot, eind]}}
    winst = "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
    feiten[winst] = {"units": {"USD": [{**eind, "start": "2025-01-01", "val": 11309700000}]}}
    for tag, waarde in (("InterestIncomeExpenseNet", 60), ("NoninterestIncome", 40)):
        feiten[tag]["units"]["EUR"] = [{**later, "start": "2025-01-01", "val": waarde}]
    for standen in ([], [{**later, "val": 80}]):
        feiten[totaal]["units"]["EUR"] = standen
        rij = laatste_jaar()
        assert rij["inkomsten"] == "100" and rij["kosten"] == "69727000000" and "ratio" not in rij
        assert rij["perioden"]["kosten"]["valuta"] == "USD" and rij["perioden"]["inkomsten"]["valuta"] == "EUR"

    # Een kostenherhaling maakt de EUR-opening geen bron voor het USD-rendement.
    feiten[totaal]["units"]["EUR"].append({**later, "end": slot["end"], "val": 80})
    kosten = feiten["NoninterestExpense"]["units"]["USD"]
    zonder = laatste_jaar()
    kosten.append({**later, "start": "2025-01-01", "val": 69727000000})
    for rij in (zonder, laatste_jaar()):
        assert rij["begin"]["referentie"] == "2024" and rij["omloopbasis"]["begin"]["referentie"] == "later"
        assert Decimal(rij["kapitaal"]["omloop"]["waarde"]) == 125
        assert Decimal(rij["kapitaal"]["rendement"]["waarde"]) == 10

    feiten[totaal]["units"]["USD"].append({**opening, "accn": "betwist", "form": "10-K/A", "filed": "2026-04-01"})
    maten = laatste_jaar()["kapitaal"]
    assert "SEC-verslag van 2026-04-01" in maten["rendement"]["reden"] and Decimal(maten["omloop"]["waarde"]) == 125
    feiten[totaal]["units"]["USD"].pop()
    kosten.pop()
    del feiten[totaal]["units"]["EUR"]
    feiten["NoninterestExpense"]["units"]["EUR"] = [{**later, "start": "2025-01-01", "val": 60}]
    rij = laatste_jaar()
    assert rij["valuta"] == "USD" and rij["afwijkende_perioden"]["ratio"]["valuta"] == "EUR"
    assert Decimal(rij["ratio"]) == 60 and Decimal(rij["kapitaal"]["rendement"]["waarde"]) == 10
    assert all("reden" in rij["kapitaal"][k] for k in ("omloop", "marge"))

    # Alleen de vergelijkende inkomsten verbinden het vorige slot aan het huidige resultaat.
    rente = feiten["InterestIncomeExpenseNet"]["units"]["USD"]
    vergelijkend = rente.pop(3)
    assert "reden" in laatste_jaar()["kapitaal"]["rendement"]
    rente.insert(3, vergelijkend)

    feiten[totaal]["units"]["USD"][0] = {**eind, "end": slot["end"]}
    feiten[totaal]["units"]["EUR"] = [{**later, "end": dag, "val": 80} for dag in (slot["end"], eind["end"])]
    maten = laatste_jaar()["kapitaal"]
    assert Decimal(maten["omloop"]["waarde"]) == 125 and Decimal(maten["rendement"]["waarde"]) == 10
    assert "reden" in maten["marge"]

    # Een losse activacorrectie bevestigt het vervangen groepstotaal niet opnieuw.
    herzien = {"form": "10-K/A", "accn": "herzien", "filed": "2026-04-01"}
    feiten[winst]["units"]["USD"].append({**feiten[winst]["units"]["USD"][0], **herzien})
    feiten[totaal]["units"]["USD"].append({**feiten[totaal]["units"]["USD"][0], **herzien})
    for tag, bedrag in (("StockholdersEquity", 120), ("Assets", 200), ("Liabilities", 80)):
        feiten[tag] = {"units": {"USD": [{**eind, **herzien, "val": bedrag * 10**9}]}}
    assert f'{Decimal(laatste_jaar()["kapitaal"]["rendement"]["waarde"]):.2f}' == "9.70"
    feiten["Assets"]["units"]["USD"].append(
        {**eind, "form": "10-K/A", "accn": "los", "filed": "2026-05-01", "val": 201 * 10**9})
    maten = laatste_jaar()["kapitaal"]
    assert "SEC-verslag van 2026-05-01" in maten["rendement"]["reden"] and Decimal(maten["omloop"]["waarde"]) == 125

    # Een losse winstpost herziet de eerder gerapporteerde kosten en inkomsten niet.
    sec = json.loads(bank_of_america())
    feiten = sec["facts"]["us-gaap"]
    for feit in feiten.values():
        vergelijkingsjaar = feit["units"]["USD"].pop(3)
    feiten["ProfitLoss"] = {"units": {"USD": [{**vergelijkingsjaar, "val": 1}]}}
    reeks = uit_levering(json.dumps(sec).encode())
    jaar = analyseer(reeks)["jaren"][3]
    assert jaar["jaar"] == 2024 and jaar["referentie"] == "2024"
    assert Decimal(jaar["ratio"]) == Decimal(66812) / (56060 + 45827) * 100


def test_berekenbaarheid_volgt_uit_de_invoer_van_het_model():
    reeks = {"model": "bank", "reden": None, "jaren": [
        {"jaar": 2023, "inkomsten": None, "kosten": "5"},
        {"jaar": 2024, "inkomsten": "10", "kosten": None},
        {"jaar": 2025, "inkomsten": "10", "kosten": "0"},
    ]}
    zonder_inkomsten, zonder_kosten, nul = analyseer(reeks)["jaren"]
    assert "inkomsten" in zonder_inkomsten["reden"] and "ratio" not in zonder_inkomsten
    assert "kosten" in zonder_kosten["reden"] and "ratio" not in zonder_kosten
    assert Decimal(nul["ratio"]) == 0
    assert analyseer({**reeks, "model": "onbekend"})["reden"]


def test_twee_balansdata_per_verslag_volstaan_voor_de_jaarvergelijking():
    def jaar(n, begin, eind):
        return dict(jaar=n, valuta="EUR", start=f"{n}-01-01", datum=f"{n}-12-31", omzet="150", resultaat="12",
                    begin=dict(datum=f"{n-1}-12-31", activa="150", kortlopend="50"),
                    eind=dict(datum=f"{n}-12-31", activa="150", kortlopend="50"),
                    bronnen=dict(begin=begin, eind=eind, resultaat=eind, omzet=eind))

    oud = jaar(2024, ["a"], ["a", "b"])
    nieuw = jaar(2025, ["a", "b"], ["b"])

    def cijfers():
        return analyseer(dict(model="onderneming", reden=None, jaren=[oud, nieuw]))["jaren"][-1]["kapitaal"]

    maten = cijfers()
    assert all("waarde" in maten[k] and "breuk" not in maten[k] for k in ("rendement", "omloop"))
    nieuw["opgaven"] = [dict(nieuw, referentie="b")]
    nieuw["bronnen"]["omzet"] = ["c"]
    nieuw["omzet"] = "190"
    assert "herziening" in cijfers()["omloop"]["breuk"]["uitleg"]
    nieuw["begin"]["datum"] = "2024-12-30"
    assert "openingsbalans" in cijfers()["rendement"]["breuk"]["uitleg"]


def test_roce_uit_xbrl_zonder_schuld_of_kas():
    nu = datetime(2027, 3, 1, tzinfo=UTC)
    verslag = {"form": "10-K", "accn": "jaar", "fy": 2025, "fp": "FY", "filed": "2026-02-01", "end": "2025-12-31"}
    jaar = {**verslag, "start": "2025-01-01"}
    opening = {**verslag, "end": "2024-12-31"}
    feiten = {
        "OperatingIncomeLoss": [{**jaar, "val": 12}],
        "Revenues": [{**jaar, "val": 150}],
        "Assets": [{**opening, "val": 140}, {**verslag, "val": 170}],
        "LiabilitiesCurrent": [{**opening, "val": 50}, {**verslag, "val": 60}],
    }

    def uitkomst(groep, bewijs=True):
        bron = {"General": {"GicGroup": groep, "CIK": 123}}
        posten = {k: {"units": {"USD": v}} for k, v in feiten.items()}
        sec = {"cik": 123, "facts": {"us-gaap": posten}}
        bestanden = {"EODHD": Bronbestand(nu, json.dumps(bron).encode()),
                     "SEC": Bronbestand(nu, json.dumps(sec).encode())}
        for r in feiten["OperatingIncomeLoss"] if bewijs else ():
            nummer = r["accn"]
            rol = "R4"
            # De segmentas maakt de rol een staat per segment; de rolnaam telt niet.
            segment = ('<loc x:label="s" x:href="http://fasb.org/us-gaap/2025#us-gaap_StatementBusinessSegmentsAxis"/>'
                       '<presentationArc x:from="a" x:to="s"/>') if nummer == "segment" else ""
            extra = "".join(f'<g:{k} contextRef="c" unitRef="u" decimals="0">{feiten[k][0]["val"]}</g:{k}>'
                            for k in ("Revenues", "CostOfRevenue", "GrossProfit", "SalesRevenueNet") if k in feiten)
            bestanden[nummer + "_htm.xml"] = Bronbestand(nu, f"""
                <xbrl xmlns="http://www.xbrl.org/2003/instance" xmlns:g="http://fasb.org/us-gaap/2025"
                      xmlns:i="http://www.xbrl.org/2003/iso4217">
                  <context id="c"><entity><identifier>123</identifier></entity>
                    <period><startDate>{r['start']}</startDate><endDate>{r['end']}</endDate></period></context>
                  <unit id="u"><measure>i:USD</measure></unit>
                  {extra}
                  <g:OperatingIncomeLoss contextRef="c" unitRef="u" decimals="0">{r['val']}</g:OperatingIncomeLoss>
                </xbrl>""".encode())
            bestanden[nummer + (".xsd" if nummer == "schema" else "_pre.xml")] = Bronbestand(nu, f"""
                <presentationLink xmlns="http://www.xbrl.org/2003/linkbase"
                                  xmlns:x="http://www.w3.org/1999/xlink" x:role="{rol}">
                  <loc x:label="a" x:href="http://fasb.org/us-gaap/2025#us-gaap_IncomeStatementAbstract"/>
                  <loc x:label="b" x:href="http://fasb.org/us-gaap/2025#us-gaap_OperatingIncomeLoss"/>
                  <presentationArc x:from="a" x:to="b"/>{segment}
                </presentationLink>""".encode())
        reeks = normaliseer(bestanden)
        return analyseer(json.loads(json.dumps(reeks)))

    zonder = uitkomst("Capital Goods", bewijs=False)["jaren"][0]
    assert zonder["resultaat"] is None and "marge" not in zonder and "reden" in zonder["kapitaal"]["rendement"]
    assert Decimal(zonder["kapitaal"]["omloop"]["waarde"]) == 150
    assert not uitkomst("Financial Services")["jaren"]
    maten = uitkomst("Capital Goods")["jaren"][0]["kapitaal"]
    assert [Decimal(maten[k]["waarde"]) for k in ("rendement", "marge", "omloop")] == [12, 8, 150]
    # Bij een onvolledige of strijdige uitsplitsing blijft de marge bruikbaar.
    feiten["CostOfRevenue"] = [{**jaar, "val": 100}]
    assert uitkomst("Capital Goods")["jaren"][0]["verdeling"] is None
    feiten["GrossProfit"] = [{**jaar, "val": 50}]
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert (rij["kostprijs"], rij["brutowinst"]) == ("100", "50") and rij["verdeling"]
    feiten["GrossProfit"][0]["val"] = 52
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert rij["verdeling"] is None and rij["kapitaal"] == maten
    del feiten["GrossProfit"], feiten["CostOfRevenue"]
    # Een herhaling van uitsluitend het resultaat laat de onderbouwde omzet en balans staan.
    origineel = feiten
    feiten = {tag: list(regels) for tag, regels in origineel.items()}
    feiten["OperatingIncomeLoss"].append({**jaar, "accn": "herhaling", "filed": "2026-02-15", "val": 12})
    assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == maten
    # Een latere bevestiging van de gewijzigde post neemt de losse afwijking weg.
    correctie = {**verslag, "form": "10-K/A", "accn": "los", "filed": "2026-03-01"}
    feiten["Assets"].append({**correctie, "val": 171})
    assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["omloop"]
    for tag in ("Assets", "LiabilitiesCurrent"):
        feiten[tag].append({**origineel[tag][-1], "form": "10-K/A", "accn": "hersteld", "filed": "2026-03-02"})
        assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == maten
    # Ook als het tussenliggende slot volledig was, kan de oorspronkelijke stand weer aansluiten.
    feiten["LiabilitiesCurrent"][-1] = {**correctie, "val": 60}
    assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == maten

    # Twee verschillende omzetbegrippen kunnen ongewijzigd zijn. De omzet blijft onzeker.
    feiten = {tag: list(regels) for tag, regels in origineel.items()}
    feiten["SalesRevenueNet"] = [{**jaar, "val": 145}]
    for tag in ("OperatingIncomeLoss", "Revenues", "SalesRevenueNet"):
        feiten[tag].append({**feiten[tag][0], "accn": "schema", "filed": "2026-03-01"})
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert rij["resultaat"] == "12" and Decimal(rij["kapitaal"]["rendement"]["waarde"]) == 12
    assert "marge" not in rij and "reden" in rij["kapitaal"]["omloop"]
    feiten["SalesRevenueNet"][-1]["val"] = 144
    assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["rendement"]

    # Een latere bevestiging van resultaat en balansen dekt geen losse omzetcorrectie.
    feiten = {tag: list(regels) for tag, regels in origineel.items()}
    feiten["OperatingIncomeLoss"].append({**jaar, "accn": "segment", "filed": "2026-03-01", "val": 30})
    assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == maten
    feiten["Revenues"].append({**jaar, "form": "10-K/A", "accn": "segment", "filed": "2026-03-01", "val": 180})
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert (rij["resultaat"], rij["omzet"]) == ("12", "180") and "marge" not in rij
    for tag in ("OperatingIncomeLoss", "Assets", "LiabilitiesCurrent"):
        feiten[tag].extend({**r, "accn": "bevestiging", "filed": "2026-03-02"} for r in origineel[tag])
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert "marge" not in rij and "Geen publicatie" in rij["reden"]
    assert rij["omzet"] == "180" and "reden" in rij["kapitaal"]["omloop"]
    assert Decimal(rij["kapitaal"]["rendement"]["waarde"]) == 12

    # Het dossiernummer geeft geen uitsluitsel tussen twee correcties op dezelfde dag.
    feiten = {tag: list(regels) for tag, regels in origineel.items()}
    for dossier, winst in [("0000000123-26-000005", 12), ("0000000456-26-000006", 15)]:
        for tag, regels in origineel.items():
            feiten[tag].extend({**r, "accn": dossier, "filed": "2026-03-01", "form": "10-K/A"} for r in regels)
        feiten["OperatingIncomeLoss"][-1]["val"] = winst
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert rij["resultaat"] is None and "marge" not in rij and "reden" in rij["kapitaal"]["rendement"]
    assert Decimal(rij["kapitaal"]["omloop"]["waarde"]) == 150
    feiten["Revenues"][-1]["val"] = 180
    rij = uitkomst("Capital Goods")["jaren"][0]
    # De marge verwijst kort naar de open invoer; de technische reden staat in de herkomst.
    assert rij["reden"] == "Bedrijfsresultaat niet vast te stellen. Netto-omzet niet vast te stellen"
    technisch = " ".join(rij["herkomst"][veld]["reden"] for veld in ("omzet", "resultaat"))
    assert all(tekst in technisch for tekst in ("omzet", "resultaat", "2 versies van het SEC-verslag van 2026-03-01"))
    assert "0000000123-26-000005" not in technisch

    # Bij twee volledige standen beslist alleen de latere bevestiging van de betwiste post.
    feiten["Revenues"][-1]["val"] = 150
    feiten["OperatingIncomeLoss"][-1]["val"] = 12
    feiten["Assets"][-1]["val"] = 171
    assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["omloop"]
    feiten["Assets"].append({**correctie, "filed": "2026-03-02", "val": 170})
    assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == maten

    feiten = origineel
    feiten["LiabilitiesCurrent"].pop(0)
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert Decimal(rij["marge"]) == 8 and "reden" in rij["kapitaal"]["rendement"]

    # Een omzetherziening vervangt de omzet, zonder de bevestigde balans te verliezen.
    feiten["LiabilitiesCurrent"].insert(0, {**opening, "val": 50})
    for regels in feiten.values():
        regels.append({**regels[-1], "accn": "later", "filed": "2026-02-20"})
    feiten["Revenues"][-1]["val"] = 160
    rij = uitkomst("Capital Goods")["jaren"][0]
    assert rij["omzet"] == "160" and rij["referentie"] == "later"
    assert rij["begin"]["referentie"] == "jaar" and rij["eind"]["referentie"] == "later"
    assert Decimal(rij["kapitaal"]["rendement"]["waarde"]) == 12
    assert Decimal(rij["kapitaal"]["omloop"]["waarde"]) == 160
    feiten["Revenues"].append({**jaar, "accn": "herhaling", "filed": "2026-03-01", "val": 160})
    assert uitkomst("Capital Goods")["jaren"][0]["kapitaal"] == rij["kapitaal"]
    feiten["Revenues"].pop()
    for post in ("Assets", "OperatingIncomeLoss"):
        feiten[post][-1]["val"] += 1
        assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["rendement"]
        feiten[post][-1]["val"] -= 1

    # Een herzien slot zonder eigen opening sluit aan via hetzelfde vorige jaar.
    basis = feiten
    feiten = {tag: list(regels) for tag, regels in basis.items()}
    feiten["Revenues"][-1] = {**feiten["Revenues"][-1], "val": 150}
    feiten["Assets"][-1] = {**feiten["Assets"][-1], "val": 172}
    vorig = dict(start="2024-01-01", end="2024-12-31", val=130)
    feiten["Revenues"].extend([{**r, **vorig} for r in feiten["Revenues"]])
    rij = uitkomst("Capital Goods")["jaren"][-1]
    assert rij["bronnen"]["begin"] == ["jaar"] and rij["bronnen"]["eind"] == ["later"]
    assert rij["kapitaal"]["gemiddeld"] == "101"
    assert all("waarde" in rij["kapitaal"][k] for k in ("rendement", "omloop"))
    feiten["Revenues"][-1]["val"] = 135
    assert "reden" in uitkomst("Capital Goods")["jaren"][-1]["kapitaal"]["rendement"]
    feiten["Revenues"][-1]["val"] = 130
    feiten["Assets"].append({**feiten["Assets"][-1], "end": opening["end"], "val": 140})
    assert "reden" in uitkomst("Capital Goods")["jaren"][-1]["kapitaal"]["omloop"]

    # De oude standen onderbouwen de herhaalde omzet, maar niet het nieuwe resultaat.
    feiten = basis
    feiten["OperatingIncomeLoss"].pop(0)
    feiten["Revenues"][-1]["val"] = 150
    feiten["Assets"].pop()
    feiten["LiabilitiesCurrent"].pop()
    maten = uitkomst("Capital Goods")["jaren"][0]["kapitaal"]
    assert Decimal(maten["omloop"]["waarde"]) == 150 and Decimal(maten["marge"]["waarde"]) == 8
    assert "reden" in maten["rendement"]

    feiten["Assets"].append({**verslag, "form": "10-K/A", "accn": "correctie", "filed": "2026-02-15",
                              "fy": 2025, "fp": "FY", "val": 171})
    assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["omloop"]
    # Het verslagjaar van de indiening beperkt de stand niet tot de volgende opening.
    feiten["Assets"][-1].update(fy=2026, filed="2027-03-01")
    assert "reden" in uitkomst("Capital Goods")["jaren"][0]["kapitaal"]["omloop"]


def test_esef_details_vergt_een_volledige_winststaat_en_rekenketen():
    from aimm.normalisatie.ondernemingen.bedrijfsresultaat import _bedrijfsresultaat

    bedrijf, winst = "ifrs-full:ProfitLossFromOperatingActivities", "ifrs-full:ProfitLoss"
    feiten = {bedrijf: (12, 0), winst: (12, 0)}
    # Onder de algemene winstkop moet de rekenketen de hele winststaat dragen; de rolnaam telt niet.
    kop = "ifrs-full:ProfitLossAbstract"
    pre = {kop: [(bedrijf, 1, None), (winst, 2, None)]}
    cal = {winst: {bedrijf: 1}}
    assert _bedrijfsresultaat({}, feiten, {"StatementDetails": (pre, cal)}).bedrag == 12
    # De segmentas, niet de rolnaam, maakt de staat een uitsplitsing per segment.
    segment = {kop: [*pre[kop], ("ifrs-full:SegmentsAxis", 3, None)]}
    assert _bedrijfsresultaat({}, feiten, {"StatementDetails": (segment, cal)}).bedrag is None
    assert _bedrijfsresultaat({}, feiten, {"StatementDetails": (pre, {})}).bedrag is None
    feiten[winst] = (9, 0)
    assert _bedrijfsresultaat({}, feiten, {"StatementDetails": (pre, cal)}).bedrag is None


def test_afstoting_bij_voortgezette_omzet_ook_zonder_resultaat():
    from aimm.normalisatie.ondernemingen.voortgezet import toets_afstoting
    from aimm.normalisatie.xbrl import Publicatie

    periode = ("2022-01-01", "2022-12-31", "EUR")
    rij = dict(start=periode[0], datum=periode[1], valuta="EUR", bronnen={"begin": ["a"], "omzet": ["b"]})
    feiten = {"ifrs-full:ProfitLossFromDiscontinuedOperations": (9, 0)}
    publicatie = Publicatie(periode[1], "2023-02-01", "b", None)
    opgaven = {(publicatie, periode): ({}, {}, feiten)}
    # De verankering, niet de naam, maakt de eigen post een herrubricering van omrekeningsverschillen.
    eigen = "ext:Herrubricering"
    ankers = {publicatie: {("ifrs-full:ReclassificationAdjustmentsOnExchangeDifferencesOnTranslationNetOfTax", eigen)}}
    toets_afstoting(rij, opgaven, ankers)
    assert "balansbeperking" not in rij
    feiten[eigen] = (3, 0)
    toets_afstoting(rij, opgaven, ankers)
    assert "balansbeperking" not in rij
    feiten["ifrs-full:IncreaseDecreaseInCashAndCashEquivalentsDiscontinuedOperations"] = (7, 0)
    toets_afstoting(rij, opgaven, {})
    assert "balansbeperking" not in rij
    toets_afstoting(rij, opgaven, ankers)
    assert "beëindigde" in rij["balansbeperking"]


def test_toelichting_met_omzet_en_winst_bewijst_geen_groepsresultaat():
    from aimm.normalisatie.ondernemingen.bedrijfsresultaat import _bedrijfsresultaat

    omzet, lasten = "ifrs-full:Revenue", "ifrs-full:OperatingExpense"
    resultaat = "ifrs-full:ProfitLossFromOperatingActivities"
    feiten = {omzet: (150, 0), lasten: (138, 0), resultaat: (12, 0), "ifrs-full:ProfitLoss": (9, 0)}
    presentatie = {"Abstract": [(t, i, None) for i, t in enumerate(feiten)]}
    berekening = {resultaat: {omzet: 1, lasten: -1}}
    staten = {}
    for rol in ("NotesOnBusinessCombinations", "SummaryOfProFormaIncomeStatements", "210000-IncomeStatementSummary"):
        staten[rol] = presentatie, berekening
        assert _bedrijfsresultaat({}, feiten, staten).bedrag is None
    kop = "ifrs-full:IncomeStatementAbstract"
    segment = "ifrs-full:DisclosureOfOperatingSegmentsAbstract"
    noord, zuid, segmentkosten = "ext:NorthProfit", "ext:SouthProfit", "ext:Costs"
    voor, rente = "ifrs-full:ProfitLossBeforeTax", "ifrs-full:InterestExpense"
    takken = {kop: [(omzet, 1, None), ("ifrs-full:ProfitLoss", 3, None)],
              segment: [(noord, 1, None), (zuid, 2, None), (segmentkosten, 3, None),
                        (resultaat, 4, None), (rente, 5, None), (voor, 6, None)]}
    segmentfeiten = feiten | {noord: (20, 0), zuid: (10, 0), segmentkosten: (120, 0),
                              resultaat: (30, 0), rente: (5, 0), voor: (25, 0)}
    for rol in ("210000", "210000-ConsolidatedStatementOfProfitOrLoss"):
        for som in ({}, {resultaat: {noord: 1, zuid: 1}}, {resultaat: {omzet: 1, segmentkosten: -1}},
                    {voor: {resultaat: 1, rente: -1}}):
            # Zonder segmentas blijft het een gemeld, maar onbevestigd resultaat.
            beslissing = _bedrijfsresultaat({}, segmentfeiten, {rol: (takken, som)})
            assert beslissing.bedrag is None
        # De som sluit, maar alleen de segmenttoelichting presenteert het totaal.
        alleen_segment = {kop: takken[kop], segment: [(resultaat, 1, None)]}
        for kosten, som in (
            (115, {resultaat: {omzet: 1, lasten: -1, rente: -1}}),
            (120, berekening | {lasten: {segmentkosten: 1, rente: 1}}),
        ):
            posten = segmentfeiten | {lasten: (kosten, 0), segmentkosten: (115, 0)}
            beslissing = _bedrijfsresultaat({}, posten, {rol: (alleen_segment, som)})
            assert beslissing.bedrag is None
        beslissing = _bedrijfsresultaat({}, feiten, {rol: (takken, berekening)})
        assert beslissing.bedrag == 12 and beslissing.onderbouwing["status"] == "gerapporteerd"
        groep = takken | {kop: presentatie["Abstract"]}
        beslissing = _bedrijfsresultaat({}, feiten, {rol: (groep, {})})
        assert beslissing.bedrag == 12 and beslissing.onderbouwing["status"] == "gerapporteerd"

    # De standaardkop maakt de rol de winst-en-verliesrekening van de groep, niet de rolnaam.
    groepsstaat = {kop: presentatie["Abstract"]}
    kosten, overig = "ifrs-full:FinanceCosts", "ext:OtherFinanceCosts"
    feiten.update({kosten: (5, 0), rente: (3, 0), overig: (2, 0)})
    financiering = {kosten: {rente: 1, overig: 1}}
    for bewijs in ((groepsstaat, {}), (groepsstaat, berekening), ({}, berekening | financiering)):
        beslissing = _bedrijfsresultaat({}, feiten, staten | {"R2": bewijs})
        keuze = beslissing.onderbouwing
        assert beslissing.bedrag == 12 and keuze["status"] == "gerapporteerd" and keuze["rol"] == "R2"


def test_gerapporteerd_resultaat_met_uitgesplitste_lasten_zonder_presentatie():
    from aimm.normalisatie.ondernemingen.bedrijfsresultaat import _bedrijfsresultaat

    omzet, kostprijs = "us-gaap:Revenues", "us-gaap:CostOfRevenue"
    beheer, winst = "us-gaap:SellingGeneralAndAdministrativeExpense", "us-gaap:OperatingIncomeLoss"
    feiten = {omzet: (150, 0), kostprijs: (100, 0), beheer: (38, 0), winst: (12, 0)}
    staat = {winst: {omzet: 1, kostprijs: -1, beheer: -1}}
    beslissing = _bedrijfsresultaat({}, feiten, {"ConsolidatedStatementsOfIncome": ({}, staat)})
    assert beslissing.bedrag == 12 and beslissing.onderbouwing["status"] == "gerapporteerd"


def test_afleiding_vereist_gelijktijdige_aansluiting_van_subtotalen():
    from aimm.normalisatie.ondernemingen.bedrijfsresultaat import _bedrijfsresultaat, _ROUTE

    bruto, lasten, voor, overig = _ROUTE
    regels = [bruto, "a", "b", "A", "c", "d", "B", lasten, overig, voor]
    kop = "us-gaap:IncomeStatementAbstract"
    presentatie = {kop: [(tag, i, None) for i, tag in enumerate(regels)]
                   + [("Nettowinst", 10, "standaard"), ("Nettowinst", 14, "totaal")]}
    staat = {voor: {bruto: 1, lasten: -1, overig: 1}, lasten: {"A": 1, "B": 1},
             "A": {"a": 1, "b": 1}, "B": {"c": 1, "d": 1}}

    def resultaat(a, c, winst):
        bedragen = [100, a, 20, 51, c, 5, 10, 60, -10, winst]
        feiten = {t: (Decimal(v), Decimal("0.5")) for t, v in zip(regels, bedragen)}
        feiten["ext:InterestAndOtherIncome"] = (2, 0)
        segment = [("us-gaap:StatementBusinessSegmentsAxis", 1, None), ("ext:InterestAndOtherIncome", 2, None)]
        return _bedrijfsresultaat({}, feiten, {
            "R4": (presentatie, staat),
            "R9": ({kop: segment}, {}),
        }).bedrag

    # Afzonderlijk passen alle sommen, maar de details vereisen minstens 61 bij maximaal 60,5 lasten.
    assert resultaat(32, 6, 30) is None
    assert resultaat(31, 5, 30) == 40
    assert resultaat(31, 5, 32) is None
    presentatie[kop].append(("a", 15, "ander label"))
    assert resultaat(31, 5, 30) == 40
    presentatie[kop][-1] = ("a", -1, "ander label")
    assert resultaat(31, 5, 30) == 40
    presentatie[kop][-1] = ("a", 1.5, "ander label")
    assert resultaat(31, 5, 30) is None


def test_kastotalen_volgen_het_laatste_vergelijkbare_paar():
    def jaar(n, valuta="EUR", basis="Hele groep", rente="1"):
        bedragen = dict(groepswinst="10", operationeel="20", investeringen="4", leases="2")
        if rente is not None:
            bedragen["rente"] = rente
        return dict(jaar=n, valuta=valuta, kas=dict(valuta=valuta, basis=basis, winstbasis=basis, bedragen=bedragen))

    reeks = [jaar(2020), jaar(2021, "USD"), jaar(2022, basis="Voortgezette activiteiten"),
             jaar(2023), jaar(2024), jaar(2025, "USD", rente=None)]
    analyse = analyseer(dict(model="onderneming", reden=None, jaren=reeks))
    perioden = analyse["winstkwaliteit"]["perioden"]
    assert perioden["5"]["jaren"] == [2025, 2021] and perioden["5"]["valuta"] == "USD"
    assert perioden["5"]["totalen"] == {"groepswinst": "20", "na_investeringen": "32"}
    aanvullend = perioden["5"]["aanvullend"]
    assert aanvullend["jaren"] == [2024, 2023] and aanvullend["valuta"] == "EUR"
    assert aanvullend["totalen"] == {"groepswinst": "20", "vrij": "26"}
    assert perioden["10"]["aanvullend"]["totalen"] == {"groepswinst": "30", "vrij": "39"}
    laatste = analyse["jaren"][-1]["kas"]["bedragen"]
    assert laatste["na_leases"] == "14" and "vrij" not in laatste


def test_us_nettowinst_vereist_beide_aansluitingen_en_geen_afwijkend_minderheidsbelang():
    from aimm.normalisatie.ondernemingen.kasstroom import kasopgave
    from aimm.normalisatie.xbrl import Publicatie

    netto, kas = "us-gaap:NetIncomeLoss", "us-gaap:NetCashProvidedByUsedInOperatingActivities"
    voor = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
    belasting = "us-gaap:IncomeTaxExpenseBenefit"
    bedragen = {voor: 12, belasting: 2, netto: 10, kas: 10}
    staten = {"resultaat": ({"us-gaap:IncomeStatementAbstract": [(netto, 1, None)]}, {netto: {voor: 1, belasting: -1}}),
              "kas": ({"us-gaap:StatementOfCashFlowsAbstract": [(kas, 1, None)]}, {kas: {netto: 1}})}
    bron = Publicatie(None, "2026-02-01", "jaar", "2026-02-01"), ("2025-01-01", "2025-12-31", "USD")

    def winst():
        posten = {t: {v} for t, v in bedragen.items()}
        feiten = {t: (v, 0) for t, v in bedragen.items()}
        return kasopgave({bron: (posten, staten, feiten)})["bedragen"].get("groepswinst")

    assert winst() == "10"
    for tag in (kas, belasting):
        bedragen[tag] += 1
        assert winst() is None
        bedragen[tag] -= 1
    bedragen["us-gaap:NetIncomeLossAttributableToNoncontrollingInterest"] = 1
    assert winst() is None
    bedragen["us-gaap:ProfitLoss"] = 11
    assert winst() == "11"


def test_kasopgave_met_afzonderlijke_investering_en_winstbron():
    from aimm.normalisatie.ondernemingen.kasstroom import kasopgave
    from aimm.normalisatie.xbrl import Publicatie

    periode = ("2024-12-30", "2025-12-28", "EUR")
    kas = Publicatie(periode[1], "2026-02-01", "kas", "2026-02-01")
    winst = Publicatie(periode[1], "2026-03-01", "winst", "2026-03-01")
    materieel = "ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
    immaterieel = "ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
    totaal = "ifrs-full:CashFlowsFromUsedInInvestingActivities"
    lease = "ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
    rente = "ifrs-full:InterestPaidClassifiedAsFinancingActivities"
    financiering = "ifrs-full:CashFlowsFromUsedInFinancingActivities"

    def bereken(post, ankers=(), apart=False):
        bedragen = {materieel: {2200}, post: {364}, totaal: {-2564}, lease: {1944}, rente: {261},
                    financiering: {-2205}, "ifrs-full:CashFlowsFromUsedInOperatingActivities": {6989}}
        staat = {totaal: {materieel: -1, post: -1}, financiering: {lease: -1, rente: -1}}
        opties = {(kas, periode): (bedragen, {"staat": ({}, staat)}, {})}
        if apart:
            opties[winst, periode] = ({"ifrs-full:ProfitLoss": {2264}}, {}, {})
        else:
            bedragen["ifrs-full:ProfitLoss"] = {2264}
        rij = kasopgave(opties, {kas: ankers})
        analyse = analyseer(dict(model="onderneming", reden=None, jaren=[dict(jaar=2025, kas=rij)]))
        return analyse["jaren"][0]["kas"]

    software = "ext:PaymentsForCapitalisedSoftwareDevelopment"
    # Een eigen post telt via de verankering, nooit op naam.
    assert "vrij" not in bereken(software)["bedragen"]
    anker = {(immaterieel, software)}
    rij = bereken(software, anker)
    assert rij["bedragen"]["vrij"] == "2220" and not rij["reden"]
    rij = bereken(software, anker, apart=True)
    assert rij["bedragen"]["groepswinst"] == "2264" and rij["bedragen"]["operationeel"] == "6989"
    assert rij["winstbron"]["referentie"] == "winst" and rij["referentie"] == "kas"
    assert "verschil" not in rij["bedragen"] and rij["afwijking"]
    assert bereken("ext:Post", {(immaterieel, "ext:Post")})["bedragen"]["vrij"] == "2220"
    onzeker = bereken("ext:Post")
    assert "vrij" not in onzeker["bedragen"] and "investeringen" in onzeker["ontbreekt"]


def _esef_kas(posten, relaties=(), winst=None, verslag=None, tweede_staat=None, ankers=()):
    """Eén kasopgave en eventueel een vergelijkend winstcijfer in een later verslag.

    `ankers` zijn paren (breder, smaller) voor de ESEF-verankering in elk pakket.
    """
    from io import BytesIO
    from zipfile import ZipFile

    nu = datetime(2027, 4, 1, tzinfo=UTC)
    lei = "12345678901234567890"
    ifrs = "https://xbrl.ifrs.org/taxonomy/2024-03-27/ifrs-full"
    namen = {"lei": "http://standards.iso.org/iso/17442", "munt": "http://www.xbrl.org/2003/iso4217",
             "ifrs-full": ifrs, "ext": "https://example.org/ext"}

    def bron(data):
        return Bronbestand(nu, json.dumps(data).encode())

    bestanden = {"EODHD": bron({"General": {"GicGroup": "Capital Goods"}}),
                 "GLEIF": bron({"data": [{"id": lei, "attributes": {"lei": lei}}]})}
    register = []
    for ref, jaar, bedragen in (("kas", 2025, posten), ("winst", 2026, winst)):
        if not bedragen:
            continue
        pad = f"/{lei}/{ref}.json"
        register.append(dict(attributes=dict(fxo_id=ref, period_end=f"{jaar}-12-31", published=f"{jaar+1}-03-01",
                                             json_url=pad, package_url=ref)))
        feiten = {tag: dict(value=str(v), dimensions=dict(concept=tag, unit="munt:EUR", entity="lei:" + lei,
                                                         period="2025-01-01T00:00:00/2026-01-01T00:00:00"))
                  for tag, v in bedragen.items()}
        bestanden[pad] = bron(dict(documentInfo=dict(namespaces=namen), facts=feiten))
    if tweede_staat is not None:
        register[-1]["attributes"].update(published=None, date_added="2027-03-01")
    bestanden["ESEF-register"] = bron(dict(data=register))
    for ref, relaties in (("kas", relaties), ("winst", tweede_staat)):
        if not relaties:
            continue
        pakket = BytesIO()
        with ZipFile(pakket, "w") as z:
            if verslag:
                z.writestr("verslag.xhtml", verslag)
            tags = {t for a, b, _ in relaties for t in (a, b)} | {t for paar in ankers for t in paar}
            eigen = "".join(f'<element id="ext_{t[4:]}" name="{t[4:]}"/>'
                            for t in tags | posten.keys() if t.startswith("ext:"))
            z.writestr("ext.xsd", f'<schema xmlns="http://www.w3.org/2001/XMLSchema" targetNamespace="{namen["ext"]}">{eigen}</schema>')
            regels = [f'<loc x:label="{t}" x:href="{ifrs if t.startswith("ifrs-full:") else "ext.xsd"}#{t.replace(":", "_")}"/>'
                      for t in tags]
            regels.extend(f'<calculationArc x:from="{a}" x:to="{b}" weight="{w}"/>' for a, b, w in relaties)
            z.writestr("cal.xml", '<calculationLink xmlns="http://www.xbrl.org/2003/linkbase" '
                       'xmlns:x="http://www.w3.org/1999/xlink" x:role="CashFlows">' + "".join(regels) + '</calculationLink>')
            if ankers:
                bogen = "".join(f'<definitionArc x:arcrole="http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower" '
                                f'x:from="{a}" x:to="{b}"/>' for a, b in ankers)
                z.writestr("def.xml", '<definitionLink xmlns="http://www.xbrl.org/2003/linkbase" '
                           'xmlns:x="http://www.w3.org/1999/xlink" x:role="Ankers">'
                           + "".join(r for r in regels if "<loc" in r) + bogen + '</definitionLink>')
        bestanden[ref] = Bronbestand(nu, pakket.getvalue())
    return analyseer(normaliseer(bestanden))


def test_kapitaaluitgaven_zonder_financiele_beleggingen():
    saldo = "ifrs-full:CashFlowsFromUsedInInvestingActivities"
    totaal = "ext:CashCapitalExpenditures"
    activa = "ifrs-full:PurchaseOfOtherLongtermAssetsClassifiedAsInvestingActivities"
    effecten = "ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities"
    posten = {"ifrs-full:CashFlowsFromUsedInOperatingActivities": 100, saldo: -35, totaal: 35,
              activa: 30, effecten: 5}
    relaties = [(saldo, totaal, -1), (totaal, activa, 1), (totaal, effecten, 1)]

    def kas():
        return _esef_kas(posten, relaties)["jaren"][0]["kas"]

    assert kas()["bronnen"]["investeringen"] == {activa: "30"}
    assert kas()["bedragen"]["na_investeringen"] == "70"
    posten[effecten] = 4
    assert "investeringen" not in kas()["bedragen"]
    # Een kloppend saldo en de naam van een eigen begrip alleen bewijzen de inhoud niet.
    relaties = [(saldo, totaal, -1)]
    assert "investeringen" not in kas()["bedragen"]


def test_bruto_investeringen_onder_een_kassaldo():
    totaal = "ifrs-full:CashFlowsFromUsedInInvestingActivities"
    materieel = "ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
    saldo = "ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities"
    software = "ext:PaymentsForCapitalisedSoftwareDevelopment"
    # De verankering aan de aankoop van immateriële activa, niet de naam, maakt de softwarepost een investering.
    anker = {("ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities", software)}
    # De rekenrelaties van de financieringskasstroom tonen lease en rente als uitgaven; de naam niet.
    financiering = [("ifrs-full:CashFlowsFromUsedInFinancingActivities", t, -1)
                    for t in ("ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities",
                              "ifrs-full:InterestPaidClassifiedAsFinancingActivities")]

    def esef_kas(opgave, staat=(), tweede_staat=None, **kwargs):
        if tweede_staat:
            tweede_staat = [*tweede_staat, *financiering]
        return _esef_kas(opgave, [*staat, *financiering] if staat else staat,
                         tweede_staat=tweede_staat, ankers=anker, **kwargs)
    verkoop = "ifrs-full:ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
    relaties = [(totaal, materieel, -1), (totaal, saldo, 1), (saldo, software, -1), (saldo, verkoop, 1)]
    posten = {"ifrs-full:ProfitLoss": 2264, "ifrs-full:CashFlowsFromUsedInOperatingActivities": 6989,
              "ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities": 1944,
              "ifrs-full:InterestPaidClassifiedAsFinancingActivities": 261,
              "ifrs-full:CashFlowsFromUsedInFinancingActivities": -2205, materieel: 2200, software: 364}

    def controleer_open(opgave, verslag=None, staat=relaties[:2]):
        analyse = esef_kas(opgave, staat, verslag=verslag)
        kas = analyse["jaren"][0]["kas"]
        assert not {"investeringen", "na_investeringen", "vrij"} & kas["bedragen"].keys()
        assert kas["bronnen"]["investeringen"][materieel] == str(opgave[materieel])
        assert kas["bedragen"]["verschil"] == "4725"
        for periode in analyse["winstkwaliteit"]["perioden"].values():
            assert not periode["jaren"] and "totalen" not in periode
            assert "investeringen" in periode["uitgesloten"]["2025"]
        return kas

    for ontvangst in (0, 364, 500):
        posten.update({verkoop: ontvangst, saldo: ontvangst - 364, totaal: ontvangst - 2564})
        kas = esef_kas(posten, relaties)["jaren"][0]["kas"]
        assert kas["bronnen"]["investeringen"] == {materieel: "2200", software: "364"}
        assert kas["bedragen"]["vrij"] == "2220" and not kas["reden"]
        # Dezelfde bedragen zonder uitsplitsing van het saldo. Ook een exact
        # passend bedrag bewijst niet waar de softwarebetaling is verwerkt.
        kas = controleer_open(posten)
        assert kas["bronnen"]["investeringen"] == {materieel: "2200", software: "364"}
    # Beide publicaties melden dezelfde betalingen, maar slechts één verklaart het saldo.
    samen = esef_kas(posten, relaties, winst=posten, tweede_staat=relaties[:2])
    rij = samen["jaren"][0]["kas"]
    assert rij["publicatie"] is None and rij["referentie"] == "kas, winst"
    assert rij["bronnen"] == kas["bronnen"] and rij["bedragen"] == kas["bedragen"]
    for periode in samen["winstkwaliteit"]["perioden"].values():
        assert not periode["jaren"] and "publicatievolgorde" in periode["uitgesloten"]["2025"]
    gelijk = esef_kas(posten, relaties, winst=posten, tweede_staat=relaties)
    assert gelijk["jaren"][0]["kas"]["bedragen"]["vrij"] == "2220"
    for waarde in (2200, 2300):
        deel = esef_kas(posten, relaties, winst={materieel: waarde}, tweede_staat=())
        rij = deel["jaren"][0]["kas"]
        verwacht = {materieel: "2200", software: "364"} if waarde == 2200 else {software: "364"}
        assert rij["bronnen"]["investeringen"] == verwacht
        assert f"{software} gemeld in kas." in rij["uitleg"]["investeringen"]
        assert rij["bedragen"]["verschil"] == "4725"
        assert not {"investeringen", "na_investeringen", "vrij"} & rij["bedragen"].keys()
        assert all(not p["jaren"] for p in deel["winstkwaliteit"]["perioden"].values())
    operationeel = "ifrs-full:CashFlowsFromUsedInOperatingActivities"
    deel = esef_kas(posten, relaties, winst={operationeel: 6989}, tweede_staat=())
    rij = deel["jaren"][0]["kas"]
    assert rij["referentie"] == "kas, winst" and rij["winstbron"]["referentie"] == "kas"
    assert rij["bedragen"]["verschil"] == "4725" and rij["bedragen"]["vrij"] == "2220"
    assert all(p["jaren"] == [2025] for p in deel["winstkwaliteit"]["perioden"].values())
    afwijkend = esef_kas(posten, relaties, winst={operationeel: 6990}, tweede_staat=())
    assert not {"operationeel", "verschil", "vrij"} & afwijkend["jaren"][0]["kas"]["bedragen"].keys()
    herzien = esef_kas(posten, relaties, winst={**posten, "ifrs-full:ProfitLoss": 2265}, tweede_staat=relaties)
    rij = herzien["jaren"][0]["kas"]
    assert "groepswinst" in rij["ontbreekt"] and "verschil" not in rij["bedragen"]
    assert rij["bedragen"]["vrij"] == "2220"
    lease = "ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
    for deel in ({lease: 2044}, {lease: 2044, "ifrs-full:ProfitLoss": 2264}):
        analyse = esef_kas(posten, relaties, winst=deel, tweede_staat=())
        rij = analyse["jaren"][0]["kas"]
        assert rij["bedragen"]["na_investeringen"] == "4425" and rij["bedragen"]["rente"] == "261"
        assert not {"leases", "na_leases", "vrij"} & rij["bedragen"].keys()
        assert "publicatievolgorde" in rij["ontbreekt"]["leases"]
        for periode in analyse["winstkwaliteit"]["perioden"].values():
            assert periode["jaren"] == [2025] and not periode["aanvullend"]["jaren"]
    herhaald = esef_kas(posten, relaties, winst={lease: 1944}, tweede_staat=())["jaren"][0]["kas"]
    assert herhaald["bedragen"]["vrij"] == "2220" and "winst" in herhaald["uitleg"]["leases"]
    los = {t: v for t, v in posten.items() if t not in (software, verkoop)}
    los.update({saldo: -364, totaal: -2564})
    # Een eigen saldo kan ook bij gelijke of hogere ontvangsten een aankoop verhullen.
    eigen = "ext:Saldo"
    staat = [(totaal, materieel, -1), (totaal, eigen, 1)]
    basis = {t: v for t, v in los.items() if t not in (saldo, totaal)}
    for waarde in (0, 136):
        opgave = {**basis, eigen: waarde, totaal: waarde - 2200, verkoop: waarde + 364}
        controleer_open({**opgave, "ext:Post": 364}, staat=staat)
        uitsplitsing = [*staat, (eigen, software, -1), (eigen, verkoop, 1)]
        kas = esef_kas({**opgave, software: 364}, uitsplitsing)["jaren"][0]["kas"]
        assert kas["bedragen"]["vrij"] == "2220" and not kas["reden"]
    # Ahold 2025: het algemene saldo van overige investeringskasstromen telt niet mee en
    # blokkeert niet, ook niet met een eigen begrip dat volgens de verankering daaronder valt.
    # Een eigen begrip buiten die verankering telt niet op naam en blokkeert evenmin.
    lening = "ext:LeasePaymentsReceivedOnLeaseReceivables"
    opgave = {**los, materieel: 2564, saldo: -61, lening: 138, totaal: -2487,
              "ext:PaymentsToAcquireCapitalisedSoftwareDevelopmentCosts": 364}
    for ankers in ({(saldo, lening)}, {(saldo, lening), (lening, materieel)}):
        kas = _esef_kas(opgave, [*relaties[:2], (totaal, lening, 1), *financiering], ankers=ankers)["jaren"][0]["kas"]
        if len(ankers) == 1:
            assert kas["bronnen"]["investeringen"] == {materieel: "2564"}
            assert kas["bedragen"]["na_investeringen"] == "4425" and kas["bedragen"]["vrij"] == "2220"
        else:
            # Verankerd aan meer dan het algemene saldo: dan blijft het totaal onzeker.
            assert "vrij" not in kas["bedragen"] and kas["ontbreekt"]["investeringen"]
    # Een afzonderlijke uitgaande betaling onder het algemene saldo kan een aankoop zijn:
    # alleen een verklaarde tussenstand na materiële aankopen.
    betaling = "ext:Betaling"
    analyse = _esef_kas({**los, betaling: 364}, [*relaties[:1], (totaal, betaling, -1), *financiering],
                        ankers={(saldo, betaling)})
    kas = analyse["jaren"][0]["kas"]
    assert kas["bedragen"]["na_materieel"] == "4789" and "investeringen" in kas["ontbreekt"]
    assert not {"investeringen", "na_investeringen", "vrij"} & kas["bedragen"].keys()
    assert analyse["winstkwaliteit"]["perioden"]["5"]["tussenstand_uitleg"]
    # De betaling die het totaal onzeker maakt, blijft vindbaar en telt niet mee.
    assert kas["bronnen"]["investeringen"] == {materieel: "2200", betaling: "364"}
    feiten = {f["begrip"]: f for f in kas["herkomst"]["investeringen"]["feiten"]}
    assert feiten[betaling]["teken"] == 0 and Decimal(feiten[betaling]["waarde"]) == 364
    assert feiten[betaling]["bewijs"]["ankers"] == [[saldo, betaling]] and feiten[materieel]["teken"] == 0
    # Een negatief gerapporteerde aankoop met rekengewicht +1 is niet eenduidig ingedeeld:
    # de normalisatie gaat door, zonder onbewezen totaal, met de aankoop vindbaar.
    analyse = _esef_kas({**los, materieel: -2200, totaal: -2564},
                        [(totaal, materieel, 1), (totaal, saldo, 1), *financiering])
    kas = analyse["jaren"][0]["kas"]
    assert kas["bedragen"]["operationeel"] == "6989" and kas["bedragen"]["verschil"] == "4725"
    assert not {"investeringen", "na_investeringen", "vrij"} & kas["bedragen"].keys()
    assert "eenduidig" in kas["ontbreekt"]["investeringen"]
    assert kas["bronnen"]["investeringen"] == {materieel: "-2200"}
    # Samen met de onzekere betaling van 364: in elke volgorde blijven beide bronbedragen
    # via Herkomst vindbaar, het totaal blijft open en de jaarcijfers blijven staan.
    gemengd = [(totaal, materieel, 1), (totaal, betaling, -1)]
    for volgorde in (gemengd, gemengd[::-1]):
        analyse = _esef_kas({**los, materieel: -2200, betaling: 364, totaal: -2564},
                            [*volgorde, *financiering], ankers={(saldo, betaling)})
        kas = analyse["jaren"][0]["kas"]
        assert kas["bedragen"]["operationeel"] == "6989" and kas["bedragen"]["verschil"] == "4725"
        assert not {"investeringen", "na_investeringen", "vrij"} & kas["bedragen"].keys()
        assert "eenduidig" in kas["ontbreekt"]["investeringen"]
        assert kas["bronnen"]["investeringen"] == {materieel: "-2200", betaling: "364"}
        feiten = {f["begrip"]: f for f in kas["herkomst"]["investeringen"]["feiten"]}
        assert {t: (f["teken"], Decimal(f["waarde"])) for t, f in feiten.items()} == {
            materieel: (0, -2200), betaling: (0, 364)}
    controleer_open({**basis, materieel: 2564, eigen: 136, totaal: -2428}, staat=staat)
    # Als de betaling ook onder een bruto standaardpost staat, telt alleen die post.
    bruto = "ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
    specificatie = [*relaties[:2], (saldo, bruto, -1), (bruto, software, 1), relaties[-1]]
    kas = esef_kas({**posten, bruto: 364}, specificatie)["jaren"][0]["kas"]
    assert kas["bronnen"]["investeringen"] == {materieel: "2200", bruto: "364"}
    assert kas["bedragen"]["vrij"] == "2220"
    del posten[software]
    analyse = esef_kas(posten, relaties)
    assert "vrij" not in analyse["jaren"][0]["kas"]["bedragen"]
    assert "investeringen" in analyse["winstkwaliteit"]["perioden"]["5"]["uitgesloten"]["2025"]


def test_afzonderlijke_winstbron_voortgezette_activiteiten():
    kas = _esef_kas({"ifrs-full:CashFlowsFromUsedInOperatingActivitiesContinuingOperations": 6989},
                    winst={"ifrs-full:ProfitLossFromContinuingOperations": 2264})["jaren"][0]["kas"]
    assert kas["bedragen"]["groepswinst"] == "2264" and kas["bedragen"]["operationeel"] == "6989"
    assert kas["winstbron"]["referentie"] == "winst" and kas["referentie"] == "kas"
    assert kas["basis"] == kas["winstbasis"] == "Voortgezette activiteiten"
    assert "verschil" not in kas["bedragen"] and kas["afwijking"]


def test_kerncijfers_apple_en_grensgevallen():
    from aimm.analyse.kerncijfers import kerncijfers

    def jaar(n, resultaat=None, omzet=None, begin=None, eind=None, vrij=None, valuta="USD"):
        rij = {"jaar": n, "datum": f"{n}-09-26", "kapitaal": {}}
        if resultaat is not None:
            r, m, o = (Decimal(resultaat), Decimal(omzet), (Decimal(begin) + Decimal(eind)) / 2)
            rij["kapitaal"] = {"rendement": {"waarde": str(100 * r / o)}, "marge": {"waarde": str(100 * r / m)},
                               "omloop": {"waarde": str(100 * m / o)}}
        if vrij is not None:
            rij["kas"] = {"valuta": valuta, "basis": "Hele groep", "bedragen": {"na_investeringen": vrij}}
        return rij

    jaren = [jaar(2017, 61344, 229234, 321686 - 79006, 375319 - 100814)]
    jaren += [jaar(n) for n in range(2018, 2022)]
    jaren += [jaar(2022, 119437, 394328, 351002 - 125481, 352755 - 153982)]
    jaren += [jaar(n) for n in range(2023, 2025)]
    jaren += [jaar(2025, vrij="16", valuta="EUR"), jaar(2026, 158063, 478834, 359241 - 165631, 404548 - 169915, "16")]
    uitkomst = kerncijfers(jaren, None)
    assert uitkomst["afsluitmaand"] == "september"
    for n, marge, omloop in (("10", "18.5", "81.5"), ("5", "31.8", "68.2")):
        bijdrage = uitkomst["perioden"][n]["ontleding"]["bijdrage"]
        assert [f"{100 * Decimal(bijdrage[k]):.1f}" for k in ("marge", "omloop")] == [marge, omloop]
    assert round(Decimal(uitkomst["perioden"]["10"]["ontleding"]["maten"]["rendement"]["index"]["2026"])) == 311
    vrij = uitkomst["perioden"]["5"]["vrije_kasstroom"]
    assert "verschil" not in vrij and "EUR" in vrij["verschil_reden"] and vrij["vorige"]["valuta"] == "EUR"

    jaren[-2:] = [jaar(2025, vrij="-100"), jaar(2026, 1, 100, 50, 50, "-50")]
    vrij = kerncijfers(jaren, None)["perioden"]["5"]["vrije_kasstroom"]
    assert vrij["verschil"] == "50" and "groei" not in vrij and vrij["groei_reden"]

    # Dubbele marge bij halve omloop: rendement gelijk, geen procentuele aandelen.
    reeks = [jaar(2025, 10, 100, 50, 50), jaar(2026, 10, 50, 50, 50)]
    assert set(kerncijfers(reeks, None)["perioden"]["5"]["ontleding"]["bijdrage"]) == {"reden"}

    # Gelijke omloop bij hogere marge: de analyse noemt de omloop gelijk, niet lager.
    reeks = [jaar(2025, 10, 100, 50, 50), jaar(2026, 20, 100, 50, 50)]
    bijdrage = kerncijfers(reeks, None)["perioden"]["5"]["ontleding"]["bijdrage"]
    assert bijdrage["richting"] == {"marge": "hoger", "omloop": "gelijk"} and bijdrage["rendement"] == "stijging"
    assert Decimal(bijdrage["omloop"]) == 0 and Decimal(bijdrage["marge"]) == 1

    # Een hiaat noemt het beschikbare jaarverslag; zonder verslag ontbreekt het boekjaar zelf.
    reeks = [jaar(2024, 10, 100, 50, 50), jaar(2025), jaar(2026, 20, 100, 50, 50)]
    reeks[1].update(verslag="het jaarverslag over 2025", omzet="100", kapitaal={
        m: {"reden": "Geen vergelijkbare balans"} for m in ("rendement", "marge", "omloop")})
    reeks[1]["kas"] = {"reden": "Geen bruikbare kasopgave voor dit boekjaar.", "verslag": "het SEC-verslag van 2025-11-01"}
    wissel = {"van": 2025, "tot": 2026, "uitleg": "2025 is gerapporteerd in EUR en 2026 in USD."}
    for m in ("rendement", "omloop"):
        reeks[2]["kapitaal"][m]["breuk"] = wissel
    periode = kerncijfers(reeks, None)["perioden"]["5"]
    assert periode["marge"]["verschil_reden"] == "Marge 2025: Bedrijfsresultaat niet vast te stellen"
    # Zonder gemiddeld kapitaal verwijst de omloop kort naar één melding; de balansreden blijft in de herkomst.
    assert periode["ontleding"]["maten"]["omloop"]["ontbreekt"] == {
        "2025": "Gemiddeld aangewend kapitaal niet vast te stellen"}
    assert [(m["invoer"], m["jaren"], m["maten"]) for m in periode["ontbrekend"]] == [
        ("resultaat", [2025], ["marge", "rendement"]), ("kapitaal", [2025], ["rendement", "omloop"])]
    assert "in het SEC-verslag van 2025-11-01" in periode["vrije_kasstroom"]["verschil_reden"]
    assert periode["ontleding"]["beperkte_overgangen"] == [{
        "van": 2025, "tot": 2026, "maten": ["rendement", "omzet per 100 aangewend kapitaal"], "uitleg": [wissel["uitleg"]]}]
    leeg = kerncijfers([jaar(2025), jaar(2026, 20, 100, 50, 50)], None)["perioden"]["5"]
    assert leeg["marge"]["verschil_reden"] == "Marge 2025: Geen jaarverslag met cijfers over 2025."


def test_uitgesloten_tussenjaar_noemt_het_jaarverslag():
    from aimm.analyse.kasstroom import winstkwaliteit

    def jaar(n, **extra):
        bedragen = dict(groepswinst="10", operationeel="20", investeringen="4")
        kas = dict(valuta="USD", basis="Hele groep", winstbasis="Hele groep", bedragen=bedragen,
                   verslag=f"het jaarverslag over {n}")
        return dict(jaar=n, verslag=f"het jaarverslag over {n}", kas=kas, **extra)

    zonder_kas = dict(jaar=2023, verslag="het jaarverslag over 2023")
    zonder_verslag = dict(jaar=2022, reden="Boekjaar ontbreekt")
    reeks = [jaar(2021), zonder_verslag, zonder_kas, jaar(2024), jaar(2025)]
    uitgesloten = winstkwaliteit(reeks)["perioden"]["5"]["operationeel"]["uitgesloten"]
    assert uitgesloten == {"2023": "Geen bruikbare kasopgave (in het jaarverslag over 2023).",
                           "2022": "Geen jaarverslag met cijfers over 2022."}
    # Ook zonder kasopgave toont elke cel van dat jaar de reden, zonder feit.
    assert {h["reden"] for h in zonder_kas["kas"]["herkomst"].values()} == {uitgesloten["2023"]}
    assert not any(h["feiten"] for h in zonder_kas["kas"]["herkomst"].values())
