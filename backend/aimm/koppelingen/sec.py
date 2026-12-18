"""Companyfacts en de XBRL-bijlagen van dezelfde jaarverslagen."""

import json
import re
import time

from ..brondata import Bronbestand
from .web import Antwoord, haal

_URL = "https://data.sec.gov"


class Sec:
    def __init__(self, contact: str = "") -> None:
        # De SEC vraagt om een contactadres.
        self._user_agent = f"AIMM ({contact})" if contact else "AIMM"

    def cijfers(self, cik: int) -> Antwoord:
        return haal(f"{_URL}/api/xbrl/companyfacts/CIK{cik:010}.json", "SEC", self._user_agent)

    def verslagen(self, cik: int) -> Antwoord:
        return haal(f"{_URL}/submissions/CIK{cik:010}.json", "SEC", self._user_agent)

    def levering(self, cik):
        antwoord = self.cijfers(cik)
        if antwoord.inhoud is None:
            raise ValueError(antwoord.fout or "SEC kon geen gegevens leveren.")
        return {"SEC": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}

    def bijlagen(self, cik):
        bestanden = {}
        register = self.verslagen(cik)
        if not register.inhoud:
            return bestanden
        try:
            recent = json.loads(register.inhoud)["filings"]["recent"]
            dossiers = [nummer for nummer, vorm in zip(recent["accessionNumber"], recent["form"])
                        if vorm in ("10-K", "10-K/A") and re.fullmatch(r"\d{10}-\d{2}-\d{6}", nummer)]
        except (ValueError, KeyError, TypeError):
            return bestanden
        for nummer in dossiers:
            pad = f"/Archives/edgar/data/{cik}/{nummer.replace('-', '')}/"
            index = self._archief(pad + nummer + "-index.htm")
            if not index.inhoud:
                continue
            html = index.inhoud.decode(errors="replace")
            patroon = re.compile(r'href=["\']' + pad + r'([\w.-]+\.xml)["\']', re.I)
            links = set(patroon.findall(html))
            instanties = {naam for rij in re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.I | re.S)
                          if re.search(r">\s*EX-101\.INS\s*<", rij, re.I)
                          for naam in patroon.findall(rij)}
            for soort in ("_cal.xml", "_pre.xml", "_htm.xml"):
                namen = [naam for naam in links if naam.lower().endswith(soort)]
                if soort == "_htm.xml" and not namen:
                    namen = list(instanties)
                if len(namen) != 1:
                    continue
                bijlage = self._archief(pad + namen[0])
                if bijlage.inhoud:
                    bestanden[nummer + soort] = Bronbestand(bijlage.opgehaald_op, bijlage.inhoud)
        return bestanden

    def _archief(self, pad):
        time.sleep(0.1)
        accept = "text/html" if pad.endswith(".htm") else "application/xml, text/xml"
        return haal("https://www.sec.gov" + pad, "SEC", self._user_agent, accept=accept)
