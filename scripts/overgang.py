"""De eenmalige overgang van het eigen volume van de app naar de gedeelde broncache (zie overgang.sh en README).

    vastleggen   leg per aandeel vast wat de app vóór de overgang toont
    overnemen    neem de bestanden van de leveringen die blijven over uit het oude volume (/oud); alleen lezen in de database
    registreren  zet elke actuele volledige levering met bekend verzoek in het register
    vergelijken  vergelijk elk aandeel met die uitgangssituatie, en de getoonde cijfers met een herberekening uit de cache
    terugzetten  vul bij een verschil het oude volume en de cache met elkaar aan, zodat de vorige versie en haar back-up verder kunnen
    afgerond     stop zolang de overgang nog niet is afgerond, vóór de herstelproef
    herstelcontrole  controleer een herstelde back-up (herstelproef.sh)
    opruimen     noem welke leveringen en bestanden verdwijnen; met `akkoord` verdwijnen ze

Elke stap kan opnieuw draaien. Status 0 alleen als de stap volledig is geslaagd,
3 bij een verschil met de uitgangssituatie.
"""

import json
import os
import sys
from hashlib import sha256

import psycopg

from aimm import analyse, normalisatie
from aimm.opruimen import beoordeel, ruim_op
from aimm.opslag import Aandelen, Broncache, Jaarcijfers, Ontbreekt, Uitgangssituatie, Vermelding, bewijs, broncache, kenmerk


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
        for digest in opslag.oude_bestanden() - totaal:
            totaal.add(digest)
            if not cache.heeft(digest):
                nieuw.add(digest)
                omvang += len(oud.lees({"bron": digest, "sha256": digest, "opgehaald_op": None}).buffer)
                cache.neem_over(Vermelding(oud, "app", {"bestanden": [{"bron": digest, "sha256": digest}]}))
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


def _vingerafdruk(waarde):
    return sha256(json.dumps(waarde, sort_keys=True).encode()).hexdigest()


def _stand(opslag, aandeel):
    """Wat de app nu voor dit aandeel toont: de gekozen levering met haar opgeslagen jaarcijfers en analyse."""
    sleutel = opslag.onderneming(aandeel["id"])
    actueel = opslag.actuele_levering(sleutel) if sleutel else None
    stand = {"naam": aandeel["naam"], "isin": aandeel["isin"], "code": aandeel["code"], "keuze": None}
    if actueel is None:
        return stand, None
    reeks, uitkomst = opslag.reeks(actueel), opslag.uitkomst(actueel, "verdienkracht")
    return {**stand, "keuze": kenmerk(opslag.item(actueel)), "jaarcijfers": _vingerafdruk(reeks),
            "analyse": _vingerafdruk(uitkomst), "boekjaren": len((reeks or {}).get("jaren", ())),
            "opgehaald": (reeks or {}).get("opgehaald_op")}, actueel


def vastleggen(db, cache, _):
    """Leg vóór de overgang per aandeel in de eigen database vast wat de app toont. Daarna ruimt de app niets op tot de overgang klaar is."""
    opslag, standen = Jaarcijfers(db, cache), []
    for aandeel in Aandelen(db).lijst():
        stand, actueel = _stand(opslag, aandeel)
        if actueel is not None and (normalisatie.verouderd(reeks := opslag.reeks(actueel))
                                    or analyse.verouderd(opslag.uitkomst(actueel, "verdienkracht"), reeks)):
            raise ValueError(f"De cijfers van {stand['naam']} zijn nog van een oudere versie. Open het aandeel eerst in AIMM.")
        standen.append(stand)
        print(f"  {stand['naam']} {stand['code']}: " + ("geen gekozen levering" if actueel is None else
              f"levering #{actueel}, {stand['boekjaren']} boekjaren, opgehaald {stand['opgehaald'][:10]}"))
    cache.blokkeer_opruimen()
    Uitgangssituatie(db).bewaar(standen)
    db.commit()
    print(f"Uitgangssituatie vastgelegd: {len(standen)} aandelen, waarvan "
          f"{sum(s['keuze'] is None for s in standen)} zonder gekozen levering")
    return 0


def _herberekend(opslag, sleutel, actueel):
    """Wat afwijkt als Normalisatie en Analyse de gekozen levering opnieuw uit de broncache verwerken."""
    if normalisatie.verouderd(bewaard := opslag.reeks(actueel)) or analyse.verouderd(opslag.uitkomst(actueel, "verdienkracht"), bewaard):
        return ["cijfers van een oudere versie; open het aandeel eerst in AIMM"]
    try:
        reeks = _json(normalisatie.normaliseer(opslag.levering(actueel)))
    except (Ontbreekt, OSError, ValueError) as fout:
        return [f"bronbestanden ({fout})"]
    gelijk = {"herberekende jaarcijfers": reeks == bewaard,
              "herberekende analyse": _json(analyse.analyseer(reeks)) == opslag.uitkomst(actueel, "verdienkracht"),
              "keuze van Normalisatie": normalisatie.gegevensbasis(opslag.reeksen(sleutel)) == actueel}
    return [onderdeel for onderdeel, ok in gelijk.items() if not ok]


def _vergelijk(db, cache, voor):
    """Het aantal aandelen dat afwijkt van `voor`, de vastgelegde uitgangssituatie, of van de eigen bronbestanden.
    Zonder `voor` telt alleen dat laatste."""
    opslag = Jaarcijfers(db, cache)
    nu = {a["isin"]: a for a in Aandelen(db).lijst()}
    telling = {"gelijk": 0, "zonder cijfers": 0, "nieuw": 0, "verschil": 0}
    los, voor = voor is None, {s["isin"]: s for s in voor or ()}
    for isin in [*voor, *(nu.keys() - voor.keys())]:
        eerder, aandeel = voor.get(isin), nu.get(isin)
        if aandeel is None:
            soort, uitleg = "verschil", "staat niet meer in de aandelenlijst"
        else:
            stand, actueel = _stand(opslag, aandeel)
            anders = _herberekend(opslag, opslag.onderneming(aandeel["id"]), actueel) if actueel is not None else []
            if eerder and eerder["keuze"]:
                anders += (["de gekozen levering is verdwenen"] if actueel is None else
                           [naam for veld, naam in (("keuze", "gekozen levering"), ("jaarcijfers", "getoonde jaarcijfers"),
                            ("analyse", "getoonde analyse")) if stand[veld] != eerder[veld]])
            uitleg = ", ".join(anders)
            nieuw = not los and not (eerder and eerder["keuze"])
            soort = "verschil" if anders else "zonder cijfers" if actueel is None else "nieuw" if nieuw else "gelijk"
        telling[soort] += 1
        a = aandeel or eerder
        print(f"  {soort}  {a['naam']} {a['code']}{f': {uitleg}' if uitleg else ''}")
    print("Resultaat: " + ", ".join(f"{aantal} {soort}" for soort, aantal in telling.items()))
    return telling["verschil"]


def vergelijken(db, cache, _):
    voor = Uitgangssituatie(db).lees()
    if voor is None:
        raise ValueError("Er is geen uitgangssituatie vastgelegd. Begin met voorbereiden.")
    return VERSCHIL if _vergelijk(db, cache, voor) else 0


def terugzetten(db, cache, oud):
    """Maak het oude volume en de broncache voor elk bestand uit de database gelijk.

    De vorige versie heeft zo ook wat sinds de release is bewaard. De back-up kopieert de cache en vindt daar ook
    de oude leveringen die `overnemen` bewust oversloeg."""
    nodig = sorted(Jaarcijfers(db, cache).bronbestanden())

    def vul_aan(doel, bron):
        nieuw = [s for s in nodig if not doel.heeft(s) and bron.heeft(s)]
        for s in nieuw:
            doel.neem_over(Vermelding(bron, None, {"bestanden": [{"bron": s, "sha256": s}]}))
        return len(nieuw)

    print(f"Oude opslag aangevuld met {vul_aan(oud, cache)} bestanden", flush=True)
    with cache.bewaren():
        print(f"Broncache aangevuld met {vul_aan(cache, oud)} bestanden")
    weg = [s for s in nodig if not oud.heeft(s)]
    print(f"{len(weg)} bestanden ontbreken in beide")
    return 1 if weg else 0


def afgerond(db, cache, _):
    """Tot het opruimen noemt de database ook oude leveringen die bewust niet zijn overgenomen. De back-up voor de
    herstelproef keurt dat terecht af."""
    if cache.overgang_loopt():
        raise ValueError("De overgang is niet afgerond; doe eerst opruimen akkoord.")
    return 0


def herstelcontrole(db, cache, _):
    """Controleer een herstelde back-up: elke levering in register en lijsten, elke levering uit de dump en elk aandeel."""
    aantal, opslag = cache.controleer_alles(), Jaarcijfers(db, cache)
    print(f"Register en lijsten: {aantal} leveringen volledig gelezen en gecontroleerd")
    fouten, ids = 0, [r["id"] for r in opslag.overzicht()]
    for item in map(opslag.item, ids):
        try:
            cache.levering(item)
        except (Ontbreekt, OSError, ValueError) as fout:
            fouten += 1
            print(f"  onvolledig  {_naam(item)}: {fout}")
    print(f"Database: {len(ids) - fouten} van {len(ids)} leveringen volledig gelezen en gecontroleerd")
    return VERSCHIL if _vergelijk(db, cache, None) or fouten else 0


def opruimen(db, cache, _, akkoord=""):
    uitvoeren, voor = akkoord == "akkoord", Uitgangssituatie(db).lees()
    if voor is None and uitvoeren:
        raise ValueError("Er is geen uitgangssituatie vastgelegd; de overgang is al afgerond of nog niet begonnen.")
    if voor is not None and _vergelijk(db, cache, voor):
        print("Er is niets opgeruimd.")
        return VERSCHIL
    db.commit()
    opslag = Jaarcijfers(db, cache)
    items = {r["id"]: (opslag.item(r["id"]), r["opgehaald_op"]) for r in opslag.overzicht()}
    oordeel = ruim_op(db, opslag, uitvoeren=uitvoeren, in_overgang=True)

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
    for item in oordeel.uit_register.values():
        print(f"  weg     alleen in het register: {_naam(item)}, opgehaald {max(b['opgehaald_op'] for b in item['bestanden'])[:16]}")
    for pad, omvang in oordeel.bestanden.items():
        print(f"  weg     bestand {pad.name}, {omvang} bytes")
    print(f"{'Opgeruimd' if uitvoeren else 'Te verwijderen'}: {len(oordeel.weg)} van {len(items)} leveringen in de app, "
          f"{len(oordeel.uit_register)} alleen in het register en {len(oordeel.bestanden)} bestanden "
          f"({sum(oordeel.bestanden.values()) / 1e9:.2f} GB)")
    if uitvoeren:
        if _vergelijk(db, cache, voor):
            return VERSCHIL
        # Eerst de blokkering: na een onderbreking hier kan de stap opnieuw.
        cache.geef_opruimen_vrij()
        Uitgangssituatie(db).verwijder()
        db.commit()
        print("De overgang is afgerond.")
    return 0


VERSCHIL = 3  # overgang.sh zet hierop de vorige versie met de oude opslag terug
STAPPEN = {"vastleggen": vastleggen, "overnemen": overnemen, "registreren": registreren, "vergelijken": vergelijken,
           "terugzetten": terugzetten, "opruimen": opruimen, "afgerond": afgerond,
           "herstelcontrole": herstelcontrole}

if __name__ == "__main__":
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as verbonden:
            sys.exit(STAPPEN[sys.argv[1]](verbonden, broncache(), Broncache("/oud"), *sys.argv[2:]))
    except (Ontbreekt, OSError, ValueError) as reden:
        print(f"Gestopt: {reden}")
        sys.exit(1)
