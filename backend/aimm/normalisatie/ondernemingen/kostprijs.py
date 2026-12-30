"""De kostprijs die bij de gekozen netto-omzet hoort, los van brutowinst en bedrijfsresultaat."""

from ..publicaties import actuele_opgaven
from ..xbrl import bereik, controleer_bedragen
from .bedrijfsresultaat import _invoer
from .resultatenrekening import (_BRUTO, _BRUTO_IFRS, _GOEDEREN, _GOEDERENKOSTEN, _IFRS, _KOSTPRIJS, _OMZETBEGRIPPEN, _US)

# Volgens hun eigen omschrijving de kosten van alle verkochte goederen en geleverde diensten. De andere posten kunnen een deel
# van de activiteiten weglaten en tellen daarom alleen met een sluitende brutowinst.
_VOLLEDIG = {*_IFRS["kostprijs"], _US["kostprijs_volledig"]}
_POSTEN = (*_KOSTPRIJS, _GOEDERENKOSTEN)
# Kosten buiten de kostprijs: staan zij in de opbouw, dan is de post een breder kostentotaal.
_OVERIGE_KOSTEN = {*_US["bedrijfskosten"], *_IFRS["functionele_lasten"]} - {*_POSTEN}

_GEEN = "De publicatie vermeldt geen afzonderlijke kostprijs als XBRL-bedrag"
_MEER = "De publicatie vermeldt meer dan één kostprijs"
_DEEL = ("De publicatie vermeldt wel kosten van verkochte goederen of diensten, maar bewijst niet dat die bij de hele "
         "netto-omzet horen")
_TOTAAL = "De gemelde kosten omvatten ook andere bedrijfskosten en zijn dus geen afzonderlijke kostprijs"
_BOTST = "De gemelde netto-omzet, kostprijs en brutowinst sluiten niet op elkaar aan"
_ANDERE_OMZET = "De laatste publicatie met een kostprijs bevestigt deze netto-omzet niet"


def _gewichten(cal, totaal):
    """Per onderliggende post de gewichten waarmee zij in dit totaal telt."""
    uit = {}

    def loop(post, gewicht, pad):
        for deel, teken in cal.get(post, {}).items():
            if deel not in pad:
                uit.setdefault(deel, set()).add(gewicht * teken)
                loop(deel, gewicht * teken, pad | {deel})

    loop(totaal, 1, {totaal})
    return uit


def _trekt_af(cal, omzet, kost):
    """Of een totaal van de groepsrekening deze kostprijs van deze omzet aftrekt."""
    return any(any(w.get(o) == {1} for o in omzet) and w.get(kost) == {-1} for w in (_gewichten(cal, t) for t in cal))


def _kies(opgave, posten, staten, feiten, ankers, ifrs):
    """(kostprijspost, brutowinstpost of None, reden) binnen één publicatie."""
    omzet = opgave["bronposten"]["omzet"][0]
    bruto = _BRUTO_IFRS if ifrs else _BRUTO
    tags = (_GOEDERENKOSTEN,) if omzet == _GOEDEREN else _KOSTPRIJS
    kosten = [t for t in tags if t in posten]
    if len(kosten) != 1:
        gemeld = any(t in posten for t in _POSTEN)
        return None, None, _MEER if kosten else _DEEL if gemeld else _GEEN
    kost = kosten[0]
    if controleer_bedragen({}, (omzet, kost), posten, feiten):
        return None, None, _BOTST
    if bruto in posten:
        if controleer_bedragen({bruto: {omzet: 1, kost: -1}}, (bruto, omzet, kost), posten, feiten):
            return None, None, _BOTST
        return kost, bruto, None
    if kost not in _VOLLEDIG:
        return None, None, _DEEL
    verschil, resultaat = feiten[omzet][0] - feiten[kost][0], opgave.get("resultaat")
    # Dezelfde omzet kan in de rekenrelaties onder een ander omzetbegrip staan.
    gelijk = {omzet, *(t for t in _OMZETBEGRIPPEN if feiten.get(t, (None,))[0] == feiten[omzet][0])}
    rollen = [r.cal for r in _invoer(posten, feiten, staten, ankers).rollen]
    if (resultaat is not None and verschil == type(verschil)(resultaat)
            or any(_OVERIGE_KOSTEN & bereik(cal, [kost]) for cal in rollen)):
        return None, None, _TOTAAL
    return (kost, None, None) if any(_trekt_af(cal, gelijk, kost) for cal in rollen) else (None, None, _DEEL)


def vul_aan(rij, opgaven, ankers):
    """Leg de kostprijs vast bij de gekozen omzet, met de brutowinst als de publicatie die meldt; anders waarom zij open blijft."""
    if rij.get("omzet") is None:
        if pakketreden := rij.get("zonder_pakket", {}).get("omzet"):
            # Zonder vaststaande omzet blijft ook een gemelde kostprijs open; een ontbrekende post volgt uit de feiten.
            if any(t in posten for posten, _, _ in opgaven.values() for t in _POSTEN):
                rij["zonder_pakket"].update(kostprijs=pakketreden, brutowinst=pakketreden)
            else:
                rij["kostprijs_reden"] = _GEEN + "."
        return
    bronnen, periode = rij["bronnen"], rij.get("perioden", {}).get("omzet", rij)
    context = periode["start"], periode["datum"], periode["valuta"]
    per_bron = {o["referentie"]: o for o in rij["opgaven"] if (o["start"], o["datum"], o["valuta"]) == context}
    gemeld = [(p, sleutel) for (p, sleutel), (posten, _, _) in opgaven.items()
              if sleutel == context and any(t in posten for t in _POSTEN)]
    uitkomst = {}
    for p, sleutel in gemeld:
        posten, staten, feiten = opgaven[p, sleutel]
        opgave = per_bron.get(p.referentie)
        if not opgave or opgave.get("omzet") is None:
            uitkomst[p] = None, None, _ANDERE_OMZET
            continue
        kost, bruto, _ = uitkomst[p] = _kies(opgave, posten, staten, feiten, ankers.get(p, ()), bool(p.verslagperiode))
        for veld, tag in (("kostprijs", kost), ("brutowinst", bruto)):
            if tag:
                opgave[veld] = str(feiten[tag][0])
                opgave["bronposten"][veld] = [tag]
    laatste = [p for p, _ in actuele_opgaven(gemeld)]
    redenen = [uitkomst[p][2] or (None if p.referentie in bronnen["omzet"] else _ANDERE_OMZET) for p in laatste] or [_GEEN]
    waarden = {tuple(per_bron[p.referentie].get(v) for v in ("kostprijs", "brutowinst")) for p in laatste
               if p.referentie in per_bron}
    if reden := next(filter(None, redenen), None) or (_BOTST if len(waarden) != 1 else None):
        rij["kostprijs_reden"] = reden + "."
        niet = {t: [t, 0, {"waarde": str(opgaven[p, context][2][t][0]), "reden": reden, "referentie": p.referentie, "periode": context}]
                for p in laatste for t in _POSTEN
                if opgaven[p, context][2].get(t, (None,))[0] is not None}
        if niet:
            rij.setdefault("herkomst", {})["kostprijs"] = {"niet_gebruikt": list(niet.values()), "reden": reden + "."}
        return
    for veld, waarde in zip(("kostprijs", "brutowinst"), waarden.pop()):
        if waarde is None:
            continue
        bewijs = [o for r, o in per_bron.items() if r in bronnen["omzet"] and o.get(veld) == waarde]
        rij[veld] = waarde
        rij.setdefault("perioden", {})[veld] = periode
        bronnen[veld] = sorted(o["referentie"] for o in bewijs)
        rij["bronposten"][veld] = sorted({t for p in laatste for t in per_bron[p.referentie]["bronposten"][veld]})
        rij.setdefault("herkomst", {})[veld] = {"referentie": laatste[0].referentie}
