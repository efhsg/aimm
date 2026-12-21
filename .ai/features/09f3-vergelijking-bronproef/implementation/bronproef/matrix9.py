"""R9: nieuwe notering C na een bevestigde overgang CIK 40987 → LEI, met de echte identiteit() met de echte identiteit() op nagespeelde bronantwoorden, zonder netwerk.

    matrix8b.py <werkmap-code> <uitvoermap>

Gedeeld alleen CIK:40987 bij A. B (DE000GPC0001) is onbekend. EODHD noemt CIK 40987, GicGroup Energy
en ISIN B; GLEIF geeft één LEI (bevestigd), of geen LEI, of EODHD noemt geen CIK (onbevestigd).
"""
import contextlib, hashlib, io, itertools, json, os, shutil, socket, sys
from datetime import datetime, timezone
WERK, UIT = sys.argv[1], sys.argv[2]
sys.path.insert(0, WERK + "/backend"); sys.path.insert(0, WERK + "/scripts")
socket.socket.connect = lambda *a: (_ for _ in ()).throw(OSError("geen netwerk"))
from aimm import bronlevering
from aimm.brondata import Bronbestand
import broncache
NU = datetime(2026, 12, 21, 17, tzinfo=timezone.utc)
BRON = "/projects/aim/proef-09f3-r5.N4kA/g2"
A, CA, B, CB = "US3724601055", "GPC.US", "DE000GPC0002", "GPC.F"  # B is hier de nieuwe notering C
LEI, CIK = "LEI:TESTLEI0000000000040", "CIK:40987"
GEVAL, VRAGEN = None, []
def jaarcijfers(code):
    VRAGEN.append("EODHD")
    algemeen = {"GicGroup": "Energy", "GicSector": "Energy", "GicIndustry": "Oil & Gas", "ISIN": B,
                "Code": "GPC", "PrimaryTicker": "GPC.DE", "CIK": "40987"}
    return {"EODHD": Bronbestand(NU, json.dumps({"General": algemeen}).encode())}
def aanvulling(bron, _):
    VRAGEN.append(bron)
    if bron == "GLEIF":
        lei = {"geen LEI": None, "andere LEI": "ANDERELEI00000000099", "zelfde LEI": LEI[4:]}[GEVAL]
        data = [{"id": lei, "attributes": {"lei": lei}}] if lei else []
        return {"GLEIF": Bronbestand(NU, json.dumps({"data": data}).encode())}
    if bron == "ESEF":
        return [("rapport.zip", Bronbestand(NU, b"esef"))]
    raise AssertionError(f"ongeoorloofde opvraag bij {bron}")
bronlevering.haal_jaarcijfers, bronlevering.haal_aanvulling = jaarcijfers, aanvulling

basis = json.load(open(f"{BRON}/selecties/aangevuld.json"))
gpc = next(i for i in basis["leveringen"] if i["isin"] == A)["bestanden"]
anderen = [i for i in basis["leveringen"] if i["isin"] != A]
def schrijf(map_, naam, extra):
    os.makedirs(f"{map_}/selecties", exist_ok=True)
    inhoud = json.dumps({"leveringen": anderen + extra}, indent=2).encode()
    d = hashlib.sha256(inhoud).hexdigest()
    open(f"{map_}/selecties/{naam}.json", "wb").write(inhoud)
    open(f"{map_}/selecties/{naam}.sha256", "w").write(f"{d}  selecties/{naam}.json\n")
    return d
def item(sleutel, isin, code):
    return {"id": 21, "onderneming": sleutel, "isin": isin, "code": code, "volledig": True, "bestanden": gpc}
def run(map_, opdracht, isin, code, lijst, d, naar):
    VRAGEN.clear(); uit = io.StringIO()
    with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
        try:
            status = broncache.main(map_, opdracht, isin, code, lijst, d, naar)
        except AssertionError as fout:  # een ongeoorloofde bronopvraag telt als fout, niet als stop
            status = f"opvraag ({fout})"
    t = uit.getvalue()
    sl = next((r.split("Levering: ")[1].split(" ·")[0] for r in t.splitlines() if r.startswith("Levering: ")), None)
    return status, sl, t, ", ".join(VRAGEN) or "geen"
def sha(map_, n): return hashlib.sha256(open(f"{map_}/selecties/{n}.json", "rb").read()).hexdigest()

fouten = totaal = 0
def check(label, ok):
    global fouten, totaal
    totaal += 1; fouten += not ok
    print(f"  {'ok  ' if ok else 'FOUT'} {label}")

for GEVAL, opdracht in itertools.product(("geen LEI", "andere LEI", "zelfde LEI"), ("aanvullen", "verversen")):
    print(f"## {opdracht} nieuwe notering C (CIK 40987); GLEIF: {GEVAL}; gedeeld CIK bij A en LEI bij A met vervangt CIK")
    m = f"{UIT}/{GEVAL.replace(' ', '-')}-{opdracht}"; shutil.rmtree(m, ignore_errors=True); os.makedirs(f"{m}/g")
    g = f"{m}/g"; os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{g}/bronnen")
    schrijf(g, "cik", [item(CIK, A, CA)])
    dl = schrijf(g, "lei", [{**item(LEI, A, CA), "vervangt": [CIK]}])
    st, sl, t, v = run(g, opdracht, B, CB, "lei", dl, "nieuw")
    nieuw = os.path.exists(f"{g}/selecties/nieuw.json")
    if GEVAL == "zelfde LEI":
        verwacht = "EODHD, GLEIF" if opdracht == "aanvullen" else "EODHD, GLEIF, ESEF"
        check(f"bevestigde LEI: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == verwacht)
    else:
        melding = next((r for r in t.splitlines() if r.startswith("Gestopt")), "")
        check(f"onzekere koppeling stopt na identificatie: opvragen {v}, status {st}; {melding[:110]}",
              st == 1 and v == "EODHD, GLEIF" and not nieuw)
    st, sl, t, v = run(g, "aanvullen", A, CA, "lei", dl, "x-a")
    check(f"A daarna: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == "geen")
print(f"RESULTAAT: {totaal - fouten}/{totaal} goed")
