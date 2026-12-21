"""R6: matrix zonder netwerk. matrix.py <werkmap-code> <uitvoermap>"""
import contextlib, hashlib, io, itertools, json, os, shutil, socket, sys
WERK, UIT = sys.argv[1], sys.argv[2]
sys.path.insert(0, WERK + "/backend"); sys.path.insert(0, WERK + "/scripts")
socket.socket.connect = lambda *a: (_ for _ in ()).throw(OSError("geen netwerk"))
from datetime import datetime, timezone
from aimm import bronlevering
from aimm.brondata import Bronbestand
from aimm.normalisatie.identificatie import Identificatie
NU = datetime(2026, 12, 21, 15, tzinfo=timezone.utc)
# Alleen de identificatie van een voor de gedeelde cache nieuwe notering is toegestaan (EODHD, GLEIF).
bronlevering.haal_jaarcijfers = lambda code: {"EODHD": Bronbestand(NU, b"eodhd " + code.encode())}
TOEGESTAAN = {"GLEIF"}
def aanvulling(bron, _):
    assert bron in TOEGESTAAN, f"ongeoorloofde opvraag bij {bron}"
    return {"GLEIF": {"GLEIF": Bronbestand(NU, b"gleif")}, "ESEF": [("rapport.zip", Bronbestand(NU, b"esef"))]}[bron]
bronlevering.haal_aanvulling = aanvulling
bronlevering.normalisatie.identiteit = lambda bestanden, isin, code: Identificatie(
    "Energy", None, lei="TESTLEI0000000000040" if "GLEIF" in bestanden else None)
import broncache
BRON = "/projects/aim/proef-09f3-r5.N4kA/g2"
A, CA, B, CB = "US3724601055", "GPC.US", "DE000GPC0001", "GPC.DE"
LEI, CIK = "LEI:TESTLEI0000000000040", "CIK:40987"
basis = json.load(open(f"{BRON}/selecties/aangevuld.json"))
gpc = next(i for i in basis["leveringen"] if i["isin"] == A)
anderen = [i for i in basis["leveringen"] if i["isin"] != A]
lei = json.load(open("/projects/aim/proef-09f3-r5.N4kA/l1/selecties/naar-lei.json"))
leib = next(i for i in lei["leveringen"] if i["isin"] == A)["bestanden"]

def schrijf(map_, naam, extra):
    os.makedirs(f"{map_}/selecties", exist_ok=True)
    inhoud = json.dumps({"leveringen": anderen + extra}, indent=2).encode()
    d = hashlib.sha256(inhoud).hexdigest()
    open(f"{map_}/selecties/{naam}.json", "wb").write(inhoud)
    open(f"{map_}/selecties/{naam}.sha256", "w").write(f"{d}  selecties/{naam}.json\n")
    return d
def item(sleutel, isin, code, bestanden, vervangt=None):
    return {"id": 21, "onderneming": sleutel, "isin": isin, "code": code, "volledig": True,
            "bestanden": bestanden, **({"vervangt": vervangt} if vervangt else {})}
def run(map_, isin, code, lijst, d, naar, lokaal=None, opdracht="aanvullen"):
    uit = io.StringIO()
    with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
        status = broncache.main(map_, opdracht, isin, code, lijst, d, naar, lokaal)
    tekst = uit.getvalue()
    sleutel = next((r.split("Levering: ")[1].split(" ·")[0] for r in tekst.splitlines() if r.startswith("Levering: ")), None)
    vragen = next((r.split(": ", 1)[1] for r in tekst.splitlines() if r.startswith("Opvragen bij bronnen")), "?")
    return status, sleutel, tekst, vragen
def sha(map_, n): return hashlib.sha256(open(f"{map_}/selecties/{n}.json", "rb").read()).hexdigest()

fouten = totaal = 0
def check(label, ok):
    global fouten, totaal
    totaal += 1; fouten += not ok
    print(f"  {'ok  ' if ok else 'FOUT'} {label}")

for opzet, bij, eerst in itertools.product(("gekozen CIK-A", "gekozen LEI-B"), ("A", "B"), ("B", "A")):
    tweede = "A" if eerst == "B" else "B"
    print(f"## {opzet}; overgang bij {bij}; eerst {eerst} met lokaal, dan beide zonder lokaal")
    m = f"{UIT}/{opzet[-5:]}-{bij}-{eerst}"; shutil.rmtree(m, ignore_errors=True); os.makedirs(m)
    g, l = f"{m}/g", f"{m}/l"
    for c in (g, l): os.makedirs(c); os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{c}/bronnen")
    dA = schrijf(g, "aangevuld", [item(CIK, A, CA, gpc["bestanden"])])
    if opzet == "gekozen LEI-B":
        kies, dk = "kies", schrijf(g, "kies", [item(LEI, B, CB, leib)])
    else:
        kies, dk = "aangevuld", dA
    schrijf(l, "l-a", [item(LEI, A, CA, leib, [CIK] if bij == "A" else None)])
    schrijf(l, "l-b", [item(LEI, B, CB, leib, [CIK] if bij == "B" else None)])
    vraag = {"A": (A, CA), "B": (B, CB)}
    st, sl, t, v = run(g, *vraag[eerst], kies, dk, "nieuw", l)
    check(f"{eerst} met lokaal: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == "geen")
    lijst, d = ("nieuw", sha(g, "nieuw")) if os.path.exists(f"{g}/selecties/nieuw.json") else (kies, dk)
    if lijst == "nieuw":
        gpcs = [(i["onderneming"], i["isin"]) for i in json.load(open(f"{g}/selecties/nieuw.json"))["leveringen"] if "GPC" in i["code"]]
        check(f"nieuwe lijst: één levering per onderneming {gpcs}", len(gpcs) == 1 and gpcs[0][0] == LEI)
    for wie in (tweede, eerst):
        bekend = any(i["isin"] == vraag[wie][0] for n in os.listdir(f"{g}/selecties") if n.endswith(".json")
                     for i in json.load(open(f"{g}/selecties/{n}"))["leveringen"])
        st, sl, t, v = run(g, *vraag[wie], lijst, d, f"x-{wie}")
        check(f"{wie} zonder lokaal op {lijst}: {sl}, opvragen {v}{'' if bekend else ' (notering nieuw voor de gedeelde cache)'}, status {st}",
              st == 0 and sl == LEI and v == ("geen" if bekend else "EODHD, GLEIF"))
    st, sl, t, v = run(g, A, CA, "aangevuld", dA, "x-oud")
    check(f"A zonder lokaal op oude lijst aangevuld: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == "geen")
    # derde, werkelijk strijdige sleutel bij A
    schrijf(g, "strijdig", [item("CIK:99999", A, CA, gpc["bestanden"])])
    st, sl, t, v = run(g, A, CA, lijst, d, "x-strijdig")
    check(f"strijdige derde sleutel bij A stopt: status {st}", st == 1 and "verschillende ondernemingen" in t and "EODHD" not in t)
# LEI pas na identificatie bekend: gedeeld CIK bij A; lokaal lijst a met LEI (bij A of bij notering C) zonder
# overgang en lijst z met LEI bij A en vervangt CIK. De nieuwe notering B identificeert dezelfde LEI.
C, CC = "DE000GPC0002", "GPC.F"
for opdracht, x in itertools.product(("aanvullen", "verversen"), ("A", "C")):
    print(f"## na identificatie: {opdracht} B met lokaal; lijst a heeft LEI bij {x}")
    m = f"{UIT}/ident-{opdracht}-{x}"; shutil.rmtree(m, ignore_errors=True); os.makedirs(m)
    g, l = f"{m}/g", f"{m}/l"
    for c in (g, l): os.makedirs(c); os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{c}/bronnen")
    dA = schrijf(g, "aangevuld", [item(CIK, A, CA, gpc["bestanden"])])
    schrijf(l, "a", [item(LEI, *((A, CA) if x == "A" else (C, CC)), leib)])
    schrijf(l, "z", [item(LEI, A, CA, leib, [CIK])])
    TOEGESTAAN.add("ESEF") if opdracht == "verversen" else TOEGESTAAN.discard("ESEF")
    st, sl, t, v = run(g, B, CB, "aangevuld", dA, "nieuw", l, opdracht)
    check(f"B met lokaal: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI
          and v == ("EODHD, GLEIF" if opdracht == "aanvullen" else "EODHD, GLEIF, ESEF"))
    TOEGESTAAN.discard("ESEF")
    nieuw = json.load(open(f"{g}/selecties/nieuw.json"))["leveringen"]
    gpcs = [(i["onderneming"], i["isin"], i.get("vervangt")) for i in nieuw if "GPC" in i["code"]]
    check(f"nieuwe lijst: één levering per onderneming met voorgangers {gpcs}", len(gpcs) == 1 and gpcs[0][0] == LEI and gpcs[0][2] == [CIK])
    dn = sha(g, "nieuw")
    for wie, (isin, code) in (("A", (A, CA)), ("B", (B, CB))):
        bekend = any(i["isin"] == isin for i in nieuw)
        st, sl, t, v = run(g, isin, code, "nieuw", dn, f"x-{wie}")
        check(f"{wie} zonder lokaal op nieuw: {sl}, opvragen {v}, status {st}",
              st == 0 and sl == LEI and v == ("geen" if bekend or wie == "A" else "EODHD, GLEIF"))
    st, sl, t, v = run(g, A, CA, "aangevuld", dA, "x-oud")
    check(f"A zonder lokaal op oude lijst aangevuld: {sl}, opvragen {v}, status {st}", st == 0 and sl == LEI and v == "geen")
    schrijf(g, "strijdig", [item("CIK:99999", A, CA, gpc["bestanden"])])
    st, sl, t, v = run(g, A, CA, "nieuw", dn, "x-strijdig")
    check(f"strijdige derde sleutel bij A stopt: status {st}", st == 1 and "verschillende ondernemingen" in t and "EODHD" not in t)
print(f"RESULTAAT: {totaal - fouten}/{totaal} goed")
