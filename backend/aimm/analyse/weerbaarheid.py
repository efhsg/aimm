"""Hoeveel keer het resultaat de rente dekt en de kas wat binnen een jaar vervalt, en wat de zwaarste bekende daling nu zou doen.

Normalisatie geeft per boekjaar de rentelast, de kas en de financiële verplichtingen, elk met grenzen of de reden waarom zij open
blijven. Elke conclusie volgt hier, vóór afronding. Alle jaren van de reeks tellen, los van de periode op het scherm.
"""

from decimal import Decimal

from .ontbrekend import INVOER, waarom_open

_MINSTENS, _HOOGSTENS, _ONGEVEER = "minstens", "hoogstens", "ongeveer"
_GEEN = "Er is geen jaarverslag over dit boekjaar verwerkt."


def weerbaarheid(jaren, gegevens):
    """`jaren`: de boekjaren van de reeks met hun bedrijfsresultaat. `gegevens`: de uitkomst van Normalisatie per boekjaar."""
    if not gegevens:
        return None
    per_jaar = {g["jaar"]: g for g in gegevens}
    uit = [_jaar(rij, per_jaar.get(rij["jaar"], {})) for rij in jaren]
    # Bedragen in een andere valuta dan het nieuwste jaar zijn er niet mee te vergelijken.
    telt = [r for r in uit if r.get("valuta") == uit[-1].get("valuta")]
    zonder = {veld: [r["jaar"] for r in uit if r not in telt or "reden" in r[veld]] for veld in ("dekking", "resultaat")}
    return {"jaren": uit, **_ervoor(per_jaar.get(jaren[0]["jaar"] - 1)), "krapste": _krapste(telt), "zonder": zonder, "stel": _stel(telt, uit[-1])}


def _ervoor(gegeven):
    """Alleen de kas van het boekjaar vóór de reeks: het eerste jaar begint met die stand."""
    return {"ervoor": {k: gegeven[k] for k in ("jaar", "eind", "valuta", "verslag", "vergelijkend", "kas") if k in gegeven}} if gegeven else {}


def _jaar(rij, gegeven):
    ontbreekt = {"reden": not rij.get("verslag") and rij.get("reden") or _GEEN}
    rente, kas, kort, totaal = (gegeven.get(k, ontbreekt) for k in ("rente", "kas", "kort", "totaal"))
    per_onderdeel = gegeven.get("per_onderdeel", False)
    resultaat = _resultaat(rij, "eind" in gegeven)
    return {"jaar": rij["jaar"], **{k: gegeven[k] for k in ("eind", "valuta", "verslag", "vergelijkend", "verkoopgroep") if k in gegeven},
            "resultaat": resultaat, "rente": rente, "dekking": _dekking(resultaat, rente, per_onderdeel),
            "kas": kas, "kort": kort, "totaal": totaal, "kasdekking": _kasdekking(kas, kort),
            **({"per_onderdeel": True} if per_onderdeel else {})}


def _resultaat(rij, met_balans):
    if rij.get("resultaat") is None:
        # Is er een balans, dan ontbreekt niet het hele boekjaar maar alleen het resultaat.
        return {"reden": waarom_open(rij, "resultaat", INVOER["resultaat"][0]) if rij.get("verslag") or met_balans else rij.get("reden") or _GEEN,
                **({"zonder_pakket": zonder} if (zonder := rij.get("zonder_pakket", {}).get("resultaat")) else {})}
    keuze = rij.get("onderbouwing", {}).get("resultaat", {})
    return {"waarde": rij["resultaat"], **{k: keuze[k] for k in ("status", "opbouw") if k in keuze},
            "herkomst": rij.get("herkomst", {}).get("resultaat")}


def _dekking(resultaat, rente, per_onderdeel):
    """Resultaat gedeeld door rente, met de grens of benadering die de soort rente meebrengt. Verlies krijgt geen verhouding."""
    if "reden" in resultaat:
        return {k: resultaat[k] for k in ("reden", "zonder_pakket") if k in resultaat}
    bedrag = Decimal(resultaat["waarde"])
    if bedrag < 0:
        return {"verlies": True}
    if "reden" in rente:
        return {k: rente[k] for k in ("reden", "zonder_pakket") if k in rente}
    last = Decimal(rente["waarde"])
    if last <= 0:
        return {"reden": "Het verslag meldt geen rentelast boven nul."}
    keer = bedrag / last
    grens = _HOOGSTENS if rente.get("onbewezen") else {"financieringslasten": _MINSTENS, "betaald": _ONGEVEER}.get(rente["soort"])
    if per_onderdeel and keer != 1:
        # Rente die al in de bedrijfslasten zit, hoort bij beide bedragen en trekt de verhouding naar 1.
        extra = _HOOGSTENS if keer > 1 else _MINSTENS
        if {grens, extra} == {_MINSTENS, _HOOGSTENS}:
            return {"reden": "Een deel van de rente kan in de bedrijfslasten zitten en de gemelde rente is zelf al een grens."}
        grens = grens or extra
    return {"waarde": str(keer), **({"grens": grens} if grens else {})}


def _kasdekking(kas, kort):
    """De laagste en hoogste dekking, en wat vaststaat: een tekort, precies genoeg of meer, een overschot, of geen van alle.
    Een kasmaximum bewijst alleen een tekort en geeft alleen een hoogste dekking."""
    if reden := kas.get("reden") or kort.get("reden"):
        return {"reden": reden}
    maximum = kas.get("grens") == _HOOGSTENS
    bedrag, laag, hoog = Decimal(kas["waarde"]), Decimal(kort["laag"] or 0), kort["hoog"] and Decimal(kort["hoog"])
    if hoog == 0:
        return {"oordeel": "niets"}
    oordeel = ("tekort" if laag > bedrag else "onzeker" if maximum or hoog is None or hoog > bedrag
               else "genoeg" if hoog == bedrag else "overschot")
    if oordeel == "onzeker" and hoog is None and not laag:
        return {"reden": "Van wat binnen een jaar vervalt is geen bedrag of grens bekend."}
    if maximum and not laag:
        return {"reden": "De kas is alleen als maximum bekend, en van wat binnen een jaar vervalt staat geen bedrag vast."}
    return {"oordeel": oordeel, "laag": str(bedrag / hoog) if hoog and not maximum else None, "hoog": str(bedrag / laag) if laag else None}


def _krapste(rijen):
    """Het jaar met de laagste bekende dekking. `soort` zegt of vaststaat dat geen ander bekend jaar lager lag."""
    if verlies := [r["jaar"] for r in rijen if "verlies" in r["dekking"]]:
        return {"jaren": verlies, "soort": "verlies"}
    bekend = [r for r in rijen if "waarde" in r["dekking"]]
    if len(bekend) < 2:
        return None
    laagste = min(bekend, key=lambda r: Decimal(r["dekking"]["waarde"]))
    grenzen = {r["dekking"].get("grens") for r in bekend if r is not laagste}
    eigen = laagste["dekking"].get("grens")
    soort = ("schatting" if _ONGEVEER in {eigen, *grenzen} else "ondergrens" if eigen == _MINSTENS
             else "bovengrens" if _HOOGSTENS in grenzen else "vast")
    return {"jaren": [laagste["jaar"]], "soort": soort}


def _stel(rijen, nu):
    """De grootste procentuele daling van een jaar naar een later jaar, toegepast op het nieuwste resultaat bij de rente van nu."""
    if "waarde" not in nu["dekking"]:
        return {"soort": "nu_verlies" if "verlies" in nu["dekking"] else "nu_open"}
    bekend = [(r["jaar"], Decimal(r["resultaat"]["waarde"])) for r in rijen if "waarde" in r["resultaat"]]
    if verlies := [jaar for jaar, bedrag in bekend if bedrag < 0]:
        return {"soort": "verlies", "jaren": verlies}
    if len(bekend) < 2:
        return {"soort": "te_kort"}
    dalingen = [((van - tot) / van, jaar, later) for i, (jaar, van) in enumerate(bekend) for later, tot in bekend[i + 1:] if van > tot]
    if not dalingen:
        return {"soort": "geen_daling"}
    deel, van, tot = max(dalingen, key=lambda d: d[0])
    resultaat = {"waarde": str(Decimal(nu["resultaat"]["waarde"]) * (1 - deel))}
    return {"soort": "daling", "van": van, "tot": tot, "percentage": str(deel * 100), "resultaat": resultaat,
            "dekking": _dekking(resultaat, nu["rente"], nu.get("per_onderdeel", False))}
