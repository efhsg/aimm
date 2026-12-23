"""Verdienkracht volgens het opgeslagen model, en de prijs van een notering (`prijs`)."""

from ..boekjaren import MAX_BOEKJAREN
from . import banken, ondernemingen, verzekeraars
from .prijs import prijs as _prijs
from .prijs import verouderd as _prijs_verouderd
from .verwachting import jaarverslag as jaarverslag


ANALYSEVERSIE = 24
# Per model de uitkomsten die vervallen als de reeks geen jaarcijfers geeft.
_UITKOMSTEN = {"onderneming": "operationele marge, ROCE en kas tegenover groepswinst",
               "bank": "kostenratio en rendement op eigen vermogen",
               "verzekeraar": "groepsrendement en de marge op verzekeringsdiensten"}


def verouderd(analyse, reeks):
    return (not analyse or analyse.get("analyseversie") != ANALYSEVERSIE
            or analyse.get("max_boekjaren") != MAX_BOEKJAREN
            or analyse.get("publicatiekeuze") != reeks.get("publicatiekeuze")
            or analyse.get("opgehaald_op") != reeks.get("opgehaald_op"))


def prijs(reeks: dict | None, gegevens: dict) -> dict:
    """Het kasrendement rust op dezelfde kas, met dezelfde voorbehouden, als Verdienkracht."""
    verdienkracht = analyseer(reeks) if reeks and reeks["model"] == "onderneming" else {}
    return _prijs(reeks, gegevens, verdienkracht, ANALYSEVERSIE)


def prijs_verouderd(uitkomst, reeks, gegevens):
    return _prijs_verouderd(uitkomst, reeks, gegevens, ANALYSEVERSIE)


def analyseer(reeks: dict) -> dict:
    # De winst per aandeel, de boekwaarde en de uitkering horen bij Prijs.
    reeks = {k: v for k, v in reeks.items() if k not in ("per_aandeel", "boekwaarde", "uitkering")}
    reeks = {**reeks, "analyseversie": ANALYSEVERSIE, "max_boekjaren": MAX_BOEKJAREN}
    if reeks["reden"]:
        return {**reeks, "berekend": False, "ontbrekend": _UITKOMSTEN.get(reeks["model"])}
    jaren = reeks["jaren"]
    if jaren and "jaar" in jaren[-1]:
        per_jaar = {r["jaar"]: r for r in jaren}
        laatste = jaren[-1]["jaar"]
        uitgesloten = {p["boekjaar"]: f"Boekjaar ontbreekt. {p['verslag']} {p['referentie']}: {p['uitgesloten']}"
                       for p in reeks.get("grondslagbewijs", ()) if p["uitgesloten"]}
        jaren = [per_jaar.get(j, {"jaar": j, "reden": uitgesloten.get(j, "Boekjaar ontbreekt")})
                 for j in range(max(min(per_jaar), laatste + 1 - MAX_BOEKJAREN), laatste + 1)]
        reeks["jaren"] = jaren
    if reeks["model"] == "verzekeraar":
        return verzekeraars.analyseer(reeks)
    if reeks["model"] == "bank":
        return banken.analyseer(reeks)
    if reeks["model"] == "onderneming":
        return ondernemingen.analyseer(reeks)
    return {**reeks, "model": None, "berekend": False, "reden": "Geen passend rekenmodel.", "jaren": []}
