from datetime import UTC, datetime

from aimm.ophalen import eodhd
from aimm.ophalen.web import Antwoord


def test_een_antwoord_bewaart_de_sleutel_niet(monkeypatch):
    nu = datetime.now(UTC)

    def ophalen(url, bron, **_):
        assert bron == "EODHD"
        assert "/id-mapping?" in url and "test-key" in url
        return Antwoord(nu, b'{"data": [], "token": "test-key"}')

    monkeypatch.setattr(eodhd, "haal", ophalen)
    antwoord = eodhd.Eodhd("test-key").koppeling("NL0011794037")
    assert antwoord == Antwoord(nu, b'{"data": [], "token": "***"}')
