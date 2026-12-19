"""Balans van voortgezette activiteiten na afzonderlijke presentatie onder US GAAP."""

import re
from decimal import Decimal

from .xbrl import RESULTAATKOP, TOELICHTING, bereik, controleer_bedragen

OMZET = "us-gaap:DisposalGroupIncludingDiscontinuedOperationRevenue"
RESULTAAT = "us-gaap:IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity"
_ACTIVA = "us-gaap:Assets"
_VLOTTEND = "us-gaap:AssetsCurrent"
_KORT = "us-gaap:LiabilitiesCurrent"
_AF_ACTIVA = "us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperation"
_AF_VLOTTEND = "us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperationCurrent"
_AF_VAST = "us-gaap:DisposalGroupIncludingDiscontinuedOperationAssetsNoncurrent"
_AF_KORT = "us-gaap:LiabilitiesOfDisposalGroupIncludingDiscontinuedOperationCurrent"
_RECHT = "us-gaap:OperatingLeaseRightOfUseAsset"
_MINIMUM = "us-gaap:OperatingLeasesFutureMinimumPaymentsDue"


def afzonderlijk(feiten, staten):
    # De winst uit beëindigde activiteiten moet buiten de voortgezette winst vallen.
    netto = "us-gaap:NetIncomeLoss"
    door = "us-gaap:IncomeLossFromContinuingOperations"
    for rol, (pre, cal) in staten.items():
        if TOELICHTING.search(re.sub("[-_ ]", "", rol)) or cal.get(netto) != {door: 1, RESULTAAT: 1}:
            continue
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items() if not TOELICHTING.search(t)}
        koppen = [t for t in takken if RESULTAATKOP.fullmatch(t)]
        if {netto, door, RESULTAAT} <= bereik(takken, koppen):
            return not controleer_bedragen({netto: cal[netto]}, [netto, door, RESULTAAT], {}, feiten)
    return False


def _groepsbalans(staten):
    kop = "us-gaap:StatementOfFinancialPositionAbstract"
    for rol, (pre, cal) in staten.items():
        if kop not in pre or TOELICHTING.search(re.sub("[-_ ]", "", rol)):
            continue
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items() if not TOELICHTING.search(t)}
        if "parenthetical" in rol.lower() or any(kop == k for tak in pre.values() for k, _, _ in tak):
            continue
        regels = bereik(takken, [kop])
        if {_ACTIVA, _VLOTTEND, _KORT, _AF_VLOTTEND, _AF_VAST, _AF_KORT} <= regels:
            yield {t: cal.get(t, {}) for t in (_ACTIVA, _VLOTTEND, _KORT)}


def splitsing(stand, posten, bewijs):
    """Bewijs op de groepsbalans wat al in beide geconsolideerde totalen zit."""
    if not {_ACTIVA, _KORT, _AF_ACTIVA, _AF_KORT, _AF_VAST, _AF_VLOTTEND} <= posten.keys():
        return
    perioden, staten = bewijs(stand["referentie"])
    feiten = perioden.get((None, stand["datum"], stand["valuta"]), {})
    balansen = list(_groepsbalans(staten))
    if len(balansen) != 1:
        return
    staat, = balansen
    for totaal, deel in ((_ACTIVA, _VLOTTEND), (_ACTIVA, _AF_VAST), (_VLOTTEND, _AF_VLOTTEND), (_KORT, _AF_KORT)):
        if staat[totaal].get(deel) != 1:
            return
    delen = [t for tak in staat.values() for t in tak]
    if len(delen) != len(set(delen)) or {_ACTIVA, _KORT, _AF_ACTIVA}.intersection(delen):
        return
    # Ook het afzonderlijk gerapporteerde totaal moet bij de twee delen passen.
    if controleer_bedragen(staat, [*staat, _AF_ACTIVA, *(t for t in delen if t not in staat)], posten, feiten):
        return
    activa, kort, vlottend, vast = (feiten[t][0] for t in (_AF_ACTIVA, _AF_KORT, _AF_VLOTTEND, _AF_VAST))
    if (activa != vlottend + vast or min(activa, kort, vlottend, vast) < 0 or activa > feiten[_ACTIVA][0] or kort > feiten[_KORT][0]
            or vlottend > feiten[_VLOTTEND][0] or vast > feiten[_ACTIVA][0] - feiten[_VLOTTEND][0]):
        return
    stand["bronposten"].update({t: str(feiten[t][0]) for t in (_AF_ACTIVA, _AF_KORT, _AF_VLOTTEND, _AF_VAST)})
    stand["afgestoten"] = {"activa": str(activa), "kortlopend": str(kort)}


def _leasebreuk(rij, bewijs, samen):
    def waarde(ref, kant, tag):
        perioden, _ = bewijs(ref)
        return perioden.get((None, rij[kant]["datum"], rij["valuta"]), {}).get(tag, (None,))[0]

    if not any(waarde(ref, "eind", _RECHT) and not waarde(ref, "begin", _RECHT) for ref in samen):
        return False
    return any(waarde(ref, "begin", _MINIMUM) for ref in rij["bronnen"]["begin"])


def pas_toe(rij, publicaties, bewijs):
    """Behoud de groepsbedragen. Toets iedere stand aan dezelfde jaaropgave als de teller."""
    bronnen = rij["bronnen"]
    bevestigd = {}
    for kant in ("begin", "eind"):
        stand = rij[kant]
        geldig = publicaties.intersection(bronnen.get(kant, ()))
        kandidaten = [s for s in stand.get("opgaven", ()) if s["referentie"] in geldig and s.get("afgestoten")]
        waarden = {(s["afgestoten"]["activa"], s["afgestoten"]["kortlopend"]) for s in kandidaten}
        rij[kant] = {**stand, "voortgezet": None}
        if len(waarden) != 1:
            continue
        bron = max(kandidaten, key=lambda s: (s["publicatie"], s["referentie"]))
        af = bron["afgestoten"]
        rij[kant]["voortgezet"] = {
            "referentie": bron["referentie"], "afgestoten": af,
            **{k: str(Decimal(stand[k]) - Decimal(af[k])) for k in ("activa", "kortlopend")},
        }
        bevestigd[kant] = {s["referentie"] for s in kandidaten}

    # Historische opgaven mogen bij de jaarvergelijking niet stilzwijgend
    # de integrale groepsbalans combineren met de voortgezette winst.
    for opgave in rij.get("opgaven", ()):
        if opgave["referentie"] in publicaties:
            for kant in ("begin", "eind"):
                deel = rij[kant]["voortgezet"] if opgave["referentie"] in bevestigd.get(kant, ()) else None
                opgave[kant] = {**opgave[kant], "voortgezet": deel}

    ontbreekt = [rij[k]["datum"] for k in ("begin", "eind") if k not in bevestigd]
    if ontbreekt:
        reden = ("Voor " + " en ".join(ontbreekt) + " is de splitsing van activa en kortlopende verplichtingen "
                 "tussen voortgezette en afgestoten activiteiten niet bevestigd.")
    elif not bevestigd["begin"] & bevestigd["eind"]:
        reden = "Geen jaarrekening bevestigt beide kapitaalstanden van de voortgezette activiteiten samen."
    elif _leasebreuk(rij, bewijs, bevestigd["begin"] & bevestigd["eind"]):
        reden = ("Bij aanvang waren er al leaseverplichtingen. Alleen de eindbalans toont gebruiksrechten "
                 "voor operationele leases. Een vergelijkbare openingsbalans ontbreekt.")
    else:
        return
    rij["balansbeperking"] = reden
