"""Wat het bedrijf uitkeerde, tegenover de beurswaarde en tegenover zijn kas na leases en rente.

Dividend en inkoop komen per boekjaar uit Normalisatie. Elk is een bedrag, een bovengrens of open; een betaling is nooit negatief.
Een grens op de uitkering geldt in dezelfde richting voor het rendement en het aandeel van de kas, en omgekeerd voor kas min
uitkering. Een uitkomst waarvan de grenzen elkaar tegenwerken blijft open. Rust het dividend op een aanname over de beginschuld, dan staat
bij een tekort wat er zonder die aanname van overblijft. Rekent met onafgeronde bedragen.
"""

from decimal import Decimal

from .jaargrenzen import bij_bedrag
from .kasstroom import _som
from .kasvoorbehoud import kasbedrag
from .nietzinvol import niet_zinvol
from .notatie import jarenreeks

_MINSTENS, _HOOGSTENS = "minstens", "hoogstens"
_SOORTEN = ("dividend", "inkoop")
_GEEN = {"reden": "Er is geen jaarverslag met kasstromen over dit boekjaar verwerkt."}


def uitkering(verdienkracht, uitkeringen, jaren, noemer, grenzen):
    """`uitkeringen`: dividend en inkoop per boekjaar. `jaren`: hoeveel boekjaren tellen. `noemer`: valuta -> de beurswaarde op de
    rekendag van het kasrendement, met de dag, de koersen en zo nodig waarom zij een schatting is, of de reden waarom zij open is.
    `grenzen`: de jaargrenzen bij de bedragen van Verdienkracht."""
    if not verdienkracht.get("kerncijfers"):
        return {"reden": verdienkracht.get("reden") or "Er zijn geen bruikbare jaarcijfers met dividend en inkoop."}
    per_jaar = {u["jaar"]: u for u in uitkeringen}
    rijen = [(r, _jaar(r, per_jaar.get(r["jaar"], {}), grenzen)) for r in verdienkracht["jaren"][-jaren:]]
    uit = [u for _, u in rijen]
    return {"jaren": uit, "rendement": _rendement(uit[-1], noemer), "periode": _periode(rijen),
            "groter": [u["jaar"] for u in uit if u["verschil"].get("bewijst") == "tekort"]}


def _jaar(rij, uitkering_, grenzen):
    delen = {soort: {**uitkering_.get(soort, _GEEN), **bij_bedrag(grenzen, soort, rij["jaar"])} for soort in _SOORTEN}
    kas, som = _kas(rij), _uitgekeerd(delen)
    telt = _telt(delen, som, kas)
    # Zonder valuta van de uitkering is er ook geen bedrag.
    return {"jaar": rij["jaar"], **{k: uitkering_[k] for k in ("eind", "valuta") if k in uitkering_}, **delen, "som": som, "kas": kas,
            "telt": telt, "verschil": _bij_aanname(_verschil(kas, som, [{**delen, "som": som}[veld] for veld in telt]), delen["dividend"]), "van_de_kas": _aandeel(som, kas, [rij["jaar"]])}


def _kas(rij):
    """Kas na leases en rente van één boekjaar, zoals Verdienkracht haar toont."""
    kas = rij.get("kas", {})
    if "vrij" in kas.get("bedragen", {}):
        return {"waarde": kas["bedragen"]["vrij"], "valuta": kas["valuta"], "kasmaat": kas["kasmaat"]}
    if grens := kas.get("grenzen", {}).get("vrij"):
        return {"waarde": grens["bedrag"], "grens": _HOOGSTENS, "grens_reden": grens["reden"], "valuta": kas["valuta"], "kasmaat": kas["kasmaat"]}
    return {"reden": kas.get("reden") or kas.get("herkomst", {}).get("vrij", {}).get("reden") or rij.get("reden") or "De kas na leases en rente ontbreekt."}


def _bereik(delen):
    """Tussen welke bedragen de uitkering ligt: het laagste is None zonder bekend bedrag, het hoogste als een deel open is."""
    vast = [Decimal(d["waarde"]) for d in delen.values() if "waarde" in d and "grens" not in d]
    laag = sum(vast) if vast else None
    hoog = sum(Decimal(d["waarde"]) for d in delen.values()) if all("waarde" in d for d in delen.values()) else None
    return laag, hoog


def _uitgekeerd(delen):
    laag, hoog = _bereik(delen)
    if hoog is not None:
        return _met_grens(hoog, laag != hoog and _HOOGSTENS)
    if laag is not None:
        # Een betaling is nooit negatief; ook een bekende nul geeft dus een minimum. Een bovengrens alleen niet.
        return _met_grens(laag, _MINSTENS)
    return {"reden": " ".join(f"{soort.capitalize()} open: {d['reden']}" for soort, d in delen.items() if "reden" in d)}


def _telt(delen, som, kas):
    """Welke bedragen van de kas afgaan: de som, of dividend en inkoop apart als alleen telt wat van beide vaststaat. Dat is zo als een
    deel open is en als ook de kas een bovengrens is."""
    if all("waarde" in d for d in delen.values()) and not ("grens" in kas and "grens" in som):
        return ["som"]
    return [soort for soort, d in delen.items() if "waarde" in d and "grens" not in d]


def _verschil(kas, som, telt):
    """Kas min uitkering, of de grens die vaststaat, en in `bewijst` of dat een overschot of een tekort is. Zonder `bewijst` staat
    geen van beide vast: een bovengrens boven nul bewijst geen overschot en een ondergrens onder nul geen tekort."""
    if reden := kas.get("reden") or som.get("reden"):
        return {"reden": reden}
    if not telt:
        return {"reden": "Van zowel de kas als de uitkering staat alleen een bovengrens vast. Het verschil kan dan hoger of lager zijn."}
    # Is de kas hoogstens dit bedrag en de uitkering minstens wat vaststaat, dan begrenst dat het verschil naar boven.
    return _met_bewijs(Decimal(kas["waarde"]) - sum(Decimal(d["waarde"]) for d in telt),
                       _HOOGSTENS if "grens" in kas else {_MINSTENS: _HOOGSTENS, _HOOGSTENS: _MINSTENS}.get(som.get("grens")))


def _bij_aanname(verschil, dividend):
    """Bij een tekort in `zonder_aanname` het verschil als de hele beginschuld aan dividend naar de minderheid ging, hooguit het betaalde
    bedrag. Een overschot wordt dan alleen groter."""
    schuld = dividend.get("aanname", {}).get("beginschuld")
    if not schuld or verschil.get("bewijst") != "tekort":
        return verschil
    return {**verschil, "zonder_aanname": str(Decimal(verschil["waarde"]) + min(Decimal(schuld), Decimal(dividend["waarde"])))}


def _met_bewijs(waarde, grens):
    bewijst = "overschot" if waarde > 0 and grens != _HOOGSTENS else "tekort" if waarde < 0 and grens != _MINSTENS else None
    return {**_met_grens(waarde, grens), **({"bewijst": bewijst} if bewijst else {})}


def _aandeel(som, kas, jaren):
    """De uitkering als percentage van de kas, alleen als vaststaat dat de kas positief is."""
    if reden := kas.get("reden") or som.get("reden"):
        return {"reden": reden}
    noemer = Decimal(kas["waarde"])
    if noemer <= 0:
        return niet_zinvol("Een percentage", f"De kas na leases en rente over {jarenreeks(jaren)}", kasbedrag(kas))
    if "grens" in kas:
        return {"reden": "Van de kas staat alleen een bovengrens vast. Dat zij positief is, is niet bewezen; een percentage blijft daarom open."}
    return _met_grens(Decimal(som["waarde"]) / noemer * 100, som.get("grens"))


def _periode(rijen):
    """De uitkering tegenover de kas over de boekjaren met een bedrag of grens voor beide.

    Hebben minstens twee jaren een kasbedrag, dan staan jaren met alleen een bovengrens voor de kas apart, zoals bij Verdienkracht."""
    mee, uitgesloten = [], {}
    for rij, u in reversed(rijen):
        reden = u["kas"].get("reden") or u["som"].get("reden")
        if not reden and mee:
            anker = mee[0][0]["kas"]
            if rij["kas"]["valuta"] != anker["valuta"]:
                reden = f"Andere valuta dan {anker['valuta']}."
            elif rij["kas"]["basis"] != anker["basis"]:
                reden = "De kas betreft andere activiteiten dan in het recentste jaar."
        if reden:
            uitgesloten[str(u["jaar"])] = reden
        else:
            mee.append((rij, u))
    vast = [p for p in mee if "grens" not in p[1]["kas"]]
    apart = [u["jaar"] for _, u in mee if "grens" in u["kas"]] if len(vast) >= 2 else []
    mee = vast if len(vast) >= 2 else mee
    uit = {"jaren": sorted(u["jaar"] for _, u in mee), "apart": sorted(apart), "uitgesloten": uitgesloten}
    if len(mee) < 2:
        return {**uit, "reden": "Een verhouding over de periode vraagt minstens twee boekjaren met kas en uitkering."}
    totalen, maat = _som([rij for rij, _ in mee])
    kas = {"waarde": totalen["vrij"], "kasmaat": maat, "valuta": mee[0][1]["kas"]["valuta"], **({"grens": _HOOGSTENS} if "grens" in maat else {})}
    grenzen = {u["som"].get("grens") for _, u in mee} - {None}
    som = ({"reden": "In sommige jaren staat alleen een ondergrens van de uitkering vast en in andere alleen een bovengrens."} if len(grenzen) > 1
           else _met_grens(sum(Decimal(u["som"]["waarde"]) for _, u in mee), next(iter(grenzen), None)))
    return {**uit, "kas": kas, "som": som, **_aandeel(som, kas, uit["jaren"])}


def _rendement(jaar, noemer):
    """Dividend, inkoop en hun som als percentage van de beurswaarde. Blijft een deel open, dan blijft het andere staan."""
    if "valuta" not in jaar:
        return {"reden": jaar["som"]["reden"]}
    dag = noemer(jaar["valuta"])
    if "reden" in dag:
        return dag
    beurswaarde = Decimal(dag["beurswaarde"]) * Decimal(dag["wisselkoers"] or 1)

    def deel(bedrag):
        return _met_grens(Decimal(bedrag["waarde"]) / beurswaarde * 100, bedrag.get("grens")) if "waarde" in bedrag else {"reden": bedrag["reden"]}

    som = deel(jaar["som"])
    return {**dag, **{soort: deel(jaar[soort]) for soort in _SOORTEN}, **som}


def _met_grens(waarde, grens):
    return {"waarde": str(waarde), **({"grens": grens} if grens else {})}
