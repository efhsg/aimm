"""EODHD: jaarcijfers, koersen en het zoeken van aandelen."""

from dataclasses import replace
from urllib.parse import quote, urlencode

from aimm.ophalen.web import Antwoord, haal

_URL = "https://eodhd.com/api"


class Eodhd:
    def __init__(self, sleutel: str) -> None:
        self._sleutel = sleutel

    def jaarcijfers(self, code: str) -> Antwoord:
        return self._haal(f"fundamentals/{quote(code, safe='')}")

    def koersen(self, code: str) -> Antwoord:
        """Alle dagelijkse slotkoersen, ook van een valutapaar (`EURUSD.FOREX`)."""
        return self._haal(f"eod/{quote(code, safe='')}", {"from": "1900-01-01"}, seconden=20)

    def splitsingen(self, code: str, vanaf: str) -> Antwoord:
        return self._haal(f"splits/{quote(code, safe='')}", {"from": vanaf}, seconden=10)

    def dividenden(self, code: str) -> Antwoord:
        """Alle dividenden per aandeel van deze notering met hun ex-datum."""
        return self._haal(f"div/{quote(code, safe='')}", {"from": "1900-01-01"}, seconden=10)

    def zoek(self, tekst: str, beurs: str | None = None) -> Antwoord:
        vraag = {"type": "stock", "limit": "50"}
        if beurs:
            vraag["exchange"] = beurs
        return self._haal(f"search/{quote(tekst, safe='')}", vraag)

    def koppeling(self, isin: str) -> Antwoord:
        """De noteringen die EODHD aan precies dit ISIN koppelt, ook als het zoeken geen ISIN noemt."""
        return self._haal("id-mapping", {"filter[isin]": isin}, seconden=10)

    def kenmerken(self, code: str) -> Antwoord:
        """De identificaties die EODHD bij precies deze notering noemt, zoals de LEI."""
        return self._haal("id-mapping", {"filter[symbol]": code}, seconden=10)

    def _haal(self, pad: str, vraag: dict[str, str] | None = None, **opties) -> Antwoord:
        query = urlencode({**(vraag or {}), "fmt": "json", "api_token": self._sleutel})
        antwoord = haal(f"{_URL}/{pad}?{query}", "EODHD", **opties)
        if antwoord.inhoud is None:
            return antwoord
        # Een antwoord mag de sleutel niet meedragen naar de database.
        return replace(antwoord, inhoud=antwoord.inhoud.replace(self._sleutel.encode(), b"***"))
