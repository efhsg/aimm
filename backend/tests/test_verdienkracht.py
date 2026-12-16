import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from aimm.jaarcijfers import normaliseer
from aimm.verdienkracht import analyseer


def test_operationele_marge():
    bron = json.loads(Path(__file__).with_name("AD.AS-2026-12-14.json").read_bytes())
    bron["General"] = {"GicGroup": "Consumer Staples Distribution & Retail"}

    def jaren():
        return analyseer(normaliseer(json.dumps(bron).encode(), date(2026, 12, 14)))["jaren"]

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
