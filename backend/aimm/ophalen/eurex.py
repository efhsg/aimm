"""De openbare berichten van Eurex over ondernemingen op één kalenderdag: de lijst van die dag en elk bericht daaruit.

De opvraag noemt alleen de dag. Eén bestand per dag houdt elke pagina met haar adres, ongewijzigd. Levert Eurex niet, dan geldt het bestand dat
eerder is opgehaald en bij de app is bewaard, met de ophaaltijd van toen."""

import gzip
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from html import unescape
from pathlib import Path

from .web import Antwoord, haal

_EUREX = "https://www.eurex.com"
_LIJST = _EUREX + "/ex-en/rules-regs/corporate-actions/corporate-action-information/3656!search?dateFrom={0}&dateTo={0}&hitsPerPage=50"
_BERICHT = re.compile(r'class="teasable-search-result-link[^"]*"\s+href="(/ex-en/[^"]+)"')
_BEWAARD = Path(__file__).with_name("beursberichten")


def _pagina(adres):
    antwoord = haal(adres, "Eurex", "Python-urllib/3", accept="text/html", seconden=8)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "Eurex gaf geen antwoord.")
    return antwoord.inhoud.decode("utf-8", "replace")


def berichten(dag: date) -> Antwoord:
    """Elke pagina van deze dag, of niets als er één ontbreekt: een gemist bericht kan de andere tegenspreken."""
    nu, lijst = datetime.now(UTC), _LIJST.format(f"{dag:%m%%2F%d%%2F%Y}")
    try:
        paginas = {lijst: _pagina(lijst)}
        adressen = [_EUREX + unescape(pad) for pad in dict.fromkeys(_BERICHT.findall(paginas[lijst]))]
        with ThreadPoolExecutor(max_workers=4) as tegelijk:
            paginas |= zip(adressen, tegelijk.map(_pagina, adressen))
        return Antwoord(nu, json.dumps(paginas).encode())
    except ValueError as fout:
        return bewaard(dag) or Antwoord(nu, None, str(fout))


def bewaard(dag: date) -> Antwoord | None:
    """Het bestand van deze dag dat bij de app hoort, of None."""
    pad = _BEWAARD / f"{dag.isoformat()}.json.gz"
    if not pad.is_file():
        return None
    bron = json.loads(gzip.decompress(pad.read_bytes()))
    return Antwoord(datetime.fromisoformat(bron["opgehaald_op"]), json.dumps(bron["paginas"]).encode())
