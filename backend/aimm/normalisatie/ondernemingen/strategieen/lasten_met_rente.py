"""Netto-omzet min de lasten vóór winstbelasting, exclusief de rente en andere lasten buiten het bedrijfsresultaat.

Morningstar Operating Income (20109) sluit beleggingsinkomsten uit. AIMM laat bij deze presentatie
alle baten buiten de netto-omzet weg, ook het resultaat uit deelnemingen. Dan hoeft de samenstelling
van een volledig weggelaten batenpost niet bekend te zijn. De tegenproef vanaf de winst vóór belasting
telt dezelfde lasten terug en verwijdert die baten met hun eigen teken.
"""

from collections import Counter

from ...xbrl import controleer_bedragen
from ..resultatenrekening import (_LASTEN_MET_RENTE, _OMZETBEGRIPPEN, NietVanToepassing, Onzeker, _met_bedrag,
                                  _presentatieregels, afgeleid, buiten_omzet, omzet_via_eigen_leden)


def _kandidaten(invoer):
    """Elke winst vóór belasting in de groepsrekening waarvan het lastentotaal rente of een andere uitgesloten last bevat."""
    for r in invoer.rollen:
        for grondslag in _LASTEN_MET_RENTE:
            lasten = grondslag["lasten"]
            for voor in grondslag["voor_belasting"]:
                if (lasten in r.cal.get(voor, {})
                        and not grondslag["uitgesloten"].isdisjoint(r.berekening.get(lasten, {}))):
                    yield r, grondslag, voor


def _baten(invoer, staat, totaal):
    """De netto-omzet en de overige baten met hun gewicht, of de reden waarom de omzet niet volledig vaststaat."""
    if totaal in _OMZETBEGRIPPEN and totaal not in staat:
        return totaal, {}, None
    delen = staat.get(totaal, {})
    omzet = [t for t in delen if t in _OMZETBEGRIPPEN]
    if len(omzet) != 1 or delen[omzet[0]] != 1:
        return None, {}, "De netto-omzet is niet eenduidig uitgesplitst uit de totale baten."
    omzet, = omzet
    overig = {t: w for t, w in delen.items() if t != omzet}
    # Een eigen post die volgens de verankering bij de omzet hoort, maakt de netto-omzet onvolledig.
    for t in sorted(overig):
        if any((o, t) in invoer.ankers for o in _OMZETBEGRIPPEN):
            return None, {}, f"De post {t} hoort volgens de ESEF-verankering bij de omzet. De netto-omzet is onvolledig."
        # Een tweede standaardpost die omzet kan zijn: dan staat niet vast dat de omzet de bedrijfsomzet dekt.
        if not buiten_omzet(t):
            return None, {}, (f"De baten bevatten naast {omzet} ook {t}. Of {omzet} de volledige "
                              "bedrijfsomzet dekt, is onzeker.")
    return omzet, overig, None


def lasten_met_rente(invoer):
    kandidaten = list(_kandidaten(invoer))
    if not kandidaten:
        return NietVanToepassing()
    if len(kandidaten) != 1:
        return Onzeker("Geen eenduidige rekenstaat voor winst vóór belasting.")
    (r, grondslag, voor), = kandidaten
    feiten, staat, presentatie = invoer.feiten, r.berekening, r.pre
    totaal_lasten = grondslag["lasten"]
    delen = staat[voor]
    baten = [t for t in delen if t != totaal_lasten]
    if len(baten) != 1 or delen != {baten[0]: 1, totaal_lasten: -1}:
        return Onzeker("De totale baten en lasten zijn niet afzonderlijk bevestigd.")
    totaal, = baten
    omzet, overig, reden = _baten(invoer, staat, totaal)
    if reden:
        return Onzeker(reden)
    if reden := omzet_via_eigen_leden(invoer.staten, [omzet]):
        return Onzeker(reden + ".")

    lasten = staat[totaal_lasten]
    uitgesloten = sorted(lasten.keys() & grondslag["uitgesloten"])
    kosten = lasten.keys() - grondslag["uitgesloten"]
    if any(w != 1 for w in lasten.values()) or not kosten:
        return Onzeker("De rentelasten zijn niet eenduidig te scheiden van de bedrijfskosten.")
    if vreemd := sorted(kosten - grondslag["kosten"]):
        return Onzeker(f"De lasten bevatten {', '.join(vreemd)}. Dat is geen erkende bedrijfskost; "
                       "een verborgen financieringslast is niet uit te sluiten.")

    # De presentatie toont precies de baten, hun totaal, de lasten, hun totaal en de winst vóór belasting.
    inkomsten = {omzet: 1, **overig} if overig else {}
    regels = _met_bedrag(presentatie, _presentatieregels(presentatie, omzet, voor), feiten)
    grens = len(inkomsten)
    if (regels[grens:grens + 1] != [totaal] or regels[-2:] != [totaal_lasten, voor]
            or Counter(regels[:grens]) != Counter(inkomsten) or Counter(regels[grens + 1:-2]) != Counter(lasten)
            or len(set(regels)) != len(regels) or staat.keys() & (inkomsten.keys() | lasten.keys())):
        return Onzeker("De presentatie bevestigt de uitsplitsing van de baten en lasten niet.")
    volgorde = [voor, totaal, totaal_lasten, *inkomsten, *lasten]
    if reden := controleer_bedragen(staat, volgorde, invoer.posten, feiten):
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
    }, "omzet_min_lasten_exclusief_rente", berekening, tegenproef, omzet={omzet})
