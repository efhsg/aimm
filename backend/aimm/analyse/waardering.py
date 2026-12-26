"""De economische waarde per aandeel van vier paden en de operationele marge die de koers vraagt.

Eén route: de contante waarde van de ontvangsten per blijvend aandeel tegen de kosten van eigen vermogen, volgens
docs/theorie/ondernemingen/rekenkader.md, A.4 en A.6 tot en met A.8 en A.11. Vooruit en omgekeerd rekenen met hetzelfde model.
De belegger levert de aannames; percentages staan in procenten, bedragen en aandelen in miljoenen. Rekent onafgerond.
Wat ontbreekt of niet kan, laat alleen open wat ervan afhangt.
"""

import json
from decimal import Decimal
from hashlib import sha256

REKENVERSIE = 1
PADEN = {"negatief": "Negatief", "tegenvaller": "Bescheiden tegenvaller", "basis": "Basis", "positief": "Positief"}
# Per invoerveld de naam en het toegestane bereik. Een leeg veld van een pad volgt `alle`: wat voor elk pad geldt.
JAARVELDEN = {
    "groei": ("omzetgroei", -99, None), "marge": ("operationele marge", None, 100), "capex": ("investeringen", 0, None),
    "afschrijvingen": ("afschrijvingen", 0, None), "leases": ("aflossing van leases", 0, None),
    "werkkapitaal": ("werkkapitaal", None, None), "beloning": ("beloning in aandelen", 0, None), "belasting": ("belasting", 0, 100),
    "buffer": ("vereiste kasbuffer", 0, None), "cashrente": ("rente op kas", 0, None), "schuldrente": ("rente op schuld", 0, None),
    "nieuwe_schuld": ("nieuwe schuld", 0, None), "aflossing": ("aflossing van schuld", 0, None),
    "eenmalig": ("eenmalige kasuitgave", None, None), "kasbehoefte": ("grootste kasbehoefte binnen het jaar", 0, None),
    "uitgegeven": ("uitgegeven aandelen voor beloning", 0, None), "emissie": ("opbrengst van een emissie", 0, None), "emissieprijs": ("emissieprijs per aandeel", 0, None),
    "inkoop": ("inkoop van aandelen", 0, None), "inkoopprijs": ("inkoopprijs per aandeel", 0, None),
}
EINDVELDEN = {"eindmarge": ("duurzame marge", None, 100), "eindgroei": ("duurzame groei", None, None),
              "rendement": ("rendement op nieuw eigen vermogen", None, None)}
VELDEN = JAARVELDEN | EINDVELDEN
# Leeg heeft hier een eigen betekenis; elk ander leeg veld ontbreekt.
MAG_LEEG = {"schuldrente", "kasbehoefte", "emissieprijs", "inkoopprijs", "eindmarge"}
KAPITAAL = {"rente": ("risicovrije rente", None), "premie": ("marktpremie", 0), "beta": ("sectorbèta zonder schuld", 0),
            "verhouding": ("schuld ten opzichte van eigen vermogen", 0), "opslag": ("kredietopslag", 0), "voordeel": ("benutbaar belastingvoordeel", 0)}
START = {"omzet": "omzet", "kas": "kas", "schuld": "schuld"}
ONDERBOUWING = {"waarneming": "waarneming", "mechanisme": "mechanisme", "bereik": "bereik", "timing": "timing",
                "tegenbewijs": "tegenbewijs", "toetsmoment": "toetsmoment"}
OORDELEN = ("goedkoop", "fair", "duur", "onzeker")
STAPPEN = 100       # het zoekinterval wordt eerst in zoveel stukken bekeken
HALVERINGEN = 60


def kenmerk(invoer, basis):
    """Waarop een oordeel rust: elke aanname met haar onderbouwing en de grondslag, niet het oordeel zelf."""
    tekst = json.dumps([{k: v for k, v in invoer.items() if k not in ("oordeel", "naam")}, basis], ensure_ascii=False, sort_keys=True)
    return sha256(tekst.encode()).hexdigest()


def waardeer(invoer, basis):
    """`basis`: de grondslag van `waarderingsbasis`. De historie daaruit is alleen vergelijking; het model rekent met `invoer`."""
    n, start = invoer["jaren"], {k: _d(v) for k, v in invoer["start"].items() if k not in ("koersdatum", "toelichting")}
    kapitaal = _kapitaalkosten({k: _d(p["waarde"]) for k, p in invoer["kapitaal"].items()})
    velden = {pad: _velden(invoer["paden"], pad, n) for pad in PADEN}
    aanspraken = {"geen": None, "wel": "Er zijn andere aanspraken op de winst die deze berekening niet verwerkt."}.get(
        invoer["aanspraken"], "Nog niet vastgesteld of anderen dan gewone aandeelhouders aanspraak op de winst hebben.")

    def reken(pad, start=start, kapitaal=kapitaal, **anders):
        return _pad({**velden[pad][0], **anders}, velden[pad][1], start, n, kapitaal, aanspraken)

    koers, koersreden = _koers(start, basis)
    paden = {}
    for pad in PADEN:
        paden[pad] = uit = reken(pad)
        if "waarde" in uit:
            gelijk = reken(pad, rendement=kapitaal["eigen"])
            uit["bij_kapitaalkosten"] = {k: gelijk[k] for k in ("waarde", "reden") if k in gelijk}
    zoek = {k: _d(invoer["zoek"][k]) for k in ("van", "tot")}

    def vereist(**anders):
        return _vereiste_marge(lambda m: reken("basis", marge=[m] * n, eindmarge=m, **anders), koers, koersreden, zoek, basis)

    variant = {k: _d(v) for k, v in invoer["variant"].items()}
    schuldvariant = None
    if None not in variant.values():
        met = {"start": {**start, "schuld": variant["schuld"]},
               "kapitaal": _kapitaalkosten({**{k: _d(p["waarde"]) for k, p in invoer["kapitaal"].items()}, "verhouding": variant["verhouding"]})}
        schuldvariant = {"kapitaal": met["kapitaal"], "pad": reken("basis", **met), "vereist": vereist(**met)}
    for uit in [*paden.values(), *([schuldvariant["pad"]] if schuldvariant else [])]:
        if "waarde" in uit and koers is not None:
            uit["in_koersvaluta"] = uit["waarde"] / start["wisselkoers"] if _omrekenen(basis) else uit["waarde"]
            uit["tegenover_koers"] = (uit["waarde"] / koers - 1) * 100
    beurswaarde = koers * start["aandelen"] if koers is not None and start["aandelen"] else None
    uitkomst = {"rekenversie": REKENVERSIE, "kenmerk": kenmerk(invoer, basis), "kapitaal": kapitaal, "paden": paden, "vereist": vereist(),
                "variant": schuldvariant, "koers": {"waarde": koers} if koers is not None else {"reden": koersreden},
                "schuld_op_beurswaarde": start["schuld"] / beurswaarde * 100 if beurswaarde and start["schuld"] is not None else None}
    return _json({**uitkomst, "oordeel": _oordeel(invoer, uitkomst)})


def _d(waarde):
    return None if waarde is None else Decimal(waarde)


def _json(waarde):
    if isinstance(waarde, Decimal):
        return format(waarde, "f")
    if isinstance(waarde, dict):
        return {k: _json(v) for k, v in waarde.items()}
    return [_json(v) for v in waarde] if isinstance(waarde, list) else waarde


def _nl(waarde, decimalen=2):
    return f"{waarde:,.{decimalen}f}".translate(str.maketrans(",.-", ".,−"))


def _omrekenen(basis):
    return basis["koersvaluta"] != basis["rekenvaluta"]


def _koers(start, basis):
    """De toetskoers in de rekenvaluta, of waarom zij niet met de waarde te vergelijken is."""
    if basis["ongeschikt"]:
        return None, basis["ongeschikt"]
    if not start["koers"] or start["koers"] < 0:
        return None, "Vul een positieve toetskoers in."
    if not _omrekenen(basis):
        return start["koers"], None
    if not start["wisselkoers"] or start["wisselkoers"] < 0:
        return None, f"De berekening is in {basis['rekenvaluta']} en de koers in {basis['koersvaluta']}. Vul de wisselkoers van de koersdatum in."
    return start["koers"] * start["wisselkoers"], None


def _kapitaalkosten(k):
    """A.8: de hefboomcorrectie en het model met één marktrisico."""
    ontbreekt = [naam for veld, (naam, _) in KAPITAAL.items() if k[veld] is None]
    fout = [f"{naam} mag niet negatief zijn" for veld, (naam, laagst) in KAPITAAL.items() if k[veld] is not None and laagst is not None and k[veld] < laagst]
    if k["voordeel"] is not None and k["voordeel"] > 100:
        fout.append("benutbaar belastingvoordeel is hoogstens 100%")
    uit = {"schuld": k["rente"] + k["opslag"]} if k["rente"] is not None and k["opslag"] is not None else {}
    if ontbreekt or fout:
        return {**uit, "ontbreekt": ontbreekt, "fout": fout, "rente": k["rente"]}
    beta = k["beta"] * (1 + (1 - k["voordeel"] / 100) * k["verhouding"] / 100)
    return {**uit, "rente": k["rente"], "beta": beta, "eigen": k["rente"] + beta * k["premie"]}


def _velden(paden, pad, n):
    """(waarden per veld, wat er mis is). Een leeg veld volgt wat voor alle paden geldt; een getal geldt voor elk jaar, anders is er één per jaar."""
    uit, ontbreekt, fout = {}, [], []
    for veld, (naam, laagst, hoogst) in VELDEN.items():
        per_jaar = veld in JAARVELDEN
        gegeven = paden[pad].get(veld) or paden["alle"].get(veld) or []
        reeks = [_d(w) for w in gegeven]
        if per_jaar and len(reeks) == 1:
            reeks *= n
        if len(reeks) not in ((0, n) if per_jaar else (0, 1)):
            fout.append(f"{naam}: geef één getal of precies {n}, voor elk jaar een" if per_jaar else f"{naam}: geef één getal")
            reeks = []
        elif veld not in MAG_LEEG and (not reeks or None in reeks):
            ontbreekt.append(naam)
        elif any(w is not None and (laagst is not None and w < laagst or hoogst is not None and w > hoogst) for w in reeks):
            fout.append(f"{naam}: " + (f"tussen {laagst} en {hoogst}" if None not in (laagst, hoogst) else f"minstens {laagst}" if hoogst is None else f"hoogstens {hoogst}"))
        uit[veld] = (reeks or [None] * n) if per_jaar else (reeks or [None])[0]
    # A.5: geld uit aandelen en teruggetelde beloning horen bij aandelen die er werkelijk bij komen of verdwijnen.
    ontbreekt += [f"{naam} per aandeel" for post, naam in (("emissie", "emissieprijs"), ("inkoop", "inkoopprijs"))
                  if any(bedrag and not prijs for bedrag, prijs in zip(uit[post], uit[naam]))]
    if any(beloning and not aandelen for beloning, aandelen in zip(uit["beloning"], uit["uitgegeven"])):
        fout.append("beloning in aandelen telt alleen terug in de kas met uitgegeven aandelen in hetzelfde jaar")
    return uit, {"ontbreekt": ontbreekt, "fout": fout}


def _pad(p, gebreken, start, n, kapitaal, aanspraken):
    """Het jaarpad, de financiering, de eindfase en de waarde per aandeel, elk zover als de invoer reikt."""
    ontbreekt = [f"{naam} bij de start" for veld, naam in START.items() if start[veld] is None] + gebreken["ontbreekt"]
    fout = [f"{naam} bij de start mag niet negatief zijn" for veld, naam in START.items() if start[veld] is not None and start[veld] < 0] + gebreken["fout"]
    if start["omzet"] == 0:
        fout.append("omzet bij de start moet positief zijn")
    if any(r is None for r in p["schuldrente"]):
        if "schuld" in kapitaal:
            p = {**p, "schuldrente": [kapitaal["schuld"] if r is None else r for r in p["schuldrente"]]}
        else:
            ontbreekt.append("rente op schuld, of risicovrije rente en kredietopslag")
    if ontbreekt or fout:
        return {"ontbreekt": ontbreekt, "fout": fout, "reden": "De invoer van dit pad is niet volledig of past niet."}
    aandelen = start["aandelen"] if start["aandelen"] and start["aandelen"] > 0 else None
    jaren, reden = _jaren(p, start, n, aandelen)
    uit = {"jaren": jaren, "financiering": _financiering(jaren, start, p["buffer"][0])}
    if reden:
        return {**uit, "reden": reden}
    eind, reden = _eindfase(p, jaren[-1], kapitaal)
    uit["eindfase"] = eind
    if reden := reden or aanspraken or (None if aandelen else "Het aantal aandelen op de koersdatum ontbreekt."):
        return {**uit, "reden": reden}
    factor = 1 + kapitaal["eigen"] / 100
    for jaar in jaren:
        jaar["contant"] = jaar["per_aandeel"] / factor ** jaar["jaar"]
    eind["per_aandeel"] = (eind["eindwaarde"] - eind["aanvulling_contant"]) / jaren[-1]["aandelen"]
    eind["contant"] = eind["per_aandeel"] / factor ** n
    waarde = sum(jaar["contant"] for jaar in jaren) + eind["contant"]
    if waarde <= 0:
        return {**uit, "reden": "De berekende waarde is niet positief."}
    eind["deel"] = eind["contant"] / waarde * 100
    return {**uit, "waarde": waarde}


def _jaren(p, start, n, aandelen):
    """A.4: de jaarlijkse brug van omzet naar uitkering. Stopt bij een ongedekt tekort: negatieve kas is geen krediet."""
    omzet, kas, schuld, jaren = start["omzet"], start["kas"], start["schuld"], []
    for t in range(n):
        v = {veld: p[veld][t] for veld in JAARVELDEN}
        vorige, omzet = omzet, omzet * (1 + v["groei"] / 100)
        deel = {veld: omzet * v[veld] / 100 for veld in ("marge", "capex", "afschrijvingen", "leases", "beloning")}
        rente, cashrente = schuld * v["schuldrente"] / 100, kas * v["cashrente"] / 100
        voor_belasting = deel["marge"] - rente + cashrente
        belasting = max(voor_belasting, Decimal(0)) * v["belasting"] / 100
        winst = voor_belasting - belasting
        werkkapitaal = (omzet - vorige) * v["werkkapitaal"] / 100
        herinvestering = deel["capex"] - deel["afschrijvingen"] - deel["beloning"] + deel["leases"] + werkkapitaal - v["nieuwe_schuld"] + v["aflossing"]
        kasstroom = winst - herinvestering - v["eenmalig"]
        jaar = {"jaar": t + 1, "omzet": omzet, "groei": v["groei"], "marge": v["marge"], "resultaat": deel["marge"], "rente": rente, "cashrente": cashrente,
                "belasting": belasting, "winst": winst, "afschrijvingen": deel["afschrijvingen"], "beloning": deel["beloning"], "werkkapitaal": werkkapitaal,
                "capex": deel["capex"], "leases": deel["leases"], "nieuwe_schuld": v["nieuwe_schuld"], "aflossing": v["aflossing"],
                "herinvestering": herinvestering, "herinvestering_deel": herinvestering / winst * 100 if winst > 0 else None, "eenmalig": v["eenmalig"],
                "kasstroom": kasstroom, "emissie": v["emissie"], "inkoop": v["inkoop"], "buffer": v["buffer"],
                # Binnen het jaar telt alleen de kas waarmee het jaar begon.
                "tussentijds": None if v["kasbehoefte"] is None else kas - v["kasbehoefte"]}
        jaren.append(jaar)
        if v["aflossing"] > schuld:
            return jaren[:-1], f"In jaar {t + 1} is de aflossing hoger dan de schuld aan het begin van het jaar."
        schuld += v["nieuwe_schuld"] - v["aflossing"]
        voor = kas + kasstroom + v["emissie"] - v["inkoop"]
        uitkering = max(voor - v["buffer"], Decimal(0))
        kas = voor - uitkering
        jaar |= {"kas_voor_uitkering": voor, "uitkering": uitkering, "kas": kas, "ruimte": kas - v["buffer"], "schuld": schuld}
        for moment, stand in (("Binnen", jaar["tussentijds"]), ("Aan het eind van", kas)):
            if stand is not None and stand < 0:
                return jaren, f"{moment} jaar {t + 1} is er een ongedekt financieringstekort van {_nl(-stand)} miljoen."
        if aandelen is not None:
            aandelen += v["uitgegeven"] + (v["emissie"] / v["emissieprijs"] if v["emissie"] else 0) - (v["inkoop"] / v["inkoopprijs"] if v["inkoop"] else 0)
            if aandelen <= 0:
                return jaren, f"Na de inkoop in jaar {t + 1} blijven er geen aandelen over."
            jaar |= {"aandelen": aandelen, "per_aandeel": uitkering / aandelen}
    return jaren, None


def _financiering(jaren, start, eerste_buffer):
    """A.6: het krapste moment dat werkelijk is getoetst. Zonder opgave is de stand binnen het jaar niet getoetst."""
    momenten = [m for j in jaren for m in (
        {"jaar": j["jaar"], "moment": "binnen", "kas": j["tussentijds"], "buffer": j["buffer"]}, {"jaar": j["jaar"], "moment": "eind", "kas": j["kas"], "buffer": j["buffer"]})
        if m["kas"] is not None]
    momenten.append({"jaar": 0, "moment": "start", "kas": start["kas"], "buffer": eerste_buffer})
    krapste = min(momenten, key=lambda m: m["kas"] - m["buffer"])
    ruimte = krapste["kas"] - krapste["buffer"]
    # Een tekort gaat voor, ook als een ander moment verder onder zijn eigen buffer ligt.
    if tekort := next((m for m in momenten if m["kas"] < 0), None):
        krapste, ruimte = tekort, tekort["kas"] - tekort["buffer"]
    return {**krapste, "ruimte": ruimte, "stand": "tekort" if tekort else "buffertekort" if ruimte < 0 else "voldoet",
            "tussentijds_open": [j["jaar"] for j in jaren if j["tussentijds"] is None]}


def _eindfase(p, laatste, kapitaal):
    """A.7: de genormaliseerde winst, de herinvestering voor blijvende groei en de eindwaarde. Rente op kas telt niet mee."""
    marge, groei, rendement, eigen = laatste["marge"] if p["eindmarge"] is None else p["eindmarge"], p["eindgroei"], p["rendement"], kapitaal.get("eigen")
    resultaat = laatste["omzet"] * marge / 100
    rente = laatste["schuld"] * p["schuldrente"][-1] / 100
    voor_belasting = resultaat - rente
    belasting = max(voor_belasting, Decimal(0)) * p["belasting"][-1] / 100
    winst = voor_belasting - belasting
    uit = {"marge": marge, "resultaat": resultaat, "rente": rente, "belasting": belasting, "winst": winst, "groei": groei, "rendement": rendement,
           # Kas boven de buffer is al uitgekeerd; wat aan de buffer ontbreekt, gaat zoals in elk jaar van de volgende uitkering af.
           "aanvulling": laatste["buffer"] - laatste["kas"]}
    if winst <= 0:
        return uit, "Zonder positieve duurzame winst is er geen eindwaarde."
    if groei < 0:
        return uit, "Blijvende krimp valt buiten deze berekening."
    if eigen is None:
        return uit, "De kapitaalkosten zijn nog niet volledig."
    if groei >= eigen:
        return uit, f"Er is geen geldige eindwaarde: de duurzame groei van {_nl(groei)}% ligt niet onder de kosten van eigen vermogen van {_nl(eigen)}%."
    if groei > kapitaal["rente"]:
        return uit, f"Er is geen geldige eindwaarde: een groei van {_nl(groei)}% ligt boven de risicovrije rente van {_nl(kapitaal['rente'])}% en is niet blijvend vol te houden."
    if rendement <= groei:
        return uit, f"Er is geen geldige eindwaarde: het rendement op nieuw eigen vermogen van {_nl(rendement)}% kan een groei van {_nl(groei)}% niet betalen."
    volgend, deel = winst * (1 + groei / 100), groei / rendement
    uitkering = volgend * (1 - deel)
    uit |= {"herinvestering_deel": deel * 100, "winst_volgend": volgend, "herinvestering": volgend * deel, "uitkering_volgend": uitkering}
    if uit["aanvulling"] > uitkering:
        return uit, (f"Aan het eind van jaar {laatste['jaar']} ontbreekt {_nl(uit['aanvulling'])} miljoen aan de buffer. "
                     f"De uitkering van {_nl(uitkering)} miljoen in het jaar erna dekt dat niet. Reken met meer jaren tot de buffer is aangevuld.")
    return {**uit, "eindwaarde": uitkering / ((eigen - groei) / 100), "aanvulling_contant": uit["aanvulling"] / (1 + eigen / 100)}, None


def _vereiste_marge(reken, koers, koersreden, zoek, basis):
    """A.11: de constante marge, ook in de eindwinst, waarbij de waarde gelijk is aan de koers. `reken` geeft het hele pad bij een marge.

    Het interval wordt eerst in stukken bekeken en dan per omslag gehalveerd. Een omslag zonder gelijke waarde is geen oplossing:
    daar wordt het pad pas bruikbaar terwijl de waarde al boven de koers ligt."""
    van, tot = zoek["van"], zoek["tot"]
    uit = {"van": van, "tot": tot}
    if koers is None:
        return {**uit, "stand": "open", "reden": koersreden}
    if van is None or tot is None or van >= tot or tot > 100:
        return {**uit, "stand": "open", "reden": "Kies een zoekinterval met een lagere en een hogere marge, hoogstens 100%."}
    if not (boven := reken(tot)).get("jaren"):
        return {**uit, "stand": "open", "reden": boven["reden"]}

    def haalt(marge):
        return reken(marge).get("waarde", Decimal(0)) >= koers

    punten = [van + (tot - van) * i / STAPPEN for i in range(STAPPEN + 1)]
    standen = [haalt(m) for m in punten]
    oplossingen, grens = [], None
    for i in range(STAPPEN):
        if standen[i] == standen[i + 1]:
            continue
        laag, hoog = punten[i], punten[i + 1]
        for _ in range(HALVERINGEN):
            midden = (laag + hoog) / 2
            laag, hoog = (midden, hoog) if haalt(midden) == standen[i] else (laag, midden)
        pad = reken(hoog if standen[i + 1] else laag)
        if abs(pad["waarde"] / koers - 1) < Decimal("1e-9"):
            oplossingen.append({"marge": hoog, "pad": pad})
        else:
            lager = punten[i] if standen[i + 1] else punten[i + 1]
            grens = {"marge": hoog, "reden": f"Bij {_nl(lager)}% geldt: {reken(lager).get('reden')}"}
    if len(oplossingen) == 1:
        marge = oplossingen[0]["marge"]
        historie = [{"jaar": j["jaar"], "marge": Decimal(j["marge"]), "plaats": "boven" if marge > Decimal(j["marge"]) else "onder" if marge < Decimal(j["marge"]) else "gelijk"}
                    for j in basis["jaren"] if j.get("marge") is not None]
        return {**uit, "stand": "gevonden", **oplossingen[0], "historie": historie}
    if oplossingen:
        return {**uit, "stand": "meerdere", "marges": [o["marge"] for o in oplossingen], "reden": "Meer dan één marge past bij deze koers."}
    if grens:
        return {**uit, "stand": "onbruikbaar", "grens": grens["marge"],
                "reden": f"Vanaf {_nl(grens['marge'])}% marge is het pad pas bruikbaar en dan ligt de waarde al boven de koers. {grens['reden']}"}
    if standen[0]:
        return {**uit, "stand": "geen", "reden": f"Al bij {_nl(van)}% marge, de ondergrens van het interval, ligt de waarde boven de koers."}
    if "waarde" not in boven:
        return {**uit, "stand": "open", "reden": boven["reden"]}
    return {**uit, "stand": "geen", "reden": f"Ook bij {_nl(tot)}% marge, de bovengrens van het interval, ligt de waarde onder de koers."}


def _oordeel(invoer, uitkomst):
    """Of het vastgelegde oordeel geldt. Het blijft open zolang de onderbouwing ontbreekt en vervalt als een aanname of de grondslag wijzigt."""
    o = invoer["oordeel"]
    if o["label"] is None:
        return {"stand": "geen"}
    voorkeur, alternatief = o["voorkeur"], o["alternatief"]
    redenen = [] if o["motivering"].strip() else ["de reden van je oordeel ontbreekt"]
    if o["label"] != "onzeker":
        if invoer["soort"] != "eigen":
            redenen.append("dit is een rekenproef")
        if voorkeur is None:
            redenen.append("je centrale pad ontbreekt")
        else:
            naam = PADEN[voorkeur]
            if "waarde" not in uitkomst["paden"][voorkeur]:
                redenen.append(f"het pad {naam} heeft geen bruikbare waarde")
            if leeg := [n for k, n in ONDERBOUWING.items() if not invoer["onderbouwing"][voorkeur][k].strip()]:
                redenen.append(f"bij het pad {naam} ontbreekt: {', '.join(leeg)}")
        if uitkomst["vereist"]["stand"] != "gevonden":
            redenen.append("de vereiste marge is niet gevonden")
        if leeg := [naam for veld, (naam, _) in KAPITAAL.items() if not all(invoer["kapitaal"][veld][k].strip() for k in ("bron", "datum", "motivering"))]:
            redenen.append(f"bron, datum of motivering ontbreekt bij: {', '.join(leeg)}")
        if not invoer["vergelijkingsgroep"].strip():
            redenen.append("de vergelijkingsgroep ontbreekt")
        if alternatief is None or alternatief == voorkeur or not o["tegenargument"].strip():
            redenen.append("het sterkste alternatief ontbreekt")
        if not o["omslag"].strip():
            redenen.append("de omslagvoorwaarde ontbreekt")
    if redenen:
        return {"stand": "open", "redenen": redenen}
    return {"stand": "geldig" if o["bij"] == uitkomst["kenmerk"] else "te bevestigen"}
