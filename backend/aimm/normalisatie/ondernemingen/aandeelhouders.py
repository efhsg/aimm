"""Welke winst en hoeveel aandelen per boekjaar bij de verwaterde winst per aandeel horen.

Alles komt uit dezelfde publicatie en over dezelfde periode als de winst per aandeel van dat jaar. De teller volgt de bepaling van
de winst voor gewone aandeelhouders bij de boekwaarde (`boekwaarde/opbouw.py`). Staat daar alleen een bovengrens, dan is een
vergoeding op andere instrumenten `onzeker`. Wijst de XBRL op zulke instrumenten, dan is de moederwinst `hoogstens` de teller. Een
aanwijzing is nooit een aftrek: een eigen begrip telt alleen via zijn verankering en niet op naam.
"""

from datetime import date, timedelta
from decimal import Decimal
from functools import partial
from typing import NamedTuple

from .. import koppeltabellen
from ..boekwaarde.opbouw import Verslag, winst
from ..lezers.sec import regels
from ..lezers.xbrl import US_GAAP, beste_feit, samengesteld, valuta
from ..per_aandeel import _feit, _getal, _jaarfeiten

_IFRS, _IFRS_GEDEELD = koppeltabellen.ifrs("ondernemingen"), koppeltabellen.ifrs("gedeeld")
_US, _US_GEDEELD = koppeltabellen.us_gaap("ondernemingen"), koppeltabellen.us_gaap("gedeeld")
_AS, _MOEDERLID = (_IFRS_GEDEELD["boekwaarde"][k] for k in ("as", "aandeelhouderslid"))
AANDELEN = "aandelen"


class _Grondslag(NamedTuple):
    moeder: str
    groep: str
    minderheid: tuple      # winst of stand van minderheden: dan is de groepswinst niet van de moeder alleen
    afgestoten: tuple
    aantal: str
    tellers: tuple         # tabellen voor `winst`, in volgorde van voorkeur
    instrumenten: tuple    # standen van andere eigenvermogensinstrumenten


_ESEF = _Grondslag(
    _IFRS_GEDEELD["winst_aandeelhouders"], _IFRS_GEDEELD["nettowinst"],
    (*(b for b in _IFRS["winstverdeling"] if b != _IFRS_GEDEELD["winst_aandeelhouders"]), _IFRS_GEDEELD["eigen_vermogen"]["minderheid"]),
    (_IFRS["afstoting"]["resultaat"],), _IFRS["aandeelhouders"]["aantal"], (_IFRS_GEDEELD["boekwaarde"],),
    tuple(_IFRS_GEDEELD["boekwaarde"]["andere_instrumenten"]))
_SEC = _Grondslag(
    _US_GEDEELD["nettowinst"], _US_GEDEELD["groepswinst"],
    (_US["kasstroom"]["minderheid"], _US_GEDEELD["eigen_vermogen"]["minderheid"]),
    (_US["voortgezet"]["afgestoten_resultaat"],), _US["aandeelhouders"]["aantal"],
    ({**_US_GEDEELD["boekwaarde"], "winst_gewoon": _US["aandeelhouders"]["winst_gewoon"]}, _US_GEDEELD["boekwaarde"]),
    (*_US_GEDEELD["preferent_kapitaal"], _US_GEDEELD["per_aandeel"]["preferent_uitstaand"]))


class _Publicatie(NamedTuple):
    """De feiten van één publicatie: (begrip, start of '', eind, eenheid, kolom) -> (bedrag, feit-id)."""
    referentie: str
    gepubliceerd: str | None
    bekend_op: str
    eind: str               # het einde van het eigen boekjaar
    feiten: dict
    grondslag: _Grondslag
    andere_uitkering: frozenset = frozenset()


def esef(uitsplitsingen, ankers, bron):
    """Per referentie de feiten zonder uitsplitsing en in de kolommen van het eigen vermogen."""
    andere, uit = _IFRS["aandeelhouders"]["andere_uitkering"], {}
    for pub in {p for per_pub in uitsplitsingen.values() for p in per_pub}:
        opgaven = {}
        for per_pub in uitsplitsingen.values():
            for f in per_pub.get(pub, ()):
                eenheid = f.valuta or (AANDELEN if f.in_aandelen else None)
                if f.begrip and f.periode and eenheid:
                    sleutel = f.begrip, f.periode[0], f.periode[1].isoformat(), eenheid, next(iter(f.uitsplitsing.values()), None)
                    opgaven.setdefault(sleutel, []).append((_getal(f.waarde), f.marge, f.id))
        feiten = {}
        for sleutel, gemeld in opgaven.items():
            if any(w is not None for w, *_ in gemeld):
                waarde, _ = beste_feit([g[:2] for g in gemeld])
                feiten[sleutel] = waarde, next((id for w, _, id in gemeld if w == waarde), None)
        smal = {andere, *(smal for breed, smal in ankers.get(pub, ()) if breed == andere)}
        uit[pub.referentie] = _Publicatie(pub.referentie, pub.gepubliceerd, pub.bekend_op, pub.verslagperiode, feiten, _ESEF, frozenset(smal))
    return uit, partial(_feit, bron)


def sec(feiten, bron):
    """Per dossiernummer van een 10-K de feiten zonder uitsplitsing uit Companyfacts."""
    slot = {}
    for _, _, r in _jaarfeiten(feiten):
        slot[r["accn"]] = max(slot.get(r["accn"], ("", "")), (r["end"], r["filed"]))
    opgaven = {}
    for tag, munt, r in regels(feiten):
        eenheid = AANDELEN if munt == "shares" else valuta(munt)
        if r["accn"] in slot and eenheid:
            sleutel = samengesteld(US_GAAP, tag), r.get("start") or "", r["end"], eenheid, None
            opgaven.setdefault(r["accn"], {}).setdefault(sleutel, set()).add(_getal(r.get("val")))
    return {nummer: _Publicatie(nummer, ingediend, ingediend, eind, {
        k: (next(iter(w)) if len(w) == 1 else None, None) for k, w in opgaven.get(nummer, {}).items()}, _SEC)
        for nummer, (eind, ingediend) in slot.items()}, partial(_feit, bron)


def boekjaren(jaren, winsten, bewijzen):
    """Per boekjaar de winst voor aandeelhouders, de teller van de winst per aandeel, het gemelde aantal en een resultaat uit
    beëindigde activiteiten, of de reden waarom een bedrag openblijft."""
    publicaties, feit = bewijzen
    per_jaar = {w["jaar"]: next((b["feit"] for b in w["bedragen"].values() if b.get("feit")), None) for w in winsten}
    uit = []
    for rij in jaren:
        aandeel = per_jaar.get(rij["jaar"])
        # Zonder winst per aandeel blijft de winst uit de winststaat van het jaar zelf staan.
        kern = next((r for r in (rij.get("kas", {}), rij) if "start" in r), None)
        periode = ((aandeel["start"], aandeel["eind"], aandeel["eenheid"]) if aandeel
                   else (kern["start"], kern["datum"], kern["valuta"]) if kern else None)
        pub = periode and (publicaties.get(aandeel["referentie"]) if aandeel else min(
            (p for p in publicaties.values() if p.eind == periode[1]), key=lambda p: (p.bekend_op, p.referentie), default=None))
        uit.append({"jaar": rij["jaar"], **(_boekjaar(pub, *periode, feit) if pub else {
            "moederwinst": {"reden": "Geen gelezen jaarverslag meldt de winst van de aandeelhouders over dit boekjaar."}})})
    return uit


def _boekjaar(pub, start, eind, munt, feit):
    g = pub.grondslag

    def sleutel(begrip, stroom=True, eenheid=munt, lid=None, dag=eind):
        return begrip, start if stroom else "", dag, eenheid, lid

    def lees(*args, **opties):
        return pub.feiten.get(sleutel(*args, **opties), (None, None))[0]

    def bron(begrip, waarde, stroom=True, eenheid=munt, lid=None, dag=eind):
        _, id = pub.feiten.get(sleutel(begrip, stroom, eenheid, lid, dag), (None, None))
        uit = feit(pub.referentie, pub.gepubliceerd, pub.bekend_op, (start if stroom else "", dag), begrip, waarde, eenheid, id)
        return {**uit, "lid": lid} if lid else uit

    verslag = Verslag(eind, munt, pub.bekend_op, lambda b, jaar=False: sleutel(b, jaar) in pub.feiten,
                      lambda b, jaar=False: lees(b, jaar), None, [], lambda b, w, jaar=False: bron(b, w, jaar), None)
    # Meldt het verslag niets over minderheden, dan is de groepswinst volledig van de moeder.
    moeder = g.groep if not verslag.gemeld(g.moeder, True) and not any(
        lees(b) or lees(b, False) for b in g.minderheid) else g.moeder
    uit = {"start": start, "eind": eind, "valuta": munt}
    if not verslag.gemeld(moeder, True):
        moederwinst = {"reden": "Het jaarverslag meldt de winst van de aandeelhouders van de moedermaatschappij niet als XBRL-bedrag."}
    elif (waarde := verslag.bedrag(moeder, True)) is None:
        moederwinst = {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor de winst van de aandeelhouders."}
    else:
        moederwinst = {"waarde": str(waarde), "feiten": [bron(moeder, waarde)],
                       **({"groepswinst": True} if moeder == g.groep else {})}
    tabel = next((t for t in g.tellers if verslag.gemeld(t["winst_gewoon"], True)), g.tellers[-1])
    uit |= {"moederwinst": moederwinst, "teller": _teller(winst(verslag, tabel, moeder), _aanwijzing(pub, start, eind, munt, lees, bron))}
    if (aantal := lees(g.aantal, eenheid=AANDELEN)):
        uit["aantal"] = {"waarde": str(aantal), "feit": bron(g.aantal, aantal, eenheid=AANDELEN)}
    if begrip := next((b for b in g.afgestoten if lees(b)), None):
        uit["afgestoten"] = bron(begrip, lees(begrip))
    return uit


def _teller(uitkomst, aanwijzing):
    if "waarde" not in uitkomst or not uitkomst.pop("grens", None):
        return {**uitkomst, **({"status": "bewezen"} if "waarde" in uitkomst else {})}
    uitkomst.pop("grens_reden")
    return {**uitkomst, "status": "hoogstens", "aanwijzing": aanwijzing} if aanwijzing else {**uitkomst, "status": "onzeker"}


def _aanwijzing(pub, start, eind, munt, lees, bron):
    """Het feit dat op andere eigenvermogensinstrumenten wijst, of None. Een mutatie tussen onderdelen van het eigen vermogen, zoals
    de toekenning van gratis aandelen, laat het totaal van de moeder gelijk en telt daarom niet."""
    for begrip in sorted(pub.andere_uitkering):
        for lid in (_MOEDERLID, None):
            if waarde := lees(begrip, lid=lid):
                return bron(begrip, waarde, lid=lid)
    dagen = eind, (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    standen = [(b, None, e) for b in pub.grondslag.instrumenten for e in (munt, AANDELEN)]
    if pub.grondslag is _ESEF:
        standen += [(_IFRS_GEDEELD["eigen_vermogen"]["totaal"], lid, munt) for lid in _IFRS["aandeelhouders"]["andere_leden"]]
    for begrip, lid, eenheid in standen:
        for dag in dagen:
            if waarde := lees(begrip, False, eenheid=eenheid, lid=lid, dag=dag):
                return bron(begrip, waarde, False, eenheid=eenheid, lid=lid, dag=dag)
    return None
