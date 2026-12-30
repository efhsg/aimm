"""De kaart Winst en kas in de vorm van `cijfer.py`: per periode elk jaarbedrag, de waterval van het laatste jaar, de totalen met hun verdeling en
de conclusie.

Rekent niets uit: de bedragen, welke daarvan meetellen en de conclusie komen uit `kasstroom.py` en `kerncijfers.py`.
"""

from .cijfer import cijfer, reeks
from .herkomst import formule, saldo
from .jaargrenzen import tekst_bij
from .kasstroom import na_aankopen, waarde
from .kasvoorbehoud import betalingen, ontvangsten, vastgesteld, voorbehouden
from .notatie import groot, jarenreeks, klein, opsomming, per_tekst, zonder_punt
from .vaststelling import BEREKEND, GESCHAT, opbouw_van, uit_herkomst

_CONCLUSIE = {"minder": ("Minder kas dan winst", "minder kas"), "meer": ("Meer kas dan winst", "meer kas"), "gelijk": ("Evenveel kas als winst", "gelijk")}
# Welke jaren wat zeggen, in deze volgorde.
_PER_JAAR = (("minder", "minder kas"), ("meer", "meer kas"), ("gelijk", "evenveel kas"), ("open", "open"))
_AL_IN = "al in operationele kasstroom"
_ONTVANGSTEN = "overige_ontvangsten"
# Hoe de operationele kasstroom over de periode uiteenvalt, met het teken in kas na leases en rente.
_DELEN = {"investeringen": -1, "leases": -1, "saldo_rente": 1}
# De posten die de ene onderneming wel en de andere niet afzonderlijk meldt.
_POSTEN = ("leases", "saldo_rente")
_FORMULES = ("vrij", "na_investeringen", "saldo_rente")
_UITLEG = ("Wat al in de {operationeel} zit, telt niet opnieuw mee. Ontbreekt een betaling, dan is het getal de som van de bekende posten, vóór die betaling. "
           "{Overige_ontvangsten} tellen niet mee; ze bepalen alleen of een conclusie standhoudt. Desinvesteringen en financiële beleggingen tellen niet mee. "
           "{Beloning} kan het verschil met de {groepswinst} deels verklaren en wordt niet opnieuw afgetrokken. De cijfers laten niet zien welk deel van de "
           "investeringen voor groei is.")


def kaskaart(analyse):
    """Per periode: `volgorde` (de velden zoals de kaart ze toont), `reeksen` (wat voor een bedrag in elk jaar geldt), `jaren`, `waterval`, `totalen`, `buiten` (wat niet in de som telt),
    `verdeling`, `verhouding` en `conclusie`. `samenstelling`: de `posten` tussen de operationele kasstroom en wat overblijft en, met een verdeling, de `delen` die
    samen 100 zijn en de `bijtelling` die bij de operationele kasstroom is opgeteld. `uitleg`: hoe de bedragen zijn berekend en wat niet meetelt.
    `beantwoord`: of minstens één jaar zegt of de winst ook kas wordt. `eenheid`: de valuta van de vergelijkbare jaren. `toelichting`: welke
    jaren niet in de som tellen."""
    kwaliteit, grenzen = analyse["winstkwaliteit"], analyse["jaargrenzen"]
    namen = dict(kwaliteit["regels"])
    return {"perioden": {n: _periode(analyse["jaren"][-int(n):], selectie, analyse["kerncijfers"]["perioden"][n]["kas_per_winst"], namen,
                                     (grenzen["bedragen"], grenzen["perioden"].get(n, {})))
                         for n, selectie in kwaliteit["perioden"].items()}}


def _periode(rijen, selectie, dekking, namen, grenzen):
    vergelijking = selectie["operationeel"]
    jaren = {str(r["jaar"]): _jaar(r, namen, vergelijking["uitgesloten"].get(str(r["jaar"])), grenzen) for r in rijen}
    geteld = [j["conclusie"] for j in jaren.values() if "kort" in j["conclusie"]]
    if not geteld:
        # Zonder kas na leases en rente in een vergelijkbaar jaar stelt de kaart de vraag niet.
        jaren = {jaar: {veld: c for veld, c in j.items() if veld != "conclusie"} for jaar, j in jaren.items()}
    reeksen = _reeksen(rijen, namen)
    return {"volgorde": list(namen), "reeksen": reeksen, "uitleg": _uitleg(reeksen, namen), "jaren": jaren, "waterval": _waterval(rijen[-1], namen), **_som(dekking, rijen, namen),
            "beantwoord": any("woorden" in c for c in geteld), **({"eenheid": vergelijking["valuta"]} if "valuta" in vergelijking else {}),
            "merk_uitleg": _merken(rijen, namen), "toelichting": _toelichting(rijen, selectie)}


def _reeksen(rijen, namen):
    """De naam van elk bedrag, in de volgorde van de kaart, met de berekening van de uitkomsten waar het om draait."""
    formules = {veld: next((f for r in reversed(rijen) if (f := r["kas"]["herkomst"].get(veld, {}).get("formule"))), None) for veld in _FORMULES}
    if formules["vrij"] is None:
        # Zonder berekend jaar de opbouw van de maat.
        delen = ("operationeel", "investeringen", "leases", "rente"), ("rente_ontvangen", "dividend_ontvangen")
        formules = {"vrij": " + ".join([" − ".join(klein(namen[v]) for v in delen[0]), *(klein(namen[v]) for v in delen[1])])}
    return {veld: reeks(begrip=naam, formule=formules.get(veld)) for veld, naam in namen.items()}


def _uitleg(reeksen, namen):
    woorden = {**{veld: klein(naam) for veld, naam in namen.items()}, **{groot(veld): naam for veld, naam in namen.items()}}
    return [*(f"{reeksen[v]['begrip']} = {klein(reeksen[v]['formule'])}." for v in _FORMULES if "formule" in reeksen[v]), _UITLEG.format(**woorden)]


# ---------------------------------------------------------------- per jaar


def _jaar(rij, namen, uitgesloten, grenzen):
    kas = rij["kas"]
    cijfers = {veld: _bedrag(rij, veld, grenzen) for veld in namen}
    if uitgesloten:
        cijfers["groepswinst"]["toets"] = {"woorden": "niet in de vergelijking", "uitleg": uitgesloten}
    maat, deelt = kas.get("kasmaat") or {}, {"begrip": "Conclusie", "periode": {"jaar": rij["jaar"]}}
    if uitgesloten or "conclusie" not in maat:
        return {**cijfers, "conclusie": cijfer(**deelt, reden=uitgesloten or cijfers["vrij"].get("reden"))}
    return {**cijfers, "conclusie": _conclusie(maat, deelt, herkomst=_tegenover(namen))}


def _tegenover(namen, *plek):
    """De twee bedragen achter de conclusie en de verhouding."""
    kas, winst = "vrij", "groepswinst"
    return formule(f"{klein(namen[kas])} tegenover {klein(namen[winst])}", *((namen[v], [*plek, v]) for v in (kas, winst)))


def _bedrag(rij, veld, grenzen):
    kas = rij["kas"]
    bron = (veld == "groepswinst" and kas.get("winstbron")) or kas
    blok, bedrag, grens = kas["herkomst"].get(veld) or {}, waarde(kas, veld), None if veld in kas.get("bedragen", {}) else kas.get("grenzen", {}).get(veld)
    maat = kas.get("kasmaat") if veld == "vrij" else None
    merken = maat.get("markeringen", ()) if maat else kas.get("markeringen", {}).get(veld, ())
    status = (" · ".join(m for m in merken if m != GESCHAT) or uit_herkomst(blok)) if bedrag is not None else None
    periode = {"jaar": rij["jaar"], **({"start": bron["start"], "eind": bron["datum"]} if kas.get("bedragen") else {})}
    return cijfer(periode=periode, basis=kas.get("winstbasis") if veld == "groepswinst" else kas.get("basis"), waarde=bedrag, eenheid=bron.get("valuta"),
                  grens=grens and grens["soort"], reden=grens["reden"] if grens else blok.get("reden") if bedrag is None else None, status=status,
                  geschat=GESCHAT if GESCHAT in merken else None, opbouw=opbouw_van(blok, status), inbegrepen=_AL_IN if veld in kas.get("verwerkt", ()) else None,
                  buiten=[_ONTVANGSTEN] if maat and ontvangsten(maat, None) else None, voorbehoud=(_kaszinnen(maat, grens) or None) if maat else None,
                  kort=(voorbehouden(maat, kas["valuta"]) or None) if maat else None,
                  vergelijking=list(dict.fromkeys(z for g in grenzen for z in tekst_bij(g, f"kas.{veld}", rij["jaar"])))  or None,
                  herkomst={"pad": ["kas", veld], **_bronnen(kas, bron, veld)})


def _bronnen(kas, bron, veld):
    """Het `verslag` waaruit het bedrag komt, met de gemelde `posten` en de `uitleg` van Normalisatie. Een bedrag dat AIMM uit andere bedragen berekent,
    heeft geen eigen posten."""
    posten = kas.get("bronnen", {}).get(veld, {} if veld in kas.get("ontbreekt", {}) else None)
    return {"verslag": {k: bron.get(k) for k in ("publicatie", "referentie")},
            **({"posten": [{"begrip": begrip, "waarde": bedrag} for begrip, bedrag in posten.items()]} if posten is not None else {}),
            **({"uitleg": kas["uitleg"][veld]} if kas.get("uitleg", {}).get(veld) else {})}


def _kaszinnen(maat, grens):
    """Wat de kas na leases en rente van één jaar begrenst, elk als eigen zin."""
    return [*([f"Vóór {opsomming(maat['voor'])}: niet bekend en niet afgetrokken."] if maat["voor"] else []), *(f"{groot(t)}." for t in maat["onzeker"]),
            *(["Een deel van de ontvangsten is niet in te delen."] if ontvangsten(maat, None) else []),
            *([f"Alleen een bovengrens bekend. {groot(grens['reden'])}."] if grens else [])]


def _conclusie(maat, deelt, **bij):
    """De vergelijking van kas met winst: in woorden, of open met wat haar nog kan veranderen."""
    if maat["conclusie"] != "open":
        woorden, kort = _CONCLUSIE[maat["conclusie"]]
        return cijfer(**deelt, woorden=woorden, kort=[kort], **bij)
    meervoud = len(maat["voor"]) > 1 or maat["voor"][:1] and maat["voor"][0].endswith("betalingen")
    reden = {"grens": lambda: "alleen een bovengrens is bekend", "ontvangsten": lambda: "ontvangsten zijn niet in te delen",
             "betalingen": lambda: f"de {opsomming(maat['voor'])} {'ontbreken' if meervoud else 'ontbreekt'}",
             "onzeker": lambda: "; ".join(map(klein, maat["onzeker"]))}[maat["reden"]]()
    return cijfer(**deelt, kort=["open"], reden=reden, buiten=[_ONTVANGSTEN] if maat["reden"] == "ontvangsten" else None, **bij)


def _waterval(rij, namen):
    """De stappen van de operationele kasstroom naar wat overblijft. Een `stand` is de som van wat ervoor staat; een andere stap telt mee met zijn
    `teken`. Zonder bedrag zegt de stap in `woorden` waarom. `open`: de uitkomst die ontbreekt."""
    kas, jaar = rij["kas"], rij["jaar"]
    stand, maat = na_aankopen(kas), kas.get("kasmaat") or {}
    # Wat de winst wel drukt en de kas niet.
    naast = {"naast": {"veld": "beloning", "uitleg": "drukt de winst zonder dezelfde kasuitgave. Dit bedrag is niet opnieuw afgetrokken."}
             } if waarde(kas, "beloning") is not None else {}
    if stand["status"] == "onbekend":
        return {"titel": f"{stand['titel']} {jaar}", "reden": stand["uitleg"], **naast}
    stappen = [{"veld": "operationeel", "begrip": namen["operationeel"], "stand": True}, {"veld": stand["uitgave"], "begrip": stand["aftrek"], "teken": -1},
               {"veld": stand["saldo"], "begrip": stand["naam"], "stand": True}]
    volledig = stand["status"] != "tussenstand" and waarde(kas, "vrij") is not None
    if volledig:
        for veld in _POSTEN:
            verwerkt = maat["posten"][veld] == "verwerkt"
            stappen.append({"veld": veld, "begrip": namen[veld], "teken": _DELEN[veld],
                            **({"woorden": "Al verwerkt" if verwerkt else "Ontbreekt"} if verwerkt or waarde(kas, veld) is None else {})})
        stappen.append({"veld": "vrij", "begrip": namen["vrij"], "stand": True})
    begrensd = stand["status"] == "grens"
    return {"titel": f"Wat blijft over in {jaar}?" if volledig else f"{stand['titel']} {jaar}", "stappen": stappen, **naast,
            **({"uitleg": stand["uitleg"] + ("." if begrensd else "")} if stand.get("uitleg") else {}), **({"open": "vrij"} if begrensd and not volledig else {})}


# ---------------------------------------------------------------- over de periode


def _som(dekking, rijen, namen):
    """De kas tegenover de winst over de jaren die meetellen, met de totalen en hun aandeel in de operationele kasstroom."""
    jaren, valuta, maat = sorted(dekking.get("jaren", [])), dekking.get("valuta"), dekking.get("kasmaat") or {}
    periode, naam = {"jaren": jaren}, f"{namen['vrij']} / {klein(namen['groepswinst'])}"
    if "totalen" not in dekking:
        return {"verhouding": cijfer(begrip=naam, periode=periode, eenheid="%", reden=dekking["reden"])}
    totalen, velden = dekking["totalen"], dekking.get("grens", {}).get("velden", {})
    begrensd = (f"Alleen een bovengrens bekend in {jarenreeks(dekking['grens']['jaren'])}. Daarom zijn de som en het percentage hoogstens."
                if "grens" in dekking else None)
    vast, verlies = vastgesteld(maat), dekking["verliesjaren"]
    voor = betalingen(maat, len(jaren)) or None

    delen = {v: teken for v, teken in _DELEN.items() if v in totalen}
    opbouw = saldo(namen["operationeel"] + "".join(f" {'+' if teken > 0 else '−'} {klein(namen[v])}" for v, teken in delen.items()),
                   (namen["operationeel"], ["totalen", "operationeel"], 1), *((namen[v], ["totalen", v], teken) for v, teken in delen.items()))

    def deelt(veld):
        return {"begrip": namen[veld], "periode": periode, "grens": velden.get(veld), "reden": begrensd if veld in velden else None,
                **(vast if veld in ("leases", "vrij") else {})}

    def bedrag(veld):
        stand = _stand(maat, veld, namen)
        if veld not in totalen:
            return cijfer(begrip=namen[veld], periode=periode, eenheid=valuta, **stand)
        return cijfer(**deelt(veld), waarde=totalen[veld], eenheid=valuta, status=BEREKEND, kort=stand.get("kort") or (
                          [f"met het groepsverlies van {jarenreeks(verlies)}"] if veld == "groepswinst" and verlies else voor if veld == "vrij" else None),
                      herkomst=opbouw if veld == "vrij" else formule(f"Som over {jarenreeks(jaren)}"))

    def aandeel(veld):
        """Het deel zoals `kerncijfers.py` het berekende: met welk teken het telt en waarvan het een deel is."""
        noemer = " + ".join(klein(namen[v]) for v in basis)
        return cijfer(**deelt(veld), kort=["opgeteld"] * (veld in basis) + _stand(maat, veld, namen).get("kort", []) or None, waarde=verdeling[veld], eenheid="%",
                      status=BEREKEND, herkomst=formule(f"{'− ' if tekens[veld] < 0 else ''}{klein(namen[veld])} ÷ {f'({noemer})' if len(basis) > 1 else noemer} × 100%",
                                                        *((namen[v], ["totalen", v]) for v in dict.fromkeys([veld, *basis]))))

    verdeling = dekking.get("verdeling")
    basis, tekens = (dekking.get("verdeling_opbouw", {}).get(k, []) for k in ("basis", "tekens"))
    volgorde = [v for v in namen if v in totalen or v in _POSTEN]
    los = ontvangsten(maat, valuta)
    waarom = {"meer": "; die conclusie houdt stand: als ze meetellen, is de kas alleen hoger",
              "minder": "; die conclusie houdt stand: ook als ze allemaal meetellen, blijft de kas lager dan de winst"}.get(maat["conclusie"], "")
    telt = "verhouding" in dekking
    uit = {
        "totalen": {veld: bedrag(veld) for veld in volgorde},
        "verhouding": cijfer(begrip=naam, periode=periode, waarde=dekking.get("verhouding"), eenheid="%", grens=dekking["grens"]["soort"] if "grens" in dekking else None,
                             reden=dekking.get("reden") or begrensd, status=BEREKEND if telt else None, kort=voor, **(vast if telt else {}),
                             herkomst=formule(f"{klein(namen['vrij'])} ÷ {klein(namen['groepswinst'])} × 100%", *((namen[v], ["totalen", v]) for v in ("vrij", "groepswinst")))),
        "conclusie": _conclusie(maat, {"begrip": "Conclusie", "periode": periode}, herkomst=_tegenover(namen, "totalen"),
                                voorbehoud=[f"Over {jarenreeks(jaren)} is {los} aan ontvangsten niet in te delen{waarom}."] if los and maat.get("reden") != "ontvangsten" else None)}
    if los:
        uit["buiten"] = {_ONTVANGSTEN: cijfer(begrip=namen[_ONTVANGSTEN], periode=periode, waarde=maat["ontvangsten"], eenheid=valuta, status=BEREKEND,
                                              herkomst=formule(f"Som over {jarenreeks(jaren)}"))}
    if per_jaar := dekking.get("per_jaar"):
        uit["per_jaar"] = ", ".join(f"{tekst} in {jarenreeks(per_jaar[k])}" for k, tekst in _PER_JAAR if k in per_jaar)
    if not verdeling:
        return {**uit, "samenstelling": {"posten": list(_DELEN)}, "geen_verdeling": dekking["verdeling_reden"]}
    return {**uit, "samenstelling": {"posten": list(_DELEN), "bijtelling": [v for v in _DELEN if v in basis], "delen": ["vrij", *(v for v in _DELEN if v not in basis)]},
            "verdeling": {veld: aandeel(veld) if veld in verdeling else cijfer(begrip=namen[veld], periode=periode, eenheid="%", **_stand(maat, veld, namen))
                          for veld in ("vrij", *_DELEN, "groepswinst")}}


def _stand(maat, post, namen):
    """Waarom een post niet of niet in elk jaar meetelt; een bekend nulbedrag geeft niets. Is zij elk jaar al verwerkt, dan is dat de uitkomst."""
    standen = maat.get("posten_jaren", {}).get(post)
    if not standen:
        return {}
    alle = sum(map(len, standen.values()))
    per = {stand: tekst + (f" in {jarenreeks(standen[stand])}" if len(standen[stand]) < alle else "") for stand, tekst in (
        ("ontbreekt", "ontbreekt"), ("verwerkt", f"al verwerkt in de {klein(namen['operationeel'])}")) if stand in standen}
    if list(standen) == ["verwerkt"]:
        return {"woorden": per["verwerkt"]}
    return {"kort": list(per.values()), **({} if "bekend" in standen else {"reden": f"Geen bedrag in {jarenreeks(standen['ontbreekt'])}."})} if per else {}


def _merken(rijen, namen):
    """Wat `≈` betekent en welke bedragen uit een andere bron komen dan een XBRL-post."""
    regels = [(r["jaar"], GESCHAT in merken, ", ".join([klein(namen.get(veld, veld)), *(m for m in [" · ".join(m for m in merken if m != GESCHAT)] if m)]))
              for r in rijen if r["kas"].get("kasmaat") for veld, merken in r["kas"].get("markeringen", {}).items()]
    schatting, vast = (per_tekst((jaar, tekst) for jaar, geschat, tekst in regels if geschat is zeker) for zeker in (True, False))
    return [*([f"≈ is geschat: {opsomming(f'{tekst} ({jaren})' for jaren, tekst in schatting)}. Dat geldt ook voor {klein(namen['vrij'])} en voor elke uitkomst "
               "die daarop rust."] if schatting else []), *(f"{groot(tekst)} ({jaren})." for jaren, tekst in vast)]


def _toelichting(rijen, selectie):
    """Welke jaren niet in de som tellen. Bij een jaar met een kasbedrag staat dat al bij dat bedrag."""
    bekend = {str(r["jaar"]) for r in rijen if waarde(r["kas"], "vrij") is not None}
    buiten = ((j, r) for j, r in sorted(selectie["uitgesloten"].items()) if j not in bekend)
    apart = selectie.get("grensjaren", {})
    return [*({"kop": jaren, "tekst": f"Telt niet mee in de som · {reden}"} for jaren, reden in per_tekst(buiten)),
            *({"kop": jaren, "jaren": [int(j) for j in sorted(apart) if apart[j] == reden], "tekst": f"Apart, telt niet mee in de som · {zonder_punt(reden)}."}
              for jaren, reden in per_tekst(sorted(apart.items()))),
            *([{"tekst": selectie["tussenstand_uitleg"]}] if "tussenstand_uitleg" in selectie else [])]
