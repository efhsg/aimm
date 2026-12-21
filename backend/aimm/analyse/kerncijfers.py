"""Vergelijkingspunten per gekozen periode: vorig jaar, gemiddelde, index en ontleding van het rendement."""

from decimal import Decimal

from .ontbrekend import meldingen, reden as open_reden

MATEN = ("rendement", "marge", "omloop")
NAMEN = {"rendement": "rendement", "marge": "operationele marge", "omloop": "omzet per 100 aangewend kapitaal"}
MAANDEN = ("januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december")


def afsluitmaand(jaren):
    """Een boekjaar van 52 of 53 weken dat in de eerste week eindigt, hoort bij de maand ervoor."""
    datum = next((r["datum"] for r in reversed(jaren) if r.get("datum")), None)
    if not datum:
        return None
    maand, dag = int(datum[5:7]), int(datum[8:10])
    return MAANDEN[(maand - 2) % 12 if dag <= 7 else maand - 1]


def hiaat(rij, reden, verslag=None):
    """Noem bij een hiaat het beschikbare jaarverslag; zonder verslag ontbreekt het hele boekjaar."""
    verslag = verslag or rij.get("verslag")
    if not verslag:
        return reden if reden and reden != "Boekjaar ontbreekt" else f'Geen jaarverslag met cijfers over {rij["jaar"]}.'
    if "verslag" in reden:
        return reden
    return f'{reden.rstrip(". ")} (in {verslag}).'


def _waarde(rij, maat):
    cijfer = rij.get("kapitaal", {}).get(maat, {})
    if "waarde" in cijfer:
        return Decimal(cijfer["waarde"]), None
    # Open invoer: de melding noemt verslag en jaren al.
    if reden := open_reden(rij, maat):
        return None, reden
    return None, hiaat(rij, cijfer.get("reden") or rij.get("reden") or "Boekjaar ontbreekt")


def _marge(reeks):
    nieuw, vorig = reeks[-1], reeks[-2] if len(reeks) > 1 else None
    waarde, reden = _waarde(nieuw, "marge")
    uitkomst = {"jaar": nieuw["jaar"]}
    if waarde is None:
        uitkomst["reden"] = f'Marge {nieuw["jaar"]}: {reden}'
    else:
        uitkomst["waarde"] = str(waarde)
    if vorig:
        eerder, reden = _waarde(vorig, "marge")
        uitkomst["vorig_jaar"] = vorig["jaar"]
        # Zonder eigen waarde valt er niets te vergelijken; dat herhaalt geen reden.
        if eerder is None and waarde is not None:
            uitkomst["verschil_reden"] = f'Marge {vorig["jaar"]}: {reden}'
        elif waarde is not None:
            uitkomst["vorige"] = str(eerder)
            uitkomst["verschil"] = str(waarde - eerder)
            if breuk := nieuw.get("kapitaal", {}).get("marge", {}).get("breuk"):
                uitkomst["voorbehoud"] = breuk["uitleg"]
    marges = [(r["jaar"], _waarde(r, "marge")) for r in reeks]
    bekend = [w for _, (w, _) in marges if w is not None]
    if bekend:
        uitkomst["gemiddeld"] = str(sum(bekend) / len(bekend))
        uitkomst["gemiddeld_jaren"] = [j for j, (w, _) in marges if w is not None]
    uitkomst["ontbreekt"] = {str(j): reden for j, (w, reden) in marges if w is None}
    return uitkomst


def _rendement(reeks):
    eerste, nieuw = reeks[0], reeks[-1]
    uitkomst = {"jaar": nieuw["jaar"], "eerste_jaar": eerste["jaar"]}
    for sleutel, rij in (("waarde", nieuw), ("eerste", eerste)):
        waarde, reden = _waarde(rij, "rendement")
        if waarde is not None:
            uitkomst[sleutel] = str(waarde)
        # Zonder eigen waarde valt er niets te vergelijken; dat herhaalt geen reden.
        elif sleutel == "waarde" or "waarde" in uitkomst:
            uitkomst[sleutel + "_reden"] = f'Rendement {rij["jaar"]}: {reden}'
    return uitkomst


def _vrije_kasstroom(reeks):
    nieuw = reeks[-1]
    uitkomst = {"jaar": nieuw["jaar"]}

    def bedrag(rij):
        kas = rij.get("kas", {})
        waarde = kas.get("bedragen", {}).get("na_investeringen")
        if waarde is None:
            return None, hiaat(rij, kas.get("reden") or rij.get("reden") or "Boekjaar ontbreekt", kas.get("verslag"))
        return {"bedrag": waarde, "valuta": kas["valuta"], "basis": kas["basis"]}, None

    huidig, reden = bedrag(nieuw)
    if huidig:
        uitkomst.update(huidig)
    else:
        uitkomst["reden"] = f'Vrije kasstroom {nieuw["jaar"]}: {reden}'
    if len(reeks) < 2:
        return uitkomst
    vorig = reeks[-2]
    uitkomst["vorig_jaar"] = vorig["jaar"]
    eerder, reden = bedrag(vorig)
    if not eerder:
        uitkomst["verschil_reden"] = f'Vrije kasstroom {vorig["jaar"]}: {reden}'
        return uitkomst
    uitkomst["vorige"] = eerder
    if not huidig:
        return uitkomst
    if eerder["valuta"] != huidig["valuta"]:
        uitkomst["verschil_reden"] = (f'{vorig["jaar"]} is gerapporteerd in {eerder["valuta"]} en '
                                      f'{nieuw["jaar"]} in {huidig["valuta"]}. Het verschil is niet vast te stellen.')
    elif eerder["basis"] != huidig["basis"]:
        uitkomst["verschil_reden"] = (f'{vorig["jaar"]} en {nieuw["jaar"]} betreffen verschillende activiteiten '
                                      f'({eerder["basis"]} tegenover {huidig["basis"]}).')
    else:
        verschil = Decimal(huidig["bedrag"]) - Decimal(eerder["bedrag"])
        uitkomst["verschil"] = str(verschil)
        if Decimal(eerder["bedrag"]) > 0:
            uitkomst["groei"] = str(verschil / Decimal(eerder["bedrag"]) * 100)
        else:
            uitkomst["groei_reden"] = f'Vrije kasstroom {vorig["jaar"]} is niet positief.'
    return uitkomst


def _kas_per_winst(selectie):
    uitkomst = dict(selectie)
    totalen = selectie.get("totalen")
    if not totalen:
        uitkomst["reden"] = ("Minder dan twee vergelijkbare jaren." if selectie["jaren"]
                             else "Geen vergelijkbare jaren.")
    elif Decimal(totalen["groepswinst"]) <= 0:
        uitkomst["reden"] = "Totale groepswinst is niet positief."
    else:
        uitkomst["verhouding"] = str(Decimal(totalen["operationeel"]) / Decimal(totalen["groepswinst"]) * 100)
    return uitkomst


def _ontleding(reeks):
    """Index per maat op één gemeenschappelijk basisjaar en de logaritmische ontleding (LMDI) van het rendement.

    Het basisjaar is het vroegste jaar met de meeste positieve maten; zo blijven alle bekende waarden
    zichtbaar, ook nul en verlies. De bijdrage blijft over het eerste en laatste jaar van de periode gaan.
    """
    eerste, nieuw = reeks[0], reeks[-1]
    waarden = {maat: {rij["jaar"]: _waarde(rij, maat)[0] for rij in reeks} for maat in MATEN}
    positief = {rij["jaar"]: [m for m in MATEN if (waarden[m][rij["jaar"]] or 0) > 0] for rij in reeks}
    basisjaar = max(positief, key=lambda j: (len(positief[j]), -j))
    uitkomst = {"eerste_jaar": eerste["jaar"], "basisjaar": basisjaar, "jaar": nieuw["jaar"], "maten": {}}
    for maat in MATEN:
        begin, begin_reden = _waarde(eerste, maat)
        eind, eind_reden = _waarde(nieuw, maat)
        regel = {"begin": None if begin is None else str(begin), "eind": None if eind is None else str(eind),
                 "waarden": {str(j): None if w is None else str(w) for j, w in waarden[maat].items()}}
        if begin_reden:
            regel["begin_reden"] = begin_reden
        if eind_reden:
            regel["eind_reden"] = eind_reden
        basis = waarden[maat][basisjaar]
        if maat in positief[basisjaar]:
            regel["index"] = {str(j): None if w is None else str(100 * w / basis) for j, w in waarden[maat].items()}
        elif any(w is not None for w in waarden[maat].values()):
            regel["index_reden"] = (f'Geen waarde in {basisjaar}.' if basis is None
                                    else f'Geen positieve waarde in {basisjaar}.')
        regel["waarschuwingen"] = [
            {"jaar": rij["jaar"], **breuk} for rij in reeks[1:]
            if (breuk := rij.get("kapitaal", {}).get(maat, {}).get("breuk"))]
        regel["ontbreekt"] = {str(rij["jaar"]): reden for rij in reeks if (reden := _waarde(rij, maat)[1])}
        uitkomst["maten"][maat] = regel
    uitkomst["bijdrage"] = _bijdrage(uitkomst["maten"], eerste, nieuw)
    # Eén jaarovergang telt eenmaal, ook als meer maten erdoor beperkt zijn; de uitleg blijft concreet.
    overgangen = {}
    for maat, regel in uitkomst["maten"].items():
        for w in regel["waarschuwingen"]:
            overgang = overgangen.setdefault((w["van"], w["tot"]), {"van": w["van"], "tot": w["tot"],
                                                                     "maten": [], "uitleg": []})
            overgang["maten"].append(NAMEN[maat])
            if w["uitleg"] not in overgang["uitleg"]:
                overgang["uitleg"].append(w["uitleg"])
    uitkomst["beperkte_overgangen"] = [overgangen[k] for k in sorted(overgangen)]
    return uitkomst


def _richting(begin, eind):
    return "hoger" if eind > begin else "lager" if eind < begin else "gelijk"


def _bijdrage(maten, eerste, nieuw):
    if eerste is nieuw:
        return {"reden": "Er is maar één boekjaar."}
    waarden = {maat: (maten[maat]["begin"], maten[maat]["eind"]) for maat in MATEN}
    if any(w is None or Decimal(w) <= 0 for paar in waarden.values() for w in paar):
        return {"reden": (f'Een bijdrage vraagt positieve waarden van rendement, marge en omloop in '
                          f'{eerste["jaar"]} en {nieuw["jaar"]}.')}
    r0, r1 = (Decimal(w) for w in waarden["rendement"])
    for i, rij in enumerate((eerste, nieuw)):
        r, m, o = (Decimal(waarden[maat][i]) for maat in MATEN)
        if abs(r - m * o / 100) > r / 10**9:
            return {"reden": (f'In {rij["jaar"]} is het rendement niet gelijk aan marge × omloop, '
                              "bijvoorbeeld door een andere kapitaalbasis of periode voor de omzet.")}
    if r0 == r1:
        return {"reden": "Het rendement is gelijk gebleven. Er is geen verandering om te verdelen."}
    totaal = (r1 / r0).ln()
    return {"verandering": str(r1 - r0), "rendement": "stijging" if r1 > r0 else "daling",
            "richting": {maat: _richting(*map(Decimal, waarden[maat])) for maat in ("marge", "omloop")},
            **{maat: str((Decimal(waarden[maat][1]) / Decimal(waarden[maat][0])).ln() / totaal)
               for maat in ("marge", "omloop")}}


def kerncijfers(jaren, winstkwaliteit, perioden=(5, 10)):
    if not jaren or not all("jaar" in rij for rij in jaren):
        return None
    uitkomst = {}
    for n in perioden:
        reeks = jaren[-n:]
        kas = (winstkwaliteit or {}).get("perioden", {}).get(str(n), {}).get("operationeel")
        uitkomst[str(n)] = {
            "jaren": [reeks[0]["jaar"], reeks[-1]["jaar"]],
            "marge": _marge(reeks),
            "rendement": _rendement(reeks),
            "kas_per_winst": _kas_per_winst(kas) if kas else {"reden": "Geen kasopgave."},
            "vrije_kasstroom": _vrije_kasstroom(reeks),
            "ontleding": _ontleding(reeks),
            "ontbrekend": meldingen(reeks),
        }
    return {"afsluitmaand": afsluitmaand(jaren), "perioden": uitkomst}
