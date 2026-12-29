"""Wat de specialist tijdens één beurt op het web raadpleegde: waarop zij zocht en welke pagina's zij opende, met hun herkomst.

Elke dienst meldt hier zelf wat haar programma deed. Geopend is alleen wat de specialist kon lezen. Van wie een pagina is, noemt de
specialist: een titel of domein zegt dat niet, zoals bij een jaarverslag dat een onderneming bij de SEC indiende. AIMM voegt alleen toe
dat sec.gov toezicht is.
"""

import re
from datetime import UTC, datetime
from urllib.parse import urldefrag, urlsplit

_REGEL = re.compile(r"^[-*\s]*<?(https?://[^\s<>]+)>?[\s·:|—–-]+(\S.*)$", re.M)


class Raadpleging:
    def __init__(self):
        self._zoekopdrachten, self._paginas, self._gemist = {}, {}, {}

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
        """Een pagina die de specialist opvroeg en niet kon lezen, of alleen dit `deel` ervan. Wat zij daarna alsnog leest, vervalt in `stand`."""
        adres = urldefrag(url).url
        _, delen = self._gemist.setdefault(_pagina(adres), (adres, []))
        if deel and deel not in delen:
            delen.append(deel)

    def _ongelezen(self):
        for sleutel, (adres, delen) in self._gemist.items():
            pagina = self._paginas.get(sleutel)
            if pagina:
                delen = [d for d in delen if pagina["delen"] is not None and not _omvat(pagina["delen"], d)]
            if delen or not pagina:
                yield {"url": adres, "deel": ", ".join(delen) or None}

    def benoem(self, regels):
        """De herkomst zoals de specialist haar per geopende pagina noemt: het adres met daarachter wie het zegt."""
        for adres, herkomst in _REGEL.findall(regels):
            if pagina := self._paginas.get(_pagina(adres)):
                pagina["herkomst"] = herkomst.strip()[:200]

    def stand(self):
        """Om te bewaren en te tonen. `herkomst` is None als niemand haar noemde, `delen` als het hele document is gelezen.
        `ongelezen` noemt ook een deel van een geopende pagina; zonder `deel` is de hele pagina niet gelezen."""
        return {"zoekopdrachten": list(self._zoekopdrachten), "ongelezen": list(self._ongelezen()),
                "paginas": [{**p, "herkomst": _herkomst(p["url"], p["herkomst"]), "delen": p["delen"] and ", ".join(p["delen"])} for p in self._paginas.values()]}


def _omvat(gelezen, deel):
    """Of elke bladzijde van `deel`, zoals "7" of "5-9", in de gelezen delen zit."""
    grenzen = [re.fullmatch(r"(\d+)(?:-(\d+))?", d.strip()) for d in (*gelezen, deel)]
    if not grenzen[-1]:
        return False
    *delen, (begin, einde) = [(int(g[1]), int(g[2] or g[1])) for g in grenzen if g]
    return all(any(b <= blad <= e for b, e in delen) for blad in range(begin, einde + 1))


def _pagina(adres):
    """Waaraan dezelfde pagina te herkennen is: een plek erin en een slotstreep tellen niet. `isGeopend` in
    frontend/app/dialoog/raadpleging.tsx vergelijkt net zo."""
    return urldefrag(adres).url.rstrip("/")


def _herkomst(adres, genoemd):
    if not f".{urlsplit(adres).hostname}".endswith(".sec.gov") or "toezicht" in (genoemd or "").lower():
        return genoemd
    return f"{genoemd}, via de SEC (toezicht)" if genoemd else "SEC (toezicht)"
