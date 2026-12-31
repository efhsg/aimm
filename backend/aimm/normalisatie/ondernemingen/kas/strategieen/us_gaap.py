"""US GAAP (SEC): rente en ontvangen dividend zitten in de operationele kasstroom.

Companyfacts en de bijlagen kennen geen verankering. Alleen standaardbegrippen en de rekenrelaties tellen.
"""

from .... import koppeltabellen
from ....gedeeld import VOOR_BELASTING, VOOR_BELASTING_OUD, groepsstaten, segmentstaat
from ....publicaties import actuele_opgaven
from ....xbrl import controleer_bedragen
from ...kasposten import (AANKOOP, ANDERS, KASSTROOM, ONTVANGEN, ONVERKLAARD, Begrippen, Investeringen, eenduidige_winst,
                          uitsplitsing)

_US, _KAS = koppeltabellen.us_gaap("ondernemingen")["kasposten"], KASSTROOM[False]
_MATERIEEL, _IMMATERIEEL, _BEDRIJFSMIDDELEN = _US["materieel"], _US["immaterieel"], _US["bedrijfsmiddelen"]
_BELEGGINGEN = _US["beleggingen"]
_NETTO, _MINDERHEID = _KAS["nettowinst"], _KAS["minderheid"]
_DEELNEMINGEN = koppeltabellen.us_gaap("ondernemingen")["deelnemingen"]
# De optellingen die van winst vóór belasting rechtstreeks naar de winst van de hele groep lopen.
_SOMMEN = [{voor: 1, _KAS["belasting"]: -1, **deelnemingen} for voor in (VOOR_BELASTING, VOOR_BELASTING_OUD)
           for deelnemingen in ({}, {_DEELNEMINGEN: 1})]
_BEGRIPPEN = Begrippen(frozenset({_MATERIEEL, _IMMATERIEEL, _BEDRIJFSMIDDELEN}), frozenset(_US["overige_aankopen"]),
                       frozenset(_US["ontvangsten"]), _US["overige_investeringen"])


def us_gaap(opgave):
    opgave.namen["leases"] = "Aflossing van financiële leases"
    opgave.neem("leases", _US["leases"])
    # US GAAP verwerkt betaalde rente en operationele leases al in de bedrijfsvoering.
    _in_operationeel(opgave, "rente", "Onder US GAAP valt betaalde rente in de operationele kasstroom.",
                     "rente_in_operationele_kasstroom")
    # ASC 230-10-45-16(b): ontvangen rente en dividend horen bij de operationele kasstroom.
    for veld, naam in ONTVANGEN.items():
        _in_operationeel(opgave, veld, f"Onder US GAAP valt {naam} in de operationele kasstroom (ASC 230-10-45-16).",
                         "ontvangst_in_operationele_kasstroom")
    opgave.neem_eerste("beloning", _US["beloning"])
    _investeringen(opgave)
    if not opgave.voortgezet:
        # De nettowinst betreft de hele groep.
        opgave.vervang_groepswinst = _nettowinst_als_groepswinst


def _in_operationeel(opgave, veld, uitleg, strategie):
    opgave.bedragen[veld] = "0"
    opgave.uitleg[veld] = uitleg
    opgave.herkomst[veld] = {"strategie": strategie}
    opgave.verwerkt.add(veld)


def _investeringen(opgave):
    posten = opgave.posten
    materieel, bruto = _MATERIEEL, {_MATERIEEL, _IMMATERIEEL}
    if _BEDRIJFSMIDDELEN in posten:
        # Dit begrip omvat materiële activa, software en andere immateriële activa.
        bruto.add(_BEDRIJFSMIDDELEN)
        if materieel not in posten:
            materieel = _BEDRIJFSMIDDELEN
    inv = Investeringen(opgave, _BEGRIPPEN, materieel, _IMMATERIEEL, bruto, posten.keys() & bruto)
    zonder_beleggingen = (inv.delen and inv.delen.get(_BELEGGINGEN) == -1 and inv.kandidaten == {materieel}
                          and _bevestigd_in_segmentstaat(opgave, materieel))
    if zonder_beleggingen:
        opgave.uitleg["investeringen"] = ("De toelichting over kapitaaluitgaven per segment bevestigt de aankooppost. "
                                          "Het saldo van beleggingen is niet meegeteld.")

    def soort(tag, gewicht, waarde):
        if zonder_beleggingen and tag == _BELEGGINGEN:
            return ANDERS
        return inv.standaardsoort(tag, gewicht, waarde) or (AANKOOP if tag in inv.kandidaten else ONVERKLAARD)

    inv.deel_in(soort)
    if reden := inv.reden_open():
        if _US["investeringen_beeindigd"] in posten and not opgave.voortgezet:
            opgave.uitleg["investeringen"] = ("De kasstroom betreft de hele groep. Trek de investeringen van beëindigde "
                                              "activiteiten niet afzonderlijk af van dit groepsbedrag.")
        inv.houd_open(reden, not {_MATERIEEL, _BEDRIJFSMIDDELEN}.isdisjoint(inv.aankopen or ()))
    else:
        inv.neem(inv.aankopen)


def _bevestigd_in_segmentstaat(opgave, aankoop):
    # Dezelfde standaardpost voor de groep moet ook de kapitaaluitgaven
    # in de afzonderlijke toelichting dragen. De som is alleen een tegenproef.
    delen = opgave.segmentfeiten(aankoop)
    if not delen or len({lid[0] for lid in delen}) < 2:
        return False
    if any(v is None or v < 0 or (len(lid) > 1 and lid[:1] in delen) for lid, v in delen.items()):
        return False
    totaal = sum(delen.values())
    if totaal <= 0 or opgave.posten[aankoop] != {totaal}:
        return False
    # Een toelichting per segment: de presentatie toont de segmentas.
    for presentatie, _ in opgave.staten.values():
        if segmentstaat(presentatie):
            for kinderen in presentatie.values():
                regels = {t for t, _, _ in kinderen}
                if aankoop in regels and _US["afschrijving"] in regels:
                    return True
    return False


def _nettowinst_als_groepswinst(opties):
    """De nettowinst als groepswinst, of de reden waarom zij die niet kan vervangen; zie `eenduidige_winst`."""
    gemeld = {k: posten[_NETTO] for k, (posten, _, _) in opties.items() if _NETTO in posten}
    sommen = {k: som for k in gemeld if (som := _bevestigde_som(*opties[k]))}
    if gemeld and not sommen:
        return None, "De nettowinst sluit niet aantoonbaar aan op de winststaat en de operationele kasstroom"
    winst, reden = eenduidige_winst(_NETTO, {k: gemeld[k] for k in sommen})
    if reden:
        return None, reden
    # Een latere deelopgave zonder eigen kasstaat kan wel tegenspreken.
    for post, verwacht in ((_NETTO, winst.waarden), (_MINDERHEID, {0})):
        for k in actuele_opgaven([k for k, (posten, _, _) in opties.items() if post in posten]):
            posten, _, feiten = opties[k]
            if (k[1] != winst.periode or posten[post] != verwacht
                    or (post in feiten and {feiten[post][0]} != verwacht)):
                return None, "Een andere opgave bevestigt de groepswinst niet"
    plus = " plus het resultaat uit deelnemingen" if _DEELNEMINGEN in sommen[winst.actueel[0]] else ""
    return winst._replace(uitleg=f"De nettowinst sluit aan op de groepswinst vóór belasting min belasting{plus} en op de "
                                 "operationele kasstroom."), None


def _bevestigde_som(posten, staten, feiten):
    """De optelling waarmee de winststaat bewijst dat NetIncomeLoss de groepswinst is, of None zonder aansluiting op beide groepsstaten."""
    staten = groepsstaten(staten)
    if _NETTO not in posten or (_MINDERHEID in posten and posten[_MINDERHEID] != {0}):
        return None
    if _MINDERHEID in feiten and feiten[_MINDERHEID][0] != 0:
        return None
    # Ook het oudere begrip is alleen passend als elke winststaat zelf rechtstreeks van dat subtotaal
    # via belasting, en zo nodig het resultaat uit deelnemingen, naar nettowinst loopt.
    sommen = [staat[_NETTO] for _, staat in staten.values() if _NETTO in staat]
    if not sommen or sommen[0] not in _SOMMEN or any(som != sommen[0] for som in sommen):
        return None
    som = sommen[0]
    if controleer_bedragen({_NETTO: som}, [_NETTO, *som], posten, feiten):
        return None
    delen, _, _ = uitsplitsing(posten, staten, feiten, _KAS["operationeel"], ()) or ({}, (), {})
    return som if delen.get(_NETTO) == 1 else None
