"""Voer scripts/broncache.py uit met tellende vervangers voor Ophalen en zonder netwerk.

    proef.py geen|ververs|onderbreek <broncache-argumenten>

geen: elke opvraag is ongeoorloofd. ververs: speel het opgeslagen bronantwoord van Genuine Parts na met
een herkenbaar andere ophaaltijd. onderbreek: idem, maar de verbinding valt weg bij de SEC-bijlagen.
"""
import json, os, runpy, socket, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

WERKMAP = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(WERKMAP / "backend"))
from aimm import bronlevering
from aimm.brondata import Bronbestand
from aimm.opslag import Broncache

ORIG = Broncache(os.environ.get("AIMM_CACHE_ORIGINEEL", "/projects/aim/aimm-cache"))
NIEUW = datetime(2026, 12, 21, 12, 0, 0, tzinfo=timezone.utc)
modus, *argumenten = sys.argv[1:]
opvragen, verbindingen = Counter(), []

def weiger(_, adres, *__):
    verbindingen.append(str(adres))
    raise OSError("De bronproef maakt geen netwerkverbinding.")
socket.socket.connect = socket.socket.connect_ex = weiger

def origineel():
    item = next(l for l in ORIG.selectie("loop-65", "6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd")
                if l["code"] == "GPC.US")
    return {n: Bronbestand(NIEUW, b.buffer) for n, b in ORIG.levering(item).bestanden.items()}

def jaarcijfers(code):
    opvragen[f"EODHD {code}"] += 1
    if modus == "geen":
        raise AssertionError(f"ongeoorloofde opvraag bij EODHD voor {code}")
    return {"EODHD": origineel()["EODHD"]}

def aanvulling(bron, identificatie):
    opvragen[f"{bron} {identificatie if bron != 'SEC-bijlagen' else identificatie[0]}"] += 1
    if modus == "geen":
        raise AssertionError(f"ongeoorloofde opvraag bij {bron}")
    bestanden = origineel()
    if bron == "SEC":
        return {n: bestanden[n] for n in ("SEC", "SEC-indieningen")}.items()
    if bron == "SEC-bijlagen":
        if modus == "onderbreek":
            raise OSError("Verbinding verbroken tijdens de SEC-bijlagen (nagespeeld).")
        cik, dossiers = identificatie
        return {n: b for n, b in bestanden.items() if any(n.startswith(d) for d in dossiers)}.items()
    raise AssertionError(f"onverwachte bron {bron}")

bronlevering.haal_jaarcijfers, bronlevering.haal_aanvulling = jaarcijfers, aanvulling
sys.argv = [str(WERKMAP / "scripts" / "broncache.py"), *argumenten]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
except SystemExit as einde:
    status = einde.code
print(f"[proef] opvragen: {dict(opvragen) or 'geen'}; netwerkverbindingen: {len(verbindingen)}; status {status}")
