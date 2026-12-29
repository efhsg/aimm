"""De jaargrenzen die alleen een onderneming kent, bij omzet, bedrijfsresultaat, winst, kas en uitkering."""

from collections import defaultdict

from ..aandelensoort import voor_soort
from .jaargrenzen import afwijkend, breukgrenzen, maatgrenzen, per_tekst, tekst_bij
from .kerncijfers import PERIODEN
from .vaststelling import GERAPPORTEERD, VOLGENS_AIMM
from .vergelijking import jaren_tekst

# De plaats in de jaarrij van elke reeks uit Groei.
_GROEI = {"omzet": "omzet", "resultaat": "resultaat", "groepswinst": "kas.groepswinst", "per_aandeel": "per_aandeel"}
# De posten van de winstbrug naast bedrijfsresultaat en groepswinst; die gaan over het boekjaar van het bedrijfsresultaat.
_BRUGPOSTEN = "deelnemingen", "rente", "belasting", "overig"
# De invoer van Herinvestering met haar plaats in de kascijfers; het verschil rust op beide.
_HERINVESTERING = {"investeringen": ("investeringen",), "vervanging": ("vervanging",), "verschil": ("investeringen", "vervanging")}


def ondernemingsgrenzen(uit, analyse, kalender, omzetbreuken, winsten, aandeelhouders, uitkeringen):
    jaren = analyse["jaren"]
    uit["omzet"] += breukgrenzen(omzetbreuken)
    uit["omzet"] += per_tekst({r["jaar"]: r.get("voorbehoud") for r in jaren if r.get("omzet") is not None})
    uit["kostprijs_per_100"] += maatgrenzen(jaren, lambda r: r["kostprijs_per_100"])
    # De operationele marge staat ook buiten de ontleding van het rendement.
    uit["marge"] = uit["kapitaal.marge"]
    # Alleen het rendement rust op een balans waarin deelnemingen kunnen zitten. De langste periode omvat alle boekjaren.
    if voorbehoud := analyse["kerncijfers"]["perioden"][str(max(PERIODEN))]["rendement"].get("voorbehoud"):
        uit["kapitaal.rendement"].append(voorbehoud)
    _kas(uit, jaren, kalender)
    _winst_per_aandeel(uit, analyse, kalender, winsten)
    _vaststelling(uit, jaren)
    _winstbrug(uit, jaren, kalender)
    uit["rente"] += kalender.grenzen({j["jaar"]: rij for j in (analyse["weerbaarheid"] or {"jaren": ()})["jaren"] if "waarde" in j["rente"]
                                      and (rij := kalender.perioden.get(j["jaar"]))})
    _aandeelhouders(uit, kalender, aandeelhouders, uitkeringen)


def periodegrenzen(analyse, n):
    """Wat van het gekozen beginjaar afhangt: de vergelijking daarmee in Groei, en welke jaren meetellen in de som van de kas."""
    uit, groei = defaultdict(list), analyse["groei"]["perioden"][n]
    for veld, reeks in groei.get("reeksen", {}).items():
        van = groei["van"]
        for grens in per_tekst({p["jaar"]: p.get("onvergelijkbaar") for p in reeks["punten"]},
                               lambda jaren, reden, van=van: f"Niet te vergelijken met {van}: {jaren_tekst(jaren)}. {reden}"):
            uit[_GROEI[veld]].append({**grens, "jaren": [van, *grens["jaren"]]})
    buiten = analyse["winstkwaliteit"]["perioden"][n]["uitgesloten"]
    uit["kas.vrij"] += per_tekst({r["jaar"]: buiten.get(str(r["jaar"])) for r in analyse["jaren"][-int(n):] if "vrij" in _kasbedragen(r["kas"])},
                                 lambda jaren, reden: f"{jaren_tekst(jaren)} {'tellen' if len(jaren) > 1 else 'telt'} niet mee in de som: {reden}")
    return uit


def met_voorbehoud(analyse):
    """Zet de grenzen bij de cijfers die hun voorbehoud zelf dragen."""
    grenzen = analyse.get("jaargrenzen", {}).get("bedragen", {})
    for rij in analyse["jaren"]:
        for veld, invoer in _HERINVESTERING.items():
            if "waarde" in (c := rij["herinvestering"][veld]) and (zinnen := [z for i in invoer for z in tekst_bij(grenzen, f"kas.{i}", rij["jaar"])]):
                c["voorbehoud"] = list(dict.fromkeys([*c.get("voorbehoud", ()), *zinnen]))
    return analyse


def _kas(uit, jaren, kalender):
    for veld in {veld for r in jaren for veld in _kasbedragen(r["kas"])}:
        # De groepswinst kan uit een ander verslag komen dan de kasstroom.
        uit[f"kas.{veld}"] += kalender.grenzen({
            r["jaar"]: (veld == "groepswinst" and kas.get("winstbron")) or kas
            for r in jaren if veld in _kasbedragen(kas := r["kas"])})
    # Elke post tussen winst en kas komt uit hetzelfde kasstroomoverzicht.
    uit["kas.brug"] += kalender.grenzen({r["jaar"]: r["kas"] for r in jaren if r["kas"].get("brug")})


def _kasbedragen(kas):
    return {**kas.get("grenzen", {}), **kas.get("bedragen", {})}


def _winst_per_aandeel(uit, analyse, kalender, winsten):
    """Ook van oudere jaren dan de jaarcijfers: Koers en jaarwinst toont die."""
    feiten = {w["jaar"]: soort["feit"] for w in winsten if (soort := voor_soort(w.get("bedragen", {}), "gewoon")) and soort["waarde"] is not None}
    uit["per_aandeel"] += kalender.grenzen({jaar: {"start": feit["start"], "datum": feit["eind"]} for jaar, feit in feiten.items()})
    uit["per_aandeel"] += per_tekst({int(jaar): " ".join(p.get("basis_onzeker", ())) for jaar, p in analyse["groei"]["winst_per_aandeel"].items()})


def _vaststelling(uit, jaren):
    """Een gerapporteerd en een afgeleid bedrijfsresultaat kunnen andere baten en lasten omvatten; dat werkt door in wat erop rust. De grens
    staat, net als bij de lengte van een boekjaar, bij de jaren die van de gangbare vaststelling afwijken."""
    per = {status: lijst for status in (GERAPPORTEERD, VOLGENS_AIMM) if (lijst := [
        r["jaar"] for r in jaren if r.get("resultaat") is not None and r.get("onderbouwing", {}).get("resultaat", {}).get("status") == status])}
    genoemd, gewoon = afwijkend(per)
    if not genoemd:
        return
    delen = " en ".join([*(f"{status} in {jaren_tekst(lijst)}" for status, lijst in genoemd.items()), *([f"{gewoon} in de andere boekjaren"] if gewoon else [])])
    tekst = f"Beperkt vergelijkbaar: het bedrijfsresultaat is {delen}. Andere baten en lasten kunnen meetellen."
    geraakt = sorted(sum(genoemd.values(), []))
    uit["resultaat"].append({"jaren": geraakt, "tekst": tekst})
    for veld, sleutel in (("overig", "bedrag"), ("per_100", "waarde")):
        if hier := [r["jaar"] for r in jaren if r["jaar"] in geraakt and sleutel in r["winstbrug"][veld]]:
            uit[f"winstbrug.{veld}"].append({"jaren": hier, "tekst": tekst})


def _winstbrug(uit, jaren, kalender):
    for veld in _BRUGPOSTEN:
        uit[f"winstbrug.{veld}"] += kalender.grenzen({
            r["jaar"]: r["winstbrug"]["resultaat"] for r in jaren if "bedrag" in r["winstbrug"][veld] and "bedrag" in r["winstbrug"]["resultaat"]})


def _aandeelhouders(uit, kalender, aandeelhouders, uitkeringen):
    def periode(bron):
        return {"start": bron.get("start"), "datum": bron.get("eind")}

    # Prijs leest een jaar dat de jaarcijfers missen uit het volgende verslag.
    bronnen = {r["jaar"]: r.get("aanvulling", r) for r in aandeelhouders}
    for veld in ("moederwinst", "teller"):
        uit[veld] += kalender.grenzen({jaar: periode(b) for jaar, b in bronnen.items() if "waarde" in (b.get(veld) or {})})
    for veld in ("dividend", "inkoop"):
        uit[veld] += kalender.grenzen({r["jaar"]: periode(r) for r in uitkeringen if "waarde" in (r.get(veld) or {})})
