"""Vergelijk de uitkomsten van twee versies van AIMM op dezelfde leveringen uit de gedeelde broncache.

Draait in het api-image zonder netwerk en zonder database (zie vergelijk.sh). De huidige Opslag
leest de selectie, controleert vóór het rekenen haar SHA-256 en de aanwezigheid van elk bestand en
controleert elk bestand bij het lezen. Per versie ontvangt een eigen proces die leveringen en bouwt
er zijn eigen `Levering` van. Het speelt de stappen van `app.verzamel` na met alleen de bestanden die
per stap beschikbaar waren, en normaliseert en analyseert elke levering. Per onderdeel vergelijkt het
de SHA-256 van de JSON met gesorteerde sleutels. Bij jaarcijfers en analyse volgt per levering, boekjaar
en veld elk verschil met de oude en nieuwe waarde; een lege waarde heet open, een ontbrekend veld afwezig.
Een technische fout bij het lezen of verwerken van een levering maakt de vergelijking ongeldig, ook als
beide versies dezelfde fout geven: de onderneming krijgt dan verwerkingsfout met levering en versie.
Met AIMM_REKENUITVOER volgen ook de velden van beide versies; is alles gelijk, dan alleen die van
`huidig`, met de melding dat de referentie gelijk is. Status 0 alleen als alles gelijk is. Daarna volgt het aantal overige verschillen: zonder de verhoging
van `publicatiekeuze` en zonder nieuw toegevoegde velden `herkomst` met hun inhoud (afwezig → aanwezig).

    vergelijk.py <map> <cache> <selectie> <sha256>        <map>/referentie/aimm en <map>/huidig/aimm; <cache> alleen-lezen
    vergelijk.py lever <map> <cache> <selectie> <sha256>  (intern) de huidige Opslag levert de selectie
    vergelijk.py reken <versiemap>                (intern) de uitkomsten van één versie als JSON
"""

import hashlib
import json
import os
import pickle
import socket
import subprocess
import sys
import time
from dataclasses import asdict

ONDERDELEN = ["model", "identificatie", "jaarcijfers", "analyse",
              "identificatiebronnen", "aanvullende_bronnen", "bijlagen"]
# Van deze onderdelen toont de vergelijking ook elk veldverschil.
PER_VELD = ["jaarcijfers", "analyse"]
# De bestanden die app.verzamel per bron ophaalt; de rest van een levering zijn bijlagen.
PER_BRON = {"GLEIF": ("GLEIF", "FIRDS"), "SEC": ("SEC",), "ESEF-register": ("ESEF-register",)}


def _hash(waarde):
    tekst = json.dumps(waarde, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(tekst.encode()).hexdigest()


def _kenmerken(normalisatie, k):
    return {**asdict(k), "model": k.model, "onderneming": k.onderneming}


def _levering(normalisatie, analyse, levering):
    """Speel app.verzamel na voor één opgeslagen levering."""
    alle, isin, code = levering.bestanden, levering.isin, levering.code
    bestanden = {"EODHD": alle["EODHD"]}
    k = normalisatie.identiteit(bestanden, isin, code, levering.bevestiging)
    stappen = [_kenmerken(normalisatie, k)]
    identificatiebronnen = normalisatie.identificatiebronnen(k, isin)
    for bron in identificatiebronnen:
        bestanden.update({n: alle[n] for n in PER_BRON.get(bron, ()) if n in alle})
        k = normalisatie.identiteit(bestanden, isin, code, levering.bevestiging)
        stappen.append(_kenmerken(normalisatie, k))
    sleutel = normalisatie.onderneming(isin, [k])
    aanvullend = normalisatie.aanvullende_bronnen(k)
    for bron in aanvullend:
        bestanden.update({n: alle[n] for n in PER_BRON.get(bron, ()) if n in alle})
    bijlagen = normalisatie.bijlagen(k, bestanden)
    reeks = normalisatie.normaliseer(levering)
    uitkomst = analyse.analyseer(reeks)
    # Opslag bewaart beide als JSON; een waarde die dat niet is, maakt de levering ongeldig.
    json.dumps(reeks), json.dumps(uitkomst)
    return {
        "model": {"identificatie": k.model, "jaarcijfers": reeks.get("model")},
        "identificatie": {"stappen": stappen, "sleutel": sleutel},
        "jaarcijfers": reeks,
        "analyse": uitkomst,
        "identificatiebronnen": identificatiebronnen,
        "aanvullende_bronnen": aanvullend,
        "bijlagen": bijlagen,
    }


_POGINGEN = []


def _zonder_netwerk():
    """Weiger en tel elke netwerkverbinding; de vergelijking haalt nooit gegevens op."""
    def weiger(_, adres, *__):
        _POGINGEN.append(str(adres))
        raise OSError("De vergelijking maakt geen netwerkverbinding.")
    socket.socket.connect = socket.socket.connect_ex = weiger


def lever(map_, cache, selectie, verwacht):
    """Lever de gecontroleerde selectie via de publieke API van Opslag als stroom van eenvoudige waarden.

    Eerst de lijst of de reden waarom zij ontbreekt of ongeldig is, daarna per levering haar inhoud
    of de leesfout. Zo bouwt elke versie haar eigen `Levering` uit dezelfde invoer.
    """
    _zonder_netwerk()
    from aimm.opslag import Broncache, Ontbreekt
    uit = sys.stdout.buffer
    cache = Broncache(cache)
    try:
        leveringen = cache.selectie(selectie, verwacht)
    except Ontbreekt as fout:
        return pickle.dump({"ontbreekt": str(fout)}, uit)
    except (OSError, ValueError) as fout:
        return pickle.dump({"ongeldig": str(fout)}, uit)
    pickle.dump({"leveringen": [{k: v for k, v in l.items() if k != "bestanden"} for l in leveringen]}, uit)
    for item in leveringen:
        try:
            levering = cache.levering(item)
            def inhoud(van):
                return {naam: (b.opgehaald_op, pickle.PickleBuffer(b.buffer)) for naam, b in van.bestanden.items()}

            bestanden, bewijs = inhoud(levering), levering.bevestiging
            record = {"id": item["id"], "onderneming": levering.onderneming, "isin": levering.isin,
                      "code": levering.code, "bestanden": bestanden,
                      "bevestiging": bewijs and (bewijs.onderneming, bewijs.isin, bewijs.code, inhoud(bewijs))}
        except Exception as fout:  # noqa: BLE001 - een leesfout maakt de levering ongeldig
            record = {"id": item["id"], "fout": repr(fout)}
        pickle.dump(record, uit, protocol=5)
        uit.flush()
        record = levering = bewijs = None
    pickle.dump({"bronverzoeken": len(_POGINGEN)}, uit)


def reken(map_):
    """De uitkomsten van de versie in `map_` per onderneming en onderdeel, uit de stroom op stdin."""
    _zonder_netwerk()
    import aimm
    if not aimm.__file__.startswith(map_):
        raise SystemExit(f"Verkeerde versie geladen: {aimm.__file__}")
    from aimm import analyse, normalisatie
    from aimm.brondata import Bronbestand, Levering

    versie = os.path.basename(map_)
    invoer = sys.stdin.buffer
    kop = pickle.load(invoer)
    if "leveringen" not in kop:
        return json.dump({"invoer": kop}, sys.stdout)
    ondernemingen, van = {}, {}
    for item in kop["leveringen"]:
        ondernemingen.setdefault(item["onderneming"], []).append(item)
        van[str(item["id"])] = item["onderneming"]
    uitkomst, verwerkt, bronverzoeken = {}, 0, None
    per_levering = {}
    while True:
        try:
            record = pickle.load(invoer)
        except EOFError:
            break
        if "bronverzoeken" in record:
            bronverzoeken = record["bronverzoeken"]
            continue
        id_ = str(record["id"])
        if "fout" in record:
            per_levering[id_] = {"fout": record["fout"]}
        else:
            try:
                def bouw(onderneming, isin, code, bestanden, bevestiging=None):
                    return Levering(onderneming, isin, code,
                                    {n: Bronbestand(op, inhoud) for n, (op, inhoud) in bestanden.items()}, bevestiging)

                levering = bouw(record["onderneming"], record["isin"], record["code"], record["bestanden"],
                                record["bevestiging"] and bouw(*record["bevestiging"]))
                per_levering[id_] = _levering(normalisatie, analyse, levering)
                verwerkt += 1
            except Exception as fout:  # noqa: BLE001 - een fout maakt de vergelijking ongeldig
                per_levering[id_] = {"fout": repr(fout)}
        record = levering = None
        onderneming = van.get(id_)
        if onderneming and all(str(i["id"]) in per_levering for i in ondernemingen[onderneming]):
            verzoek = ", ".join(f"{i['isin']} {i['code']}" for i in ondernemingen[onderneming])
            print(f"{versie}: {onderneming} ({verzoek}) verwerkt ({len(uitkomst) + 1}/{len(ondernemingen)})",
                  file=sys.stderr, flush=True)
            uitkomst[onderneming] = _onderneming(ondernemingen[onderneming], per_levering)
    for onderneming, items in ondernemingen.items():
        uitkomst.setdefault(onderneming, _onderneming(items, per_levering))
    json.dump({"invoer": "gecontroleerd", "ondernemingen": uitkomst, "verwerkt": verwerkt,
               "bronverzoeken": None if bronverzoeken is None else bronverzoeken + len(_POGINGEN)},
              sys.stdout)


def _onderneming(items, per_levering):
    """Per onderdeel de hash over de leveringen van de onderneming, met het verzoek en de fouten."""
    ids = [str(i["id"]) for i in items]
    fouten = {i: per_levering[i]["fout"] if i in per_levering else "niet geleverd"
              for i in ids if "fout" in per_levering.get(i, {"fout": None})}
    resultaten = {i: per_levering[i] for i in ids if i not in fouten}
    per_onderdeel = {o: {i: r[o] for i, r in resultaten.items()} for o in ONDERDELEN}
    return {"leveringen": ids, "verzoek": [(i["isin"], i["code"]) for i in items], "verwerkingsfout": fouten,
            **{o: _hash(w) for o, w in per_onderdeel.items()},
            "velden": {o: json.loads(json.dumps(per_onderdeel[o], default=str)) for o in PER_VELD}}


def _start(map_, versie, cache, selectie, verwacht):
    """Start voor één versie de levering door de huidige Opslag en het rekenproces van die versie."""
    script, huidig, pad = os.path.abspath(__file__), os.path.join(map_, "huidig"), os.path.join(map_, versie)
    leverancier = subprocess.Popen([sys.executable, script, "lever", map_, cache, selectie, verwacht],
                                   env={**os.environ, "PYTHONPATH": huidig}, cwd=huidig, stdout=subprocess.PIPE)
    rekenaar = subprocess.Popen([sys.executable, script, "reken", pad],
                                env={**os.environ, "PYTHONPATH": pad}, cwd=pad,
                                stdin=leverancier.stdout, stdout=subprocess.PIPE, text=True)
    leverancier.stdout.close()
    return leverancier, rekenaar


def _versies(map_, cache, selectie, verwacht):
    processen = {v: _start(map_, v, cache, selectie, verwacht) for v in ("referentie", "huidig")}
    uitkomst = {}
    for versie, (leverancier, rekenaar) in processen.items():
        uit, _ = rekenaar.communicate()
        leverancier.wait()
        if rekenaar.returncode or leverancier.returncode:
            raise SystemExit(f"{versie}: rekenproces stopte met status {rekenaar.returncode}, "
                             f"levering met status {leverancier.returncode}")
        uitkomst[versie] = json.loads(uit)
    return uitkomst["referentie"], uitkomst["huidig"]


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


def main(map_, cache, selectie, verwacht):
    begin = time.monotonic()
    referentie, huidig = _versies(map_, cache, selectie, verwacht)
    print(f"Selectie {selectie}, SHA-256 {verwacht}")
    for invoer in (referentie["invoer"], huidig["invoer"]):
        if invoer != "gecontroleerd":
            soort, reden = next(iter(invoer.items()))
            print(f"\nResultaat: {soort}\n  {reden}")
            return 1
    breedte = max(len(o) for o in ONDERDELEN)
    gelijk = True
    ongeldig = False
    overig = gelijke_onderdelen = 0
    for naam, oud in referentie["ondernemingen"].items():
        nieuw = huidig["ondernemingen"][naam]
        print(f"{naam}  {', '.join(f'{isin} {code}' for isin, code in oud['verzoek'])}")
        print(f"  {'leveringen':<{breedte}}  {', '.join(f'{selectie} #{i}' for i in oud['leveringen'])}")
        fouten = {"referentie": oud["verwerkingsfout"], "huidig": nieuw["verwerkingsfout"]}
        if any(fouten.values()):
            # Ook dezelfde fout in beide versies: er is dan niets vergeleken.
            for levering in sorted(fouten["referentie"].keys() | fouten["huidig"].keys(), key=int):
                for versie, per_levering in fouten.items():
                    if levering in per_levering:
                        print(f"  verwerkingsfout  {naam} · {selectie} #{levering} · {versie}: "
                              f"{per_levering[levering]}")
            gelijk, ongeldig = False, True
            continue
        for onderdeel in ONDERDELEN:
            status = "gelijk" if oud[onderdeel] == nieuw[onderdeel] else "verschil"
            gelijk &= status == "gelijk"
            gelijke_onderdelen += status == "gelijk"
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
            print(f"    {onderdeel} · {selectie} #{levering} · {' · '.join(pad)}: {_toon(a)} → {_toon(b)}")
        for soort, aantal in sorted(paden.items()):
            print(f"    toegevoegd · {' · '.join(soort)} · {aantal} bladen")
    aantal = len(referentie["ondernemingen"])
    leveringen = sum(len(o["leveringen"]) for o in referentie["ondernemingen"].values())
    print("\nResultaat: " + ("alles gelijk" if gelijk else
                             "ongeldig door verwerkingsfouten" if ongeldig else "verschil"))
    print(f"Ondernemingen: {aantal}, gelijke onderdelen: {gelijke_onderdelen} van {aantal * len(ONDERDELEN)}")
    print(f"Verwerkte leveringen: referentie {referentie['verwerkt']} en huidig {huidig['verwerkt']} van {leveringen}")
    print(f"Bronverzoeken: referentie {referentie['bronverzoeken']}, huidig {huidig['bronverzoeken']}")
    print(f"Overige verschillen na uitsluiting van publicatiekeuze en nieuwe herkomst: {overig}")
    print(f"Rekentijd: {time.monotonic() - begin:.0f} s")
    if os.environ.get("AIMM_REKENUITVOER"):
        # Voor een bronproef uit dezelfde vergelijking: de jaarcijfers en analyse. Gelijke uitvoer
        # staat er één keer in, want beide versies samen zijn tientallen MB.
        versies = {"huidig": huidig} if gelijk else {"referentie": referentie, "huidig": huidig}
        if gelijk:
            print("Let op: alles is gelijk, dus de rekenuitvoer hieronder bevat alleen `huidig`; die geldt ook voor de referentie.")
        print("Rekenuitvoer: " + json.dumps({v: {n: o["velden"] for n, o in u["ondernemingen"].items()}
                                             for v, u in versies.items()}, ensure_ascii=False))
    return 0 if gelijk else 1


if __name__ == "__main__":
    if len(sys.argv) == 6 and sys.argv[1] == "lever":
        lever(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] == "reken":
        reken(sys.argv[2])
    elif len(sys.argv) == 5:
        sys.exit(main(*sys.argv[1:]))
    else:
        raise SystemExit("Gebruik: vergelijk.py <map> <cache> <selectie> <sha256>")
