"""Opzet van de bronproef: zelfstandige tijdelijke caches met symbolische links naar de originelen.

De originelen worden alleen gelezen: geen harde links, geen chmod, geen kopie van de hele cache.
Alleen de lijsten (klein) en, waar de proef dat vraagt, de nieuwe bestanden zijn eigen bestanden.
"""
import json, os, sys
from hashlib import sha256
from pathlib import Path

ORIG = Path(os.environ.get("AIMM_CACHE_ORIGINEEL", "/projects/aim/aimm-cache"))
P = Path(sys.argv[1])

def koppel(cache, digests):
    for d in digests:
        doel = cache / "bronnen" / d[:2] / d
        doel.parent.mkdir(parents=True, exist_ok=True)
        if not doel.exists():
            doel.symlink_to(ORIG / "bronnen" / d[:2] / d)

def schrijf_lijst(cache, naam, kop, leveringen):
    (cache / "selecties").mkdir(parents=True, exist_ok=True)
    inhoud = json.dumps({**kop, "leveringen": leveringen}, ensure_ascii=False, indent=2).encode() + b"\n"
    (cache / "selecties" / f"{naam}.json").write_bytes(inhoud)
    digest = sha256(inhoud).hexdigest()
    regels = [f"{digest}  selecties/{naam}.json"] + [f"{d}  bronnen/{d[:2]}/{d}" for d in
              sorted({b["sha256"] for l in leveringen for b in l["bestanden"]})]
    (cache / "selecties" / f"{naam}.sha256").write_text("\n".join(regels) + "\n")
    return digest

origineel = (ORIG / "selecties" / "loop-65.json").read_bytes()
assert sha256(origineel).hexdigest() == "6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd"
lijst = json.loads(origineel)
alle = lijst["leveringen"]
zonder = [l for l in alle if l["code"] != "GPC.US"]
gpc = [l for l in alle if l["code"] == "GPC.US"]
kop = {"project": "AIMM", "proef": "09f3: loop-65 zonder Genuine Parts"}

# A: loop-65 (eigen kopie van de lijst en haar controlebestand) en zonder-gpc; alle bestanden als symbolische link.
A = P / "cache-a"
(A / "selecties").mkdir(parents=True)
for soort in (".json", ".sha256"):
    (A / "selecties" / f"loop-65{soort}").write_bytes((ORIG / "selecties" / f"loop-65{soort}").read_bytes())
koppel(A, {b["sha256"] for l in alle for b in l["bestanden"]})
print("zonder-gpc", schrijf_lijst(A, "zonder-gpc", kop, zonder))

# B: alleen zonder-gpc, zonder de bestanden van Genuine Parts. L: een lokale cache met alleen Genuine Parts.
B, L = P / "cache-b", P / "lokaal"
koppel(B, {b["sha256"] for l in zonder for b in l["bestanden"]})
print("zonder-gpc (B)", schrijf_lijst(B, "zonder-gpc", kop, zonder))
koppel(L, {b["sha256"] for l in gpc for b in l["bestanden"]})
print("export-gpc (L)", schrijf_lijst(L, "export-gpc", {"project": "AIMM", "proef": "09f3: alleen Genuine Parts"}, gpc))
