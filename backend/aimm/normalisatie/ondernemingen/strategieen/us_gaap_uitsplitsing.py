"""US-GAAP-uitsplitsing: winst vóór belasting volledig verdeeld over bedrijfskosten en posten erbuiten."""

from collections import Counter

from ...gedeeld import staatkoppen
from ...xbrl import controleer_bedragen
from ..resultatenrekening import (_BRUTO, _GOEDEREN, _GOEDERENKOSTEN, _KOSTEN, _KOSTPRIJS_US, _OMZET_US, _US, _VOOR,
                                  _VOOR_OUD, NietVanToepassing, Onzeker, _dubbele_berekening, _met_bedrag,
                                  _presentatieregels, _raakt_buiten)

_VERKOOP = _US["verkoopkosten"]
_BEDRIJF = set(_US["bedrijfskosten"])
# Per post buiten het bedrijfsresultaat het teken in de winst vóór belasting.
_BUITEN = _US["buiten_bedrijfsresultaat"]
# De rente onder die posten: de afleiding vraagt een afzonderlijke rentepost.
_RENTE_BUITEN = set(_US["rente_buiten_bedrijfsresultaat"])


def _jaarposten(invoer, rol, pre, cal, voor):
    posten, feiten = invoer.posten, invoer.feiten
    # De winst vóór belasting moet volledig zijn verdeeld. Laat geen restpost
    # stilzwijgend meetellen en neem ieder gerapporteerd subtotaal eenmaal.
    delen = cal[voor]
    basis = _BRUTO if _BRUTO in delen else _US["omzetbasis"]
    lasten = _VERKOOP if basis == _BRUTO else _KOSTEN
    if delen.get(basis) != 1 or delen.get(lasten) != -1:
        return
    buiten = {t: w for t, w in _BUITEN.items() if t in delen}
    if not buiten or any(delen[t] != w for t, w in buiten.items()):
        return
    kosten = delen.keys() - buiten.keys() - {basis}
    regels = _presentatieregels(pre, basis, voor)
    if (basis not in regels or voor not in regels or (_KOSTEN in delen and basis == _BRUTO)
            or buiten.keys().isdisjoint(_RENTE_BUITEN)):
        return
    # Alleen standaardbegrippen voor bedrijfskosten, elk afgetrokken.
    if any(t not in _BEDRIJF or delen[t] != -1 for t in kosten):
        return

    # Controleer ook de samenstelling van de brede kostenpost. De groep
    # kan de kostprijs alleen per product uitsplitsen. Het groepstotaal
    # moet zelf in de instantie staan en in de winstberekening sluiten.
    if basis == _BRUTO:
        bruto = cal.get(_BRUTO, {})
        if not any(bruto == {o: 1, k: -1} for o in (*_OMZET_US, _GOEDEREN) for k in (*_KOSTPRIJS_US, _GOEDERENKOSTEN)):
            return
    elif cal.get(_KOSTEN) != _US["opbouw_kosten_en_lasten"]:
        return
    takken = {voor: delen}
    volgorde = [voor, *delen]
    getoond = set(delen)
    for t in (basis, *kosten):
        if t not in cal:
            continue
        tak = cal[t]
        if (not tak.keys().isdisjoint(volgorde) or not tak.keys().isdisjoint(cal)
                or any(_raakt_buiten(k) for k in tak)
                or any(k not in regels or t not in regels or regels.index(k) > regels.index(t) for k in tak)):
            return
        if t != basis:
            getoond.update(tak)
        kostprijs = _US["kostprijs_goederen_en_diensten"]
        if t == _KOSTEN and kostprijs not in feiten and kostprijs not in posten:
            volgorde.extend(tak.keys() - {kostprijs})
        else:
            volgorde.extend(tak)
            takken[t] = tak
    venster = _met_bedrag(pre, regels[regels.index(basis):-1], feiten)
    if Counter(venster) != Counter(getoond):
        return
    if reden := controleer_bedragen(takken, volgorde, posten, feiten):
        return Onzeker(reden)
    return _dubbele_berekening(invoer, rol, {basis: 1, **{t: -1 for t in venster if t in kosten}},
                               {voor: 1, **{t: -w for t, w in buiten.items()}})


def us_gaap_uitsplitsing(invoer):
    # Alleen één winststaat onder een standaardkop; een gerapporteerd resultaat telt alleen per segment.
    staten = [(r, voor) for r in invoer.rollen for voor in (_VOOR, _VOOR_OUD)
              if voor in r.cal and staatkoppen(r.pre, "resultaat")]
    if len(staten) == 1 and (not invoer.tags or invoer.segment):
        (r, voor), = staten
        if beslissing := _jaarposten(invoer, r.naam, r.pre, r.cal, voor):
            return beslissing
    return NietVanToepassing(groepsrekening=bool(staten))
