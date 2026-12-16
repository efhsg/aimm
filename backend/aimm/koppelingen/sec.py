"""SEC: alle gerapporteerde cijfers van een Amerikaanse onderneming, en haar verslagen."""

from aimm.koppelingen.web import Antwoord, haal

_URL = "https://data.sec.gov"


class Sec:
    def __init__(self, contact: str = "") -> None:
        # De SEC vraagt om een contactadres.
        self._user_agent = f"AIMM ({contact})" if contact else "AIMM"

    def cijfers(self, cik: int) -> Antwoord:
        return haal(f"{_URL}/api/xbrl/companyfacts/CIK{cik:010}.json", "SEC", self._user_agent)

    def verslagen(self, cik: int) -> Antwoord:
        return haal(f"{_URL}/submissions/CIK{cik:010}.json", "SEC", self._user_agent)
