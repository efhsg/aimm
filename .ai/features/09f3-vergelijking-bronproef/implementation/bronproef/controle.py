import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "backend"))
from aimm.opslag import Broncache
P = Path(sys.argv[1])
ORIG, A, B = Broncache(os.environ.get("AIMM_CACHE_ORIGINEEL", "/projects/aim/aimm-cache")), Broncache(P / "cache-a"), Broncache(P / "cache-b")
L65 = "6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd"
sha = lambda c, n: c._controlegetal(n)
gpc = lambda items: next(i for i in items if i["code"] == "GPC.US")
bestanden = lambda i: sorted((b["bron"], b["opgehaald_op"], b["sha256"]) for b in i["bestanden"])
o = gpc(ORIG.selectie("loop-65", L65))
lok = gpc(B.selectie("lokaal-aangevuld", sha(B, "lokaal-aangevuld")))
print("lokaal: ophaaltijden en SHA-256 gelijk aan loop-65 #20:", bestanden(lok) == bestanden(o), "| herkomst", lok["herkomst"])
eigen = [b for b in lok["bestanden"] if (B.map / "bronnen" / b["sha256"][:2] / b["sha256"]).is_symlink()]
print("lokaal: bestanden in B zijn eigen kopieën:", not eigen, "| gelezen en gecontroleerd:", len(B.levering(lok).bestanden))
aan, ver = A.selectie("aangevuld", sha(A, "aangevuld")), A.selectie("ververst", sha(A, "ververst"))
print("ververst: overige 19 identiek aan aangevuld:", [i for i in aan if i["code"] != "GPC.US"] == [i for i in ver if i["code"] != "GPC.US"])
v = gpc(ver)
print("ververst: GPC ophaaltijden", sorted({b["opgehaald_op"] for b in v["bestanden"]}), "| zelfde inhoud (SHA-256):",
      sorted((b["bron"], b["sha256"]) for b in v["bestanden"]) == sorted((b["bron"], b["sha256"]) for b in o["bestanden"]),
      "| id", v["id"])
for naam, item in (("aangevuld #20", gpc(aan)), ("loop-65 #20 in A", gpc(A.selectie("loop-65", L65)))):
    lev = A.levering(item)
    print(f"na verversen leesbaar: {naam}, {len(lev.bestanden)} bestanden, ophaaltijden gelijk aan origineel:",
          bestanden(item) == bestanden(o))
nieuw = [p for p in (A.map / "bronnen").rglob("*") if p.is_file() and not p.is_symlink()]
print("nieuwe bronbestanden in A (geen, want gelijke inhoud):", len(nieuw))
try:
    A.publiceer("aangevuld", "aangevuld", sha(A, "aangevuld"), {**gpc(aan), "volledig": True})
except ValueError as f:
    print("bestaande lijst overschrijven:", f)
