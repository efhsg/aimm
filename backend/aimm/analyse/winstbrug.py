"""De winst als stroom: wat er tussen bedrijfsresultaat en groepswinst bij komt en af gaat, per boekjaar.

Elk bedrag is een bijdrage aan de winst: een last telt negatief, een bate positief. Deelnemingen en rente komen uit de publicatie die
bedrijfsresultaat, winstbelasting en groepswinst samen bevestigt; Overig is de berekende rest, zodat de stroom sluit. Zonder zo'n
publicatie blijft het jaar open, zodat een herziening niet als overige post telt.
"""

from decimal import Decimal

from .groei import gemiste_jaren, groepswinstpunt, open_bedrag, resultaatpunt
from .herkomst import formule
from .vaststelling import GERAPPORTEERD, OPGETELD, OPTELSOM, REST, rest as reststatus
from .vergelijking import weken

# Per uitsplitsing: de naam in de berekening en waar haar herkomst staat.
_UITSPLITSINGEN = {"deelnemingen": ("deelnemingen", ["winstposten", "deelnemingen"]), "rente": ("rente", ["winstposten", "rente"])}
_HOOFD = "resultaat", "belasting", "groepswinst"


def winstbrug(jaren, groei, onbereikbaar):
    """Leg per jaar de stroom vast, en per periode waarin haar jaren verschillen."""
    if groei is None:
        return None
    gemist = gemiste_jaren(onbereikbaar)
    for rij in jaren:
        rij["winstbrug"] = _jaar(rij, gemist)
    return {"perioden": {n: _verschillen(jaren[-int(n):]) for n in groei["perioden"]}}


def _jaar(rij, gemist):
    punten = {"resultaat": resultaatpunt(rij, gemist), "belasting": _belasting(rij, gemist), "groepswinst": groepswinstpunt(rij, gemist)}
    # De afronding dient alleen de vergelijking van de groei.
    punten = {veld: {k: v for k, v in punt.items() if k != "afronding"} for veld, punt in punten.items()}
    posten = rij.get("winstposten", {})
    if redenen := dict.fromkeys(p["reden"] for p in (*punten.values(), posten) if "reden" in p):
        open_ = {"reden": " ".join(redenen)}
        return {**punten, **{veld: open_ for veld in (*_UITSPLITSINGEN, "overig", "per_100")},
                "herkomst": {"overig": {**open_, "feiten": []}}}
    if opbouw := rij.get("onderbouwing", {}).get("resultaat", {}).get("opbouw"):
        punten["resultaat"]["opbouw"] = opbouw
    for veld in _UITSPLITSINGEN:
        punten[veld] = _uitsplitsing(posten[veld], posten["valuta"])
    resultaat, belasting, winst = (Decimal(punten[veld]["bedrag"]) for veld in _HOOFD)
    apart = [veld for veld in _UITSPLITSINGEN if "bedrag" in punten[veld]]
    rest = winst - resultaat - belasting - sum(Decimal(punten[veld]["bedrag"]) for veld in apart)
    punten["overig"] = {"bedrag": str(rest), "valuta": posten["valuta"], "opbouw": REST,
                        "status": reststatus(punten["resultaat"]["status"], punten["groepswinst"]["status"])}
    per_100 = {"verlies": True} if min(resultaat, winst) <= 0 else {
        "waarde": str(100 * winst / resultaat), "status": punten["resultaat"]["status"]}
    namen = {veld: _UITSPLITSINGEN[veld] for veld in apart}
    return {**punten, "per_100": per_100, "herkomst": {
        "overig": formule("Groepswinst − bedrijfsresultaat" + "".join(f" − {naam}" for naam, _ in namen.values())
                          + " − winstbelasting, elk als bijdrage aan de winst: een last telt negatief", ("Groepswinst", ["kas", "groepswinst"]),
                          ("Bedrijfsresultaat", ["resultaat"]), *((naam.capitalize(), pad) for naam, pad in namen.values()),
                          ("Winstbelasting", ["winstbelasting", "bedrag"])),
        "per_100": formule("100 × groepswinst / bedrijfsresultaat", ("Groepswinst", ["kas", "groepswinst"]), ("Bedrijfsresultaat", ["resultaat"]))}}


def _belasting(rij, gemist):
    belasting = rij.get("winstbelasting", {})
    if "bedrag" not in belasting:
        return open_bedrag(rij, gemist, belasting.get("reden"))
    return {"bedrag": str(0 - Decimal(belasting["bedrag"])), **{k: belasting[k] for k in ("valuta", "start", "datum")},
            "status": GERAPPORTEERD}


def _uitsplitsing(post, valuta):
    """Een apart bewezen post. `minstens`: ernaast staat een last die ook rente kan zijn."""
    if "reden" in post:
        return {"reden": post["reden"]}
    return {"bedrag": post["bedrag"], "valuta": valuta, **({"status": OPGETELD, "opbouw": OPTELSOM} if len(post["posten"]) > 1 else {"status": GERAPPORTEERD}),
            **{k: post[k] for k in ("soort", "uitleg") if k in post}, **({"minstens": True} if "onbewezen" in post else {})}


def _verschillen(jaren):
    """Waarin de bevestigde jaren van een periode verschillen: de lengte van het boekjaar en hoe het bedrijfsresultaat is vastgesteld."""
    bekend = [rij for rij in jaren if "bedrag" in rij["winstbrug"]["overig"]]
    per = {"weken": lambda punt: str(weken(punt)), "vaststelling": lambda punt: punt["status"]}
    uit = {}
    for naam, kenmerk in per.items():
        groepen = {}
        for rij in bekend:
            groepen.setdefault(kenmerk(rij["winstbrug"]["resultaat"]), []).append(rij["jaar"])
        if len(groepen) > 1:
            uit[naam] = groepen
    return uit
