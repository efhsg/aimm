"""Balansposten en de looptijd van verplichtingen."""

from .. import koppeltabellen
from ..gedeeld import groepsstaat
from ..xbrl import bereik, controleer_bedragen, zonder_pakket
from .groepsstaat import _bedrag

_US_BALANS = koppeltabellen.us_gaap("ondernemingen")["balans"]
_IFRS_BALANS = koppeltabellen.ifrs("ondernemingen")["balans"]
_BALANS = {veld: (_US_BALANS[veld], _IFRS_BALANS[veld]) for veld in _IFRS_BALANS}
_KORTLOPEND = koppeltabellen.ifrs("ondernemingen")["kortlopend"]


def _kortlopend(stand, posten, pakket):
    # IFRS 5: de apart gepresenteerde verplichtingen zijn alleen kortlopend
    # als de groepsbalans dat bevestigt. Een expliciete nul volstaat ook.
    kort = _KORTLOPEND["totaal"]
    deel = _KORTLOPEND["zonder_verkoopgroepen"]
    verkoop = _KORTLOPEND["verkoopgroepen"]
    if "activa" not in stand or not {kort, deel}.intersection(posten):
        return
    staten, _, marges = pakket
    if reden := zonder_pakket(staten):
        # Meldt de publicatie nergens een verkoopgroep, dan kan haar balans die niet buiten het gemelde totaal houden.
        if kort not in posten or any(verkoop in tags for tags in marges.values()):
            stand.pop("kortlopend", None)
            stand.update(onvolledig=True, balansreden=reden + ".", zonder_pakket=reden)
        return
    bedragen = marges.get(("", stand["datum"], stand["valuta"]), {})
    feiten = {t: (_bedrag(posten, [t]), m) for t, m in bedragen.items()}
    actief, passief = _KORTLOPEND["activa"], _KORTLOPEND["passiva"]
    eigen, vreemd = _KORTLOPEND["eigen_vermogen"], _KORTLOPEND["verplichtingen"]
    lang = _KORTLOPEND["langlopend"]
    kop = _KORTLOPEND["balanskop"]
    # Alleen de groepsbalans: de standaardkop, de rekenrelaties voor het balanstotaal en geen
    # uitsplitsing per segment of enkelvoudige jaarrekening.
    opties = [(pre, cal) for pre, cal in staten.values()
              if kop in pre and passief in cal and groepsstaat(pre, "balans")]
    if len(opties) != 1:
        return
    pre, cal = opties[0]
    takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
    if kort in posten:
        # Een als totaal getagde post kan in de som zelf exclusief de
        # verkoopgroep zijn. De looptijd van het losse deel is dan onzeker.
        if (posten.get(verkoop) != {0} and any(
                cal.get(t, {}).get(kort) == cal.get(t, {}).get(verkoop) == 1 for t in (passief, vreemd))):
            stand.pop("kortlopend", None)
            stand["onvolledig"] = True
            stand["balansreden"] = ("De balans telt de verplichtingen van onderdelen die te koop staan apart op. "
                                     "Het is onzeker welk deel kortlopend is.")
        return
    delen = {lang: 1, deel: 1, verkoop: 1}
    if cal[passief] == {eigen: 1, **delen}:
        staat = {passief: cal[passief]}
    elif cal[passief] == {eigen: 1, vreemd: 1} and cal.get(vreemd) == delen:
        staat = {passief: cal[passief], vreemd: delen}
    else:
        return
    volgorde = [*staat, eigen, *delen, actief]
    if (not set(volgorde) <= bereik(takken, [kop]) or controleer_bedragen(staat, volgorde, posten, feiten)
            or feiten[actief][0] != feiten[passief][0] or any(feiten[t][0] < 0 for t in delen)):
        return
    groep = _KORTLOPEND["groepskop"]
    if feiten[verkoop][0] and (groep not in bereik(takken, [kop]) or not {deel, verkoop} <= set(takken.get(groep, ()))):
        stand["balansreden"] = ("De balans vermeldt verplichtingen van onderdelen die te koop staan. "
                            "Het is onzeker welk deel kortlopend is.")
        return
    totaal = feiten[deel][0] + feiten[verkoop][0]
    stand["kortlopend"] = str(totaal)
    stand["bronposten"].update({t: str(feiten[t][0]) for t in (deel, verkoop)})
    stand["afgeleid"] = {kort: str(totaal)}
    stand.setdefault("herkomst", {})["kortlopend"] = {
        "strategie": "kortlopend_met_verkoopgroepen", "termen": [[deel, 1], [verkoop, 1]]}
    return {kort: totaal, **{t: feiten[t][0] for t in staat}}


def _balans(stand, posten, ifrs):
    for veld, (us_gaap, ifrs_full) in _BALANS.items():
        tag = ifrs_full if ifrs else us_gaap
        waarde = _bedrag(posten, [tag])
        if tag in posten and (waarde is None or waarde < 0):
            stand["onvolledig"] = True
        if waarde is not None and waarde >= 0:
            stand[veld] = stand["bronposten"][tag] = str(waarde)
            stand.setdefault("herkomst", {})[veld] = {"termen": [[tag, 1]]}
