"""De jaargrenzen die alleen een onderneming kent, bij omzet, bedrijfsresultaat, winst en kas."""

from .jaargrenzen import boekjaargrenzen, breukgrenzen, maatgrenzen, per_tekst
from .vaststelling import GERAPPORTEERD, VOLGENS_AIMM
from .vergelijking import jaren_tekst

# De plaats in de jaarrij van elke reeks uit Groei.
_GROEI = {"omzet": "omzet", "resultaat": "resultaat", "groepswinst": "kas.groepswinst", "per_aandeel": "per_aandeel"}
# De posten van de winstbrug naast bedrijfsresultaat en groepswinst; die gaan over het boekjaar van het bedrijfsresultaat.
_BRUGPOSTEN = "deelnemingen", "rente", "belasting", "overig"


def ondernemingsgrenzen(uit, analyse, reeks, n, omzetbreuken):
    jaren = {r["jaar"] for r in reeks}
    uit["omzet"] += breukgrenzen([b for b in omzetbreuken if {b["van"], b["tot"]} <= jaren])
    uit["omzet"] += per_tekst({r["jaar"]: r.get("voorbehoud") for r in reeks if r.get("omzet") is not None})
    uit["kostprijs_per_100"] += maatgrenzen(reeks, lambda r: r["kostprijs_per_100"])
    # De operationele marge staat ook buiten de ontleding van het rendement.
    uit["marge"] = uit["kapitaal.marge"]
    # Alleen het rendement rust op een balans waarin deelnemingen kunnen zitten.
    if voorbehoud := analyse["kerncijfers"]["perioden"][n]["rendement"].get("voorbehoud"):
        uit["kapitaal.rendement"].append(voorbehoud)
    _kas(uit, analyse, reeks, n)
    _winst(uit, analyse, n)
    _vaststelling(uit, reeks)
    _winstbrug(uit, reeks)
    _aandeelhouders(uit, analyse, jaren)


def _kas(uit, analyse, reeks, n):
    for veld in {veld for r in reeks for veld in _kasbedragen(r["kas"])}:
        # De groepswinst kan uit een ander verslag komen dan de kasstroom.
        uit[f"kas.{veld}"] += boekjaargrenzen({
            r["jaar"]: (veld == "groepswinst" and kas.get("winstbron")) or kas
            for r in reeks if veld in _kasbedragen(kas := r["kas"])})
    buiten = analyse["winstkwaliteit"]["perioden"][n]["uitgesloten"]
    uit["kas.vrij"] += per_tekst({r["jaar"]: buiten.get(str(r["jaar"])) for r in reeks if "vrij" in _kasbedragen(r["kas"])},
                                 lambda jaren, reden: f"{jaren_tekst(jaren)} {'tellen' if len(jaren) > 1 else 'telt'} niet mee in de som: {reden}")


def _kasbedragen(kas):
    return {**kas.get("grenzen", {}), **kas.get("bedragen", {})}


def _winst(uit, analyse, n):
    """Wat Groei vastlegt over de vergelijking met het beginjaar."""
    groei = analyse["groei"]["perioden"][n]
    for veld, reeks in groei.get("reeksen", {}).items():
        punten, van = {p["jaar"]: p for p in reeks["punten"]}, groei["van"]
        if veld == "per_aandeel":
            uit[_GROEI[veld]] += boekjaargrenzen({jaar: p for jaar, p in punten.items() if "bedrag" in p})
        for grens in per_tekst({jaar: p.get("onvergelijkbaar") for jaar, p in punten.items()},
                               lambda jaren, reden: f"Niet te vergelijken met {van}: {jaren_tekst(jaren)}. {reden}"):
            uit[_GROEI[veld]].append({**grens, "jaren": [van, *grens["jaren"]]})
        uit[_GROEI[veld]] += per_tekst({jaar: " ".join(p.get("basis_onzeker", ())) for jaar, p in punten.items()})


def _vaststelling(uit, reeks):
    """Een gerapporteerd en een afgeleid bedrijfsresultaat kunnen andere baten en lasten omvatten; dat werkt door in wat erop rust."""
    per = {status: [r["jaar"] for r in reeks if r.get("resultaat") is not None and r.get("onderbouwing", {}).get("resultaat", {}).get("status") == status]
           for status in (GERAPPORTEERD, VOLGENS_AIMM)}
    if not all(per.values()):
        return
    delen = " en ".join(f"{status} in {jaren_tekst(jaren)}" for status, jaren in per.items())
    tekst = f"Beperkt vergelijkbaar: het bedrijfsresultaat is {delen}. Andere baten en lasten kunnen meetellen."
    uit["resultaat"].append({"jaren": sorted(sum(per.values(), [])), "tekst": tekst})
    for veld, sleutel in (("overig", "bedrag"), ("per_100", "waarde")):
        if geraakt := [r["jaar"] for r in reeks if sleutel in r["winstbrug"][veld]]:
            uit[f"winstbrug.{veld}"].append({"jaren": geraakt, "tekst": tekst})


def _winstbrug(uit, reeks):
    for veld in _BRUGPOSTEN:
        uit[f"winstbrug.{veld}"] += boekjaargrenzen({
            r["jaar"]: r["winstbrug"]["resultaat"] for r in reeks if "bedrag" in r["winstbrug"][veld] and "bedrag" in r["winstbrug"]["resultaat"]})


def _aandeelhouders(uit, analyse, jaren):
    for veld in ("moederwinst", "teller"):
        uit[veld] += boekjaargrenzen({
            int(jaar): {"start": bron.get("start"), "datum": bron.get("eind")} for jaar, bron in analyse["kapitaalallocatie"]["boekjaren"].items()
            if int(jaar) in jaren and "waarde" in bron.get(veld, {})})
