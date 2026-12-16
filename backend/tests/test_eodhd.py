from datetime import UTC, datetime

from aimm.koppelingen import eodhd
from aimm.koppelingen.web import Antwoord


def test_jaarcijfers_behouden_brongegevens_zonder_sleutel(monkeypatch):
    nu = datetime.now(UTC)

    def ophalen(url, bron):
        assert bron == "EODHD"
        assert "/fundamentals/AD.AS?" in url
        return Antwoord(nu, b'{"totalRevenue": "0", "operatingIncome": null, "token": "test-key"}')

    monkeypatch.setattr(eodhd, "haal", ophalen)
    antwoord = eodhd.Eodhd("test-key").jaarcijfers("AD.AS")
    assert antwoord == Antwoord(nu, b'{"totalRevenue": "0", "operatingIncome": null, "token": "***"}')
