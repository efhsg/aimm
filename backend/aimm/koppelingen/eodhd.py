"""EODHD: jaarcijfers, koersen en het zoeken van aandelen."""

from dataclasses import replace
from datetime import date
from urllib.parse import quote, urlencode

from aimm.koppelingen.web import Antwoord, haal

_URL = "https://eodhd.com/api"


class Eodhd:
    def __init__(self, sleutel: str) -> None:
        self._sleutel = sleutel

    def jaarcijfers(self, code: str) -> Antwoord:
        return self._haal(f"fundamentals/{quote(code, safe='')}")

    def koersen(self, code: str, vanaf: date) -> Antwoord:
        return self._haal(f"eod/{quote(code, safe='')}", {"from": vanaf.isoformat()})

    def zoek(self, tekst: str, beurs: str | None = None) -> Antwoord:
        vraag = {"type": "stock", "limit": "50"}
        if beurs:
            vraag["exchange"] = beurs
        return self._haal(f"search/{quote(tekst, safe='')}", vraag)

    def _haal(self, pad: str, vraag: dict[str, str] | None = None) -> Antwoord:
        query = urlencode({**(vraag or {}), "fmt": "json", "api_token": self._sleutel})
        antwoord = haal(f"{_URL}/{pad}?{query}", "EODHD")
        if antwoord.inhoud is None:
            return antwoord
        # Een antwoord mag de sleutel niet meedragen naar de database.
        return replace(antwoord, inhoud=antwoord.inhoud.replace(self._sleutel.encode(), b"***"))
