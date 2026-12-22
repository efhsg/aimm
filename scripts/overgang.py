"""De eenmalige overgang van het eigen volume van de app naar de gedeelde broncache (zie overgang.sh en README).

    overnemen    neem de bestanden van de leveringen die blijven over uit het oude volume (/oud); alleen lezen in de database
    registreren  zet elke actuele volledige levering met bekend verzoek in het register
    vergelijken  bereken jaarcijfers en analyse opnieuw uit de broncache en vergelijk ze met wat het scherm toont
    opruimen     noem welke leveringen en bestanden verdwijnen; met `akkoord` verdwijnen ze

Elke stap kan opnieuw draaien. Status 0 alleen als de stap volledig is geslaagd.
"""

import json
import os
import sys

import psycopg

from aimm import analyse, normalisatie
from aimm.opruimen import beoordeel, ruim_op
from aimm.opslag import Aandelen, Broncache, Jaarcijfers, Ontbreekt, Vermelding, bewijs, broncache


def _naam(item):
    return f"{item['onderneming']} · {item['isin'] or 'verzoek onbekend'} {item['code'] or ''}".rstrip()


def registreerbaar(opslag):
    """Per actuele levering haar id en onderneming, of de reden waarom zij niet in het register komt."""
    goed, afgewezen = {}, {}
    rijen = [r for r in opslag.overzicht() if r["actueel"] and r["volledig"]]
    bevestigd = {r["isin"] for r in rijen if not r["huidig"].startswith("ISIN:")}
    for r in rijen:
        if not (r["isin"] and r["code"]):
            afgewezen[r["id"]] = "het oorspronkelijke verzoek is niet bekend"
            continue
        levering = opslag.levering(r["id"])
        kenmerken = normalisatie.identiteit(levering.bestanden, levering.isin, levering.code, levering.bevestiging)
        sleutel = normalisatie.onderneming(levering.isin, [kenmerken])
        if sleutel != r["onderneming"]:
            afgewezen[r["id"]] = f"de bewaarde identificatie geeft {sleutel}"
        elif sleutel.startswith("ISIN:") and r["isin"] in bevestigd:
            afgewezen[r["id"]] = "een bevestigde sleutel bij hetzelfde ISIN gaat voor"
        else:
            goed[r["id"]] = r["huidig"]
    return goed, afgewezen


def overnemen(db, cache, oud):
    db.execute("SET TRANSACTION READ ONLY")
    opslag = Jaarcijfers(db, oud)
    goed, _ = registreerbaar(opslag)
    oordeel = beoordeel(opslag, Jaarcijfers(db, cache).cache, geregistreerd=goed.values())
    items = [opslag.item(i) for i in oordeel.blijft] + [bewijs(opslag.item(i)) for i in oordeel.als_bewijs]
    nieuw, omvang, totaal = set(), 0, set()
    with cache.bewaren():
        for item in items:
            for b in [*item["bestanden"], *item.get("bevestiging", {}).get("bestanden", ())]:
                totaal.add(b["sha256"])
                if not cache.heeft(b["sha256"]):
                    nieuw.add(b["sha256"])
                    omvang += len(oud.lees({**b, "opgehaald_op": None}).buffer)
                    cache.neem_over(Vermelding(oud, "app", {**item, "bestanden": [b], "bevestiging": {}}))
            cache.levering(item)  # elk bestand uit de cache gelezen en tegen zijn SHA-256 gecontroleerd
            print(f"  gecontroleerd  {_naam(item)}, {len(item['bestanden'])} bestanden")
    print(f"Leveringen in de app: {len(oordeel.blijft) + len(oordeel.als_bewijs) + len(oordeel.weg)}, blijven: "
          f"{len(oordeel.blijft)}, alleen als bewijs: {len(oordeel.als_bewijs)}, vervallen later: {len(oordeel.weg)}")
    print(f"Bestanden: {len(totaal)} nodig, {len(nieuw)} nieuw in de cache ({omvang / 1e9:.2f} GB)")
    return 0


def registreren(db, cache, oud):
    opslag = Jaarcijfers(db, oud)
    # Leg eerst vast wat elke identificatie bevestigt, zolang ook het bewijs van oude leveringen leesbaar is.
    for id_ in opslag.onbeoordeeld():
        opslag.bewaar_bevestigt(id_, normalisatie.bevestigt(opslag.identificatie(id_)))
    db.commit()
    goed, afgewezen = registreerbaar(opslag)
    with cache.bewaren():
        for id_, sleutel in goed.items():
            cache.registreer(opslag.item(id_), opslag.voorgangers(sleutel))
            print(f"  in het register  #{id_} {_naam(opslag.item(id_))}")
    for id_, reden in afgewezen.items():
        print(f"  niet in het register  #{id_} {_naam(opslag.item(id_))}: {reden}")
    print(f"Geregistreerd: {len(goed)}, niet: {len(afgewezen)}")
    return 0


def _json(waarde):
    return json.loads(json.dumps(waarde))


def vergelijken(db, cache, _):
    opslag, verschillen = Jaarcijfers(db, cache), 0
    aandelen = Aandelen(db).lijst()
    for aandeel in aandelen:
        sleutel = opslag.onderneming(aandeel["id"])
        actueel = opslag.actuele_levering(sleutel) if sleutel else None
        if actueel is None:
            print(f"  geen cijfers  {aandeel['naam']} {aandeel['code']}")
            continue
        reeks = _json(normalisatie.normaliseer(opslag.levering(actueel)))
        gelijk = {"jaarcijfers": reeks == opslag.reeks(actueel),
                  "analyse": _json(analyse.analyseer(reeks)) == opslag.uitkomst(actueel, "verdienkracht"),
                  "keuze": normalisatie.gegevensbasis(opslag.reeksen(sleutel)) == actueel}
        anders = [onderdeel for onderdeel, ok in gelijk.items() if not ok]
        verschillen += bool(anders)
        print(f"  {'verschil in ' + ', '.join(anders) if anders else 'gelijk'}  {aandeel['naam']} {aandeel['code']}, "
              f"levering #{actueel}, {len(reeks['jaren'])} boekjaren, opgehaald {reeks['opgehaald_op'][:10]}")
    print(f"Resultaat: {len(aandelen) - verschillen} van {len(aandelen)} aandelen gelijk"
          + (". De oude opslag blijft in gebruik; ruim niets op." if verschillen else ""))
    return 1 if verschillen else 0


def opruimen(db, cache, _, akkoord=None):
    opslag = Jaarcijfers(db, cache)
    items = {r["id"]: (opslag.item(r["id"]), r["opgehaald_op"]) for r in opslag.overzicht()}
    oordeel = ruim_op(db, opslag, uitvoeren=akkoord == "akkoord")

    def regel(id_):
        item, tijd = items[id_]
        return f"#{id_} {_naam(item)}, opgehaald {tijd:%Y-%m-%d %H:%M}"

    if oordeel.gestopt:
        print(f"Er is niets opgeruimd. {oordeel.gestopt}")
        for id_, bronnen in oordeel.gemist.items():
            print(f"  mist {len(bronnen)} bestanden  {regel(id_)}")
        return 1
    for id_, reden in sorted(oordeel.blijft.items()):
        print(f"  blijft  {regel(id_)}: {reden}")
    for id_ in oordeel.als_bewijs:
        print(f"  blijft  {regel(id_)}: alleen de identificatie, als enig bewijs van LEI en CIK")
    for id_ in oordeel.weg:
        print(f"  weg     {regel(id_)}")
    for pad, omvang in oordeel.bestanden.items():
        print(f"  weg     bestand {pad.name}, {omvang} bytes")
    print(f"{'Opgeruimd' if akkoord == 'akkoord' else 'Te verwijderen'}: {len(oordeel.weg)} van {len(items)} leveringen "
          f"en {len(oordeel.bestanden)} bestanden ({sum(oordeel.bestanden.values()) / 1e9:.2f} GB)")
    return 0


STAPPEN = {"overnemen": overnemen, "registreren": registreren, "vergelijken": vergelijken, "opruimen": opruimen}

if __name__ == "__main__":
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as verbonden:
            sys.exit(STAPPEN[sys.argv[1]](verbonden, broncache(), Broncache("/oud"), *sys.argv[2:]))
    except (Ontbreekt, OSError, ValueError) as reden:
        print(f"Gestopt: {reden}")
        sys.exit(1)
