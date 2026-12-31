"""Companyfacts en de XBRL-bijlagen van dezelfde jaarverslagen."""

import re
import time

from ..brondata import Bronbestand
from .web import Antwoord, haal

_URL = "https://data.sec.gov"
_ARCHIEF = "https://www.sec.gov"


BIJLAGEN = ("_cal.xml", "_pre.xml", "_lab.xml", "_htm.xml")


def _namen(nummer, soorten):
    # Een schema telt alleen waar het een ontbrekende linkbase kan vervangen.
    return [nummer + s for s in (*soorten, *([".xsd"] if "_pre.xml" in soorten else []))]


def ongewijzigd(dossiers, eerdere, soorten=BIJLAGEN):
    """Per bijlage van deze indieningen de verwijzingen uit `eerdere`, de nieuwste eerst.

    De SEC wijzigt de documenten van een indiening niet: een correctie na acceptatie raakt alleen de kopgegevens
    (EDGAR PDS Technical Specification, "No document text is updated in a PAC"). Het indieningsnummer volstaat."""
    return {naam: [b[naam] for b in eerdere if naam in b] for nummer in dossiers for naam in _namen(nummer, soorten)}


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

    def namen(self):
        """De naam en het nummer van elke onderneming met een notering bij de SEC."""
        return {"SEC-namen": self._verplicht(haal(f"{_ARCHIEF}/files/company_tickers.json", "SEC", self._user_agent))}

    def mislukte_leveringen(self):
        """De halfmaandbestanden met mislukte leveringen, de nieuwste eerst: per effect de ticker en de CUSIP. Een effect staat er
        alleen in als er toen een levering mislukte; een half jaar noemt ruim 90% van de beurstickers bij de SEC. Elk bestand volgt pas als erom wordt gevraagd."""
        pagina = self._verplicht(haal(f"{_ARCHIEF}/data-research/sec-markets-data/fails-deliver-data", "SEC", self._user_agent,
                                      accept="text/html", seconden=10))
        paden = {m[2]: m[1] for m in re.finditer(r'href="(/files/[^"]*cnsfails([0-9]{6}[ab])[^"/]*\.zip)"', pagina.inhoud.decode(errors="replace"))}
        if not paden:
            raise ValueError("SEC noemt geen bestanden met mislukte leveringen.")
        for periode in sorted(paden, reverse=True)[:12]:
            yield self._verplicht(haal(_ARCHIEF + paden[periode], "SEC", self._user_agent, accept="*/*", seconden=10)).inhoud

    def lijsten(self, ciks):
        """Per onderneming haar indieningen."""
        return {f"SEC-indieningen {cik}": self._verplicht(self.indieningen(cik)) for cik in ciks}

    def vervolglijsten(self, namen):
        """Per onderneming de lijsten met haar oudere indieningen. Wat niet te bereiken is, ontbreekt."""
        antwoorden = {naam: haal(f"{_URL}/submissions/{naam}", "SEC", self._user_agent) for lijst in namen.values() for naam in lijst
                      if re.fullmatch(r"CIK[0-9]{10}-submissions-[0-9]+\.json", naam)}
        return {naam: Bronbestand(a.opgehaald_op, a.inhoud) for naam, a in antwoorden.items() if a.inhoud is not None}

    @staticmethod
    def _verplicht(antwoord):
        if antwoord.inhoud is None:
            raise ValueError(antwoord.fout or "SEC kon geen gegevens leveren.")
        return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)

    def bijlagen(self, cik, dossiers, bewaard, soorten=BIJLAGEN):
        """De XBRL-bijlagen van deze soorten per indiening. Wat niet te bereiken is, ontbreekt.

        `bewaard` bevat de bijlagen die nog gelden. De index is alleen nodig als er een ontbreekt."""
        bestanden = {}
        for nummer in dossiers:
            if not re.fullmatch(r"[0-9]{10}-[0-9]{2}-[0-9]{6}", nummer):
                raise ValueError("Ongeldig SEC-dossiernummer.")
            bekend = {naam: bewaard[naam] for naam in _namen(nummer, soorten) if naam in bewaard}
            bestanden.update(bekend)
            if all(nummer + soort in bekend for soort in soorten):
                continue
            pad = f"/Archives/edgar/data/{cik}/{nummer.replace('-', '')}/"
            index = self._archief(pad + nummer + "-index.htm")
            if not index.inhoud:
                continue
            html = index.inhoud.decode(errors="replace")
            # Bij een gezamenlijke indiening verwijst de index naar het nummer van een van de andere indieners.
            map_ = rf'href=["\']/Archives/edgar/data/\d+/{nummer.replace("-", "")}/'
            patroon = re.compile(map_ + r'([\w.-]+\.xml)["\']', re.I)
            links = set(patroon.findall(html))
            instanties = {naam for rij in re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.I | re.S)
                          if re.search(r">\s*EX-101\.INS\s*<", rij, re.I)
                          for naam in patroon.findall(rij)}
            # Een SEC-schema kan de presentatie, de berekeningen en de labels zelf bevatten.
            if any(s in soorten and not any(n.lower().endswith(s) for n in links) for s in ("_pre.xml", "_cal.xml", "_lab.xml")):
                schemas = set(re.findall(map_ + r'([\w.-]+\.xsd)["\']', html, re.I))
                if len(schemas) == 1 and nummer + ".xsd" not in bekend:
                    schema = self._archief(pad + schemas.pop())
                    if schema.inhoud:
                        bestanden[nummer + ".xsd"] = Bronbestand(schema.opgehaald_op, schema.inhoud)
            for soort in soorten:
                if nummer + soort in bekend:
                    continue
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
        return haal(_ARCHIEF + pad, "SEC", self._user_agent, accept=accept)
