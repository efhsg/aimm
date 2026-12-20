"""Companyfacts en de XBRL-bijlagen van dezelfde jaarverslagen."""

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

    def indieningen(self, cik: int) -> Antwoord:
        """Per indiening onder meer het hoofddocument en of het inline XBRL is (submissions)."""
        return haal(f"{_URL}/submissions/CIK{cik:010}.json", "SEC", self._user_agent)

    def levering(self, cik):
        antwoord = self.cijfers(cik)
        if antwoord.inhoud is None:
            raise ValueError(antwoord.fout or "SEC kon geen gegevens leveren.")
        bestanden = {"SEC": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}
        # Zonder deze gegevens verwijst de herkomst naar de indexpagina van de indiening.
        indieningen = self.indieningen(cik)
        if indieningen.inhoud is not None:
            bestanden["SEC-indieningen"] = Bronbestand(indieningen.opgehaald_op, indieningen.inhoud)
        return bestanden

    def bijlagen(self, cik, dossiers):
        bestanden = {}
        for nummer in dossiers:
            if not re.fullmatch(r"[0-9]{10}-[0-9]{2}-[0-9]{6}", nummer):
                raise ValueError("Ongeldig SEC-dossiernummer.")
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
            # Een SEC-schema kan de presentatie en berekeningen zelf bevatten.
            if any(not any(n.lower().endswith(s) for n in links) for s in ("_pre.xml", "_cal.xml")):
                schemas = set(re.findall(r'href=["\']' + pad + r'([\w.-]+\.xsd)["\']', html, re.I))
                if len(schemas) == 1:
                    schema = self._archief(pad + schemas.pop())
                    if schema.inhoud:
                        bestanden[nummer + ".xsd"] = Bronbestand(schema.opgehaald_op, schema.inhoud)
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
