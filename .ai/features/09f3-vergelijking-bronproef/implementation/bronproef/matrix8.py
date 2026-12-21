"""R8: de keten ISIN:P → CIK bij Q → LEI uit ruwe lijsten, zonder netwerk.

    matrix8.py <werkmap-code> <uitvoermap>

Gedeeld: `voorlopig` met ISIN:P bij P en `cik` met CIK bij Q (gekozen lijst). Lokaal: CIK bij P,
met of zonder uitdrukkelijke `vervangt` ISIN:P. De LEI komt uit een verversing van Q (de overgang
CIK → LEI wordt dan pas bevestigd), of bij aanvullen uit een lokale LEI-levering bij Q met
`vervangt` CIK, ook voor een nieuwe notering R die de sleutel pas na identificatie kent.
"""
import contextlib, hashlib, io, itertools, json, os, shutil, socket, sys
from datetime import datetime, timezone
WERK, UIT = sys.argv[1], sys.argv[2]
sys.path.insert(0, WERK + "/backend"); sys.path.insert(0, WERK + "/scripts")
socket.socket.connect = lambda *a: (_ for _ in ()).throw(OSError("geen netwerk"))
from aimm import bronlevering
from aimm.brondata import Bronbestand
from aimm.normalisatie.identificatie import Identificatie
import broncache
NU = datetime(2026, 12, 21, 16, tzinfo=timezone.utc)
BRON = "/projects/aim/proef-09f3-r5.N4kA/g2"
A, CA, B, CB, R, CR = "US3724601055", "GPC.US", "DE000GPC0001", "GPC.DE", "DE000GPC0002", "GPC.F"
LEI, CIK = "LEI:TESTLEI0000000000040", "CIK:40987"
TOEGESTAAN = set()
bronlevering.haal_jaarcijfers = lambda code: {"EODHD": Bronbestand(NU, b"eodhd " + code.encode())}
def aanvulling(bron, _):
    assert bron in TOEGESTAAN, f"ongeoorloofde opvraag bij {bron}"
    return {"GLEIF": {"GLEIF": Bronbestand(NU, b"gleif")}, "ESEF": [("rapport.zip", Bronbestand(NU, b"esef"))]}[bron]
bronlevering.haal_aanvulling = aanvulling
# De bron bevestigt CIK 40987 én de LEI: controleer_koppeling staat de overgang CIK → LEI toe.
bronlevering.normalisatie.identiteit = lambda bestanden, isin, code: Identificatie("Energy", 40987, lei=LEI[4:])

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
def item(sleutel, isin, code, vervangt=None):
    return {"id": 21, "onderneming": sleutel, "isin": isin, "code": code, "volledig": True, "bestanden": gpc,
            **({"vervangt": vervangt} if vervangt else {})}
def run(map_, opdracht, isin, code, lijst, d, naar, lokaal=None):
    uit = io.StringIO()
    with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
        status = broncache.main(map_, opdracht, isin, code, lijst, d, naar, lokaal)
    t = uit.getvalue()
    lev = next((r for r in t.splitlines() if r.startswith("Levering: ")), "")
    sl = lev.split("Levering: ")[1].split(" ·")[0] if lev else None
    v = next((r.split(": ", 1)[1] for r in t.splitlines() if r.startswith("Opvragen bij bronnen")), "?")
    return status, sl, t, v, lev.split(" uit ")[-1] if " uit " in lev else lev
def sha(map_, n): return hashlib.sha256(open(f"{map_}/selecties/{n}.json", "rb").read()).hexdigest()
def opzetten(m):
    shutil.rmtree(m, ignore_errors=True); os.makedirs(m)
    for c in ("g", "l"): os.makedirs(f"{m}/{c}"); os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{m}/{c}/bronnen")
    return f"{m}/g", f"{m}/l"

fouten = totaal = 0
def check(label, ok):
    global fouten, totaal
    totaal += 1; fouten += not ok
    print(f"  {'ok  ' if ok else 'FOUT'} {label}")

ID = {"A": (A, CA), "B": (B, CB)}
for (opdracht, aanvraag), (p, q), expliciet in itertools.product(
        (("verversen", "Q"), ("verversen", "R"), ("aanvullen", "Q"), ("aanvullen", "R")),
        (("A", "B"), ("B", "A")), (False, True)):
    P, CP = ID[p]; Q, CQ = ID[q]
    print(f"## {opdracht} {aanvraag}; ISIN:{p} bij {p}, CIK bij {q}; ISIN→CIK {'uitdrukkelijk' if expliciet else 'impliciet'}")
    g, l = opzetten(f"{UIT}/{opdracht}-{aanvraag}-{p}{q}-{int(expliciet)}")
    dv = schrijf(g, "voorlopig", [item(f"ISIN:{P}", P, CP)])
    dc = schrijf(g, "cik", [item(CIK, Q, CQ)])
    schrijf(l, "lp", [item(CIK, P, CP, [f"ISIN:{P}"] if expliciet else None)])
    if (opdracht, aanvraag) != ("verversen", "Q"):
        schrijf(l, "lq", [item(LEI, Q, CQ, [CIK])])          # CIK → LEI al uitdrukkelijk bevestigd
    isin, code = (Q, CQ) if aanvraag == "Q" else (R, CR)
    TOEGESTAAN.clear(); TOEGESTAAN.add("GLEIF")
    if opdracht == "verversen": TOEGESTAAN.add("ESEF")
    st, sl, t, v, _ = run(g, opdracht, isin, code, "cik", dc, "nieuw", l)
    verwacht = {("aanvullen", "Q"): ("geen",), ("aanvullen", "R"): ("EODHD, GLEIF",)}.get(
        (opdracht, aanvraag), ("EODHD, ESEF", "EODHD, GLEIF, ESEF"))
    check(f"{aanvraag} met lokaal: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v in verwacht)
    TOEGESTAAN.clear(); TOEGESTAAN.add("GLEIF")
    nieuw = json.load(open(f"{g}/selecties/nieuw.json"))["leveringen"]
    gpcs = [(i["onderneming"], i["isin"], i.get("vervangt")) for i in nieuw if "GPC" in i["code"]]
    check(f"nieuwe lijst: één GPC-levering met de keten {gpcs}",
          len(gpcs) == 1 and gpcs[0][0] == LEI and {f"ISIN:{P}", CIK} <= set(gpcs[0][2] or ()))
    check("nieuwe lijst: overige 19 ondernemingen ongewijzigd",
          [i for i in nieuw if "GPC" not in i["code"]] == anderen)
    dn = sha(g, "nieuw"); bron = {}
    for wie, (i_, c_) in (("P", (P, CP)), ("Q", (Q, CQ))):
        st, sl, t, v, bron[wie] = run(g, "aanvullen", i_, c_, "nieuw", dn, f"x-{wie}")
        check(f"{wie} zonder lokaal op nieuw: {sl}, opvragen {v}, uit {bron[wie]}, status {st}", st == 0 and sl == LEI and v == "geen")
    check("P en Q gebruiken dezelfde levering", bron["P"] == bron["Q"])
    for lijst_, d_ in (("voorlopig", dv), ("cik", dc)):
        st, sl, t, v, _ = run(g, "aanvullen", P, CP, lijst_, d_, f"x-oud-{lijst_}")
        check(f"P zonder lokaal op ruwe lijst {lijst_}: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == "geen")
    schrijf(g, "strijdig", [item("CIK:99999", P, CP)])
    st, sl, t, v, _ = run(g, "aanvullen", P, CP, "nieuw", dn, "x-strijdig")
    check(f"echte derde sleutel CIK:99999 bij P stopt: status {st}", st == 1 and "verschillende ondernemingen" in t and "EODHD" not in t)
print(f"RESULTAAT: {totaal - fouten}/{totaal} goed")
