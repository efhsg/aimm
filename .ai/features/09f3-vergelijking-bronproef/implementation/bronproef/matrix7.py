"""R7: impliciete overgang van een geïsoleerde ISIN:-sleutel, uit ruwe lijsten zonder `vervangt`.

    matrix7.py <werkmap-code> <uitvoermap>

Gedeeld: een voorlopige ISIN:A-levering bij A. Lokaal: de onderneming (LEI of CIK) bij A en bij B,
zonder `vervangt`. Gekozen lijst: de oude lijst met ISIN:A, een lijst zonder GPC, of een lijst met
de onderneming bij B. Eerst A of eerst B met lokale cache, daarna A en B zonder lokale cache.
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
NU = datetime(2026, 12, 21, 15, tzinfo=timezone.utc)
BRON = "/projects/aim/proef-09f3-r5.N4kA/g2"
A, CA, B, CB = "US3724601055", "GPC.US", "DE000GPC0001", "GPC.DE"
LEI, CIK = "LEI:TESTLEI0000000000040", "CIK:40987"
DOEL = None
# Alleen identificatie is toegestaan: EODHD en GLEIF.
bronlevering.haal_jaarcijfers = lambda code: {"EODHD": Bronbestand(NU, b"eodhd " + code.encode())}
def aanvulling(bron, _):
    assert bron == "GLEIF", f"ongeoorloofde opvraag bij {bron}"
    return {"GLEIF": Bronbestand(NU, b"gleif")}
bronlevering.haal_aanvulling = aanvulling
bronlevering.normalisatie.identiteit = lambda bestanden, isin, code: (
    Identificatie("Energy", None, lei=LEI[4:] if "GLEIF" in bestanden else None) if DOEL == LEI
    else Identificatie("Energy", 40987))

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
def run(map_, isin, code, lijst, d, naar, lokaal=None):
    uit = io.StringIO()
    with contextlib.redirect_stdout(uit), contextlib.redirect_stderr(uit):
        status = broncache.main(map_, "aanvullen", isin, code, lijst, d, naar, lokaal)
    t = uit.getvalue()
    sl = next((r.split("Levering: ")[1].split(" ·")[0] for r in t.splitlines() if r.startswith("Levering: ")), None)
    v = next((r.split(": ", 1)[1] for r in t.splitlines() if r.startswith("Opvragen bij bronnen")), "?")
    return status, sl, t, v
def sha(map_, n): return hashlib.sha256(open(f"{map_}/selecties/{n}.json", "rb").read()).hexdigest()
def kent(g, isin):
    return any(i["isin"] == isin for n in os.listdir(f"{g}/selecties") if n.endswith(".json")
               for i in json.load(open(f"{g}/selecties/{n}"))["leveringen"])
def opzetten(m):
    shutil.rmtree(m, ignore_errors=True); os.makedirs(m)
    for c in ("g", "l"): os.makedirs(f"{m}/{c}"); os.symlink(os.path.realpath(f"{BRON}/bronnen"), f"{m}/{c}/bronnen")
    return f"{m}/g", f"{m}/l"

fouten = totaal = 0
def check(label, ok):
    global fouten, totaal
    totaal += 1; fouten += not ok
    print(f"  {'ok  ' if ok else 'FOUT'} {label}")

vraag = {"A": (A, CA), "B": (B, CB)}
for DOEL, gekozen, eerst in itertools.product((LEI, CIK), ("oud", "leeg", "kies"), ("A", "B")):
    print(f"## doel {DOEL}; gekozen lijst {gekozen}; eerst {eerst} met lokaal, dan A en B zonder lokaal")
    g, l = opzetten(f"{UIT}/{DOEL[:3]}-{gekozen}-{eerst}")
    dv = schrijf(g, "voorlopig", [item(f"ISIN:{A}", A, CA)])                   # ruwe ISIN:A-levering
    kies, dk = {"oud": ("voorlopig", dv), "leeg": ("leeg", schrijf(g, "leeg", [])),
                "kies": ("kies", schrijf(g, "kies", [item(DOEL, B, CB)]))}[gekozen]
    schrijf(l, "la", [item(DOEL, A, CA)]); schrijf(l, "lb", [item(DOEL, B, CB)])   # zonder vervangt
    st, sl, t, v = run(g, *vraag[eerst], kies, dk, "nieuw", l)
    check(f"{eerst} met lokaal: {sl}, opvragen {v}, status {st}", st == 0 and sl == DOEL and v == "geen")
    lijst, d = ("nieuw", sha(g, "nieuw")) if os.path.exists(f"{g}/selecties/nieuw.json") else (kies, dk)
    gpcs = [(i["onderneming"], i["isin"], i.get("vervangt")) for i in json.load(open(f"{g}/selecties/{lijst}.json"))["leveringen"] if "GPC" in i["code"]]
    check(f"lijst {lijst}: één levering, geen ISIN:A {gpcs}", len(gpcs) == 1 and gpcs[0][0] == DOEL)
    for wie in ("A", "B"):
        bekend = kent(g, vraag[wie][0])
        st, sl, t, v = run(g, *vraag[wie], lijst, d, f"x-{wie}")
        check(f"{wie} zonder lokaal op {lijst}: {sl}, opvragen {v}, status {st}",
              st == 0 and sl == DOEL and (v == "geen" if bekend else v in ("EODHD", "EODHD, GLEIF")))
    st, sl, t, v = run(g, A, CA, "voorlopig", dv, "x-voorlopig")
    check(f"A zonder lokaal op de ruwe lijst voorlopig: {sl}, opvragen {v}, status {st}", st == 0 and sl == DOEL and v == "geen")
    ander = "CIK:99999" if DOEL == LEI else "LEI:ANDERE0000000000001"
    schrijf(g, "strijdig", [item(ander, A, CA)])
    st, sl, t, v = run(g, A, CA, lijst, d, "x-strijdig")
    check(f"echte botsing {ander} bij A stopt: status {st}", st == 1 and "verschillende ondernemingen" in t and "EODHD" not in t)

for DOEL in (LEI, CIK):
    ander = "CIK:99999" if DOEL == LEI else "LEI:ANDERE0000000000001"
    print(f"## echte botsing vooraf: gedeeld {ander} bij A, lokaal {DOEL} bij A")
    g, l = opzetten(f"{UIT}/botsing-{DOEL[:3]}")
    dv = schrijf(g, "voorlopig", [item(ander, A, CA)]); schrijf(l, "la", [item(DOEL, A, CA)])
    st, sl, t, v = run(g, A, CA, "voorlopig", dv, "nieuw", l)
    check(f"A met lokaal stopt: status {st}", st == 1 and "verschillende ondernemingen" in t and "EODHD" not in t
          and not os.path.exists(f"{g}/selecties/nieuw.json"))
print(f"RESULTAAT: {totaal - fouten}/{totaal} goed")
