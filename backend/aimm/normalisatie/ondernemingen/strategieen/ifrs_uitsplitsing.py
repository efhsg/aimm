"""IFRS-uitsplitsing: het bedrijfsresultaat uit de keten van de nettowinst, met een tegenproef vanaf die winst."""

from collections import Counter

from ...xbrl import bereik, controleer_bedragen
from ..groepsstaat import _bedrag
from ..resultatenrekening import (_BELASTINGEN, _BRUTO_IFRS, _CONTRACT, _IFRS, _LASTEN_IFRS, _NETTO, _OMZET_IFRS,
                                  NietVanToepassing, Onzeker, _dubbele_berekening, _met_bedrag, _presentatieregels,
                                  _raakt_buiten, _verankerd)

_FINANCIEEL = _IFRS["financieel_resultaat"]
_TAKS = _IFRS["winstbelasting"]
_BEDRIJFSKOSTEN = set(_IFRS["bedrijfskosten"])


def _gemengde_posten(staat, bedrijf, ankers=()):
    # Toets ook onderliggende rekenregels op financiering, beleggingen en winstbelasting,
    # volgens standaardbegrip of verankering.
    return any(_raakt_buiten(t, ankers) for t in bereik(staat, bedrijf))


def _voor_financiering(staat, ankers):
    # Een subtotaal vóór financiering en belasting kan ook beleggingsbaten
    # omvatten. Scheid die expliciet van het resultaat uit bedrijfsvoering.
    top = staat[_NETTO]
    over = top.keys() - {_FINANCIEEL, _TAKS}
    if len(over) != 1:
        return
    totaal, = over
    if top != {totaal: 1, _FINANCIEEL: 1, _TAKS: -1}:
        return
    delen = staat.get(totaal, {})
    bruto = _BRUTO_IFRS
    omzet = staat.get(bruto, {})
    kostprijs, = _IFRS["kostprijs"]
    if not any(omzet == {o: 1, kostprijs: -1} for o in (_OMZET_IFRS, _CONTRACT)):
        return
    buiten = _IFRS["buiten_bedrijf_functioneel"]
    bedrijf = {bruto: 1, **_IFRS["functionele_lasten"]}
    if delen == bedrijf | buiten and not _gemengde_posten(staat, bedrijf, ankers):
        return bedrijf, {totaal: 1, **{t: -1 for t in buiten}}, next(t for t in omzet if omzet[t] == 1)


def _netto_omzet(staat, ankers, posten):
    # Alleen een gerapporteerd subtotaal dat volgens de rekenrelaties de contractomzet
    # min een afzonderlijke belastingpost is.
    delen = staat[_NETTO]
    netto = [t for t in delen if delen[t] == 1 and len(staat.get(t, {})) == 2
             and staat[t].get(_CONTRACT) == 1
             and any(w == -1 and _verankerd(k, _BELASTINGEN, ankers) for k, w in staat[t].items())]
    if len(netto) != 1:
        return
    omzet, = netto
    tak = staat[omzet]
    belasting = [t for t in tak if t != _CONTRACT]
    accijns = _bedrag(posten, belasting)
    if accijns is None or accijns <= 0:
        return
    # Een eigen kostenpost moet door de taxonomie als operationeel of
    # financieel zijn verankerd. Controleer ook de richting van de som.
    bedrijf = {omzet: 1}
    buiten = dict(_IFRS["buiten_bedrijf_naar_aard"])
    kosten = {t: -1 for t in _BEDRIJFSKOSTEN}
    kosten.update(_IFRS["overige_bedrijfsposten"])
    for t in delen.keys() - buiten.keys() - {omzet}:
        ouders = {h for h, kind in ankers if kind == t}
        tak = staat.get(t, {})
        if t in kosten:
            bedrijf[t] = kosten[t]
        elif ouders & {_LASTEN_IFRS, *_BEDRIJFSKOSTEN} and _FINANCIEEL not in ouders:
            bedrijf[t] = -1
        elif (len(tak) == 2 and sorted(tak.values()) == [-1, 1]
              and all((_FINANCIEEL, k) in ankers for k in tak)):
            # Beide delen zijn smaller dan het financieel resultaat: de post valt erbuiten.
            buiten[t] = -1
        else:
            return
    if delen == bedrijf | buiten and len(bedrijf) > 1 and not _gemengde_posten(staat, bedrijf, ankers):
        return bedrijf, {_NETTO: 1, **{t: -w for t, w in buiten.items()}}, _CONTRACT


def _afleiding(invoer, rol, pre, cal):
    posten, feiten, ankers = invoer.posten, invoer.feiten, invoer.ankers
    indeling = _voor_financiering(cal, ankers) or _netto_omzet(cal, ankers, posten)
    if not indeling:
        return
    bedrijf, controle, begin = indeling
    # Iedere regel in de presentatie moet precies eenmaal in de rekenboom
    # voorkomen. Controleer alle tussenbedragen tot aan de nettowinst.
    volgorde = [_NETTO]
    staat = {}
    for t in volgorde:
        if t in cal:
            if not cal[t].keys().isdisjoint(volgorde):
                return
            staat[t] = cal[t]
            volgorde.extend(cal[t])
    regels = _met_bedrag(pre, _presentatieregels(pre, begin, _NETTO), feiten)
    if (begin not in regels or Counter(regels[regels.index(begin):]) != Counter(volgorde)
            or any(regels.index(k) >= regels.index(t) for t, delen in staat.items() for k in delen)):
        return
    if reden := controleer_bedragen(staat, volgorde, posten, feiten):
        return Onzeker(reden)
    return _dubbele_berekening(invoer, rol, {t: bedrijf[t] for t in regels if t in bedrijf}, controle)


def ifrs_uitsplitsing(invoer):
    # Alleen één winst-en-verliesrekening met de opbouw van de nettowinst, zonder gerapporteerd resultaat.
    staten = [r for r in invoer.rollen if _NETTO in r.cal and _IFRS["resultaatkop"] in r.pre]
    if len(staten) == 1 and not invoer.tags:
        r, = staten
        if beslissing := _afleiding(invoer, r.naam, r.pre, r.cal):
            return beslissing
    return NietVanToepassing(groepsrekening=bool(staten))
