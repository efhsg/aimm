"""Brutowinst min bedrijfslasten, met de overige baten en lasten gescheiden vóór winst vóór belasting."""

from collections import Counter

from ...xbrl import controleer_bedragen
from ..resultatenrekening import (_BRUTO, _LASTEN, _OVERIG, _ROUTE, _VOOR, NietVanToepassing, Onzeker,
                                  _met_bedrag, _presentatieregels, _raakt_buiten, afgeleid)


def _uitsplitsing(staat):
    if staat.get(_VOOR) != {_BRUTO: 1, _LASTEN: -1, _OVERIG: 1}:
        return None

    # Volg alleen de drie takken van de resultatenrekening. Een kring of
    # dubbel getelde post laat geen eenduidige toerekening toe.
    groepen = {}
    volgorde = dict.fromkeys((_VOOR, _BRUTO, _LASTEN, _OVERIG))
    for totaal in (_BRUTO, _LASTEN, _OVERIG):
        groep = groepen[totaal] = set()
        resterend = list(staat.get(totaal, ()))
        while resterend:
            tag = resterend.pop()
            if tag in volgorde:
                return None
            volgorde[tag] = None
            groep.add(tag)
            resterend.extend(staat.get(tag, ()))
    return groepen, volgorde


def _indeling(presentatie, groepen, feiten):
    regels = _presentatieregels(presentatie, _BRUTO, _VOOR)
    if _BRUTO not in regels:
        return False
    # Elke tak heeft een eigen venster. Vóór brutowinst controleren we
    # alleen de posten die de rekenstaat aan brutowinst toerekent.
    grens = regels.index(_BRUTO)
    bruto = Counter(regels[:grens])
    if any(bruto[t] != 1 for t in groepen[_BRUTO]):
        return False
    regels = regels[grens:]
    if [t for t in regels if t in _ROUTE] != [_BRUTO, _LASTEN, _OVERIG, _VOOR]:
        return False
    for begin, totaal in ((_BRUTO, _LASTEN), (_LASTEN, _OVERIG)):
        tussen = regels[regels.index(begin) + 1:regels.index(totaal)]
        if Counter(_met_bedrag(presentatie, tussen, feiten)) != Counter(groepen[totaal]):
            return False
    return regels.index(_VOOR) == regels.index(_OVERIG) + 1


def gescheiden_lasten(invoer):
    # De afleiding controleert de volledige rekentak vanaf winst vóór belasting.
    staten = {r.naam: (r.pre, r.berekening) for r in invoer.rollen if _BRUTO in r.cal.get(_VOOR, {})}
    if not staten or not invoer.aanwezig.issuperset(_ROUTE):
        return NietVanToepassing()
    posten, feiten = invoer.posten, invoer.feiten
    if len(staten) != 1:
        return Onzeker("Geen eenduidige rekenstaat voor winst vóór belasting.")
    rol, (presentatie, staat) = next(iter(staten.items()))
    if not presentatie:
        return Onzeker("Een bruikbare XBRL-presentatie bij de rekenstaat ontbreekt.")
    uitsplitsing = _uitsplitsing(staat)
    if uitsplitsing is None:
        return Onzeker("De rekenstaat verdeelt de posten niet eenduidig over de resultatenrekening.")
    groepen, volgorde = uitsplitsing
    for tag in sorted(groepen[_LASTEN] | groepen[_BRUTO]):
        if _raakt_buiten(tag):
            return Onzeker(f"De operationele indeling is onzeker door de post {tag}.")
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return Onzeker(reden)
    if not _indeling(presentatie, groepen, feiten):
        return Onzeker("De presentatie bevestigt de volledige uitsplitsing van de rekenstaat niet.")
    waarden = {t: feiten[t][0] for t in _ROUTE}
    teken = staat[_VOOR][_OVERIG]
    return afgeleid(invoer, rol, waarden[_BRUTO] - waarden[_LASTEN], {
        "status": "afgeleid", "rol": rol, "posten": {t: str(waarden[t]) for t in _ROUTE},
        "controle": str(waarden[_VOOR] - waarden[_OVERIG] * teken),
    }, "brutowinst_min_bedrijfslasten", [(_BRUTO, 1), (_LASTEN, -1)], [(_VOOR, 1), (_OVERIG, -int(teken))])
