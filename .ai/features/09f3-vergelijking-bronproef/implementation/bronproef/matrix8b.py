"""R8b: nieuwe notering B met de echte identiteit() op nagespeelde bronantwoorden, zonder netwerk.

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
A, CA, B, CB = "US3724601055", "GPC.US", "DE000GPC0001", "GPC.DE"
LEI, CIK = "LEI:TESTLEI0000000000040", "CIK:40987"
GEVAL, VRAGEN = None, []
def jaarcijfers(code):
    VRAGEN.append("EODHD")
    algemeen = {"GicGroup": "Energy", "GicSector": "Energy", "GicIndustry": "Oil & Gas", "ISIN": B,
                "Code": "GPC", "PrimaryTicker": "GPC.DE", **({} if GEVAL == "zonder CIK" else {"CIK": "40987"})}
    return {"EODHD": Bronbestand(NU, json.dumps({"General": algemeen}).encode())}
def aanvulling(bron, _):
    VRAGEN.append(bron)
    if bron == "GLEIF":
        data = [] if GEVAL == "geen LEI" else [{"id": LEI[4:], "attributes": {"lei": LEI[4:]}}]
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
        status = broncache.main(map_, opdracht, isin, code, lijst, d, naar)
    t = uit.getvalue()
    sl = next((r.split("Levering: ")[1].split(" ·")[0] for r in t.splitlines() if r.startswith("Levering: ")), None)
    return status, sl, t, ", ".join(VRAGEN) or "geen"
def sha(map_, n): return hashlib.sha256(open(f"{map_}/selecties/{n}.json", "rb").read()).hexdigest()

fouten = totaal = 0
def check(label, ok):
    global fouten, totaal
    totaal += 1; fouten += not ok
    print(f"  {'ok  ' if ok else 'FOUT'} {label}")

# Verversen met alleen een CIK vraagt SEC-antwoorden die deze proef niet naspeelt; daar alleen aanvullen (delen).
for GEVAL, opdracht in [(g_, o_) for g_, o_ in itertools.product(("bevestigd", "geen LEI", "zonder CIK"), ("verversen", "aanvullen"))
                        if (g_, o_) != ("geen LEI", "verversen")]:
    print(f"## {opdracht} nieuwe B; identificatie: {GEVAL}")
    m = f"{UIT}/{GEVAL.replace(' ', '-')}-{opdracht}"; shutil.rmtree(m, ignore_errors=True); os.makedirs(f"{m}/g")
    g = f"{m}/g"; os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{g}/bronnen")
    dc = schrijf(g, "cik", [item(CIK, A, CA)])
    st, sl, t, v = run(g, opdracht, B, CB, "cik", dc, "nieuw")
    doel = {"bevestigd": LEI, "geen LEI": CIK, "zonder CIK": LEI}[GEVAL]
    check(f"B: {sl}, opvragen {v}, status {st}", st == 0 and sl == doel)
    lijst, d = ("nieuw", sha(g, "nieuw")) if os.path.exists(f"{g}/selecties/nieuw.json") else ("cik", dc)
    items = json.load(open(f"{g}/selecties/{lijst}.json"))["leveringen"]
    gpcs = [(i["onderneming"], i["isin"], i.get("vervangt")) for i in items if "GPC" in i["code"]]
    check(f"lijst {lijst}: overige 19 ongewijzigd", [i for i in items if "GPC" not in i["code"]] == anderen)
    if GEVAL == "zonder CIK":
        # Geen bevestigde CIK: geen koppeling, twee ondernemingen blijven gescheiden.
        check(f"geen koppeling zonder bevestigde CIK: {gpcs}", sorted(x[0] for x in gpcs) == [CIK, LEI] and not any(x[2] for x in gpcs))
        verwacht_a = CIK
    else:
        check(f"één GPC-levering {gpcs}", len(gpcs) == 1 and gpcs[0][0] == doel
              and (GEVAL != "bevestigd" or gpcs[0][2] == [CIK]))
        verwacht_a = doel
    for wie, (isin, code) in (("A", (A, CA)), ("B", (B, CB))):
        st, sl, t, v = run(g, "aanvullen", isin, code, lijst, d, f"x-{wie}")
        bekend = any(i["isin"] == isin for n in os.listdir(f"{g}/selecties") if n.endswith(".json")
                     for i in json.load(open(f"{g}/selecties/{n}"))["leveringen"])
        check(f"{wie} zonder lokaal op {lijst}: {sl}, opvragen {v}, status {st}",
              st == 0 and sl == (verwacht_a if wie == "A" else doel) and (v == "geen" if bekend else v.startswith("EODHD")))
    st, sl, t, v = run(g, "aanvullen", A, CA, "cik", dc, "x-oud")
    check(f"A zonder lokaal op de oude lijst cik: {sl}, opvragen {v}, status {st}", st == 0 and sl == verwacht_a and v == "geen")
    schrijf(g, "strijdig", [item("CIK:99999", A, CA)])
    st, sl, t, v = run(g, "aanvullen", A, CA, lijst, d, "x-strijdig")
    check(f"echte derde sleutel CIK:99999 bij A stopt: status {st}, opvragen {v}", st == 1 and "verschillende ondernemingen" in t and v == "geen")
print(f"RESULTAAT: {totaal - fouten}/{totaal} goed")
