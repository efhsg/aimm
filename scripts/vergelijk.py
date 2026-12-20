"""Vergelijk de uitkomsten van twee versies van AIMM op dezelfde opgeslagen leveringen.

Draait in het api-image (zie vergelijk.sh). Per versie speelt een eigen proces de stappen van
`app.verzamel` na met alleen de bestanden die per stap beschikbaar waren, en normaliseert en
analyseert elke volledige levering van de onderneming. Per onderdeel vergelijkt het de SHA-256
van de JSON met gesorteerde sleutels. Bij jaarcijfers en analyse volgt per levering, boekjaar en veld
elk verschil met de oude en nieuwe waarde; een lege waarde heet open, een ontbrekend veld afwezig.
Een technische fout bij het lezen of verwerken van een levering maakt de vergelijking ongeldig, ook als
beide versies dezelfde fout geven: de onderneming krijgt dan verwerkingsfout met levering en versie.
Status 0 alleen als alles gelijk is. Daarna volgt het aantal overige verschillen: zonder de verhoging
van `publicatiekeuze` en zonder nieuw toegevoegde velden `herkomst` met hun inhoud (afwezig → aanwezig).

    vergelijk.py <map>          <map>/referentie/aimm en <map>/huidig/aimm
    vergelijk.py reken <map>    (intern) de uitkomsten van één versie als JSON
"""

import hashlib
import json
import os
import subprocess
import sys
from dataclasses import asdict

PROEFSET = [
    ("Shell", "GB00BP6MXD84"), ("Ahold Delhaize", "NL0011794037"), ("Heineken", "NL0000009165"),
    ("TotalEnergies", "FR0000120271"), ("ASML", "NL0010273215"), ("Airbus", "NL0000235190"),
    ("ING", "NL0011821202"), ("ABN AMRO", "NL0011540547"), ("Nordea", "FI4000297767"),
    ("Santander", "ES0113900J37"), ("NN Group", "NL0010773842"), ("Sampo", "FI4000552500"),
    ("Tryg", "DK0060636678"), ("Apple", "US0378331005"), ("Alphabet", "US02079K3059"),
    ("Nike", "US6541061031"), ("Bank of America", "US0605051046"), ("Travelers", "US89417E1091"),
    ("Progressive", "US7433151039"), ("GPC", "US3724601055"),
]
ONDERDELEN = ["model", "identificatie", "jaarcijfers", "analyse",
              "identificatiebronnen", "aanvullende_bronnen", "bijlagen"]
# Van deze onderdelen toont de vergelijking ook elk veldverschil.
PER_VELD = ["jaarcijfers", "analyse"]
# De bestanden die app.verzamel per bron ophaalt; de rest van een levering zijn bijlagen.
PER_BRON = {"GLEIF": ("GLEIF", "FIRDS"), "SEC": ("SEC",)}


def _hash(waarde):
    tekst = json.dumps(waarde, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(tekst.encode()).hexdigest()


def _kenmerken(normalisatie, k):
    return {**asdict(k), "model": k.model, "onderneming": k.onderneming}


def _levering(normalisatie, analyse, levering):
    """Speel app.verzamel na voor één opgeslagen levering."""
    alle, isin, code = levering.bestanden, levering.isin, levering.code
    bestanden = {"EODHD": alle["EODHD"]}
    k = normalisatie.identiteit(bestanden, isin, code)
    stappen = [_kenmerken(normalisatie, k)]
    identificatiebronnen = normalisatie.identificatiebronnen(k, isin)
    for bron in identificatiebronnen:
        bestanden.update({n: alle[n] for n in PER_BRON.get(bron, ()) if n in alle})
        k = normalisatie.identiteit(bestanden, isin, code)
        stappen.append(_kenmerken(normalisatie, k))
    sleutel = normalisatie.onderneming(isin, [k])
    aanvullend = normalisatie.aanvullende_bronnen(k)
    for bron in aanvullend:
        bestanden.update({n: alle[n] for n in PER_BRON.get(bron, ()) if n in alle})
    bijlagen = normalisatie.bijlagen(k, bestanden)
    reeks = normalisatie.normaliseer(levering)
    return {
        "model": {"identificatie": k.model, "jaarcijfers": reeks.get("model")},
        "identificatie": {"stappen": stappen, "sleutel": sleutel},
        "jaarcijfers": reeks,
        "analyse": analyse.analyseer(reeks),
        "identificatiebronnen": identificatiebronnen,
        "aanvullende_bronnen": aanvullend,
        "bijlagen": bijlagen,
    }


def reken(map_):
    """De uitkomsten van de versie in `map_` per onderneming en onderdeel."""
    import aimm
    if not aimm.__file__.startswith(map_):
        raise SystemExit(f"Verkeerde versie geladen: {aimm.__file__}")
    import psycopg
    from psycopg.rows import dict_row
    from aimm import analyse, normalisatie
    from aimm.opslag import Jaarcijfers

    uitkomst = {}
    # Elke levering leest in een eigen transactie: een leesfout rolt alleen die terug, zodat
    # volgende leveringen en ondernemingen gewoon gelezen worden.
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row, autocommit=True) as db:
        opslag = Jaarcijfers(db)
        for naam, isin in PROEFSET:
            rij = db.execute("""
                SELECT r.onderneming FROM aandelen a JOIN registraties r ON r.aandeel = a.id WHERE a.isin = %s
            """, (isin,)).fetchone()
            leveringen = opslag.leveringen(rij["onderneming"]) if rij else []
            if not leveringen:
                uitkomst[naam] = {"ontbreekt": f"geen opgeslagen levering voor {isin}" if rij else
                                  f"geen aandeel met ISIN {isin} in de database"}
                continue
            per_onderdeel = {o: {} for o in ONDERDELEN}
            fouten = {}
            for id in leveringen:
                try:
                    with db.transaction():
                        levering = opslag.levering(id)
                    resultaat = _levering(normalisatie, analyse, levering)
                except Exception as fout:  # noqa: BLE001 - een fout maakt de vergelijking ongeldig
                    fouten[str(id)] = repr(fout)
                    continue
                for onderdeel in ONDERDELEN:
                    per_onderdeel[onderdeel][str(id)] = resultaat[onderdeel]
            uitkomst[naam] = {"leveringen": leveringen, "verwerkingsfout": fouten,
                              **{o: _hash(w) for o, w in per_onderdeel.items()},
                              "velden": {o: json.loads(json.dumps(per_onderdeel[o], default=str))
                                         for o in PER_VELD}}
    json.dump(uitkomst, sys.stdout)


def _versie(map_, versie):
    pad = os.path.join(map_, versie)
    proces = subprocess.run([sys.executable, os.path.abspath(__file__), "reken", pad],
                            env={**os.environ, "PYTHONPATH": pad}, cwd=pad,
                            capture_output=True, text=True, check=False)
    if proces.returncode:
        raise SystemExit(f"{versie}: {proces.stderr.strip()}")
    return json.loads(proces.stdout)


_AFWEZIG = object()


def _plat(waarde, pad=()):
    """Elk blad met zijn pad; een lijst van jaarrijen per boekjaar, anders per positie."""
    if isinstance(waarde, dict):
        if not waarde:
            yield pad, {}
        for sleutel, inhoud in waarde.items():
            yield from _plat(inhoud, (*pad, str(sleutel)))
    elif isinstance(waarde, list) and waarde and all(isinstance(r, dict) and "jaar" in r for r in waarde):
        for rij in waarde:
            yield from _plat({k: v for k, v in rij.items() if k != "jaar"}, (*pad, f"boekjaar {rij['jaar']}"))
    elif isinstance(waarde, list) and waarde and any(isinstance(r, (dict, list)) for r in waarde):
        for i, inhoud in enumerate(waarde):
            yield from _plat(inhoud, (*pad, f"[{i}]"))
    else:
        yield pad, waarde


def _toon(waarde):
    if waarde is _AFWEZIG:
        return "afwezig"
    if waarde is None:
        return "open"
    return json.dumps(waarde, ensure_ascii=False) if not isinstance(waarde, str) else waarde


def verschillen(oud, nieuw):
    """Per pad de oude en nieuwe waarde, alleen waar ze verschillen."""
    links, rechts = dict(_plat(oud)), dict(_plat(nieuw))
    for pad in sorted(links.keys() | rechts.keys()):
        a, b = links.get(pad, _AFWEZIG), rechts.get(pad, _AFWEZIG)
        if a != b:
            yield pad, a, b


def _veldverschillen(oud, nieuw):
    """De veldverschillen per onderdeel en levering. De analyse herhaalt de jaarcijfers niet."""
    gezien = set()
    for onderdeel in PER_VELD:
        for levering in sorted(oud[onderdeel].keys() | nieuw[onderdeel].keys(), key=int):
            for pad, a, b in verschillen(oud[onderdeel].get(levering, {}), nieuw[onderdeel].get(levering, {})):
                sleutel = levering, pad, _toon(a), _toon(b)
                if sleutel in gezien:
                    continue
                gezien.add(sleutel)
                yield onderdeel, levering, pad, a, b


def toegevoegd(pad, a, b):
    """Alleen de verhoogde versie of een nieuw veld `herkomst` met zijn inhoud."""
    if pad and pad[-1] == "publicatiekeuze" and isinstance(a, int) and isinstance(b, int) and b > a:
        return True
    return a is _AFWEZIG and "herkomst" in pad


def main(map_):
    referentie, huidig = _versie(map_, "referentie"), _versie(map_, "huidig")
    breedte = max(len(o) for o in ONDERDELEN)
    gelijk = True
    ongeldig = False
    overig = 0
    for naam, _ in PROEFSET:
        oud, nieuw = referentie[naam], huidig[naam]
        print(naam)
        if "ontbreekt" in oud or "ontbreekt" in nieuw:
            reden = oud.get("ontbreekt") or nieuw.get("ontbreekt")
            for onderdeel in ONDERDELEN:
                print(f"  {onderdeel:<{breedte}}  ontbreekt  {reden}")
            gelijk = False
            continue
        fouten = {"referentie": oud.get("verwerkingsfout", {}), "huidig": nieuw.get("verwerkingsfout", {})}
        if any(fouten.values()):
            # Ook dezelfde fout in beide versies: er is dan niets vergeleken.
            for levering in sorted(fouten["referentie"].keys() | fouten["huidig"].keys(), key=int):
                for versie, per_levering in fouten.items():
                    if levering in per_levering:
                        print(f"  verwerkingsfout  {naam} · levering {levering} · {versie}: {per_levering[levering]}")
            gelijk, ongeldig = False, True
            continue
        print(f"  {'leveringen':<{breedte}}  {', '.join(map(str, oud['leveringen']))}")
        for onderdeel in ONDERDELEN:
            status = "gelijk" if oud[onderdeel] == nieuw[onderdeel] else "verschil"
            gelijk &= status == "gelijk"
            print(f"  {onderdeel:<{breedte}}  {status}  {nieuw[onderdeel][:16]}")
        paden = {}
        for onderdeel, levering, pad, a, b in _veldverschillen(oud["velden"], nieuw["velden"]):
            if toegevoegd(pad, a, b):
                # Per soort pad één regel: het eerste deel tot en met `herkomst`, of de versie.
                eind = pad.index("herkomst") + 1 if "herkomst" in pad else len(pad)
                soort = (onderdeel, *(p for p in pad[:eind] if not p.startswith(("boekjaar ", "["))))
                paden[soort] = paden.get(soort, 0) + 1
                continue
            overig += 1
            print(f"    {onderdeel} · levering {levering} · {' · '.join(pad)}: {_toon(a)} → {_toon(b)}")
        for soort, aantal in sorted(paden.items()):
            print(f"    toegevoegd · {' · '.join(soort)} · {aantal} bladen")
    print("\nResultaat: " + ("alles gelijk" if gelijk else
                             "ongeldig door verwerkingsfouten" if ongeldig else "niet alles gelijk"))
    print(f"Overige verschillen na uitsluiting van publicatiekeuze en nieuwe herkomst: {overig}")
    return 0 if gelijk else 1


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "reken":
        reken(sys.argv[2])
    elif len(sys.argv) == 2:
        sys.exit(main(sys.argv[1]))
    else:
        raise SystemExit("Gebruik: vergelijk.py <map>")
