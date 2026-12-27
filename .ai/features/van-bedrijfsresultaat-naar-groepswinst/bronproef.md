# Bronproef — winstbelasting in de opgeslagen XBRL

Hoort bij de [spec](spec.md#bronproef). Het script leest alleen de gedeelde broncache en schrijft niets.
Het telt per onderneming in het register, over de laatste vijf boekjaren, of winst vóór belasting en
winstbelasting als standaardpost voor de hele groep zijn gemeld en of zij samen de groepswinst geven.

Bewaar het script als `bronproef.py` buiten de repository en draai het vanuit die map:

```sh
python3 -I bronproef.py /opt/dev/aim/aimm-cache
python3 -I bronproef.py /opt/dev/aim/aimm-cache --bedragen
```

De tweede opdracht toont ook de gemelde bedragen per boekjaar, in miljoenen.

```python
"""Bronproef: staan winst vóór belasting en winstbelasting als standaardbegrip in de opgeslagen XBRL?

Leest alleen.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

cache = sys.argv[1]

VOOR = re.compile(r"^(ifrs-full:ProfitLossBeforeTax|us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
                  r"(ExtraordinaryItemsNoncontrollingInterest|MinorityInterestAndIncomeLossFromEquityMethodInvestments))$")
BELASTING = re.compile(r"^(ifrs-full:IncomeTaxExpenseContinuingOperations|us-gaap:IncomeTaxExpenseBenefit)$")
WINST = re.compile(r"^(ifrs-full:ProfitLoss|us-gaap:ProfitLoss|us-gaap:NetIncomeLoss)$")
RESULTAAT = re.compile(r"^(ifrs-full:ProfitLossFromOperatingActivities|us-gaap:OperatingIncomeLoss)$")
SOORTEN = (("voor", VOOR), ("belasting", BELASTING), ("winst", WINST), ("resultaat", RESULTAAT))


def dag(tekst):
    return datetime.date.fromisoformat(tekst[:10])


def soort(begrip):
    return next((naam for naam, patroon in SOORTEN if patroon.match(begrip)), None)


def uit_json(inhoud):
    """Feiten zonder extra dimensie uit xBRL-JSON: (soort, begrip, einddag, waarde)."""
    feiten = json.loads(inhoud).get("facts", {})
    for feit in feiten.values():
        dim = feit.get("dimensions", {})
        if set(dim) - {"concept", "entity", "period", "unit"}:
            continue
        s = soort(dim.get("concept", ""))
        periode = dim.get("period", "")
        if not s or "/" not in periode:
            continue
        start, eind = (dag(p) for p in periode.split("/"))
        if (eind - start).days < 350:
            continue
        try:
            waarde = float(feit["value"])
        except (TypeError, ValueError, KeyError):
            continue
        # xBRL-JSON noemt het einde als middernacht van de dag erna.
        yield s, dim["concept"], eind - datetime.timedelta(days=1), waarde


CONTEXT = re.compile(r"<(?:\w+:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:\w+:)?context>", re.S)
FEIT = re.compile(r"<((?:us-gaap|ifrs-full):\w+)\b([^>]*)>([^<]*)</\1>")


def uit_xml(tekst):
    """Feiten zonder segment uit een XBRL-instantie."""
    contexten = {}
    for sleutel, binnen in CONTEXT.findall(tekst):
        if "segment" in binnen or "scenario" in binnen:
            continue
        start = re.search(r"startDate>\s*([\d-]+)", binnen)
        eind = re.search(r"endDate>\s*([\d-]+)", binnen)
        if start and eind and (dag(eind.group(1)) - dag(start.group(1))).days >= 350:
            contexten[sleutel] = dag(eind.group(1))
    for begrip, kenmerken, waarde in FEIT.findall(tekst):
        s = soort(begrip)
        ref = re.search(r"contextRef=\"([^\"]+)\"", kenmerken)
        if not s or not ref or ref.group(1) not in contexten:
            continue
        try:
            yield s, begrip, contexten[ref.group(1)], float(waarde)
        except ValueError:
            continue


def lees(sha):
    with open(os.path.join(cache, "bronnen", sha[:2], sha), "rb") as f:
        return f.read()


per_onderneming = {}
for pad in sorted(glob.glob(os.path.join(cache, "register", "*.json"))):
    levering = json.load(open(pad))
    jaren = per_onderneming.setdefault((levering.get("onderneming"), levering.get("code")), collections.defaultdict(dict))
    for bestand in levering.get("bestanden", []):
        naam = bestand["bron"]
        if naam.endswith("_htm.xml"):
            feiten = uit_xml(lees(bestand["sha256"]).decode("utf-8", "replace"))
        elif naam.endswith(".json") and "/ESEF/" in naam:
            try:
                feiten = list(uit_json(lees(bestand["sha256"])))
            except (ValueError, AttributeError):
                continue
        else:
            continue
        for s, begrip, eind, waarde in feiten:
            # Het nieuwste bestand per naam wint niet aantoonbaar; bewaar daarom elke gemelde waarde.
            jaren[eind].setdefault(s, {}).setdefault(begrip.split(":")[1], set()).add(waarde)

print("code | jaren | voor belasting | belasting | sluit (voor − belasting = winst) | bedrijfsresultaat gemeld")
for (onderneming, code), jaren in sorted(per_onderneming.items(), key=lambda p: p[0][1] or ""):
    laatste = sorted(jaren)[-5:]
    if not laatste:
        print(f"{code} | geen XBRL-jaarfeiten in deze levering")
        continue
    voor = sum("voor" in jaren[j] for j in laatste)
    bel = sum("belasting" in jaren[j] for j in laatste)
    res = sum("resultaat" in jaren[j] for j in laatste)
    sluit, open_ = 0, []
    for j in laatste:
        f = jaren[j]
        if not {"voor", "belasting", "winst"} <= set(f):
            continue
        v = [w for ws in f["voor"].values() for w in ws]
        b = [w for ws in f["belasting"].values() for w in ws]
        w = [x for ws in f["winst"].values() for x in ws]
        if any(abs(a - c - d) <= max(1.0, abs(d) * 1e-6) for a in v for c in b for d in w):
            sluit += 1
        else:
            open_.append(f"{j.year}: {min(v):.0f} − {min(b):.0f} ≠ {sorted(w)}")
    begrippen = sorted({b for j in laatste for b in jaren[j].get("voor", {})})
    print(f"{code} | {laatste[0].year}–{laatste[-1].year} | {voor}/{len(laatste)} {','.join(x[:60] for x in begrippen)} | "
          f"{bel}/{len(laatste)} | {sluit}/{len(laatste)} | {res}/{len(laatste)}")
    for regel in open_:
        print("    niet sluitend ·", regel)

if len(sys.argv) > 2 and sys.argv[2] == "--bedragen":
    print()
    print("code | boekjaar eindigt | winstbelasting | winst vóór belasting | groepswinst (XBRL)")
    for (onderneming, code), jaren in sorted(per_onderneming.items(), key=lambda p: p[0][1] or ""):
        for j in sorted(jaren)[-5:]:
            f = jaren[j]
            toon = lambda s: "; ".join(f"{b[:28]}={'/'.join(f'{w / 1e6:.1f}' for w in sorted(ws))}" for b, ws in f.get(s, {}).items()) or "—"
            print(f"{code} | {j} | {toon('belasting')} | {toon('voor')} | {toon('winst')}")
```
