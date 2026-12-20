"""Omzet min bedrijfslasten waarin de rentelasten zijn opgenomen, exclusief die rente."""

from collections import Counter

from ...xbrl import controleer_bedragen
from ..resultatenrekening import (_IFRS, _LASTEN_IFRS, _NIET_OPERATIONEEL, _OMZET_IFRS, _OPERATIONEEL, _RENTE,
                                  _VOOR_IFRS, NietVanToepassing, Onzeker, _met_bedrag, _presentatieregels,
                                  afgeleid)

_DEELNEMINGEN = _IFRS["deelnemingen"]
_BEDRIJFSKOSTEN = set(_IFRS["bedrijfskosten"])


def _indeling_volgens_ankers(post, ankers):
    """Binnen of buiten het bedrijfsresultaat volgens standaardbegrip of het bredere standaardbegrip, anders None.

    Een eigen post die smaller is dan een standaardbegrip krijgt diens indeling. Ankers aan beide
    kanten laten de indeling open.
    """
    if post in _OPERATIONEEL or post in _NIET_OPERATIONEEL:
        return "binnen" if post in _OPERATIONEEL else "buiten"
    breder = {a for a, b in ankers if b == post}
    kanten = {"binnen" for t in breder if t in _OPERATIONEEL} | {"buiten" for t in breder if t in _NIET_OPERATIONEEL}
    return kanten.pop() if len(kanten) == 1 else None


def _gemengd(post, ankers):
    """De post omvat volgens de verankering standaardbegrippen aan beide kanten van de operationele grens."""
    smaller = {b for a, b in ankers if a == post}
    return bool(smaller & _OPERATIONEEL) and bool(smaller & _NIET_OPERATIONEEL)


def lasten_met_rente(invoer):
    # De afleiding controleert de volledige rekentak vanaf winst vóór belasting.
    feiten, ankers = invoer.feiten, invoer.ankers
    staten = {r.naam: (r.pre, r.berekening) for r in invoer.rollen
              if _RENTE in r.cal.get(_LASTEN_IFRS, {}) and {_LASTEN_IFRS, _RENTE} <= feiten.keys()}
    if not staten:
        return NietVanToepassing()

    # Morningstar Operating Income (20109): alleen omzet en operationele kosten.
    # Deelnemingen en een volledige post met baten buiten de bedrijfsvoering blijven erbuiten.
    if len(staten) != 1:
        return Onzeker("Geen eenduidige rekenstaat voor winst vóór belasting.")
    rol, (presentatie, staat) = next(iter(staten.items()))
    voor = staat.get(_VOOR_IFRS, {})
    baten = [t for t in voor if t != _LASTEN_IFRS]
    if len(baten) != 1 or voor != {baten[0]: 1, _LASTEN_IFRS: -1}:
        return Onzeker("De totale baten en lasten zijn niet afzonderlijk bevestigd.")
    totaal = baten[0]
    inkomsten = staat.get(totaal, {})
    overige = [t for t in inkomsten if t not in (_OMZET_IFRS, _DEELNEMINGEN)]
    if len(overige) != 1 or inkomsten != {_OMZET_IFRS: 1, _DEELNEMINGEN: 1, overige[0]: 1}:
        return Onzeker("De omzet, deelnemingen en overige baten zijn niet eenduidig uitgesplitst.")
    # Alleen de verankering kan de overige baten buiten het bedrijfsresultaat plaatsen.
    if _gemengd(overige[0], ankers):
        return Onzeker(f"De post {overige[0]} omvat volgens de ESEF-verankering baten binnen én buiten "
                       "de bedrijfsvoering. De operationele grens is daardoor onzeker.")
    if _indeling_volgens_ankers(overige[0], ankers) != "buiten":
        return Onzeker(f"De verankering toont niet dat {overige[0]} buiten de bedrijfsvoering valt.")

    lasten = staat.get(_LASTEN_IFRS, {})
    kosten = lasten.keys() - {_RENTE}
    if (_RENTE not in lasten or not kosten or not kosten <= _BEDRIJFSKOSTEN
            or any(w != 1 for w in lasten.values())):
        return Onzeker("De rentelasten zijn niet eenduidig te scheiden van de bedrijfskosten.")
    regels = _met_bedrag(presentatie, _presentatieregels(presentatie, _OMZET_IFRS, _VOOR_IFRS), feiten)
    grens = len(inkomsten)
    if (regels[grens:grens + 1] != [totaal] or regels[-2:] != [_LASTEN_IFRS, _VOOR_IFRS]
            or Counter(regels[:grens]) != inkomsten or Counter(regels[grens + 1:-2]) != lasten
            or len(set(regels)) != len(regels) or staat.keys() & (inkomsten.keys() | lasten.keys())):
        return Onzeker("De presentatie bevestigt de uitsplitsing van de baten en lasten niet.")
    volgorde = [_VOOR_IFRS, totaal, _LASTEN_IFRS, *inkomsten, *lasten]
    if reden := controleer_bedragen(staat, volgorde, invoer.posten, feiten):
        return Onzeker(reden)
    tags = (_OMZET_IFRS, _LASTEN_IFRS, _RENTE, _VOOR_IFRS, _DEELNEMINGEN, overige[0])
    omzet, uitgaven, rente, winst, deelnemingen, overig = (feiten[t][0] for t in tags)
    return afgeleid(invoer, rol, omzet - uitgaven + rente, {
        "status": "afgeleid", "rol": rol, "methode": "omzet_min_lasten_exclusief_rente",
        "posten": {t: str(feiten[t][0]) for t in tags},
        "controle": str(winst + rente - deelnemingen - overig),
    }, "omzet_min_lasten_exclusief_rente", [(tags[0], 1), (tags[1], -1), (tags[2], 1)],
        [(tags[3], 1), (tags[2], 1), (tags[4], -1), (tags[5], -1)])
