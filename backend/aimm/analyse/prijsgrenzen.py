"""Het jaarrendement dat uit de koers volgt en de prijzen die bij de eigen normen passen.

Rekent met de ongeronde jaarpaden van `waardering` en verandert ze niet, volgens docs/theorie/ondernemingen/rekenkader.md, A.6 en
A.8 tot en met A.10. De belegger levert gewichten, verkoopaannames, normen en de toets van kredietvoorwaarden. Percentages staan in
procenten, bedragen per aandeel in de rekenvaluta. Wat ontbreekt, laat alleen open wat ervan afhangt; een geblokkeerd pad valt nooit weg.
"""

import json
from decimal import Decimal
from hashlib import sha256

from .waardering import PADEN, _d, _json, _koers, _nl, aanspraakreden

NORMEN = {"koop": Decimal(10), "houd": Decimal(5)}
HORIZON = 5
WIJZEN = ("vervolgwaarde", "verhouding", "eigen")
_HALVERINGEN = 120
_LEEG = {"horizon": None, "koopnorm": None, "houdnorm": None, "houdnorm_uit": False, "normmotivering": "",
         "gewichten": {"waarden": {}, "motivering": "", "bij": None}, "ontvangst": {"motivering": "", "bij": None},
         "verkoop": {}, "realisatie": None, "peil": None, "krediet": {}}


def van_berekening(basis, invoer, uitkomst):
    """De grenzen van een berekening: die bij haar uitkomst staan, blijven gelden; alleen als zij ontbreken, volgen zij uit invoer en `basis`,
    de letterlijke tekst van de grondslag. Openen en vergelijken met een besluit gebruiken allebei deze."""
    return uitkomst.get("persoonlijk") or prijsgrenzen(invoer, json.loads(basis), uitkomst)


def prijsgrenzen(invoer, basis, uitkomst):
    """`uitkomst`: wat `waardeer` bij deze invoer gaf, ook als die eerder is bewaard. Zonder persoonlijke invoer blijft open wat de belegger kiest."""
    p = _LEEG | (invoer.get("persoonlijk") or {})
    n, versies = invoer["jaren"], _versies(invoer, basis, uitkomst)
    koop, houd, normen = _normen(p)
    uit = {"versies": versies, "normen": normen}
    h = p["horizon"] or min(HORIZON, n)
    if not 1 <= h <= n:
        return _json({**uit, "stand": "open", "redenen": [{"paden": [], "tekst": f"Je horizon van {h} jaar past niet binnen de prognose van {n} jaar."}]})
    koers = _d(uitkomst["koers"].get("waarde"))
    # Alleen een koers die `waardeer` met haar wisselkoers en datum goedkeurde, draagt een omgerekende grens.
    wissel = None if koers is None else _d(invoer["start"]["wisselkoers"]) if basis["koersvaluta"] != basis["rekenvaluta"] else Decimal(1)
    verhouding = _verhouding(p["peil"] or invoer["start"], invoer, basis, uitkomst)
    gewichten, gewichtreden = _gewichten(p["gewichten"]["waarden"])

    paden, blokkades, gaten, voorbehouden = {}, [], [], []
    for pad in PADEN:
        ontvangsten, reden = _ontvangsten(pad, h, invoer, uitkomst)
        sleutel, keuze = _keuze(p["verkoop"], pad, "wijze")
        verkopen = {wijze: _verkoop(wijze, pad, h, uitkomst, verhouding, keuze) for wijze in WIJZEN}
        verkoop, verkoopreden = verkopen.get(keuze.get("wijze"), (None, "Kies een verkoopaanname."))
        krediet = _krediet(p["krediet"], pad, versies)
        dicht, open_ = _financierbaar(uitkomst["paden"][pad], krediet, n)
        paden[pad] = rij = {"gewicht": gewichten and gewichten[pad] * 100, "ontvangsten": ontvangsten, "verkoop": verkoop, "wijze": keuze.get("wijze"), "sleutel": sleutel,
                            "vervolgwaarde": verkopen["vervolgwaarde"][0], "bij_verhouding": verkopen["verhouding"][0], "krediet": krediet, "geblokkeerd": bool(dicht),
                            # Per pad, ook bij gewicht nul: `positie` toetst het stresspad los van de weging.
                            "blokkades": dicht, "mist": [t for t in (reden, None if reden else verkoopreden) if t], "voorbehouden": open_}
        if ontvangsten and verkoop is not None:
            rij["verkoopverhouding"] = _als_verhouding(verkoop, [(Decimal(1), _jaar(pad, h, uitkomst))])
            if not dicht and koop is not None:
                rij["modelprijs"] = _contant(_reeks(ontvangsten, verkoop), koop)
                rij["bijdrage"] = gewichten and gewichten[pad] * rij["modelprijs"]
        # Een pad met gewicht nul telt nergens in mee; een ander pad verdwijnt nooit stil uit de weging.
        if gewichten and gewichten[pad]:
            blokkades += [(pad, t) for t in dicht]
            gaten += [(pad, t) for t in rij["mist"]]
            voorbehouden += [(pad, t) for t in open_]
    mee = [pad for pad in PADEN if gewichten and gewichten[pad]]
    if gewichtreden:
        gaten = [(None, gewichtreden)]
    stand = "geblokkeerd" if blokkades else "open" if gaten else "voorwaardelijk" if voorbehouden else "bruikbaar"
    uit |= {"horizon": h, "stand": stand, "redenen": _groepeer(blokkades or gaten), "voorbehouden": _groepeer(voorbehouden), "paden": paden, "verhouding": verhouding}

    def weeg(per_pad):
        return None if not mee or any(per_pad[pad] is None for pad in mee) else sum(gewichten[pad] * per_pad[pad] for pad in mee)

    uitkeringen = [weeg({pad: paden[pad]["ontvangsten"] and paden[pad]["ontvangsten"][t] for pad in mee}) for t in range(h)]
    uitkeringen = None if not mee or None in uitkeringen else uitkeringen

    def bij(verkopen, normen=(koop, houd)):
        """De gewogen uitkomst bij een verkoopprijs per pad. Een blokkade laat alleen het technische rendement staan."""
        verkoop = weeg(verkopen)
        if uitkeringen is None or verkoop is None:
            return {"verkoop": verkoop}
        reeks = _reeks(uitkeringen, verkoop)
        rendement = _rendement(reeks, koers) if koers is not None else None
        res = {"verkoop": verkoop, "rendement": rendement, "voorwaardelijk": bool(voorbehouden)}
        if stand == "geblokkeerd":
            return res
        for naam, norm in zip(NORMEN, normen):
            if norm is not None and (grens := _contant(reeks, norm)):
                res[f"{naam}grens"] = {"waarde": grens, "in_koersvaluta": grens / wissel if wissel else None, "afstand": (grens / koers - 1) * 100 if koers is not None else None}
        # Koers en grens beslissen, niet de benaderde rentevoet: op de grens zelf is de norm precies gehaald.
        if rendement is not None:
            res["haalt"] = next((naam for naam, norm in zip(NORMEN, normen) if norm is not None and koers <= _contant(reeks, norm)), "geen")
        return res

    eigen = {pad: paden[pad]["verkoop"] for pad in PADEN}
    uit |= {"uitkeringen": uitkeringen, **bij(eigen)}
    if uit.get("rendement") is None:
        uit["rendementreden"] = (uitkomst["koers"]["reden"] if koers is None else "Er zijn geen ontvangsten. Er bestaat geen bruikbare rentevoet; je inleg gaat verloren."
                                 if not gaten and not blokkades else None)
    # Per jaar en voor de verkoop wat zij nu waard zijn bij elke norm; samen zijn ze de grens.
    uit["opbouw"] = {naam: [c / (1 + norm / 100) ** t for t, c in (*enumerate(uitkeringen, 1), (h, uit["verkoop"]))]
                     for naam, norm in (("koop", koop), ("houd", houd)) if f"{naam}grens" in uit}
    uit["zone"] = _zone(uit, koop, houd, normen)
    if normen["wijkt_af"]:
        uit["standaard"] = {**(s := bij(eigen, tuple(NORMEN.values()))), "zone": _zone({**uit, "haalt": s.get("haalt")}, *NORMEN.values(), {})}
    uit["varianten"] = _varianten(paden, mee, p, bij)
    if uitkeringen is not None and koers is not None:
        met = {pad: (gewichten[pad], _jaar(pad, h, uitkomst), paden[pad]) for pad in mee}
        uit["vereist"] = {naam: _vereist(koers, uitkeringen, norm, uit["verkoop"], met) for naam, norm in (("koop", koop), ("quitte", Decimal(0))) if norm is not None}
    return _json({**uit, "herzien": _herzien(p, h, versies), "onderbouwing": _zonder_onderbouwing(p, normen)})


def _versies(invoer, basis, uitkomst):
    """Per pad een kenmerk van alles waarop het rust. De toetskoers hoort daar niet bij: die verandert geen pad."""
    gedeeld = [invoer["jaren"], invoer["aanspraken"], {k: invoer["start"][k] for k in ("aandelen", "omzet", "kas", "schuld")},
               uitkomst["kapitaal"], basis["jaren"], basis["rekenvaluta"]]
    maak = lambda *deel: sha256(json.dumps(deel, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    per_pad = {pad: maak(gedeeld, uitkomst["aannames"][pad]) for pad in PADEN}
    return {"alle": maak(per_pad), **per_pad}


def grondslag(invoer, basis, uitkomst, pad):
    """Dezelfde aannames als waarop de versie van het pad rust, maar leesbaar: per veld de waarden, zodat te zeggen is wat er veranderde."""
    return {**uitkomst["aannames"][pad], "jaren": [str(invoer["jaren"])], "aanspraken": [invoer["aanspraken"]],
            **{k: [invoer["start"][k]] for k in ("aandelen", "omzet", "kas", "schuld")}, **{k: [p["waarde"]] for k, p in invoer["kapitaal"].items()},
            "jaarcijfers": [sha256(json.dumps(basis["jaren"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()]}


def _normen(p):
    """(koopnorm, houdnorm, wat ervan te tonen is). Een norm die niet kan, is None; een uitgezette houdnorm ook."""
    koop, houd = ((_d(p[f"{naam}norm"]) if p[f"{naam}norm"] is not None else norm) for naam, norm in NORMEN.items())
    uit = {"koop": koop, "houd": None if p["houdnorm_uit"] else houd, "standaard": dict(NORMEN), "wijkt_af": bool(p["houdnorm_uit"] or koop != NORMEN["koop"] or houd != NORMEN["houd"])}
    if koop < 0:
        return None, None, {**uit, "reden": "De koopnorm is minstens 0%."}
    if p["houdnorm_uit"]:
        return koop, None, uit
    if not 0 <= houd <= koop:
        return koop, None, {**uit, "reden": f"De houdnorm van {_nl(houd)}% ligt niet tussen 0% en je koopnorm van {_nl(koop)}%."}
    return koop, houd, uit


def _gewichten(waarden):
    """De genormaliseerde gewichten, of waarom er geen weging is."""
    gegeven = {pad: _d(waarden.get(pad)) for pad in PADEN}
    if mist := [PADEN[pad] for pad, w in gegeven.items() if w is None]:
        return None, f"Er is nog geen gewicht voor: {', '.join(mist)}. Vul 0 in voor een pad dat niet meetelt."
    if any(w < 0 for w in gegeven.values()):
        return None, "Een gewicht is minstens 0."
    if not (som := sum(gegeven.values())):
        return None, "De gewichten zijn samen nul. Geef minstens één pad een gewicht."
    return {pad: w / som for pad, w in gegeven.items()}, None


def _keuze(deel, pad, veld):
    """Een leeg pad volgt wat voor alle paden geldt."""
    sleutel = pad if (deel.get(pad) or {}).get(veld) else "alle"
    return sleutel, _actief(deel.get(sleutel) or {}, veld)


def verkoopkeuze(persoonlijk, pad):
    """(waar de verkoop van dit pad is gekozen, de gekozen wijze met haar onderbouwing)."""
    return _keuze(persoonlijk["verkoop"], pad, "wijze")


def _actief(aanname, veld):
    """Alleen wat bij de gekozen wijze hoort: haar eigen bedragen, onderbouwing en vastlegging. Een andere keuze in hetzelfde vak telt nergens mee."""
    return {veld: gekozen, **aanname["keuzes"][gekozen]} if (gekozen := aanname.get(veld)) else {}


def _jaar(pad, t, uitkomst):
    """Jaar `t` van een pad met wat A.9 vraagt: de kasstroom voor aandeelhouders na rente en alle beloning, zonder rente op kas en
    zonder eenmalige uitgave, en de kas boven de buffer na uitkering. None als het pad niet zover reikt."""
    jaren = uitkomst["paden"][pad].get("jaren") or []
    if len(jaren) < t or "aandelen" not in jaren[t - 1]:
        return None
    j, tarief = {k: _d(w) for k, w in jaren[t - 1].items() if k != "jaar"}, [_d(w) for w in uitkomst["aannames"][pad]["belasting"]]
    voor_belasting = j["resultaat"] - j["rente"]
    winst = voor_belasting - max(voor_belasting, Decimal(0)) * tarief[min(t, len(tarief)) - 1] / 100
    return {"kasstroom": winst - j["herinvestering"] - j["beloning"], "overtollig": j["kas"] - j["buffer"], "aandelen": j["aandelen"]}


def _verhouding(peil, invoer, basis, uitkomst):
    """A.9: hoeveel keer de kasstroom van prognosejaar 1 in het basispad de markt op de peildatum betaalt. De peilkoers staat los van de
    toetskoers, zodat een andere toetskoers de verkoopaanname niet verandert."""
    uit = {"koers": peil["koers"], "datum": peil["koersdatum"]}
    koers, reden = _koers({k: _d(peil[k]) for k in ("koers", "wisselkoers")}, peil, basis)
    aandelen, kas, buffer = _d(invoer["start"]["aandelen"]), _d(invoer["start"]["kas"]), _d(uitkomst["aannames"]["basis"]["buffer"][0])
    eerste = _jaar("basis", 1, uitkomst)
    if koers is None:
        return {**uit, "reden": f"Bij de peilkoers: {reden}"}
    if eerste is None or kas is None or buffer is None or not aandelen:
        return {**uit, "reden": "Jaar 1 van het basispad is nog niet volledig berekend."}
    uit |= {"koers_rekenvaluta": koers, "aandelen": aandelen, "overtollig": kas - buffer, "kasstroom": eerste["kasstroom"]}
    if eerste["kasstroom"] <= 0 or koers * aandelen <= uit["overtollig"]:
        return {**uit, "reden": "In jaar 1 van het basispad blijft er geen positieve kasstroom over om de koers mee te vergelijken."}
    return {**uit, "waarde": (koers * aandelen - uit["overtollig"]) / eerste["kasstroom"]}


def _als_verhouding(prijs, jaren):
    """Welke ene verhouding deze (gewogen) verkoopprijs geeft, met dezelfde kasstroom als `_verhouding`."""
    if None in [j for _, j in jaren]:
        return None
    kasstroom = sum(w * j["kasstroom"] / j["aandelen"] for w, j in jaren)
    return (prijs - sum(w * j["overtollig"] / j["aandelen"] for w, j in jaren)) / kasstroom if kasstroom > 0 else None


def _ontvangsten(pad, h, invoer, uitkomst):
    """De uitkering per blijvend aandeel in jaar 1 tot en met `h`, of waarom die niet vaststaat."""
    p = uitkomst["paden"][pad]
    if reden := aanspraakreden(invoer):
        return None, reden
    reeks = [_d(j["per_aandeel"]) for j in (p.get("jaren") or [])[:h] if "per_aandeel" in j]
    return (reeks, None) if len(reeks) == h else (None, _padreden(p))


def _padreden(p):
    return p.get("reden") or _nodig(p) or "Het aantal aandelen of de kapitaalkosten ontbreken."


def _nodig(p):
    nodig = [*p.get("ontbreekt", ()), *p.get("fout", ())]
    return f"Voor dit pad is nog nodig: {'; '.join(nodig)}." if nodig else None


def _verkoop(wijze, pad, h, uitkomst, verhouding, keuze):
    """(prijs per aandeel na de uitkering van jaar `h`, reden als die er niet is)."""
    p = uitkomst["paden"][pad]
    if wijze == "eigen":
        voor = (keuze.get("bij") or {}).get("horizon")
        prijs = _d(keuze.get("prijs"))
        if prijs is None or prijs < 0:
            return None, "Vul een verkoopprijs van minstens 0 in."
        if voor != h:
            return None, f"Je verkoopprijs geldt voor jaar {voor}. Onderbouw een prijs voor jaar {h}." if voor else f"Bevestig dat je verkoopprijs voor jaar {h} geldt."
    elif wijze == "vervolgwaarde":
        # A.8: de latere uitkeringen en de eindwaarde per aandeel, teruggerekend tegen de economische kosten van eigen vermogen.
        if "waarde" not in p:
            return None, f"Zonder economische waarde is er geen vervolgwaarde. {_padreden(p)}"
        factor, n = 1 + _d(uitkomst["kapitaal"]["eigen"]) / 100, len(p["jaren"])
        prijs = sum((_d(j["per_aandeel"]) / factor ** (j["jaar"] - h) for j in p["jaren"][h:]), _d(p["eindfase"]["per_aandeel"]) / factor ** (n - h))
    else:
        jaar = _jaar(pad, h, uitkomst)
        if "waarde" not in verhouding or jaar is None:
            return None, verhouding.get("reden") or _padreden(p)
        prijs = (verhouding["waarde"] * jaar["kasstroom"] + jaar["overtollig"]) / jaar["aandelen"]
    return (prijs, None) if prijs >= 0 else (None, f"De berekende verkoopprijs in jaar {h} is negatief.")


def _krediet(krediet, pad, versies):
    """A.6: of het pad binnen de kredietvoorwaarden blijft. Zonder onderbouwing onbekend. Na een wijziging van het pad vervalt een
    goede toets, maar een schending blijft staan tot de belegger opnieuw toetst."""
    sleutel, k = _keuze(krediet, pad, "stand")
    if not k.get("stand"):
        return {"stand": "onbekend", "reden": "De kredietvoorwaarden zijn onbekend."}
    if not k["motivering"].strip():
        return {"stand": "onbekend", "reden": "De toets van de kredietvoorwaarden heeft nog geen onderbouwing."}
    rijen, compleet = [], True
    for v in k["voorwaarden"] if k["stand"] == "getoetst" else ():
        grens, uitkomst = _d(v["grens"]), _d(v["uitkomst"])
        if grens is None or uitkomst is None or not v["definitie"].strip() or not v["moment"].strip():
            compleet = False
            continue
        rijen.append({**v, "ruimte": grens - uitkomst if v["soort"] == "hoogstens" else uitkomst - grens})
    uit = {"voorwaarden": rijen, "sleutel": sleutel}
    if fout := [v for v in rijen if v["ruimte"] < 0]:
        return {**uit, "stand": "schending", "reden": " ".join(
            f"Kredietvoorwaarde geschonden, {v['moment']}: {v['definitie']} is {_nl(_d(v['uitkomst']))} tegenover {v['soort']} {_nl(_d(v['grens']))}." for v in fout)}
    if not compleet or k["stand"] == "getoetst" and not rijen:
        return {**uit, "stand": "onbekend", "reden": "De toets van de kredietvoorwaarden is niet volledig ingevuld."}
    if (k.get("bij") or {}).get("versie") != versies[sleutel]:
        return {**uit, "stand": "onbekend", "reden": "De toets van de kredietvoorwaarden "
                + ("hoort bij een eerdere versie van het pad." if k.get("bij") else "is nog niet bevestigd voor dit pad.")}
    return {**uit, "stand": "voldoet"}


def _financierbaar(p, krediet, n):
    """(wat het pad onuitvoerbaar maakt, wat nog niet is getoetst). Het hele pad telt, ook na de horizon: ook een koper betaalt voor wat erna komt."""
    f, dicht, open_ = p.get("financiering"), [], []
    if f and f["stand"] == "tekort":
        dicht.append(p["reden"])
    elif f and f["stand"] == "buffertekort":
        dicht.append(f"{_moment(f)} ligt de kas {'minstens ' if f.get('hoogstens') else ''}{_nl(-_d(f['ruimte']))} miljoen onder de vereiste buffer.")
    if krediet["stand"] == "schending":
        dicht.append(krediet["reden"])
    # Een blokkade vervangt de reden waarom het pad niet af is; wat ontbreekt, blijft daarom hier staan.
    if dicht and (nodig := _nodig(p)):
        open_.append(nodig)
    begrensd = f.get("begrensd") if f else None
    if begrensd:
        open_.append(f"Alleen een ondergrens van het tekort staat vast: {', '.join(_moment(m).lower() for m in begrensd)}. Het exacte bedrag hangt af van de ontbrekende invoer.")
    if not f or f["getoetst_tot"] < n:
        open_.append(f"Het jaareinde is volledig getoetst tot en met jaar {f['getoetst_tot']} van {n}." if f and f["getoetst_tot"] else "Nog geen jaareinde is volledig getoetst.")
    if not f or f["tussentijds_open"]:
        open_.append(f"De kas binnen het jaar is niet getoetst in jaar {', '.join(map(str, f['tussentijds_open'] if f else range(1, n + 1)))}.")
    if krediet["stand"] == "onbekend":
        open_.append(krediet["reden"])
    return dicht, open_


def _moment(m):
    return {"start": "Bij de start", "binnen": f"Binnen jaar {m['jaar']}", "eind": f"Aan het eind van jaar {m['jaar']}"}[m["moment"]]


def _groepeer(regels):
    """Eén regel per reden, met de paden waarvoor zij geldt."""
    uit = {}
    for pad, tekst in regels:
        uit.setdefault(tekst, []).extend([pad] if pad else [])
    return [{"paden": paden, "tekst": tekst} for tekst, paden in uit.items()]


def _reeks(uitkeringen, verkoop):
    return [*uitkeringen[:-1], uitkeringen[-1] + verkoop]


def _contant(reeks, norm):
    return sum(c / (1 + norm / 100) ** t for t, c in enumerate(reeks, 1))


def _rendement(reeks, koers):
    """De ene rentevoet waarbij de ontvangsten de koers waard zijn, ook als die negatief is. Zonder ontvangsten bestaat zij niet."""
    if not any(reeks):
        return None
    # Met x = 1 / (1 + rentevoet) stijgt de contante waarde altijd met x: er is precies één oplossing.
    waarde = lambda x: sum(c * x ** t for t, c in enumerate(reeks, 1))
    laag, hoog = Decimal(0), Decimal(1)
    while waarde(hoog) < koers:
        laag, hoog = hoog, hoog * 2
    for _ in range(_HALVERINGEN):
        midden = (laag + hoog) / 2
        laag, hoog = (midden, hoog) if waarde(midden) < koers else (laag, midden)
    return (1 / hoog - 1) * 100


def _zone(uit, koop, houd, normen):
    """A.10. Alleen een bruikbare uitkomst krijgt een handelingslabel."""
    if koop is not None and houd is None and "reden" not in normen:
        return "niet van toepassing"
    if uit["stand"] == "geblokkeerd":
        return "geblokkeerd"
    if houd is None or not uit.get("haalt"):
        return "onbekend"
    return "voorwaardelijk" if uit["stand"] == "voorwaardelijk" else {"koop": "KOPEN", "houd": "HOUDEN", "geen": "VERKOPEN"}[uit["haalt"]]


def _varianten(paden, mee, p, bij):
    """Dezelfde uitkeringen en gewichten bij een andere verkoop: een lagere realisatie, de vervolgwaarde en de huidige waarderingsverhouding."""
    uit, deel = [], _d(p["realisatie"])
    if deel is not None and deel >= 0:
        uit.append({"soort": "realisatie", "deel": deel, **bij({pad: r["verkoop"] and r["verkoop"] * deel / 100 for pad, r in paden.items()})})
    for wijze, veld in (("vervolgwaarde", "vervolgwaarde"), ("verhouding", "bij_verhouding")):
        if not mee or any(paden[pad]["wijze"] != wijze for pad in mee):
            uit.append({"soort": wijze, **bij({pad: r[veld] for pad, r in paden.items()})})
    return uit


def _vereist(koers, uitkeringen, norm, verkoop, met):
    """A.9: de gewogen verkoopprijs die bij dezelfde uitkeringen precies de norm geeft. Niet positief: de uitkeringen volstaan."""
    prijs = (koers - _contant(uitkeringen, norm)) * (1 + norm / 100) ** len(uitkeringen)
    return {"norm": norm, "verkoop": prijs, "nodig": prijs > 0, "tegenover": (prijs / verkoop - 1) * 100 if verkoop else None, **_omslag(prijs, met)}


def _omslag(prijs, met):
    """A.9: de ene verhouding die de paden met dezelfde maat samen nodig hebben, terwijl elk ander pad zijn gekozen verkoop houdt.
    Die maat is de verhouding zelf; kiest geen pad haar, dan de vervolgwaarde. Een eigen prijs beweegt nooit mee."""
    wijzen = {rij["wijze"] for *_, rij in met.values()}
    maat = next((w for w in ("verhouding", "vervolgwaarde") if w in wijzen), None)
    vast = [w * rij["verkoop"] if rij["verkoop"] is not None else None for w, _, rij in met.values() if rij["wijze"] != maat]
    if maat is None or None in vast:
        return {}
    verhouding = _als_verhouding(prijs - sum(vast), [(w, jaar) for w, jaar, rij in met.values() if rij["wijze"] == maat])
    return {"verhouding": verhouding, "verhouding_paden": [pad for pad, (*_, rij) in met.items() if rij["wijze"] == maat]} if verhouding is not None and verhouding > 0 else {}


def _herzien(p, h, versies):
    """Welke ingevulde aannames de belegger nog moet bevestigen: bij een andere horizon, een andere versie van de paden of na een wijziging daarin."""
    ingevuld = [("gewichten", None, p["gewichten"])] if any(w is not None for w in p["gewichten"]["waarden"].values()) else []
    ingevuld += [("ontvangst", None, p["ontvangst"])] if p["ontvangst"]["motivering"].strip() else []
    ingevuld += [(deel, s, _actief(p[deel][s], veld)) for deel, veld in (("verkoop", "wijze"), ("krediet", "stand")) for s in _gebruikt(p[deel], veld)]
    uit = []
    for deel, sleutel, aanname in ingevuld:
        bij = aanname.get("bij")
        if door := "wijziging" if not bij else "horizon" if deel == "verkoop" and bij["horizon"] != h else "pad" if bij["versie"] != versies[sleutel or "alle"] else None:
            uit.append({"deel": deel, "sleutel": sleutel, "door": door})
    return uit


def _gebruikt(deel, veld):
    return [s for s in ("alle", *PADEN) if (deel.get(s) or {}).get(veld) and any(_keuze(deel, pad, veld)[0] == s for pad in PADEN)]


def _zonder_onderbouwing(p, normen):
    uit = [{"deel": deel, "sleutel": None} for deel in ("gewichten", "ontvangst") if not p[deel]["motivering"].strip()]
    uit += [{"deel": "verkoop", "sleutel": s} for s in _gebruikt(p["verkoop"], "wijze") if not _actief(p["verkoop"][s], "wijze")["motivering"].strip()]
    return uit + ([{"deel": "normen", "sleutel": None}] if normen["wijkt_af"] and not p["normmotivering"].strip() else [])
