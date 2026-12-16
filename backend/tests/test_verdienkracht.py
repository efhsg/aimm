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
    nul, ontbreekt = jaren()[-2:]
    assert Decimal(nul["marge"]) == 0
    assert "marge" not in ontbreekt and ontbreekt["reden"] == "Bedrijfsresultaat ontbreekt"
