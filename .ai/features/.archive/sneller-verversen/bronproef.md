# Bronproef sneller verversen

Wat verandert er in de jaarcijfers als alleen de identificatie (EODHD, GLEIF) nieuw is?
Het script leest de gedeelde broncache alleen en vraagt niets op. De uitkomst staat in de
[spec](spec.md#bronproef).

Bewaar het script buiten de repository als `bronproef.py` en zet het pad in `PROEF`.
Draai daarna vanuit de hoofdmap van AIMM:

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" \
  -v /opt/dev/aim/aimm-cache:/broncache:ro -v "$PWD/backend:/code:ro" \
  -v "$PROEF:/proef.py:ro" --entrypoint python3 python:3-alpine -B /proef.py
```

```python
"""Leest de gedeelde broncache alleen en vraagt niets op."""
import dataclasses
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/code")
from aimm import normalisatie
from aimm.opslag import Broncache

IDENTIFICATIE = ("EODHD", "GLEIF")


def velden(waarde, pad=""):
    if isinstance(waarde, dict):
        for naam in waarde:
            yield from velden(waarde[naam], f"{pad}.{naam}")
    elif isinstance(waarde, list):
        for nummer, deel in enumerate(waarde):
            yield from velden(deel, f"{pad}[{nummer}]")
    else:
        yield pad, waarde


def moment(item):
    return max(b["opgehaald_op"] for b in item["bestanden"])


cache = Broncache(Path("/broncache"), None, normalisatie.voorlopig)
per_onderneming = {}
for v in [*cache.register(), *cache.lijsten()]:
    if v.item.get("volledig", True):
        sleutel = json.dumps(v.item["bestanden"], sort_keys=True)
        per_onderneming.setdefault(v.item["onderneming"], {})[sleutel] = v.item

for items in per_onderneming.values():
    reeks = sorted(items.values(), key=moment)
    for eerder, later in zip(reeks, reeks[1:]):
        a, b = cache.levering(eerder), cache.levering(later)
        if a.bestanden["EODHD"].digest == b.bestanden["EODHD"].digest:
            continue
        gelijk = (normalisatie.identiteit(a.bestanden, a.isin, a.code, a.bevestiging)
                  == normalisatie.identiteit(b.bestanden, b.isin, b.code, b.bevestiging))
        begin = time.time()
        nieuw = dict(velden(normalisatie.normaliseer(b)))
        duur = time.time() - begin
        gemengd = {**b.bestanden, **{n: a.bestanden[n] for n in IDENTIFICATIE if n in a.bestanden}}
        oud = dict(velden(normalisatie.normaliseer(dataclasses.replace(b, bestanden=gemengd, isin=a.isin, code=a.code))))
        print(f"{a.code} -> {b.code}: identificatie gelijk {gelijk}, normaliseren {duur:.1f} s")
        for veld in sorted(oud.keys() | nieuw.keys()):
            if oud.get(veld) != nieuw.get(veld):
                print(f"    {veld}: {oud.get(veld)} -> {nieuw.get(veld)}")
```
