import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from aimm.brondata import Bronbestand
from aimm.jaarcijfers import normaliseer
from aimm.verdienkracht import analyseer


def test_operationele_marge():
    bron = json.loads(Path(__file__).with_name("AD.AS-2026-12-14.json").read_bytes())
    bron["General"] = {"GicGroup": "Consumer Staples Distribution & Retail"}

    def jaren():
        levering = Bronbestand(datetime(2026, 12, 14, tzinfo=UTC), json.dumps(bron).encode())
        return analyseer(normaliseer({"EODHD": levering}))["jaren"]

    assert [(r["jaar"], Decimal(r["omzet"]), Decimal(r["resultaat"]),
             round(Decimal(r["marge"]), 1)) for r in jaren()] == [
        (2021, 75600000000, 3320000000, Decimal("4.4")),
        (2022, 86984000000, 3768000000, Decimal("4.3")),
        (2023, 88734000000, 2846000000, Decimal("3.2")),
        (2024, 89357000000, 2784000000, Decimal("3.1")),
        (2025, 92352000000, 3542000000, Decimal("3.8")),
    ]
    regels = bron["Financials"]["Income_Statement"]["yearly"]
    regels["2024-12-31"]["operatingIncome"] = "0"
    del regels["2025-12-31"]["operatingIncome"]
    # Altria 2021: omzet met accijns, kostprijs en brutowinst zonder.
    regels["2021-12-31"] |= {"totalRevenue": "26013", "operatingIncome": "11560",
                             "costOfRevenue": "7119", "grossProfit": "13992"}
    altria, geen_kosten, _, nul, ontbreekt = jaren()
    assert {naam: round(Decimal(deel), 1) for naam, deel in altria["verdeling"].items()} == {
        "kostprijs": Decimal("27.4"), "overig": Decimal("9.3"), "verschil": Decimal("18.8")}
    assert geen_kosten["verdeling"] is None and Decimal(geen_kosten["marge"]) > 0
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
    jaren = analyseer(reeks)["jaren"]
    assert [f'{Decimal(r["ratio"]):.2f}' for r in jaren] == ["67.03", "64.71", "64.07", "63.12", "61.65"]
    assert "2022–2023" in jaren[2]["waarschuwing"]

    # De nieuwe 10-K rapporteert 2024, maar zonder de drie gevraagde posten.
    sec = json.loads(bank_of_america())
    feiten = sec["facts"]["us-gaap"]
    for feit in feiten.values():
        vergelijkingsjaar = feit["units"]["USD"].pop(3)
    feiten["ProfitLoss"] = {"units": {"USD": [{**vergelijkingsjaar, "val": 1}]}}
    reeks = uit_levering(json.dumps(sec).encode())
    jaar = analyseer(reeks)["jaren"][3]
    assert jaar["jaar"] == 2024 and jaar["referentie"] == "2025" and "ratio" not in jaar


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
