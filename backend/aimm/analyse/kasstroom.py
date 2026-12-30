"""Van groepswinst naar kas na leases en rente: de som van de bekende posten, met wat ontbreekt."""

from decimal import Decimal

from .herkomst import formule
from .kerncijfers import VRIJE_KAS, hiaat, samen
from .ontbrekend import pakketredenen

_REGELS = {
    "groepswinst": "Groepswinst",
    "operationeel": "Operationele kasstroom",
    "verschil": "Verschil vóór investeringen",
    "materieel": "Aankopen materiële vaste activa",
    "na_materieel": "Kas na alleen materiële aankopen",
    "investeringen": "Bruto investeringen",
    "na_investeringen": "Vrije kasstroom volgens Morningstar",
    "leases": "Leasebetalingen",
    "rente": "Betaalde rente",
    "rente_ontvangen": "Ontvangen rente",
    "dividend_ontvangen": "Ontvangen dividend",
    "saldo_rente": "Saldo van rente en dividend",
    "vrij": "Kas na leases en rente",
    "overige_ontvangsten": "Niet in te delen ontvangsten",
    "beloning": "Aandelenbeloning (toelichting)",
}
# Zo tellen de posten buiten de vrije kasstroom mee in kas na leases en rente.
_SALDO = {"rente": -1, "rente_ontvangen": 1, "dividend_ontvangen": 1}
_KASDELEN = {"leases", *_SALDO, "overige_ontvangsten"}
_ONTVANGSTEN = ("rente_ontvangen", "dividend_ontvangen")
# Een ondergrens voor de investeringen begrenst elke uitkomst die erop rust.
_GRENSSOORT = {"investeringen": "minstens", "na_investeringen": "hoogstens", "vrij": "hoogstens"}


def waarde(kas, veld):
    """Het bedrag of anders de grens van een veld, of None."""
    bedrag = kas.get("bedragen", {}).get(veld)
    return bedrag if bedrag is not None else kas.get("grenzen", {}).get(veld, {}).get("bedrag")


def na_aankopen(kas):
    """De analyse bepaalt welke aftrek en welk saldo samen betekenis hebben."""
    bedragen, ontbreekt, grenzen = (kas.get(deel, {}) for deel in ("bedragen", "ontbreekt", "grenzen"))
    if "na_investeringen" in bedragen:
        return dict(status="volledig", titel="Wat blijft over na investeringen?",
                    uitgave="investeringen", aftrek=_REGELS["investeringen"],
                    saldo="na_investeringen", naam="Vrije kasstroom")
    if "na_investeringen" in grenzen:
        return dict(status="grens", titel="Wat blijft over na investeringen?",
                    uitgave="investeringen", aftrek=_REGELS["investeringen"],
                    saldo="na_investeringen", naam="Vrije kasstroom", uitleg=grenzen["investeringen"]["reden"])
    if "na_materieel" in bedragen:
        return dict(status="tussenstand", titel="Kas na materiële aankopen",
                    uitgave="materieel", aftrek="Materiële aankopen",
                    saldo="na_materieel", naam="Tussenstand",
                    uitleg="De volledige vrije kasstroom is onbekend. " + ontbreekt.get("investeringen", ""))
    mist = " en ".join(_REGELS[k].lower() for k in ("operationeel", "investeringen") if k not in bedragen)
    reden = ontbreekt.get("investeringen")
    return dict(status="onbekend", titel="Wat blijft over na investeringen?",
                uitleg=f"{mist or 'vrije kasstroom'} ontbreekt" + (f" ({reden})" if reden else ""))


# Per uitkomst de invoer: aftrek van de vorige stand.
_INVOER = {"verschil": ("operationeel", "groepswinst"), "na_materieel": ("operationeel", "materieel"),
           "na_investeringen": ("operationeel", "investeringen"), "vrij": ("na_investeringen",),
           "saldo_rente": tuple(_SALDO)}


def _open(kas, bedragen, grenzen, herkomst, gelijk):
    """Elk open bedrag in de tabel krijgt de reden in zijn herkomst."""
    def reden(veld):
        if veld in herkomst and "reden" in herkomst[veld]:
            return herkomst[veld]["reden"]
        if veld == "verschil" and not gelijk:
            return "Winst en kasstroom betreffen verschillende activiteiten"
        if veld == "verschil" and kas.get("afwijking"):
            return kas["afwijking"]
        if veld in ("materieel", "na_materieel") and "investeringen" in grenzen:
            return "De vaststaande aankopen staan bij de bruto investeringen; zie de vrije kasstroom"
        if veld == "na_materieel" and "investeringen" in bedragen:
            return "De bruto investeringen zijn bekend; zie de vrije kasstroom"
        if veld == "materieel" and "investeringen" in bedragen:
            return "Niet afzonderlijk nodig: de bruto investeringen zijn bekend"
        if veld == "vrij" and (mist := [v for v in _REGELS if v in _KASDELEN and v in kas.get("zonder_pakket", {})]):
            return ". ".join(f"{_REGELS[v]} ontbreekt ({reden(v)})" for v in mist)
        if veld == "vrij" and "investeringen" in grenzen:
            return grenzen["investeringen"].get("extra_ontvangsten", "Geen bovengrens vast te stellen")
        if veld in _INVOER:
            return ". ".join(f"{_REGELS[v]} ontbreekt ({reden(v)})" for v in _INVOER[veld]
                             if v not in bedragen and v not in grenzen) or "Niet berekend"
        return kas.get("ontbreekt", {}).get(veld, "Geen afzonderlijke XBRL-post")

    for veld in _REGELS:
        if veld not in bedragen and veld not in grenzen:
            # Bekende posten van een open bedrag blijven vindbaar; ze tellen niet mee.
            eerder = herkomst.get(veld, {})
            herkomst[veld] = {"reden": reden(veld), "feiten": eerder.get("feiten", []),
                              **({"niet_gebruikt": eerder["niet_gebruikt"]} if "niet_gebruikt" in eerder else {})}


def _formule_verschil(van, af):
    return formule(f"{_REGELS[van]} − {_REGELS[af].lower()}", (_REGELS[van], ["kas", van]), (_REGELS[af], ["kas", af]))


def _jaar(rij):
    kas = rij.get("kas", {})
    if not kas.get("bedragen"):
        # Zonder verslag ontbreekt het boekjaar; anders noemt de reden het verslag zonder kasopgave.
        standaard = rij.get("reden") if not rij.get("verslag") else "Geen bruikbare kasopgave"
        reden = hiaat(rij, kas.get("reden") or standaard or "Boekjaar ontbreekt", kas.get("verslag"))
        # Elke cel van het jaar toont dezelfde reden.
        return {"reden": reden, "herkomst": {veld: {"reden": reden, "feiten": []} for veld in _REGELS}}
    bedragen = {k: Decimal(v) for k, v in kas["bedragen"].items()}
    grenzen = dict(kas.get("grenzen", {}))
    herkomst = dict(kas.get("herkomst", {}))

    def verschil(uitkomst, van, af):
        bedragen[uitkomst] = bedragen[van] - bedragen[af]
        herkomst[uitkomst] = _formule_verschil(van, af)

    gelijk = kas["basis"] == kas["winstbasis"]
    if gelijk and not kas.get("afwijking") and {"operationeel", "groepswinst"} <= bedragen.keys():
        verschil("verschil", "operationeel", "groepswinst")
    if {"operationeel", "materieel"} <= bedragen.keys() and "investeringen" not in bedragen.keys() | grenzen.keys():
        verschil("na_materieel", "operationeel", "materieel")
    # Mist Normalisatie een deel door een ontbrekend rapportpakket, dan zou een som van de overige delen iets anders betekenen.
    zonder = kas.get("zonder_pakket", {}).keys()
    if zonder.isdisjoint(_SALDO) and (saldo := [v for v in _SALDO if v in bedragen]):
        bedragen["saldo_rente"] = sum(_SALDO[v] * bedragen[v] for v in saldo)
        herkomst["saldo_rente"] = formule(
            " ".join(f"{'+' if _SALDO[v] > 0 else '−'} {_REGELS[v].lower()}" for v in saldo).lstrip("+ "),
            *((_REGELS[v], ["kas", v]) for v in saldo))
    if {"operationeel", "investeringen"} <= bedragen.keys():
        verschil("na_investeringen", "operationeel", "investeringen")
        if zonder.isdisjoint(_KASDELEN):
            _kasmaat(kas, bedragen, herkomst)
    elif "operationeel" in bedragen and "investeringen" in grenzen:
        # Reken met de ondergrens en bewaar de uitkomsten als bovengrens, nooit als volledig bedrag.
        grens = grenzen["investeringen"]
        begrensd = {**bedragen, "investeringen": Decimal(grens["bedrag"])}
        begrensd["na_investeringen"] = bedragen["operationeel"] - begrensd["investeringen"]
        herkomst["na_investeringen"] = _formule_verschil("operationeel", "investeringen")
        velden = ["na_investeringen"]
        if "extra_ontvangsten" not in grens and zonder.isdisjoint(_KASDELEN):
            _kasmaat(kas, begrensd, herkomst, "hoogstens")
            if kas["kasmaat"]["onzeker"]:
                # Een onbekende ontvangst kan het saldo verhogen: dan is het geen bovengrens.
                del kas["kasmaat"], herkomst["vrij"]
                grenzen["investeringen"] = {**grens, "extra_ontvangsten": "Niet bekend is of er nog andere ontvangsten zijn"}
            else:
                velden.append("vrij")
        grenzen.update({v: {"soort": _GRENSSOORT[v], "bedrag": str(begrensd[v]), "reden": grens["reden"]} for v in velden})
    _open(kas, bedragen, grenzen, herkomst, gelijk)
    redenen = [kas["afwijking"]] if kas.get("afwijking") else []
    for veld in ("groepswinst", "operationeel", "investeringen"):
        if veld not in bedragen and veld not in grenzen:
            reden = kas.get("ontbreekt", {}).get(veld, "Bedrag ontbreekt")
            redenen.append(f"{_REGELS[veld]} ({reden})")
    if not gelijk:
        redenen.append("Winst en kasstroom betreffen verschillende activiteiten")
    reden = hiaat(rij, ". ".join(redenen), kas.get("verslag")) if redenen else ""
    return {**kas, "bedragen": {k: str(v) for k, v in bedragen.items()}, "grenzen": grenzen, "reden": reden,
            "herkomst": herkomst}


def _naam(kas, veld):
    return kas.get("namen", {}).get(veld, _REGELS[veld])


def _kasmaat(kas, bedragen, herkomst, grens=None):
    """Kas na leases en rente als som van de bekende posten, met wat ontbreekt en het oordeel.

    `grens`: `bedragen` bevat een ondergrens voor de investeringen, dus de som is een bovengrens.
    """
    delen = ["na_investeringen"] + [v for v in ("leases", "saldo_rente") if v in bedragen]
    bedragen["vrij"] = bedragen["na_investeringen"] - bedragen.get("leases", 0) + bedragen.get("saldo_rente", 0)
    tekst = _REGELS["na_investeringen"] + "".join(
        f" − {_naam(kas, v).lower()}" if v == "leases" else f" + {_REGELS[v].lower()}" for v in delen[1:])
    herkomst["vrij"] = formule(tekst, *((_naam(kas, v), ["kas", v]) for v in delen))
    verwerkt = set(kas.get("verwerkt", ()))
    maat = {
        # Een ontbrekende betaling: het getal is dan vóór die betaling.
        "voor": [_naam(kas, v).lower() for v in ("leases", "rente") if v not in bedragen],
        "onzeker": [kas.get("ontbreekt", {}).get(v, f"{_REGELS[v]} onbekend") for v in _ONTVANGSTEN
                    if v not in bedragen],
        "in_operationeel": [_REGELS[v].lower() for v in _SALDO if v in verwerkt],
        # Een rekenbijdrage van nul zegt niet waarom: bekend, ontbrekend of al operationeel verwerkt.
        "posten": {"leases": "bekend" if "leases" in bedragen else "ontbreekt",
                   "saldo_rente": "verwerkt" if verwerkt.issuperset(_SALDO)
                   else "bekend" if "saldo_rente" in bedragen else "ontbreekt"},
    }
    if grens:
        maat["grens"] = grens
    # Hoe de aflossing is vastgesteld, geldt ook voor het saldo en het oordeel die erop rusten.
    if markeringen := kas.get("markeringen", {}).get("leases"):
        maat["markeringen"] = markeringen
    if "overige_ontvangsten" in bedragen:
        maat["ontvangsten"] = str(bedragen["overige_ontvangsten"])
    else:
        maat["onzeker"].append(kas.get("ontbreekt", {}).get("overige_ontvangsten", "Andere ontvangsten onbekend"))
    # Alleen bij vergelijkbare winst en kasstroom (het verschil vóór investeringen staat vast).
    if "verschil" in bedragen:
        maat.update(oordeel(bedragen["vrij"], bedragen["groepswinst"], maat))
    kas["kasmaat"] = maat


def oordeel(kas, winst, maat):
    """Wat standhoudt als kas tegenover groepswinst, gegeven ontbrekende betalingen en mogelijke ontvangsten.

    Bij een open conclusie noemt `reden` wat de vergelijking nog kan veranderen: onzekere ontvangsten,
    de niet in te delen ontvangsten of de ontbrekende betalingen.
    """
    # Onbekend wat er buiten de som aan ontvangsten kan staan: geen enkele conclusie houdt dan stand.
    if maat["onzeker"] or "ontvangsten" not in maat:
        return {"conclusie": "open", "reden": "onzeker"}
    extra = Decimal(maat["ontvangsten"])
    if kas + extra < winst:
        return {"conclusie": "minder"}
    # Een bovengrens boven de winst bewijst geen overschot.
    if "grens" in maat:
        return {"conclusie": "open", "reden": "grens"}
    if not maat["voor"] and kas > winst:
        return {"conclusie": "meer"}
    if not maat["voor"] and kas == winst and extra == 0:
        return {"conclusie": "gelijk"}
    reden = "ontvangsten" if kas <= winst else "betalingen"
    return {"conclusie": "open", "reden": reden}


def _periode(jaren, maat):
    """De vergelijkbare jaren van een maat, met hun totalen.

    Twee volledige jaren volstaan; jaren met alleen een grens staan er dan apart naast. Anders tellen die mee en
    zijn ook de totalen een grens.
    """
    uitkomst = _vergelijkbaar(jaren, maat)
    begrensd = _begrensd(jaren, maat)
    if not begrensd:
        return uitkomst
    if "totalen" not in uitkomst:
        ruim = _vergelijkbaar(jaren, maat, begrensd)
        mee = [j for j in ruim["jaren"] if str(j) in begrensd]
        return {**ruim, "grens": {"soort": "hoogstens", "jaren": sorted(mee), "velden": dict(_GRENSSOORT)}} if mee else ruim
    uitkomst["uitgesloten"] = {j: r for j, r in uitkomst["uitgesloten"].items() if j not in begrensd}
    return {**uitkomst, "grensjaren": begrensd}


def _begrensd(jaren, maat):
    return {str(r["jaar"]): f"Alleen een bovengrens bekend. {r['kas']['grenzen'][maat]['reden']}" for r in jaren
            if "verschil" in r["kas"].get("bedragen", {}) and maat in r["kas"].get("grenzen", {})}


def gemiddelde(jaren, minimum=3):
    """Kas na leases en rente gemiddeld over de jaren die vergelijkbaar zijn met het laatste, met elk voorbehoud.

    Genoeg volledige jaren gaan voor. Anders tellen ook jaren met alleen een bovengrens mee en is het gemiddelde er een.
    """
    laatste = jaren[-1]["jaar"]
    for begrensd in ((), _begrensd(jaren, "vrij")):
        periode = _vergelijkbaar(jaren, "vrij", begrensd)
        if laatste in periode["jaren"] and len(periode["jaren"]) >= minimum:
            passend = [r for r in jaren if r["jaar"] in periode["jaren"]]
            totalen, maat = _som(passend)
            return {"jaren": sorted(periode["jaren"]), "bedrag": str(Decimal(totalen["vrij"]) / len(passend)),
                    "kasmaat": maat, "uitgesloten": periode["uitgesloten"]}
    return {"reden": f"Er zijn geen {minimum} boekjaren met kas die vergelijkbaar is met {laatste}.{pakketredenen(jaren, *VRIJE_KAS)}",
            "uitgesloten": periode["uitgesloten"]}


def _vergelijkbaar(jaren, maat, begrensd=()):
    passend, uitgesloten = [], {}
    for rij in reversed(jaren):
        kas = rij["kas"]
        # Het verschil bewijst dat winst en operationele kasstroom vergelijkbaar zijn.
        if {"verschil", maat} <= kas.get("bedragen", {}).keys() or str(rij["jaar"]) in begrensd:
            reden = None
        else:
            reden = kas["reden"] or kas.get("herkomst", {}).get(maat, {}).get("reden") or "Bedrag ontbreekt"
        if not reden and passend:
            anker = passend[0]["kas"]
            if kas["valuta"] != anker["valuta"]:
                reden = f'Andere valuta dan {anker["valuta"]}'
            elif kas["basis"] != anker["basis"]:
                reden = "Andere activiteiten dan in het recentste vergelijkbare jaar"
        if reden:
            uitgesloten[str(rij["jaar"])] = reden
        else:
            passend.append(rij)
    uitkomst = {"uitgesloten": uitgesloten, "jaren": [r["jaar"] for r in passend]}
    if passend:
        uitkomst["valuta"] = passend[0]["kas"]["valuta"]
    if len(passend) >= 2:
        uitkomst["totalen"] = {k: str(sum(Decimal(waarde(r["kas"], k)) for r in passend))
                               for k in ("groepswinst", maat)}
    return uitkomst


def _som(passend):
    """De som van de bekende posten over de vergelijkbare jaren; elk voorbehoud uit die jaren geldt ervoor.

    Leases en het saldo van rente en dividend hebben alleen een totaal als ze in een jaar bekend zijn;
    per post blijft zichtbaar in welke jaren ze bekend, ontbrekend of al operationeel verwerkt zijn.
    """
    totalen = {k: str(sum(Decimal(waarde(r["kas"], k)) for r in passend))
               for k in ("operationeel", "investeringen", "na_investeringen", "vrij")}
    maten = [r["kas"]["kasmaat"] for r in passend]
    voor, posten = {}, {}
    for m, rij in sorted(zip(maten, passend), key=lambda p: p[1]["jaar"]):
        for naam in m["voor"]:
            voor.setdefault(naam, []).append(rij["jaar"])
        for post, stand in m["posten"].items():
            posten.setdefault(post, {}).setdefault(stand, []).append(rij["jaar"])
    for post, standen in posten.items():
        if "bekend" in standen:
            totalen[post] = str(sum(Decimal(r["kas"]["bedragen"][post]) for r in passend
                                    if r["jaar"] in standen["bekend"]))
    maat = {"voor": list(voor), "voor_jaren": voor,
            "onzeker": list(dict.fromkeys(t for m in maten for t in m["onzeker"])),
            "in_operationeel": list(dict.fromkeys(t for m in maten for t in m["in_operationeel"])),
            "posten": {p: next(iter(s)) if len(s) == 1 else "deels" for p, s in posten.items()},
            "posten_jaren": posten}
    if any("grens" in m for m in maten):
        maat["grens"] = "hoogstens"
    if markeringen := samen(*maten):
        maat["markeringen"] = markeringen
    if all("ontvangsten" in m for m in maten):
        maat["ontvangsten"] = str(sum(Decimal(m["ontvangsten"]) for m in maten))
    return totalen, maat


def winstkwaliteit(jaren):
    if not all("jaar" in rij for rij in jaren):
        return None
    for rij in jaren:
        rij["kas"] = _jaar(rij)
    perioden = {}
    for n in (5, 10):
        reeks = jaren[-n:]
        standen = {na_aankopen(r["kas"])["status"] for r in reeks}
        # De vergelijkbare jaren van de vrije kasstroom; kas na leases en rente is daar altijd bekend.
        periode = {**_periode(reeks, "vrij"), "operationeel": _periode(reeks, "operationeel")}
        if "totalen" in periode:
            passend = [r for r in reeks if r["jaar"] in periode["jaren"]]
            totalen, maat = _som(passend)
            periode["totalen"].update(totalen)
            maat.update(oordeel(Decimal(totalen["vrij"]), Decimal(periode["totalen"]["groepswinst"]), maat))
            periode["kasmaat"] = maat
        if "tussenstand" in standen:
            periode["tussenstand_uitleg"] = (
                "Kas na alleen materiële aankopen is een tussenstand. Uitgaven aan bijvoorbeeld software "
                "of andere immateriële activa kunnen de vrije kasstroom en kas na leases en rente verder verlagen.")
        perioden[str(n)] = periode
    namen = next((r["kas"].get("namen", {}) for r in reversed(jaren) if r["kas"].get("bedragen")), {})
    regels = [(k, namen.get(k, v)) for k, v in _REGELS.items() if k not in ("materieel", "na_materieel")
              or any(k in r["kas"].get("bedragen", {}) for r in jaren)]
    return {"regels": regels, "perioden": perioden}
