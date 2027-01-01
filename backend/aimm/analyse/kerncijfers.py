"""Vergelijkingspunten per gekozen periode: gemiddelde, vorig jaar, kasdekking, omzetgroei en ontleding van het rendement."""

from datetime import date
from decimal import Decimal
from fractions import Fraction

from .ontbrekend import meldingen, pakketredenen, reden as open_reden
from .vergelijking import lengteverschil, sluit_niet_aan

MATEN = ("rendement", "marge", "omloop")
# Over zoveel boekjaren kijkt Verdienkracht terug. De eerste is de start en geldt ook in Mijn aandelen.
PERIODEN = (5, 10)
NAMEN = {"rendement": "rendement", "marge": "operationele marge", "omloop": "omzet per 100 aangewend kapitaal"}
MAANDEN = ("januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december")


def dagtekst(iso):
    dag = date.fromisoformat(iso)
    return f"{dag.day} {MAANDEN[dag.month - 1]} {dag.year}"


def overgang_in_woorden(was, nu, winst="winst", verlies="verlies"):
    """De verandering van een bedrag dat aan het begin of einde nul of negatief is: een percentage zegt dan niets."""
    if was < 0 and nu < 0:
        return f"{verlies} werd {'kleiner' if nu > was else 'groter'}" if nu != was else f"{verlies} bleef gelijk"
    if was == nu:
        return "bleef nul"
    naam = [winst if w > 0 else verlies if w < 0 else "nul" for w in (was, nu)]
    return f"van {naam[0]} naar {naam[1]}"


def maandnummer(dag):
    """Doorlopend genummerde maanden: `divmod(nummer, 12)` geeft het kalenderjaar en de plaats in MAANDEN."""
    return 12 * dag.year + dag.month - 1


def afsluiting(jaren):
    """Het nieuwste boekjaar met een bekende einddatum en het nummer van zijn afsluitmaand, of None.

    Een boekjaar van 52 of 53 weken dat in de eerste week eindigt, hoort bij de maand ervoor.
    """
    rij = next((r for r in reversed(jaren) if r.get("datum")), None)
    if not rij:
        return None
    datum = date.fromisoformat(rij["datum"])
    return rij["jaar"], maandnummer(datum) - (datum.day <= 7)


def afsluitmaand(jaren):
    slot = afsluiting(jaren)
    return MAANDEN[slot[1] % 12] if slot else None


def hiaat(rij, reden, verslag=None):
    """Noem bij een hiaat het beschikbare jaarverslag; zonder verslag ontbreekt het hele boekjaar."""
    verslag = verslag or rij.get("verslag")
    if not verslag:
        return reden if reden and reden != "Boekjaar ontbreekt" else f'Geen jaarverslag met cijfers over {rij["jaar"]}.'
    if "verslag" in reden:
        return reden
    return f'{reden.rstrip(". ")} (in {verslag}).'


def maatwaarde(rij, maat):
    cijfer = rij.get("kapitaal", {}).get(maat, {})
    if "waarde" in cijfer:
        return Decimal(cijfer["waarde"]), None
    # Open invoer: de melding noemt verslag en jaren al.
    if reden := open_reden(rij, maat):
        return None, reden
    return None, hiaat(rij, cijfer.get("reden") or rij.get("reden") or "Boekjaar ontbreekt")


# Een verschil kleiner dan de getoonde precisie geldt als gelijk.
GELIJK = Decimal("0.1")
# Een jaar beïnvloedt het gemiddelde sterk als het minstens drie keer zo ver van het gemiddelde ligt als de
# mediaan van alle afwijkingen. Daarna toetst de analyse de overige jaren opnieuw zonder dat jaar, zodat een
# tweede uitschieter niet achter de eerste verdwijnt. Een jaar dat dicht bij het getoonde gemiddelde ligt,
# trekt het niet weg en valt niet op. Onder vier jaren valt er niets uit te lichten.
INVLOED = 3
TEKST = {"marge": "Marge", "rendement": "Rendement"}


def _plaats(verschil, gelijk=GELIJK):
    return "gelijk" if not verschil or abs(verschil) < gelijk else "boven" if verschil > 0 else "onder"


def _mediaan(waarden):
    reeks, midden = sorted(waarden), len(waarden) // 2
    return reeks[midden] if len(reeks) % 2 else (reeks[midden - 1] + reeks[midden]) / 2


def _invloed(bekend):
    """De hoge of lage jaren die het gemiddelde sterk beïnvloeden, met dezelfde regel voor elk kengetal."""
    gemiddeld = sum(bekend.values()) / len(bekend)
    gewoon = _mediaan([abs(w - gemiddeld) for w in bekend.values()])
    over, gevonden = dict(bekend), {}
    while len(over) >= 4:
        midden = sum(over.values()) / len(over)
        afwijking = {j: abs(w - midden) for j, w in over.items()}
        jaar = max(afwijking, key=afwijking.get)
        if not afwijking[jaar] or afwijking[jaar] < INVLOED * _mediaan(afwijking.values()):
            break
        if abs(over.pop(jaar) - gemiddeld) > gewoon:
            gevonden[jaar] = bekend[jaar]
    return [{"jaar": j, "waarde": str(w), "soort": "verlies" if w < 0 else "piek" if w > gemiddeld else "laag"}
            for j, w in sorted(gevonden.items())]


def gemiddelde(bekend):
    """Het gemiddelde van alle bekende jaarwaarden, met de jaren waarop het rust. Een open jaar telt niet mee."""
    return {"gemiddeld": str(sum(bekend.values()) / len(bekend)), "gemiddeld_jaren": list(bekend)}


def _grootste_verandering(rijen):
    """De twee opeenvolgende boekjaren met het grootste verschil in marge, omhoog of omlaag; bij een gelijk verschil de nieuwste. Nooit over
    een ontbrekend jaar heen. Vergelijkt de breuken van de jaarbedragen: een decimale deling rondt gelijke verschillen ongelijk af."""
    marges = {r["jaar"]: Fraction(r["resultaat"]) / Fraction(r["omzet"]) for r in rijen}
    verschillen = [(abs(marge - marges[jaar - 1]), jaar) for jaar, marge in marges.items() if jaar - 1 in marges]
    return {"van": max(verschillen)[1] - 1, "tot": max(verschillen)[1]} if verschillen else None


def _tegenover_gemiddelde(reeks, maat):
    """Het nieuwste jaar tegenover het gemiddelde van alle bekende jaarwaarden van de periode, inclusief dat jaar."""
    nieuw = reeks[-1]
    waarden = [(r["jaar"], maatwaarde(r, maat)) for r in reeks]
    bekend = {j: w for j, (w, _) in waarden if w is not None}
    uitkomst = {"jaar": nieuw["jaar"], "ontbreekt": {str(j): reden for j, (w, reden) in waarden if w is None},
                "beperkt": [{"van": b["van"], "tot": b["tot"]} for r in reeks[1:]
                            if (b := r.get("kapitaal", {}).get(maat, {}).get("breuk"))]}
    # De omzet zit in de marge en niet in het rendement.
    if maat == "marge" and (voorbehoud := _voorbehoud([r for r in reeks if r["jaar"] in bekend])):
        uitkomst["voorbehoud"] = voorbehoud
    if maat == "marge" and (verandering := _grootste_verandering([r for r in reeks if r["jaar"] in bekend])):
        uitkomst["grootste_verandering"] = verandering
    waarde, reden = maatwaarde(nieuw, maat)
    if waarde is None:
        uitkomst["reden"] = f'{TEKST[maat]} {nieuw["jaar"]}: {reden}'
    else:
        uitkomst["waarde"] = str(waarde)
    if len(bekend) < 2:
        if waarde is not None:
            uitkomst["vergelijking_reden"] = f'Alleen {nieuw["jaar"]} is bekend; er is geen eerder jaar om mee te vergelijken.'
        return uitkomst
    uitkomst.update(**gemiddelde(bekend), invloed=_invloed(bekend))
    if waarde is not None:
        gemiddeld = Decimal(uitkomst["gemiddeld"])
        uitkomst.update(verschil=str(waarde - gemiddeld), plaats=_plaats(waarde - gemiddeld))
    return uitkomst


def samen(*maten):
    """De markeringen van een uitkomst die op meer jaren rust: elke markering van een van die jaren, één keer."""
    return list(dict.fromkeys(m for maat in maten for m in maat.get("markeringen", ())))


def _kas_na_leases(reeks):
    """Kas na leases en rente van het nieuwste jaar, met het verschil met het jaar ervoor."""
    nieuw = reeks[-1]
    uitkomst = {"jaar": nieuw["jaar"]}
    if verloop := _kasverloop(reeks):
        uitkomst["verloop"] = verloop

    def bedrag(rij):
        kas = rij.get("kas", {})
        waarde = kas.get("bedragen", {}).get("vrij")
        grens = kas.get("grenzen", {}).get("vrij") if waarde is None else None
        if waarde is None and not grens:
            # Zonder reden voor het hele jaar noemt de herkomst van het bedrag waarom het open blijft.
            reden = kas.get("reden") or kas.get("herkomst", {}).get("vrij", {}).get("reden")
            return None, hiaat(rij, reden or rij.get("reden") or "Boekjaar ontbreekt", kas.get("verslag"))
        return {"bedrag": grens["bedrag"] if grens else waarde, "valuta": kas["valuta"], "basis": kas["basis"],
                "kasmaat": kas["kasmaat"], **({"grens": grens["soort"], "grens_reden": grens["reden"]} if grens else {})}, None

    huidig, reden = bedrag(nieuw)
    if huidig:
        uitkomst.update(huidig)
    else:
        uitkomst["reden"] = f'Kas na leases en rente {nieuw["jaar"]}: {reden}'
    if len(reeks) < 2:
        return uitkomst
    vorig = reeks[-2]
    uitkomst["vorig_jaar"] = vorig["jaar"]
    eerder, reden = bedrag(vorig)
    if not eerder:
        uitkomst["verschil_reden"] = f'Kas na leases en rente {vorig["jaar"]}: {reden}'
        return uitkomst
    uitkomst["vorige"] = {k: v for k, v in eerder.items() if k != "kasmaat"}
    if not huidig:
        return uitkomst
    if eerder["valuta"] != huidig["valuta"]:
        uitkomst["verschil_reden"] = (f'{vorig["jaar"]} is gerapporteerd in {eerder["valuta"]} en '
                                      f'{nieuw["jaar"]} in {huidig["valuta"]}. Het verschil is niet vast te stellen.')
    elif eerder["basis"] != huidig["basis"]:
        uitkomst["verschil_reden"] = (f'{vorig["jaar"]} en {nieuw["jaar"]} betreffen verschillende activiteiten '
                                      f'({eerder["basis"]} tegenover {huidig["basis"]}).')
    elif begrensd := [str(j) for j, d in ((vorig["jaar"], eerder), (nieuw["jaar"], huidig)) if "grens" in d]:
        uitkomst["verschil_reden"] = (f'Voor {" en ".join(begrensd)} is alleen een bovengrens bekend')
    else:
        verschil = Decimal(huidig["bedrag"]) - Decimal(eerder["bedrag"])
        uitkomst["verschil"] = str(verschil)
        # Ontbreekt in een van beide jaren een betaling, dan betreft het verschil alleen de bekende posten.
        if lengte := lengteverschil(vorig["kas"], nieuw["kas"]):
            uitkomst["lengte"] = lengte
        uitkomst["verschil_bekend"] = bool(huidig["kasmaat"]["voor"] or eerder["kasmaat"]["voor"])
        if markeringen := samen(huidig["kasmaat"], eerder["kasmaat"]):
            uitkomst["verschil_markeringen"] = markeringen
        if Decimal(eerder["bedrag"]) > 0:
            uitkomst["groei"] = str(verschil / Decimal(eerder["bedrag"]) * 100)
        else:
            uitkomst["groei_reden"] = f'Kas na leases en rente {vorig["jaar"]} is niet positief.'
    return uitkomst


# De bedragen waarop de kas na leases en rente tegenover de groepswinst rust.
VRIJE_KAS = ("groepswinst", "operationeel", "investeringen", "leases", "rente", "rente_ontvangen", "dividend_ontvangen", "overige_ontvangsten")


def _kasverloop(reeks):
    """De jaren die samen op één schaal passen, in de valuta van het nieuwste jaar met een bedrag. `verbonden`: de jaren die op het
    jaar ervoor aansluiten, omdat beide bedragen dezelfde activiteiten betreffen en vóór dezelfde betalingen zijn."""
    kas = {r["jaar"]: r["kas"] for r in reeks if r.get("kas", {}).get("bedragen", {}).get("vrij") is not None}
    nieuwste = reeks[-1].get("kas", {})
    # Ook een nieuwste jaar met alleen een grens bepaalt de valuta en de activiteiten.
    anker = nieuwste if "vrij" in nieuwste.get("grenzen", {}) else next(reversed(kas.values()), None)
    if anker is None:
        return None
    passend = {jaar: (k["basis"], sorted(k["kasmaat"]["voor"])) for jaar, k in kas.items() if k["valuta"] == anker["valuta"]}
    eerder = [jaar for jaar in kas if jaar != reeks[-1]["jaar"]]
    return {"valuta": anker["valuta"], "jaren": list(passend),
            "verbonden": [jaar for jaar in passend if passend.get(jaar - 1) == passend[jaar]],
            "andere_valuta": [jaar for jaar in eerder if jaar not in passend],
            "andere_activiteiten": [jaar for jaar in eerder if jaar in passend and passend[jaar][0] != anker["basis"]]}


def _kas_per_winst(selectie, reeks):
    """Kas na leases en rente tegenover groepswinst over de vergelijkbare jaren, met het oordeel en de opbouw
    vanuit de operationele kasstroom."""
    uitkomst = {k: selectie[k] for k in ("jaren", "uitgesloten", "grensjaren", "grens", "valuta", "totalen", "kasmaat")
                if k in selectie}
    totalen = selectie.get("totalen")
    if not totalen:
        uitkomst["reden"] = (("Minder dan twee vergelijkbare jaren." if selectie["jaren"] else "Geen vergelijkbare jaren.")
                             + pakketredenen(reeks, *VRIJE_KAS))
        return uitkomst
    if per_jaar := _afwijkend_per_jaar(selectie, reeks):
        uitkomst["per_jaar"] = per_jaar
    winst, vrij, operationeel = (Decimal(totalen[k]) for k in ("groepswinst", "vrij", "operationeel"))
    saldo = Decimal(totalen.get("saldo_rente", 0))
    mee = set(selectie["jaren"])
    uitkomst["verliesjaren"] = [r["jaar"] for r in reeks if r["jaar"] in mee
                                and Decimal(r["kas"]["bedragen"]["groepswinst"]) < 0]
    if winst <= 0:
        uitkomst["reden"] = "Totale groepswinst is niet positief."
    else:
        uitkomst["verhouding"] = str(vrij / winst * 100)
    # Een positief saldo van rente en dividend telt op bij de operationele kasstroom. Een negatief saldo is een uitgave en telt met omgekeerd teken.
    # Zo is de opbouw, of de delen nu op één balk van 100 passen of niet.
    basis = ["operationeel", *(["saldo_rente"] if saldo > 0 else [])]
    tekens = {veld: -1 if veld == "saldo_rente" and saldo <= 0 else 1
              for veld in ("vrij", "investeringen", "leases", "saldo_rente", "groepswinst") if veld in totalen}
    uitkomst["verdeling_opbouw"] = {"basis": basis, "tekens": tekens}
    if operationeel <= 0 or vrij < 0:
        uitkomst["verdeling_reden"] = ("De operationele kasstroom is niet positief." if operationeel <= 0 else
                                       "De uitgaven zijn groter dan de operationele kasstroom.")
    else:
        # Alleen bekende posten krijgen een deel; hun status staat in de kasmaat.
        noemer = sum(Decimal(totalen[veld]) for veld in basis)
        uitkomst["verdeling"] = {veld: str(teken * Decimal(totalen[veld]) / noemer * 100 + 0) for veld, teken in tekens.items()}
    return uitkomst


def _afwijkend_per_jaar(selectie, reeks):
    """De meegetelde jaren per oordeel, als een jaar met een vast oordeel iets anders zegt dan het totaal. Anders None."""
    per_oordeel = {}
    for rij in reeks:
        if rij["jaar"] in selectie["jaren"]:
            per_oordeel.setdefault(rij["kas"]["kasmaat"]["conclusie"], []).append(rij["jaar"])
    return per_oordeel if per_oordeel.keys() - {"open", selectie["kasmaat"]["conclusie"]} else None


def _voorbehoud(reeks):
    """Het voorbehoud bij de omzet van een of meer jaren waarop een uitkomst rust, of None."""
    jaren = {r["jaar"]: r["voorbehoud"] for r in reeks if r.get("voorbehoud")}
    return {"jaren": list(jaren), "tekst": next(iter(jaren.values()))} if jaren else None


def omzetperiode(rij):
    return rij.get("afwijkende_perioden", {}).get("omzet", rij)


def _omzetvaluta(rij):
    return omzetperiode(rij).get("valuta")


def omzetgroei(reeks):
    """Groei van de omzet per jaar en van het eerste naar het laatste jaar van de periode."""
    def groei(van, tot):
        if van.get("omzet") is None or tot.get("omzet") is None:
            missend = [str(r["jaar"]) for r in (van, tot) if r.get("omzet") is None]
            return None, f'Omzet {" en ".join(missend)} ontbreekt.{pakketredenen((van, tot), "omzet")}'
        if _omzetvaluta(van) != _omzetvaluta(tot):
            return None, f'{van["jaar"]} is gerapporteerd in {_omzetvaluta(van)} en {tot["jaar"]} in {_omzetvaluta(tot)}.'
        if Decimal(van["omzet"]) <= 0:
            return None, f'Omzet {van["jaar"]} is niet positief.'
        return str((Decimal(tot["omzet"]) / Decimal(van["omzet"]) - 1) * 100), None

    def lengte(van, tot):
        return lengteverschil(omzetperiode(van), omzetperiode(tot))

    uitkomst = {"jaren": {}, "redenen": {}, "lengtes": {}}
    for vorige, huidige in zip(reeks, reeks[1:]):
        waarde, reden = groei(vorige, huidige)
        if waarde is not None and (breuk := sluit_niet_aan(omzetperiode(vorige), omzetperiode(huidige))):
            waarde, reden = None, breuk
        if waarde is None:
            uitkomst["redenen"][str(huidige["jaar"])] = reden
        else:
            uitkomst["jaren"][str(huidige["jaar"])] = waarde
            if verschil := lengte(vorige, huidige):
                uitkomst["lengtes"][str(huidige["jaar"])] = verschil
    # Eén van beide jaren met een voorbehoud volstaat voor een voorbehoud bij de groei.
    geraakt = [h for v, h in zip(reeks, reeks[1:]) if str(h["jaar"]) in uitkomst["jaren"] and _voorbehoud((v, h))]
    if geraakt:
        uitkomst["voorbehoud"] = {"jaren": [r["jaar"] for r in geraakt], "tekst": _voorbehoud(reeks)["tekst"]}
    if len(reeks) > 1:
        waarde, reden = groei(reeks[0], reeks[-1])
        voorbehoud = _voorbehoud((reeks[0], reeks[-1])) if waarde is not None else None
        verschil = lengte(reeks[0], reeks[-1]) if waarde is not None else None
        uitkomst["periode"] = {"van": reeks[0]["jaar"], "tot": reeks[-1]["jaar"],
                               **({"groei": waarde} if waarde is not None else {"reden": reden}),
                               **({"voorbehoud": voorbehoud["tekst"]} if voorbehoud else {}),
                               **({"lengte": verschil} if verschil else {})}
    return uitkomst


def _ontleding(reeks):
    """De waarden per maat en de logaritmische ontleding (LMDI) van het rendement over het eerste en laatste jaar."""
    eerste, nieuw = reeks[0], reeks[-1]
    waarden = {maat: {rij["jaar"]: maatwaarde(rij, maat)[0] for rij in reeks} for maat in MATEN}
    uitkomst = {"eerste_jaar": eerste["jaar"], "jaar": nieuw["jaar"], "maten": {}}
    for maat in MATEN:
        begin, begin_reden = maatwaarde(eerste, maat)
        eind, eind_reden = maatwaarde(nieuw, maat)
        regel = {"begin": None if begin is None else str(begin), "eind": None if eind is None else str(eind),
                 "waarden": {str(j): None if w is None else str(w) for j, w in waarden[maat].items()}}
        if begin_reden:
            regel["begin_reden"] = begin_reden
        if eind_reden:
            regel["eind_reden"] = eind_reden
        regel["waarschuwingen"] = [
            {"jaar": rij["jaar"], **breuk} for rij in reeks[1:]
            if (breuk := rij.get("kapitaal", {}).get(maat, {}).get("breuk"))]
        regel["ontbreekt"] = {str(rij["jaar"]): reden for rij in reeks if (reden := maatwaarde(rij, maat)[1])}
        uitkomst["maten"][maat] = regel
    uitkomst["bijdrage"] = _bijdrage(uitkomst["maten"], eerste, nieuw)
    if voorbehoud := _voorbehoud(reeks):
        uitkomst["voorbehoud"] = voorbehoud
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
                          f'{eerste["jaar"]} en {nieuw["jaar"]}.{pakketredenen((eerste, nieuw), "omzet", "resultaat", "balans")}')}
    r0, r1 = (Decimal(w) for w in waarden["rendement"])
    for i, rij in enumerate((eerste, nieuw)):
        r, m, o = (Decimal(waarden[maat][i]) for maat in MATEN)
        if abs(r - m * o / 100) > r / 10**9:
            return {"reden": (f'In {rij["jaar"]} is het rendement niet gelijk aan marge × omloop, '
                              "bijvoorbeeld door een andere kapitaalbasis of periode voor de omzet.")}
    if r0 == r1:
        return {"reden": "Het rendement is gelijk gebleven. Er is geen verandering om te verdelen."}
    totaal = (r1 / r0).ln()
    # Het aandeel van elke factor maal de verandering, zodat beide samen de verandering in procentpunt zijn.
    return {"verandering": str(r1 - r0), "rendement": "stijging" if r1 > r0 else "daling",
            "richting": {maat: _richting(*map(Decimal, waarden[maat])) for maat in ("marge", "omloop")},
            "procentpunt": {maat: str((Decimal(waarden[maat][1]) / Decimal(waarden[maat][0])).ln() / totaal * (r1 - r0))
                            for maat in ("marge", "omloop")}}


def kerncijfers(jaren, winstkwaliteit, perioden=PERIODEN):
    if not jaren or not all("jaar" in rij for rij in jaren):
        return None
    uitkomst = {}
    for n in perioden:
        reeks = jaren[-n:]
        kas = (winstkwaliteit or {}).get("perioden", {}).get(str(n))
        uitkomst[str(n)] = {
            "jaren": [reeks[0]["jaar"], reeks[-1]["jaar"]],
            "marge": _tegenover_gemiddelde(reeks, "marge"),
            "rendement": _tegenover_gemiddelde(reeks, "rendement"),
            "kas_per_winst": _kas_per_winst(kas, reeks) if kas else {"reden": "Geen kasopgave."},
            "omzet": omzetgroei(reeks),
            "kas_na_leases": _kas_na_leases(reeks),
            "ontleding": _ontleding(reeks),
            "ontbrekend": meldingen(reeks),
        }
    return {"afsluitmaand": afsluitmaand(jaren), "perioden": uitkomst}
