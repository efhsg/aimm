"""Wat de specialist tijdens één beurt op het web raadpleegde: waarop zij zocht en welke pagina's zij opende, met hun herkomst.

Elke dienst meldt hier zelf wat haar programma deed. Geopend is alleen wat de specialist kon lezen. Van wie een pagina is, noemt de
specialist: een titel of domein zegt dat niet, zoals bij een jaarverslag dat een onderneming bij de SEC indiende. AIMM voegt alleen toe
dat sec.gov toezicht is.
"""

import re
from datetime import UTC, datetime
from math import inf
from urllib.parse import urldefrag, urlsplit

_REGEL = re.compile(r"^[-*\s]*<?(https?://[^\s<>]+)>?[\s·:|—–-]+(\S.*)$", re.M)


class Raadpleging:
    def __init__(self):
        self._zoekopdrachten, self._paginas, self._gemist = {}, {}, {}
        self._gelukt = set()

    def zocht(self, opdrachten):
        self._zoekopdrachten.update(dict.fromkeys(filter(None, opdrachten)))

    def opende(self, url, *, titel=None, uittreksel=False, deel=None):
        """Een gelezen pagina. Zij telt eenmaal, met het moment waarop zij voor het eerst openging. `uittreksel`: de specialist kreeg een
        samenvatting en niet de tekst zelf. `deel`: de bladzijden die zij las, als dat niet het hele document was."""
        adres = urldefrag(url).url
        pagina = self._paginas.setdefault(_pagina(adres), {"url": adres, "titel": None, "geopend_op": datetime.now(UTC).isoformat(), "herkomst": None,
                                                           "uittreksel": uittreksel, "delen": []})
        titel = " ".join((titel or "").split()).lstrip("# ")[:300]
        if not pagina["titel"] and titel != urlsplit(adres).hostname:
            pagina["titel"] = titel or None
        if not deel:
            pagina["delen"] = None
        elif pagina["delen"] is not None and deel not in pagina["delen"]:
            pagina["delen"].append(deel)

    def miste(self, url, deel=None):
        """Een pagina die de specialist opvroeg en niet kon lezen, of alleen dit `deel` ervan. `stand` trekt de bladzijden af die zij in dezelfde beurt wel las."""
        adres = urldefrag(url).url
        _, delen = self._gemist.setdefault(_pagina(adres), (adres, []))
        if deel and deel not in delen:
            delen.append(deel)

    def bereikte(self, url):
        """Een opgevraagd adres dat een gelezen pagina gaf, ook als die pagina zelf een ander adres noemt."""
        self._gelukt.add(_pagina(url))

    def _ongelezen(self):
        for sleutel, (adres, delen) in self._gemist.items():
            if sleutel in self._gelukt:
                continue
            pagina = self._paginas.get(sleutel)
            if pagina and pagina["delen"] is None:
                continue  # het hele document is gelezen
            deel = _toon_delen(delen, zonder=pagina["delen"] if pagina else ())
            if deel or not pagina:
                yield {"url": adres, "deel": deel}

    def benoem(self, regels):
        """De herkomst zoals de specialist haar per geopende pagina noemt: het adres met daarachter wie het zegt."""
        for adres, herkomst in _REGEL.findall(regels):
            if pagina := self._paginas.get(_pagina(adres)):
                pagina["herkomst"] = herkomst.strip()[:200]

    def stand(self):
        """Om te bewaren en te tonen. `herkomst` is None als niemand haar noemde, `delen` als het hele document is gelezen.
        `ongelezen` noemt ook een deel van een geopende pagina; zonder `deel` is de hele pagina niet gelezen."""
        return {"zoekopdrachten": list(self._zoekopdrachten), "ongelezen": list(self._ongelezen()),
                "paginas": [{**p, "herkomst": _herkomst(p["url"], p["herkomst"]), "delen": p["delen"] and _toon_delen(p["delen"])} for p in self._paginas.values()]}


def _lees_bereiken(delen):
    """De delen, zoals "7" of "5-9", als gesorteerde bereiken die elkaar niet raken. Wat geen bereik is, komt er letterlijk achter."""
    bereiken, overig = [], []
    for deel in (d.strip() for stuk in delen for d in stuk.split(",")):
        grenzen = re.fullmatch(r"(\d+)(?:(-)(\d*))?", deel)
        if grenzen:
            begin = int(grenzen[1])
            bereiken.append((begin, int(grenzen[3]) if grenzen[3] else inf if grenzen[2] else begin))
        elif deel and deel not in overig:
            overig.append(deel)
    los = []
    for begin, einde in sorted(bereiken):
        if los and begin <= los[-1][1] + 1:
            los[-1] = los[-1][0], max(los[-1][1], einde)
        else:
            los.append((begin, einde))
    return los, overig


def _toon_delen(delen, zonder=()):
    """De bladzijden van `delen` als tekst, zonder die in `zonder`. None als er niets overblijft."""
    bereiken, overig = _lees_bereiken(delen)
    for begin, einde in _lees_bereiken(zonder)[0]:
        bereiken = [rest for b, e in bereiken for rest in ((b, min(e, begin - 1)), (max(b, einde + 1), e)) if rest[0] <= rest[1]]
    return ", ".join([str(b) if b == e else f"{b} en verder" if e == inf else f"{b}-{e}" for b, e in bereiken] + overig) or None


def _pagina(adres):
    """Waaraan dezelfde pagina te herkennen is: een plek erin en een slotstreep tellen niet. `isGeopend` in
    frontend/app/dialoog/raadpleging.tsx vergelijkt net zo."""
    return urldefrag(adres).url.rstrip("/")


def _herkomst(adres, genoemd):
    if not f".{urlsplit(adres).hostname}".endswith(".sec.gov") or "toezicht" in (genoemd or "").lower():
        return genoemd
    return f"{genoemd}, via de SEC (toezicht)" if genoemd else "SEC (toezicht)"
