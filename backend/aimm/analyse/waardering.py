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
# Wat alleen geld kost en minstens nul is: ontbreekt het, dan is nul de gunstigste invulling voor de kas. De rente op schuld hoort hier niet
# bij: leeg volgt zij de kapitaalkosten, en die rente kan ook negatief zijn.
ALLEEN_KOSTEN = ("capex", "leases", "belasting", "aflossing", "inkoop")
KAPITAAL = {"rente": ("risicovrije rente", None), "premie": ("marktpremie", 0), "beta": ("sectorbèta zonder schuld", 0),
            "verhouding": ("schuld ten opzichte van eigen vermogen", 0), "opslag": ("kredietopslag", 0), "voordeel": ("benutbaar belastingvoordeel", 0)}
START = {"omzet": "omzet", "kas": "kas", "schuld": "schuld"}
ONDERBOUWING = {"waarneming": "waarneming", "mechanisme": "mechanisme", "bereik": "bereik", "timing": "timing",
                "tegenbewijs": "tegenbewijs", "toetsmoment": "toetsmoment"}
# Een rekenproef draagt geen prijsoordeel, een eigen verwachting wel.
SOORTEN = ("rekenproef", "eigen")
OORDELEN = ("goedkoop", "fair", "duur", "onzeker")
STAPPEN = 100       # het zoekinterval wordt eerst in zoveel stukken bekeken
HALVERINGEN = 60


def kenmerk(invoer, basis):
    """Waarop een oordeel rust: elke aanname met haar onderbouwing en de grondslag, niet het oordeel zelf of een persoonlijke keuze."""
    tekst = json.dumps([{k: v for k, v in invoer.items() if k not in ("oordeel", "naam", "persoonlijk")}, basis], ensure_ascii=False, sort_keys=True)
    return sha256(tekst.encode()).hexdigest()


def samenvatting(basis, invoer, uitkomst):
    """(waaraan de belegger een bewaarde berekening herkent, per niet te lezen gegeven de fout). Zo'n gegeven is None; de andere blijven staan.
    `basis` is de letterlijke tekst van de grondslag. Een berekening van vóór de prijsgrenzen heeft geen horizon."""
    velden, gebreken = {}, {}

    def lees(veld, wat):
        try:
            velden[veld] = wat()
        except Exception as fout:  # noqa: BLE001 - elk gebrek geldt hier hetzelfde
            velden[veld], gebreken[veld] = None, fout

    lees("naam", lambda: invoer["naam"])
    lees("soort", lambda: SOORTEN[SOORTEN.index(invoer["soort"])])
    lees("koers", lambda: invoer["start"]["koers"])
    lees("koersdatum", lambda: invoer["start"]["koersdatum"])
    lees("koersvaluta", lambda: json.loads(basis)["koersvaluta"])
    lees("horizon", lambda: next((h for deel in (uitkomst, invoer) if (h := (deel.get("persoonlijk") or {}).get("horizon")) is not None), None))
    return velden, gebreken


def waardeer(invoer, basis):
    """`basis`: de grondslag van `waarderingsbasis`. De historie daaruit is alleen vergelijking; het model rekent met `invoer`."""
    n, start = invoer["jaren"], {k: _d(v) for k, v in invoer["start"].items() if k not in ("koersdatum", "wisseldatum", "toelichting")}
    kapitaal = _kapitaalkosten({k: _d(p["waarde"]) for k, p in invoer["kapitaal"].items()})
    velden = {pad: _velden(invoer["paden"], pad, n) for pad in PADEN}
    aanspraken = aanspraakreden(invoer)

    def reken(pad, start=start, kapitaal=kapitaal, **anders):
        """Wat `anders` invult, vraagt het pad niet meer van de belegger."""
        waarden, gebreken = velden[pad]
        return _pad({**waarden, **anders}, {k: g for k, g in gebreken.items() if k not in anders}, start, n, kapitaal, aanspraken)

    koers, koersreden = _koers(start, invoer["start"], basis)
    paden = {}
    for pad in PADEN:
        paden[pad] = uit = reken(pad)
        if "eigen" in kapitaal and "jaren" in uit:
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
            uit["tegenover_koers"], uit["plaats"] = (uit["waarde"] / koers - 1) * 100, _plaats(uit["waarde"], koers)
    beurswaarde = koers * start["aandelen"] if koers is not None and start["aandelen"] else None
    uitkomst = {"rekenversie": REKENVERSIE, "kenmerk": kenmerk(invoer, basis), "kapitaal": kapitaal, "paden": paden, "vereist": vereist(),
                "aannames": {pad: {veld: w[:1] if isinstance(w, list) and len(set(w)) == 1 else w if isinstance(w, list) else [w]
                                   for veld, w in velden[pad][0].items()} for pad in PADEN},
                "variant": schuldvariant, "koers": {"waarde": koers, "genoteerd": start["koers"], "datum": invoer["start"]["koersdatum"]} if koers is not None else {"reden": koersreden},
                "schuld_op_beurswaarde": start["schuld"] / beurswaarde * 100 if beurswaarde and start["schuld"] is not None else None}
    return _json({**uitkomst, "oordeel": _oordeel(invoer, uitkomst)})


def aanspraakreden(invoer):
    return {"geen": None, "wel": "Er zijn andere aanspraken op de winst die deze berekening niet verwerkt."}.get(
        invoer["aanspraken"], "Nog niet vastgesteld of anderen dan gewone aandeelhouders aanspraak op de winst hebben.")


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


def _plaats(waarde, ander):
    """Onafgerond: een klein verschil is geen gelijke waarde."""
    return "boven" if waarde > ander else "onder" if waarde < ander else "gelijk"


def _koers(start, dagen, basis):
    """De toetskoers in de rekenvaluta, of waarom zij niet met de waarde te vergelijken is. Koers en wisselkoers horen bij dezelfde dag."""
    dag, wisseldag = dagen["koersdatum"], dagen["wisseldatum"]
    if basis["ongeschikt"]:
        return None, basis["ongeschikt"]
    if not start["koers"] or start["koers"] < 0:
        return None, "Vul een positieve toetskoers in."
    if not dag:
        return None, "Vul de datum van de toetskoers in."
    if not _omrekenen(basis):
        return start["koers"], None
    if not start["wisselkoers"] or start["wisselkoers"] < 0:
        return None, f"De berekening is in {basis['rekenvaluta']} en de koers in {basis['koersvaluta']}. Vul de wisselkoers van de koersdatum in."
    if wisseldag != dag:
        return None, (f"De wisselkoers is van {_dag(wisseldag) if wisseldag else 'een onbekende dag'} en de toetskoers van {_dag(dag)}. "
                      "Vul de wisselkoers van de koersdatum in, met haar datum.")
    return start["koers"] * start["wisselkoers"], None


def _dag(datum):
    return "-".join(reversed(datum.split("-")))


def _kapitaalkosten(k):
    """A.8: de hefboomcorrectie en het model met één marktrisico."""
    ontbreekt = [naam for veld, (naam, _) in KAPITAAL.items() if k[veld] is None]
    fout = [f"{naam} mag niet negatief zijn" for veld, (naam, laagst) in KAPITAAL.items() if k[veld] is not None and laagst is not None and k[veld] < laagst]
    if k["voordeel"] is not None and k["voordeel"] > 100:
        fout.append("benutbaar belastingvoordeel is hoogstens 100%")
    uit = {"schuld": k["rente"] + k["opslag"]} if k["rente"] is not None and k["opslag"] is not None and k["opslag"] >= 0 else {}
    if ontbreekt or fout:
        return {**uit, "ontbreekt": ontbreekt, "fout": fout, "rente": k["rente"]}
    beta = k["beta"] * (1 + (1 - k["voordeel"] / 100) * k["verhouding"] / 100)
    return {**uit, "rente": k["rente"], "beta": beta, "eigen": k["rente"] + beta * k["premie"]}


def _meld(gebreken, veld, gebrek):
    """Per veld telt de vroegste blokkade: een later gebrek mag haar niet verbergen."""
    if veld not in gebreken or gebrek[2] < gebreken[veld][2]:
        gebreken[veld] = gebrek


def _velden(paden, pad, n):
    """(waarden per veld, gebreken). Een leeg veld volgt wat voor alle paden geldt; een getal geldt voor elk jaar, anders is er één per jaar.

    Een gebrek is (ontbreekt of fout, tekst, het aantal jaren dat zonder dit veld wel te rekenen is); een veld van de eindfase raakt geen jaar.
    Een waarde buiten haar bereik telt als leeg, zodat geen berekening haar gebruikt."""
    uit, gebreken = {}, {}
    for veld, (naam, laagst, hoogst) in VELDEN.items():
        per_jaar = veld in JAARVELDEN
        reeks = [_d(w) for w in paden[pad].get(veld) or paden["alle"].get(veld) or []]
        if per_jaar and len(reeks) == 1:
            reeks *= n
        if len(reeks) not in ((0, n) if per_jaar else (0, 1)):
            gebreken[veld] = ("fout", f"{naam}: geef één getal of precies {n}, voor elk jaar een" if per_jaar else f"{naam}: geef één getal", 0 if per_jaar else n)
            reeks = []
        reeks = reeks or [None] * (n if per_jaar else 1)
        for t, w in enumerate(reeks):
            vanaf, bij = (t, f" vanaf jaar {t + 1}" if t else "") if per_jaar else (n, "")
            if w is None and veld not in MAG_LEEG:
                _meld(gebreken, veld, ("ontbreekt", naam + bij, vanaf))
            elif w is not None and (laagst is not None and w < laagst or hoogst is not None and w > hoogst):
                _meld(gebreken, veld, ("fout", f"{naam}: " + (f"tussen {laagst} en {hoogst}" if None not in (laagst, hoogst)
                                           else f"minstens {laagst}" if hoogst is None else f"hoogstens {hoogst}"), vanaf))
                reeks[t] = None
        uit[veld] = reeks if per_jaar else reeks[0]
    # A.5: geld uit aandelen en teruggetelde beloning horen bij aandelen die er werkelijk bij komen of verdwijnen.
    for post, tegenpost, (soort, tekst) in (("emissie", "emissieprijs", ("ontbreekt", "emissieprijs per aandeel in jaar {}")), ("inkoop", "inkoopprijs", ("ontbreekt", "inkoopprijs per aandeel in jaar {}")),
                                    ("beloning", "uitgegeven", ("fout", "beloning in aandelen in jaar {} telt alleen terug in de kas met uitgegeven aandelen in dat jaar"))):
        for t in range(n):
            if uit[post][t] and not uit[tegenpost][t]:
                _meld(gebreken, tegenpost, (soort, tekst.format(t + 1), t))
    return uit, gebreken


def _pad(p, gebreken, start, n, kapitaal, aanspraken):
    """Het jaarpad, de financiering, de eindfase en de waarde per aandeel, elk zover als de invoer reikt.

    `ontbreekt` en `fout` noemen de invoer die nog nodig is, `reden` wat er met bekende invoer niet kan. Alleen een pad met `waarde` is af.
    Elke toets heeft haar eigen bereik: de kas binnen een jaar vraagt alleen de kas aan het begin van dat jaar."""
    gebreken = {**{veld: ("ontbreekt", f"{naam} bij de start", 0) if start[veld] is None else ("fout", f"{naam} bij de start mag niet negatief zijn", 0)
                   for veld, naam in START.items() if start[veld] is None or start[veld] < 0}, **gebreken}
    if start["omzet"] == 0:
        gebreken["omzet"] = ("fout", "omzet bij de start moet positief zijn", 0)
    if None in p["schuldrente"]:
        if "schuld" in kapitaal:
            # Alleen een niet ingevulde rente volgt de kapitaalkosten. Vanaf een geweigerde rente blijft zij onbekend.
            geldig = gebreken["schuldrente"][2] if "schuldrente" in gebreken else n
            p = {**p, "schuldrente": [kapitaal["schuld"] if r is None and t < geldig else r for t, r in enumerate(p["schuldrente"])]}
        else:
            _meld(gebreken, "schuldrente", ("ontbreekt", "rente op schuld, of risicovrije rente en kredietopslag", p["schuldrente"].index(None)))
    uit = {soort: teksten for soort in ("ontbreekt", "fout") if (teksten := [tekst for s, tekst, _ in gebreken.values() if s == soort])}
    # Zonder buffer is de kas vóór uitkering wel bekend; `_jaren` stopt dan zelf.
    compleet = min([n, *(vanaf for veld, (_, _, vanaf) in gebreken.items() if veld != "buffer")])
    aandelen = start["aandelen"] if start["aandelen"] and start["aandelen"] > 0 else None
    jaren, reden = _jaren(p, start, compleet, aandelen)
    grenzen = _kasgrenzen(p, start, n, aandelen) if len(jaren) < n and not reden else []
    financiering, tekort = _financiering(jaren, start["kas"], p, grenzen)
    uit |= {**({"jaren": jaren} if jaren else {}), **({"financiering": financiering} if financiering else {})}
    if reden := tekort or reden:
        return {**uit, "reden": reden}
    if len(jaren) < n or "eindmarge" in gebreken:
        return uit
    eind, reden = _eindfase(p, jaren[-1], kapitaal)
    uit["eindfase"] = eind
    if not reden and "eindwaarde" not in eind:
        return uit
    if reden := reden or aanspraken or (None if aandelen else "Het aantal aandelen op de koersdatum ontbreekt."):
        return {**uit, "reden": reden}
    factor = 1 + kapitaal["eigen"] / 100
    for jaar in jaren:
        jaar["contant"] = jaar["per_aandeel"] / factor ** jaar["jaar"]
    eind["per_aandeel"] = (eind["eindwaarde"] - eind["aanvulling_contant"]) / jaren[-1]["aandelen"]
    eind["contant"] = eind["per_aandeel"] / factor ** n
    uit["uitkeringen_contant"] = sum(jaar["contant"] for jaar in jaren)
    waarde = uit["uitkeringen_contant"] + eind["contant"]
    if waarde <= 0:
        return {**uit, "reden": "De berekende waarde is niet positief."}
    eind["deel"] = eind["contant"] / waarde * 100
    return {**uit, "waarde": waarde}


def _brug(v, vorige, omzet, kas, schuld):
    """A.4: van de omzet van één jaar naar de kasstroom, met de kas en schuld aan het begin van dat jaar."""
    deel = {veld: omzet * v[veld] / 100 for veld in ("marge", "capex", "afschrijvingen", "leases", "beloning")}
    rente, cashrente = schuld * v["schuldrente"] / 100, kas * v["cashrente"] / 100
    voor_belasting = deel["marge"] - rente + cashrente
    belasting = max(voor_belasting, Decimal(0)) * v["belasting"] / 100
    winst = voor_belasting - belasting
    werkkapitaal = (omzet - vorige) * v["werkkapitaal"] / 100
    herinvestering = deel["capex"] - deel["afschrijvingen"] - deel["beloning"] + deel["leases"] + werkkapitaal - v["nieuwe_schuld"] + v["aflossing"]
    return {"resultaat": deel["marge"], "rente": rente, "cashrente": cashrente, "belasting": belasting, "winst": winst, "afschrijvingen": deel["afschrijvingen"],
            "beloning": deel["beloning"], "werkkapitaal": werkkapitaal, "capex": deel["capex"], "leases": deel["leases"], "herinvestering": herinvestering,
            "herinvestering_deel": herinvestering / winst * 100 if winst > 0 else None, "kasstroom": winst - herinvestering - v["eenmalig"]}


def _jaren(p, start, n, aandelen):
    """A.4: de jaarlijkse brug van omzet naar uitkering, zover als `n` jaren invoer hebben. Stopt bij een ongedekt tekort, want
    negatieve kas is geen krediet, en bij een onbekende buffer, want dan is de uitkering onbekend."""
    omzet, kas, schuld, jaren = start["omzet"], start["kas"], start["schuld"], []
    for t in range(n):
        v = {veld: p[veld][t] for veld in JAARVELDEN}
        vorige, omzet = omzet, omzet * (1 + v["groei"] / 100)
        brug = _brug(v, vorige, omzet, kas, schuld)
        jaar = {"jaar": t + 1, "omzet": omzet, "groei": v["groei"], "marge": v["marge"], **brug, "nieuwe_schuld": v["nieuwe_schuld"], "aflossing": v["aflossing"],
                "eenmalig": v["eenmalig"], "emissie": v["emissie"], "inkoop": v["inkoop"], "buffer": v["buffer"],
                # Binnen het jaar telt alleen de kas waarmee het jaar begon.
                "tussentijds": None if v["kasbehoefte"] is None else kas - v["kasbehoefte"]}
        jaren.append(jaar)
        if v["aflossing"] > schuld:
            return jaren[:-1], f"In jaar {t + 1} is de aflossing hoger dan de schuld aan het begin van het jaar."
        schuld += v["nieuwe_schuld"] - v["aflossing"]
        voor = kas + brug["kasstroom"] + v["emissie"] - v["inkoop"]
        if v["buffer"] is None and voor >= 0:
            return jaren[:-1], None
        uitkering = Decimal(0) if voor < 0 else max(voor - v["buffer"], Decimal(0))
        kas = voor - uitkering
        jaar |= {"kas_voor_uitkering": voor, "uitkering": uitkering, "kas": kas, "ruimte": None if v["buffer"] is None else kas - v["buffer"], "schuld": schuld}
        if kas < 0 or (jaar["tussentijds"] or 0) < 0:
            return jaren, None
        if aandelen is not None:
            aandelen = _aandelen(v, aandelen)
            if aandelen <= 0:
                return jaren, f"Na de inkoop in jaar {t + 1} blijven er geen aandelen over."
            jaar |= {"aandelen": aandelen, "per_aandeel": uitkering / aandelen}
    return jaren, None


def _aandelen(v, aandelen):
    return aandelen + v["uitgegeven"] + (v["emissie"] / v["emissieprijs"] if v["emissie"] else 0) - (v["inkoop"] / v["inkoopprijs"] if v["inkoop"] else 0)


def _kasgrenzen(p, start, n, aandelen):
    """De momenten waarop de kas ook bij de gunstigste invulling van wat ontbreekt onder nul of onder de buffer ligt; `kas` is daar hoogstens.

    Kas boven de buffer wordt uitgekeerd. De eindkas van een onvolledig jaar is dus hoogstens de bekende buffer van dat jaar, en hoogstens de kas
    vóór uitkering bij de gunstigste invulling. None is onbekend: dan volgt er niets uit. Wat het exacte pad afwijst, bewijst ook hier niets:
    een onbruikbare start is onbekend, en bij een te hoge aflossing of inkoop stopt de toets."""
    omzet, kas, schuld = (start[k] if start[k] is not None and start[k] >= 0 else None for k in ("omzet", "kas", "schuld"))
    omzet, uit = omzet or None, []
    for t in range(n):
        v = {veld: p[veld][t] for veld in JAARVELDEN}
        # Zonder aflossing is de schuld erna onbekend, en daarmee elke latere rente.
        schuld_na = None if None in (schuld, v["nieuwe_schuld"], v["aflossing"]) else schuld + v["nieuwe_schuld"] - v["aflossing"]
        v |= {veld: Decimal(0) for veld in ALLEEN_KOSTEN if v[veld] is None}
        if not v["inkoopprijs"]:
            v["inkoop"] = Decimal(0)     # zonder prijs staat de inkoop niet vast

        def toets(moment, stand):
            if stand is not None and (stand < 0 or v["buffer"] is not None and stand < v["buffer"]):
                uit.append({"jaar": t + 1, "moment": moment, "kas": stand, "buffer": v["buffer"], "hoogstens": True})
            return stand is not None and stand < 0

        if toets("binnen", None if None in (kas, v["kasbehoefte"]) else kas - v["kasbehoefte"]):
            break
        if schuld is not None and v["aflossing"] > schuld:
            break
        vorige, omzet = omzet, None if None in (omzet, v["groei"]) else omzet * (1 + v["groei"] / 100)
        nodig = (omzet, kas, schuld, *(v[veld] for veld in ("marge", "afschrijvingen", "beloning", "werkkapitaal", "cashrente", "schuldrente", "nieuwe_schuld", "eenmalig", "emissie")))
        voor = None if None in nodig else kas + _brug(v, vorige, omzet, kas, schuld)["kasstroom"] + v["emissie"] - v["inkoop"]
        if toets("eind", voor):
            break
        uitgifte_bekend = None not in (aandelen, v["uitgegeven"], v["emissie"]) and (not v["emissie"] or v["emissieprijs"])
        aandelen = _aandelen(v, aandelen) if uitgifte_bekend else None
        if aandelen is not None and aandelen <= 0:
            break
        schuld = schuld_na
        kas = min((w for w in (voor, v["buffer"]) if w is not None), default=None)
    return uit


def _financiering(jaren, startkas, p, grenzen):
    """(financiering, reden bij een ongedekt tekort). A.6: het krapste moment dat werkelijk is getoetst, en tot waar de toets reikt.

    `stand` geldt voor het hele pad: zonder elk jaareinde blijft zij open, tenzij een getoetst moment al een tekort bewijst.
    `getoetst_tot` is het laatste getoetste jaareinde; `tussentijds_open` noemt elk jaar waarvan de kas binnen het jaar niet is getoetst.
    Na een onvolledig jaar telt alleen wat `grenzen` bewijst, met `hoogstens` bij de kas; het exacte moment gaat voor. `begrensd` noemt die
    momenten: het tekort staat daar vast, het bedrag is alleen een ondergrens."""
    n = len(p["buffer"])
    bekend = startkas is not None and startkas >= 0
    momenten = [{"jaar": 0, "moment": "start", "kas": startkas, "buffer": p["buffer"][0]}] if bekend else []
    for j in jaren:
        momenten += [{"jaar": j["jaar"], "moment": moment, "kas": kas, "buffer": j["buffer"]}
                     for moment, kas in (("binnen", j["tussentijds"]), ("eind", j["kas"])) if kas is not None]
    # Het jaar na de laatste volledige afsluiting: de kas aan het begin is bekend, ook als de rest van dat jaar ontbreekt.
    t, begin = len(jaren), jaren[-1]["kas"] if jaren else startkas
    if bekend and t < n and begin >= 0 and p["kasbehoefte"][t] is not None:
        momenten.append({"jaar": t + 1, "moment": "binnen", "kas": begin - p["kasbehoefte"][t], "buffer": p["buffer"][t]})
    exact = {(m["jaar"], m["moment"]) for m in momenten}
    grenzen = [m for m in grenzen if (m["jaar"], m["moment"]) not in exact]
    momenten += grenzen
    if len(momenten) == bekend:
        return None, None
    for m in momenten:
        m["ruimte"] = None if m["buffer"] is None else m["kas"] - m["buffer"]
    # Een tekort gaat voor, ook als een ander moment verder onder zijn eigen buffer ligt.
    tekort = next((m for m in momenten if m["kas"] < 0), None)
    krapste = tekort or min(momenten, key=lambda m: (m["ruimte"] is None, m["kas"] if m["ruimte"] is None else m["ruimte"]))
    stand = "tekort" if tekort else "buffertekort" if (krapste["ruimte"] or 0) < 0 else "voldoet" if t == n else "open"
    getoetst = {m["jaar"] for m in momenten if m["moment"] == "binnen"}
    return {**krapste, "stand": stand, "getoetst_tot": t, "tussentijds_open": [j for j in range(1, n + 1) if j not in getoetst],
            "begrensd": [{k: m[k] for k in ("jaar", "moment")} for m in grenzen]}, tekort and _tekortreden(tekort, p)


def _tekortreden(m, p):
    t, binnen, grens = m["jaar"], m["moment"] == "binnen", "hoogstens" in m
    reden = (f"{'Binnen' if binnen else 'Aan het eind van'} jaar {t} is er een ongedekt financieringstekort van "
             f"{'minstens ' if grens else ''}{_nl(-m['kas'])} miljoen.")
    if not grens:
        return reden
    if not binnen:
        return f"{reden} Dat geldt ook als de ontbrekende invoer zo gunstig mogelijk uitvalt."
    behoefte = p["kasbehoefte"][t - 1]
    begin = m["kas"] + behoefte
    return (f"{reden} Jaar {t} begint met hoogstens {_nl(begin)} miljoen kas{f', de buffer van jaar {t - 1},' if begin == p['buffer'][t - 2] else ''} "
            f"tegenover een kasbehoefte van {_nl(behoefte)} miljoen.")


def _eindfase(p, laatste, kapitaal):
    """A.7: de genormaliseerde winst, de herinvestering voor blijvende groei en de eindwaarde. Rente op kas telt niet mee.
    Wat ontbreekt, laat alleen open wat ervan afhangt. `dekking`: of de eerste uitkering erna een buffertekort aanvult."""
    marge, groei, rendement, eigen = laatste["marge"] if p["eindmarge"] is None else p["eindmarge"], p["eindgroei"], p["rendement"], kapitaal.get("eigen")
    resultaat = laatste["omzet"] * marge / 100
    rente = laatste["schuld"] * p["schuldrente"][-1] / 100
    voor_belasting = resultaat - rente
    belasting = max(voor_belasting, Decimal(0)) * p["belasting"][-1] / 100
    winst = voor_belasting - belasting
    uit = {"marge": marge, "resultaat": resultaat, "rente": rente, "belasting": belasting, "winst": winst, "groei": groei, "rendement": rendement,
           # Kas boven de buffer is al uitgekeerd; wat aan de buffer ontbreekt, gaat zoals in elk jaar van de volgende uitkering af.
           "aanvulling": laatste["buffer"] - laatste["kas"]}
    if uit["aanvulling"] > 0:
        uit["dekking"] = "open"
    if winst <= 0:
        return uit, "Zonder positieve duurzame winst is er geen eindwaarde."
    if groei is not None:
        if groei < 0:
            return uit, "Blijvende krimp valt buiten deze berekening."
        if eigen is not None and groei >= eigen:
            return uit, f"Er is geen geldige eindwaarde: de duurzame groei van {_nl(groei)}% ligt niet onder de kosten van eigen vermogen van {_nl(eigen)}%."
        if kapitaal["rente"] is not None and groei > kapitaal["rente"]:
            return uit, f"Er is geen geldige eindwaarde: een groei van {_nl(groei)}% ligt boven de risicovrije rente van {_nl(kapitaal['rente'])}% en is niet blijvend vol te houden."
        if rendement is not None:
            if rendement <= groei:
                return uit, f"Er is geen geldige eindwaarde: het rendement op nieuw eigen vermogen van {_nl(rendement)}% kan een groei van {_nl(groei)}% niet betalen."
            volgend, deel = winst * (1 + groei / 100), groei / rendement
            uitkering = volgend * (1 - deel)
            uit |= {"herinvestering_deel": deel * 100, "winst_volgend": volgend, "herinvestering": volgend * deel, "uitkering_volgend": uitkering}
            if "dekking" in uit:
                uit["dekking"] = "gedekt" if uit["aanvulling"] <= uitkering else "tekort"
            if uit.get("dekking") == "tekort":
                return uit, (f"Aan het eind van jaar {laatste['jaar']} ontbreekt {_nl(uit['aanvulling'])} miljoen aan de buffer. "
                             f"De uitkering van {_nl(uitkering)} miljoen in het jaar erna dekt dat niet. Reken met meer jaren tot de buffer is aangevuld.")
    if eigen is None:
        return uit, "De kapitaalkosten zijn nog niet volledig of passen niet."
    if "uitkering_volgend" not in uit:
        return uit, None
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
    boven = reken(tot)
    if mist := [*boven.get("ontbreekt", ()), *boven.get("fout", ())]:
        tekort = f"Ook bij {_nl(tot)}% marge: {boven['reden']} " if boven.get("financiering", {}).get("stand") == "tekort" else ""
        return {**uit, "stand": "open", "reden": f"{tekort}Voor het basispad is nog nodig: {'; '.join(mist)}."}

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
        historie = [{"jaar": j["jaar"], "marge": Decimal(j["marge"]), "plaats": _plaats(marge, Decimal(j["marge"]))}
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
    voorkeur, alternatief = o["voorkeur"], o["alternatief"]
    # Wat de voorkeur kan keren: elk ander pad dat anders tegenover de koers ligt.
    plaatsen = {pad: p.get("plaats") for pad, p in uitkomst["paden"].items()}
    uit = {"omslag": {"keert": [pad for pad, plaats in plaatsen.items() if plaats and plaats != plaatsen[voorkeur]],
                      "zonder": [pad for pad, plaats in plaatsen.items() if not plaats]}} if plaatsen.get(voorkeur) else {}
    if o["label"] is None:
        return {**uit, "stand": "geen"}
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
        return {**uit, "stand": "open", "redenen": redenen}
    return {**uit, "stand": "geldig" if o["bij"] == uitkomst["kenmerk"] else "te bevestigen"}
