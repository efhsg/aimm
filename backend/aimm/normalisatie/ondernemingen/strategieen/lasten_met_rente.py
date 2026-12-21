"""Netto-omzet min de lasten vóór winstbelasting, exclusief de rente en andere lasten buiten het bedrijfsresultaat.

Morningstar Operating Income (20109) sluit beleggingsinkomsten uit. AIMM laat bij deze presentatie
alle baten buiten de netto-omzet weg, ook het resultaat uit deelnemingen. Dan hoeft de samenstelling
van een volledig weggelaten batenpost niet bekend te zijn. De tegenproef vanaf de winst vóór belasting
telt dezelfde lasten terug en verwijdert die baten met hun eigen teken.
"""

from collections import Counter

from ...xbrl import controleer_bedragen
from ..resultatenrekening import NietVanToepassing, Onzeker, _met_bedrag, _presentatieregels, afgeleid


def lasten_met_rente(invoer):
    # De netto-omzet is al eenmaal bepaald (Batenstaat); deze strategie toetst alleen nog de lasten.
    b = invoer.baten
    if b is None:
        return NietVanToepassing()
    if b.opzet:
        return Onzeker(b.opzet)
    r, grondslag, voor, totaal, omzet, overig = b.rol, b.grondslag, b.voor, b.totaal, b.omzet, b.overig
    feiten, staat, presentatie = invoer.feiten, r.berekening, r.pre
    totaal_lasten = grondslag["lasten"]

    # Zonder uitsplitsing van de lasten of zonder rente daarin geldt deze presentatie niet.
    lasten = staat.get(totaal_lasten, {})
    uitgesloten = sorted(lasten.keys() & grondslag["uitgesloten"])
    kosten = lasten.keys() - grondslag["uitgesloten"]
    if not lasten or (not uitgesloten and not kosten - grondslag["kosten"]):
        return NietVanToepassing()
    if b.reden:
        return Onzeker(b.reden + ".")
    if not omzet or b.uitkomst[1] != [omzet]:
        return Onzeker("De uitsplitsing van de totale baten wijst geen netto-omzet aan.")
    if any(w != 1 for w in lasten.values()) or not kosten:
        return Onzeker("De rentelasten zijn niet eenduidig te scheiden van de bedrijfskosten.")
    if vreemd := sorted(kosten - grondslag["kosten"]):
        return Onzeker(f"De lasten bevatten {', '.join(vreemd)}. Dat is geen erkende bedrijfskost; "
                       "een verborgen financieringslast is niet uit te sluiten.")

    # De presentatie toont precies de baten, hun totaal, de lasten, hun totaal en de winst vóór belasting.
    inkomsten = {omzet: 1, **overig} if overig else {}
    regels = _met_bedrag(presentatie, _presentatieregels(presentatie, omzet, voor), feiten)
    # Wat vóór de netto-omzet staat (koppen, assen en leden van de tabel) hoort niet bij de uitsplitsing.
    regels = regels[regels.index(omzet):] if omzet in regels else []
    grens = len(inkomsten)
    if (regels[grens:grens + 1] != [totaal] or regels[-2:] != [totaal_lasten, voor]
            or Counter(regels[:grens]) != Counter(inkomsten) or Counter(regels[grens + 1:-2]) != Counter(lasten)
            or len(set(regels)) != len(regels) or staat.keys() & (inkomsten.keys() | lasten.keys())):
        return Onzeker("De presentatie bevestigt de uitsplitsing van de baten en lasten niet.")
    # De bedragcontrole dekt altijd de uitsplitsing van baten en lasten, ook als het batentotaal zelf de omzet is.
    volgorde = [voor, totaal, totaal_lasten, *staat.get(totaal, {}), *lasten]
    sommen = {t: staat[t] for t in (voor, totaal, totaal_lasten) if t in staat}
    if reden := controleer_bedragen(sommen, volgorde, invoer.posten, feiten):
        return Onzeker(reden)

    berekening = [(omzet, 1), (totaal_lasten, -1), *((t, 1) for t in uitgesloten)]
    tegenproef = [(voor, 1), *((t, 1) for t in uitgesloten), *((t, -int(w)) for t, w in sorted(overig.items()))]
    bedrag, controle = (sum(feiten[t][0] * w for t, w in termen) for termen in (berekening, tegenproef))
    # Beide routes geven binnen de bronprecisie hetzelfde bedrag.
    marge = sum(feiten[t][1] or 0 for t, _ in (*berekening, *tegenproef))
    if abs(bedrag - controle) > marge:
        return Onzeker("De berekening vanuit de netto-omzet en de tegenproef vanuit de winst vóór belasting verschillen.")
    return afgeleid(invoer, r.naam, bedrag, {
        "status": "afgeleid", "rol": r.naam, "methode": "omzet_min_lasten_exclusief_rente",
        "posten": {t: str(feiten[t][0]) for t, _ in (*berekening, *tegenproef)},
        "berekening": [[t, w] for t, w in berekening], "tegenproef": [[t, w] for t, w in tegenproef],
        "buiten": sorted(overig), "uitgesloten": uitgesloten, "controle": str(controle),
    }, "omzet_min_lasten_exclusief_rente", berekening, tegenproef)
