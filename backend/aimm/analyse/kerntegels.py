"""De tegels van Kerncijfers: per tegel het cijfer in de vorm van `cijfer`, één vergelijking en wat haar begrenst.

Rekent niets uit: de bedragen en vergelijkingen komen uit `kerncijfers.py` en de kas uit `kaskaart.py`. `status` is een lijst van korte
regels; `beeld` is dezelfde regel waar een grafiek bij staat. `voluit` noemt ook de redenen die anders alleen op de kaart staan."""

from decimal import Decimal

from .cijfer import cijfer
from .kasvoorbehoud import onzeker, ontvangsten, vastgesteld
from .notatie import getal, jarenreeks, klein, met_teken, miljoen, opsomming, per_tekst, samen_of_per_jaar

_BOVENGRENS = "alleen een bovengrens bekend"


def _regels(*regels):
    """Elke regel met tekst. Een paar is de regel zonder en met grafiek."""
    paren = [r if isinstance(r, tuple) else (r, None) for r in regels]
    return [{**({"tekst": tekst} if tekst else {}), **({"beeld": beeld} if beeld and beeld != tekst else {})} for tekst, beeld in paren if tekst or beeld]


def _ontbrekend(jaren):
    return f"{jarenreeks(jaren)} {'ontbreekt' if len(jaren) == 1 else 'ontbreken'}" if jaren else None


# ---------------------------------------------------------------- marge en rendement


def _maattegel(analyse, periode, rijen, maat):
    """Het nieuwste jaar tegenover het gemiddelde."""
    c, waarden = periode[maat], periode["ontleding"]["maten"][maat]["waarden"]
    naam = next((naam for veld, naam, *_ in analyse["kapitaal"]["maten"] if veld == maat), None)
    afgeleid = samen_of_per_jaar([(r["jaar"], r.get("onderbouwing", {}).get("resultaat", {}).get("opbouw")) for r in rijen if waarden.get(str(r["jaar"])) is not None])
    voorbehoud = f"voorbehoud {jarenreeks(c['voorbehoud']['jaren'])}: {c['voorbehoud']['tekst']}" if maat == "marge" and c.get("voorbehoud") else None
    # Ontbreekt het nieuwste jaar, dan staat dat al bij het getal.
    open_ = [(jaar, reden) for jaar, reden in c["ontbreekt"].items() if "waarde" in c or int(jaar) != c["jaar"]]
    meldingen = [m for m in periode["ontbrekend"] if maat in m["maten"]]
    gemeld = {jaar for m in meldingen for jaar in m["jaren"]}
    breuken = {r["jaar"]: r.get("kapitaal", {}).get(maat, {}).get("breuk", {}).get("uitleg", "") for r in rijen}
    bereiken = [f"{b['van']}–{b['tot']}" for b in c["beperkt"]]
    return {
        "cijfer": cijfer(begrip=naam, periode={"jaar": c["jaar"]}, waarde=c.get("waarde"), eenheid="%", reden=c.get("reden")),
        **({"gemiddelde": cijfer(begrip=naam, periode={"jaren": c["gemiddeld_jaren"]}, waarde=c["gemiddeld"], eenheid="%")} if "gemiddeld" in c else {}),
        "vergelijking": _tegenover(c),
        **({"verandering": _grootste_verandering(c["grootste_verandering"], rijen)} if "grootste_verandering" in c else {}),
        "status": _regels(afgeleid, _ontbrekend([int(jaar) for jaar, _ in open_]), f"beperkt vergelijkbaar: {opsomming(bereiken)}" if bereiken else None, voorbehoud),
        "voluit": {"vergelijking": " ".join(c[k] for k in ("reden", "vergelijking_reden") if k in c), "status": _regels(
            afgeleid, *(m["tekst"] for m in meldingen),
            *(f"{jaren} ontbreekt: {reden}" for jaren, reden in per_tekst([(jaar, reden) for jaar, reden in open_ if int(jaar) not in gemeld])),
            *(f"beperkt vergelijkbaar: {b['van']}–{b['tot']}. {breuken.get(b['tot'], '')}" for b in c["beperkt"]), voorbehoud)}}


def _tegenover(c):
    if "verschil" not in c:
        return c.get("vergelijking_reden") or c.get("reden")
    gemiddeld = f"het gemiddelde over {jarenreeks(c['gemiddeld_jaren'])}"
    return (f"Gelijk aan {gemiddeld}" if c["plaats"] == "gelijk"
            else f"{getal(abs(Decimal(c['verschil'])), 1, 1)} procentpunt {c['plaats']} {gemiddeld}")


def _grootste_verandering(overgang, rijen):
    """De overgang met de bedragen waarop beide marges rusten, elk in de valuta van zijn jaar."""
    per_jaar = {r["jaar"]: r for r in rijen}
    van, tot = (per_jaar[overgang[k]] for k in ("van", "tot"))

    def bedragen(veld):
        eenheid = "" if van["valuta"] == tot["valuta"] else f" miljoen {van['valuta']}"
        return f"van {miljoen(van[veld])}{eenheid} naar {miljoen(tot[veld])} miljoen {tot['valuta']}"

    marges = " naar ".join(f"{getal(r['kapitaal']['marge']['waarde'], 1, 1)}%" for r in (van, tot))
    return f"Grootste verandering: {van['jaar']}–{tot['jaar']}, van {marges}. Omzet {bedragen('omzet')}, bedrijfsresultaat {bedragen('resultaat')}."


# ---------------------------------------------------------------- de kas


def _schatting(tekens, maat):
    """Wat `≈` en een open punt in deze tegel betekenen en waar het bedrag vandaan komt."""
    return ", ".join(d for d in (f"{' en '.join(tekens)}: geschat" if tekens else None, vastgesteld(maat)["opbouw"]) if d)


def _met_jaren(naam, jaren, aantal):
    return f"{naam} ({jarenreeks(jaren)})" if jaren and len(jaren) < aantal else naam


def _open_reden(maat, valuta, betalingen, grensjaren=None):
    """Wat de vergelijking bij een open conclusie nog kan veranderen."""
    if maat.get("conclusie") != "open":
        return None
    if maat["reden"] == "grens":
        return "alleen een bovengrens is bekend" + (f" ({jarenreeks(grensjaren)})" if grensjaren else "")
    if maat["reden"] == "ontvangsten":
        return f"{ontvangsten(maat, valuta)} aan ontvangsten is niet in te delen"
    if maat["reden"] == "betalingen":
        meervoud = len(maat["voor"]) > 1 or maat["voor"][:1] and maat["voor"][0].endswith("betalingen")
        return f"de {opsomming(betalingen)} {'ontbreken' if meervoud else 'ontbreekt'}"
    return "; ".join(onzeker(maat))


def _begrenzing(maat, valuta, per_betaling, aantal, grensjaren=None):
    """Wat het getal en het oordeel begrenst, elk feit één keer: ontbreekt een betaling en blijft de conclusie daardoor open, dan staat zij alleen
    bij die conclusie. `per_betaling` noemt de jaren, `aantal` alle getoonde jaren."""
    in_reden = maat.get("voor", []) if maat.get("conclusie") == "open" and maat["reden"] == "betalingen" else []
    voor = [_met_jaren(n, jaren, aantal) for n, jaren in per_betaling.items() if n not in in_reden]
    reden = _open_reden(maat, valuta, [_met_jaren(n, per_betaling.get(n), aantal) for n in in_reden], grensjaren)
    return [f"vóór {opsomming(voor)}" if voor else None, f"Conclusie open: {reden}" if reden else None, *([] if maat.get("conclusie") else onzeker(maat))]


def _kas_per_winst(analyse, periode, rijen, n, namen):
    """De kas tegenover de groepswinst over de vergelijkbare jaren, met per jaar beide bedragen."""
    kas = periode["kas_per_winst"]
    kaart = (analyse.get("kaskaart") or {"perioden": {}})["perioden"].get(n, {})
    mee, maat, valuta, grens = sorted(kas.get("jaren", ())), kas.get("kasmaat") or {}, kas.get("valuta"), kas.get("grens")
    naam = f"{namen['vrij']} / {klein(namen['groepswinst'])}"
    punten, open_ = [], []
    for rij in rijen:
        deel = rij.get("kas", {})
        bedragen, eigen = deel.get("bedragen", {}), deel.get("kasmaat") or {}
        open_ += [rij["jaar"]] * (rij["jaar"] in mee and eigen.get("conclusie") == "open")
        # Een jaar met alleen een grens telt soms mee in de som, maar heeft geen eigen punt.
        telt = rij["jaar"] in mee and bedragen.get("vrij") is not None
        punten.append({"jaar": rij["jaar"], **({"waarde": bedragen["vrij"], "winst": bedragen["groepswinst"]} if telt else {}),
                       **({"open": True} if eigen.get("conclusie") == "open" else {}), **({"geschat": True} if vastgesteld(eigen)["geschat"] else {})})
    getoond = [p for p in punten if "waarde" in p]
    beschrijving = f"{namen['vrij']} tegenover {klein(namen['groepswinst'])} per jaar in miljoenen {valuta}. " + ". ".join(
        f"{p['jaar']}: " + (f"kas {miljoen(p['waarde'])}{' (geschat)' if p.get('geschat') else ''}, winst {miljoen(p['winst'])}{', conclusie open' if p.get('open') else ''}"
                            if "waarde" in p else "niet in beeld") for p in punten) + "." if getoond else None
    conclusie, per_jaar = kaart.get("conclusie", {}), kaart.get("per_jaar")
    uitgesloten, grensjaren, totalen = kas.get("uitgesloten") or {}, kas.get("grensjaren") or {}, kas.get("totalen")
    begrensd = _begrenzing(maat, valuta, {p: maat.get("voor_jaren", {}).get(p, mee) for p in maat.get("voor", ())}, len(mee), grens and grens["jaren"])
    boven = f"{_BOVENGRENS} in {jarenreeks(grens['jaren'])}" if grens and maat.get("reden") != "grens" else None
    # Is de conclusie over de hele periode en over elk jaar open, dan staat dat er al.
    toon_open = maat and open_ and not (maat.get("conclusie") == "open" and len(open_) == len(mee))
    open_regel = f"conclusie open in {jarenreeks(open_)}" if toon_open else None
    op_punt = toon_open and len(getoond) > 1 and any(p.get("open") for p in getoond)
    los = conclusie.get("voorbehoud")
    formule = f"Som van de kas gedeeld door de som van de {klein(namen['groepswinst'])} over de jaren die meetellen"
    schatting = _schatting(["≈"] if vastgesteld(maat)["geschat"] else [], maat)

    def per_reden():
        """Per reden de jaren waarvan het oordeel open is; de reden voor de hele periode staat er al."""
        algemeen, regels = _open_reden(maat, valuta, maat.get("voor", [])), []
        for rij in rijen:
            if rij["jaar"] in open_:
                reden = _open_reden(rij["kas"]["kasmaat"], rij["kas"].get("valuta"), rij["kas"]["kasmaat"]["voor"])
                regels.append((rij["jaar"], f": {reden}" if reden and reden != algemeen else ""))
        return " · ".join(f"conclusie open in {jaren}{reden}" for jaren, reden in per_tekst(regels))

    hoogstens = [(r["jaar"], klein(r["kas"]["grenzen"]["vrij"]["reden"])) for r in rijen if grens and r["jaar"] in grens["jaren"] and r["kas"].get("grenzen", {}).get("vrij")]
    return {
        "cijfer": {**(kaart.get("verhouding") or cijfer(begrip=naam, periode={"jaren": mee}, eenheid="%", reden=kas.get("reden"))), **({"voorbehoud": los} if los else {})},
        "vergelijking": " ".join(d for d in (kas.get("reden"), conclusie.get("woorden")) if d), **({"per_jaar": per_jaar} if per_jaar else {}),
        "punten": punten, "uitleg": [f"{formule}{f': {'≈ ' if vastgesteld(maat)['geschat'] else ''}{miljoen(totalen['vrij'])} tegenover {miljoen(totalen['groepswinst'])} miljoen {valuta}' if totalen else ''}."],
        **({"beschrijving": beschrijving} if beschrijving else {}),
        # Zonder vergelijkbare jaren zegt de reden bij het getal al dat jaren niet meetellen.
        "status": _regels(schatting, f"telt niet mee: {jarenreeks(map(int, uitgesloten))}" if mee and uitgesloten else None,
                          f"{_BOVENGRENS}, niet meegeteld: {jarenreeks(map(int, grensjaren))}" if grensjaren else None, boven, *begrensd,
                          (open_regel, f"open punt: {open_regel}") if op_punt else open_regel),
        "voluit": {"status": _regels(schatting, *(f"telt niet mee: {jaren} · {reden}" for jaren, reden in per_tekst(uitgesloten.items())),
                                     *(f"{_BOVENGRENS}, niet meegeteld: {jaren} · {reden}" for jaren, reden in per_tekst(grensjaren.items())), boven, *begrensd,
                                     *(f"hoogstens in {jaren}: {reden}" for jaren, reden in per_tekst(hoogstens)), *(los or ()), per_reden() if toon_open else None)}}


def _kas_na_leases(analyse, periode, rijen, n, namen):
    """Het nieuwste jaar tegenover het jaar ervoor, met elk jaar in dezelfde valuta."""
    vrij, naam = periode["kas_na_leases"], namen["vrij"]
    lijn, maat, jaar = vrij.get("verloop") or {}, vrij.get("kasmaat") or {}, vrij["jaar"]
    kas = {r["jaar"]: r.get("kas", {}) for r in rijen}
    met_bedrag = [j for j, k in kas.items() if k.get("bedragen", {}).get("vrij") is not None]
    in_beeld = [j for j in met_bedrag if j in lijn.get("jaren", ())]
    alleen_grens = [j for j, k in kas.items() if j not in met_bedrag and k.get("grenzen", {}).get("vrij")]

    def maat_van(j):
        return kas[j].get("kasmaat") or {}

    punten = [{"jaar": j, **({"waarde": kas[j]["bedragen"]["vrij"]} if j in in_beeld else {}), **({"open": True} if vastgesteld(maat_van(j))["geschat"] else {}),
               **({"sluitAan": True} if j in lijn.get("verbonden", ()) else {})} for j in kas]
    verloop = len(in_beeld) > 1
    getoond = [j for j in kas if j in in_beeld or "bedrag" in vrij and j == jaar]
    per_betaling = {}
    for j in getoond:
        for betaling in maat_van(j).get("voor", ()):
            per_betaling.setdefault(betaling, []).append(j)
    verschil_maat = {"markeringen": vrij.get("verschil_markeringen", ())}
    alle = {"markeringen": list(dict.fromkeys(m for deel in (maat, verschil_maat, *(map(maat_van, in_beeld) if verloop else ())) for m in deel.get("markeringen", ())))}
    tekens = ["≈"] if vastgesteld(maat)["geschat"] or vastgesteld(verschil_maat)["geschat"] else []
    op_punt = verloop and any(p.get("open") and "waarde" in p for p in punten)
    elders = [j for j in kas if j != jaar]
    lengte, vorig = vrij.get("lengte"), vrij.get("vorig_jaar")
    beschrijving = f"{naam} per jaar in miljoenen {lijn.get('valuta')}. " + ". ".join(
        f"{p['jaar']}: " + (f"{miljoen(p['waarde'])}{' (geschat)' if p.get('open') else ''}" + (f", vóór {opsomming(voor)}" if (voor := maat_van(p["jaar"]).get("voor")) else "")
                            if "waarde" in p else "niet in beeld") for p in punten) + "."
    bron = (analyse.get("kaskaart") or {"perioden": {}})["perioden"].get(n, {}).get("jaren", {}).get(str(jaar), {}).get("vrij")
    return {
        "cijfer": {"begrip": naam, **(bron or {"periode": {"jaar": jaar}, "reden": vrij.get("reden")})},
        # Blijft het oordeel over dit jaar open, dan staat de reden in de statusregel.
        "vergelijking": " · ".join(d for d in (_verandering(vrij), _oordeel(maat)) if d),
        "punten": punten, "beschrijving": beschrijving,
        "status": _regels((_schatting(tekens, alle), _schatting([*tekens, *(["open punt"] if op_punt else [])], alle)),
                          _ontbrekend([j for j in elders if j not in met_bedrag and j not in alleen_grens]),
                          f"{_BOVENGRENS} in {jarenreeks(g)}" if (g := [j for j in elders if j in alleen_grens]) else None,
                          f"andere valuta, niet in beeld: {jarenreeks(lijn['andere_valuta'])}" if lijn.get("andere_valuta") else None,
                          f"andere activiteiten in {jarenreeks(lijn['andere_activiteiten'])}" if lijn.get("andere_activiteiten") else None,
                          *_begrenzing(maat, vrij.get("valuta"), per_betaling, len(getoond)),
                          f"beperkt vergelijkbaar: {vorig} telt {lengte['van']} weken, {jaar} telt er {lengte['tot']}" if lengte else None,
                          vrij.get("grens_reden"), f"groeipercentage niet te berekenen: {vrij['groei_reden']}" if vrij.get("groei_reden") else None)}


def _oordeel(maat):
    return {"minder": "Minder kas dan winst", "meer": "Meer kas dan winst", "gelijk": "Evenveel kas als winst"}.get(maat.get("conclusie"))


def _verandering(vrij):
    if "bedrag" not in vrij:
        return vrij.get("reden")
    vorig = vrij.get("vorig_jaar")
    if "verschil" not in vrij:
        return f"Verandering ten opzichte van {vorig} niet vast te stellen: {vrij['verschil_reden']}" if vrij.get("verschil_reden") else None
    circa = "≈ " if vastgesteld({"markeringen": vrij.get("verschil_markeringen", ())})["geschat"] else ""
    groei = f" ({circa}{met_teken(vrij['groei'], getal(abs(Decimal(vrij['groei'])), 0))}%)" if "groei" in vrij else ""
    return (f"{circa}{met_teken(vrij['verschil'], miljoen(abs(Decimal(vrij['verschil']))))}{groei} ten opzichte van {vorig}"
            f"{', alleen de bekende posten' if vrij.get('verschil_bekend') else ''}")


def met_kerntegels(analyse):
    """Zet bij elke periode de tegels klaar. De status van elk bedrag en de kaart van de kas staan dan al in de uitkomst."""
    if not (kern := analyse.get("kerncijfers")):
        return analyse
    namen = dict(analyse["winstkwaliteit"]["regels"])
    for n, periode in kern["perioden"].items():
        rijen = analyse["jaren"][-int(n):]
        periode["tegels"] = {**{maat: _maattegel(analyse, periode, rijen, maat) for maat in ("marge", "rendement")},
                             "kas_per_winst": _kas_per_winst(analyse, periode, rijen, n, namen), "kas_na_leases": _kas_na_leases(analyse, periode, rijen, n, namen)}
    return analyse
