"""Wat de specialist tijdens één beurt op het web raadpleegde: waarop zij zocht en welke pagina's zij opende, met hun herkomst.

Codex meldt elke stap als `webSearch`. Alleen een resultaat met `view` in zijn kenmerk is geopend; al het andere kwam als
zoekresultaat voorbij. Van wie een pagina is, noemt de specialist: een titel of domein zegt dat niet, zoals bij een jaarverslag dat een
onderneming bij de SEC indiende. AIMM voegt alleen toe dat sec.gov toezicht is.
"""

import re
from datetime import UTC, datetime
from urllib.parse import urldefrag, urlsplit

_GEOPEND = re.compile(r"turn\d+view\d+")
_REGEL = re.compile(r"^[-*\s]*<?(https?://[^\s<>]+)>?[\s·:|—–-]+(\S.*)$", re.M)


class Raadpleging:
    def __init__(self):
        self._zoekopdrachten, self._paginas = {}, {}

    def neem_op(self, stap):
        """Een voltooide stap van Codex. Een pagina telt eenmaal, met het moment waarop zij voor het eerst openging."""
        actie = stap.get("action") or {}
        if actie.get("type") == "search":
            self._zoekopdrachten.update(dict.fromkeys(filter(None, actie.get("queries") or [actie.get("query")])))
        for resultaat in stap.get("results") or []:
            if not isinstance(resultaat, dict) or not _GEOPEND.fullmatch(str(resultaat.get("ref_id"))):
                continue
            # Een mislukte opening heeft geen adres.
            if not str(resultaat.get("url")).startswith(("http://", "https://")):
                continue
            adres = urldefrag(resultaat["url"]).url
            pagina = self._paginas.setdefault(_pagina(adres), {"url": adres, "titel": None, "geopend_op": datetime.now(UTC).isoformat(), "herkomst": None})
            # Alleen het openen noemt de titel van de pagina: een zoekresultaat noemt vaak het gevonden fragment.
            titel = " ".join((resultaat.get("title") or "").split()).lstrip("# ")[:300]
            if not pagina["titel"] and titel != urlsplit(adres).hostname:
                pagina["titel"] = titel or None

    def benoem(self, regels):
        """De herkomst zoals de specialist haar per geopende pagina noemt: het adres met daarachter wie het zegt."""
        for adres, herkomst in _REGEL.findall(regels):
            if pagina := self._paginas.get(_pagina(adres)):
                pagina["herkomst"] = herkomst.strip()[:200]

    def stand(self):
        """Om te bewaren en te tonen. `herkomst` is None als niemand haar noemde."""
        return {"zoekopdrachten": list(self._zoekopdrachten),
                "paginas": [{**p, "herkomst": _herkomst(p["url"], p["herkomst"])} for p in self._paginas.values()]}


def _pagina(adres):
    """Waaraan dezelfde pagina te herkennen is: een plek erin en een slotstreep tellen niet. `isGeopend` in
    frontend/app/dialoog/raadpleging.tsx vergelijkt net zo."""
    return urldefrag(adres).url.rstrip("/")


def _herkomst(adres, genoemd):
    if not f".{urlsplit(adres).hostname}".endswith(".sec.gov") or "toezicht" in (genoemd or "").lower():
        return genoemd
    return f"{genoemd}, via de SEC (toezicht)" if genoemd else "SEC (toezicht)"
