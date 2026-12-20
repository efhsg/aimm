"""Bewijs voor aansluiting van herziene jaarbedragen op eerdere balansen."""

from decimal import Decimal

from .. import koppeltabellen
from ..publicaties import eerder
from ..gedeeld import VOOR_BELASTING as _VOOR, VOOR_BELASTING_OUD as _VOOR_OUD, groepsstaten
from ..lezers.xbrl import US_GAAP, voorvoegsel
from ..xbrl import controleer_bedragen
from . import voortgezet
from .resultatenrekening import _BRUTO, _KOSTEN, _LASTEN, _OVERIG, _ROUTE

_TABEL = koppeltabellen.us_gaap("ondernemingen")["herzieningen"]
_STANDAARD = {US_GAAP}
_PENSIOEN = _TABEL["pensioenlast"]
_DIENSTTIJD = _TABEL["diensttijdkosten"]


def _pensioen(oud, nieuw, feiten, vorige_feiten):
    # De verschuiving tussen beide kostengroepen moet volledig aansluiten
    # op het verschil tussen de totale pensioenlast en de diensttijdkosten.
    if not all(k["status"] == "afgeleid" and set(k["posten"]) == set(_ROUTE) for k in (oud, nieuw)):
        return False
    winst = _TABEL["nettowinst"]
    netto = feiten.get(winst, (None,))[0]
    if netto is None or vorige_feiten.get(winst, (None,))[0] != netto:
        return False
    (totaal, mt), (dienst, md) = (feiten.get(t, (None, None)) for t in (_PENSIOEN, _DIENSTTIJD))
    if totaal is None or dienst is None or abs(totaal - dienst) <= mt + md:
        return False
    verschil = {t: Decimal(nieuw["posten"][t]) - Decimal(oud["posten"][t]) for t in _ROUTE}
    return (verschil[_BRUTO] == verschil[_VOOR] == 0
            and verschil[_LASTEN] == verschil[_OVERIG] == dienst - totaal)


def _kostenstaat(opgave, posten, staten, feiten):
    """Toets een gerapporteerde resultaatketen en de specificatie van overige baten en lasten."""
    bedrijfswinst = _TABEL["bedrijfsresultaat"]
    winst, belasting = _TABEL["nettowinst"], _TABEL["belasting"]
    omzet = opgave["bronposten"].get("omzet", [])
    if len(omzet) != 1 or opgave["bronposten"].get("resultaat") != [bedrijfswinst]:
        return
    if not opgave.get("resultaat") or not opgave.get("omzet"):
        return
    if (feiten.get(bedrijfswinst, (None,))[0] != Decimal(opgave["resultaat"])
            or feiten.get(omzet[0], (None,))[0] != Decimal(opgave["omzet"])):
        return

    groep = groepsstaten(staten)

    def regels(tag):
        # Alleen de detailopbouw van overige baten en lasten mag uit een
        # toelichting komen. De resultaatketen zelf vereist één groepsstaat.
        bron = staten if tag == _OVERIG else groep
        routes = [cal[tag] for _, cal in bron.values() if tag in cal]
        if routes and all(r == routes[0] for r in routes):
            return routes[0]

    voor = [t for t in (_VOOR, _VOOR_OUD) if regels(winst) == {t: 1, belasting: -1}]
    kosten, overig = regels(_KOSTEN), regels(_OVERIG)
    if (len(voor) != 1 or not kosten or not overig or set(kosten.values()) != {1}
            or regels(voor[0]) != {bedrijfswinst: 1, _OVERIG: 1}
            or regels(bedrijfswinst) != {omzet[0]: 1, _KOSTEN: -1}):
        return
    volgorde = [winst, voor[0], belasting, bedrijfswinst, _OVERIG, omzet[0], _KOSTEN, *kosten, *overig]
    if len(set(volgorde)) != len(volgorde) or not set(overig.values()) <= {-1, 1}:
        return
    staat = {t: regels(t) for t in (winst, voor[0], bedrijfswinst, _KOSTEN, _OVERIG)}
    if not any(staat.keys() - {_OVERIG} <= cal.keys() for _, cal in groep.values()):
        return
    if controleer_bedragen(staat, volgorde, posten, feiten):
        return
    return (tuple(feiten[t][0] for t in (winst, voor[0], belasting)),
            {t: feiten[t][0] for t in kosten}, overig)


def _verplaatste_last(oud, nieuw, opgaven, context, versies, nieuwref):
    """Alleen een aantoonbare verschuiving binnen de winststaat laat de balansbasis intact."""
    oudref = oud["referentie"]

    def onderbouwing(ref, rij):
        return _kostenstaat(rij, *opgaven[versies[ref][0], context])

    oud_staat = onderbouwing(oudref, oud)
    # Hetzelfde omzetbedrag kan in de andere indiening een ander begrip
    # hebben. Toets iedere staat met zijn eigen bronposten.
    bron = next((o for o in nieuw["opgaven"] if o["referentie"] == nieuwref
                 and (o["start"], o["datum"], o["valuta"]) == context), None)
    if not bron or any(bron.get(t) != nieuw.get(t) for t in ("omzet", "resultaat")):
        return
    nieuw_staat = onderbouwing(nieuwref, bron)
    if not oud_staat or not nieuw_staat:
        return
    (w1, k1, o1), (w2, k2, o2) = oud_staat, nieuw_staat
    if w1 != w2 or k1.keys() != k2.keys() or Decimal(oud["omzet"]) != Decimal(nieuw["omzet"]):
        return
    gewijzigd = [t for t in k1 if k1[t] != k2[t]]
    if len(gewijzigd) != 1:
        return
    last, = gewijzigd
    verschil = k1[last] - k2[last]
    eerder_feiten, nu = versies[oudref][1], versies[nieuwref][1]
    if (verschil != Decimal(nieuw["resultaat"]) - Decimal(oud["resultaat"])
            or verschil != eerder_feiten[_OVERIG][0] - nu[_OVERIG][0]
            or verschil != eerder_feiten[_KOSTEN][0] - nu[_KOSTEN][0]):
        return
    # Een apart benoemde nieuwe last moet het hele verschil verklaren.
    posten = [t for t, w in o2.items() if w == -1 and t not in o1 and t not in eerder_feiten
              and nu[t][0] == verschil and abs(verschil) > nu[t][1]]
    if len(posten) != 1:
        return

    # Vergelijk ook de resterende posten. Een tussenliggende publicatie
    # kan een andere uitsplitsing geven bij hetzelfde resultaat en slot.
    # Een standaardbegrip moet gelijk blijven. Een extensie heeft per indiening
    # een eigen begrip en telt alleen via haar plaats in deze rekenrelatie.
    # Een nulbedrag of twee extensies met hetzelfde gewicht en bedrag zijn dan
    # niet te onderscheiden; zo'n uitsplitsing bewijst geen ongewijzigde rest.
    def overige(regels, feiten, zonder=None):
        rest = [(t if voorvoegsel(t) in _STANDAARD else "", w, feiten[t][0])
                for t, w in regels.items() if t != zonder]
        eigen = [(w, v) for t, w, v in rest if not t]
        if any(v == 0 for _, v in eigen) or len(set(eigen)) != len(eigen):
            return None
        return sorted(rest, key=str)

    rest = overige(o2, nu, posten[0])
    if rest is None:
        return
    if overige(o1, eerder_feiten) == rest:
        return last, posten[0], verschil
    for tussen in nieuw["opgaven"]:
        ref = tussen["referentie"]
        if (ref not in nieuw["bronnen"]["eind"] or ref not in versies
                or not eerder(versies[oudref][0], versies[ref][0])
                or not eerder(versies[ref][0], versies[nieuwref][0])
                or (tussen["start"], tussen["datum"], tussen["valuta"]) != context
                or tussen.get("omzet") != oud["omzet"] or tussen.get("resultaat") != oud["resultaat"]):
            continue
        staat = onderbouwing(ref, tussen)
        if staat and staat[:2] == oud_staat[:2] and overige(staat[2], versies[ref][1]) == rest:
            return last, posten[0], verschil


def _herziening(rij, opgaven, bewijs, sec_feiten, peildatum, controle):
    bronnen = rij.get("bronnen", {})
    samen = set(bronnen.get("omzet", ())).intersection(bronnen.get("resultaat", ()))
    if not samen or "batenbasis" in rij:
        return
    context = rij["start"], rij["datum"], rij["valuta"]
    versies = {p.referentie: (p, feiten) for (p, sleutel), (_, _, feiten) in opgaven.items()
               if sleutel == context}
    oude = [o for o in rij["opgaven"] if o.get("omzet") is not None
            and (o["start"], o["datum"], o["valuta"]) == context]
    # Een latere herhaling zonder toelichting maakt de verkoop niet ongedaan.
    herzien = False
    afzonderlijk = set()
    for ref in samen:
        pub, feiten = versies[ref]
        afgestoten = feiten.get(voortgezet.OMZET, (None,))[0]
        if not afgestoten:
            continue
        if any(eerder(versies[o["referentie"]][0], pub)
               and Decimal(o["omzet"]) == Decimal(rij["omzet"]) + afgestoten for o in oude):
            herzien = True
        if feiten.get(voortgezet.RESULTAAT, (None,))[0] is not None:
            herzien = True
            if voortgezet.afzonderlijk(feiten, bewijs(ref)[1]):
                afzonderlijk.add(ref)
    if herzien:
        voortgezet.pas_toe(rij, afzonderlijk, bewijs, sec_feiten, peildatum, controle)
        return

    # Alleen een al goedgekeurde volledige balans bij dezelfde omzet kan
    # ook het anders ingedeelde resultaat dragen. De bron van de teller blijft intact.
    keuze = rij["onderbouwing"]["resultaat"]
    conflicten = rij.get("balansconflicten", {})
    if "resultaat" not in conflicten or keuze["referentie"] not in samen:
        return
    pub, feiten = versies[keuze["referentie"]]
    volledig = set(bronnen["omzet"]).intersection(bronnen["begin"], bronnen["eind"])
    for oud in oude:
        ref = oud["referentie"]
        eerder_pub, vorige_feiten = versies[ref]
        if ref not in volledig or not eerder(eerder_pub, pub):
            continue
        if keuze["status"] == "gerapporteerd":
            verplaatst = _verplaatste_last(oud, rij, opgaven, context, versies, keuze["referentie"])
            if verplaatst:
                last, post, bedrag = verplaatst
                keuze["reden"] = (f"Het verschil met {ref} sluit aan op een last die nu buiten het bedrijfsresultaat valt. "
                                  "Omzet, winst vóór belasting en nettowinst bleven gelijk. "
                                  "Daarom blijven beide balansstanden bruikbaar.")
                keuze["herindeling"] = {post: str(bedrag)}
                keuze["van"] = last
                # Alleen publicaties die de hele verschuiving zelf staven
                # kunnen twee herziene jaren met elkaar verbinden.
                keuze["bevestigd_in"] = sorted(
                    r for r in samen if eerder(eerder_pub, versies[r][0])
                    and _verplaatste_last(oud, rij, opgaven, context, versies, r) == verplaatst)
                break
        if _pensioen(oud["onderbouwing"]["resultaat"], keuze, feiten, vorige_feiten):
            keuze["reden"] = (f"Het verschil met {ref} sluit aan op de herindeling van pensioenlasten. "
                              "Omzet, brutowinst, winst vóór belasting en nettowinst bleven gelijk.")
            keuze["herindeling"] = {t: str(feiten[t][0]) for t in (_PENSIOEN, _DIENSTTIJD)}
            break
    else:
        return
    del conflicten["resultaat"]
    if not conflicten:
        del rij["balansconflicten"]


def bevestig_indeling(jaren):
    """Bewaar welke publicaties twee opeenvolgende resultaten op dezelfde grondslag staven."""
    for vorige, huidige in zip(jaren, jaren[1:]):
        if huidige["jaar"] != vorige["jaar"] + 1:
            continue
        links, rechts = (r.get("onderbouwing", {}).get("resultaat", {}) for r in (vorige, huidige))
        if (links.get("van") and links["van"] == rechts.get("van")
                and links["herindeling"].keys() == rechts["herindeling"].keys()):
            samen = sorted(set(links["bevestigd_in"]).intersection(rechts["bevestigd_in"]))
            if samen:
                huidige["zelfde_indeling"] = {"resultaat": {"jaar": vorige["jaar"], "bronnen": samen}}
