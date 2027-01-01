"""Zijn twee opeenvolgende boekjaren uit verschillende jaarverslagen vergelijkbaar?"""

from datetime import date
from decimal import Decimal

from .notatie import miljoenen, opsomming


def weken(periode):
    if not periode.get("start") or not periode.get("datum"):
        return None
    begin, eind = (date.fromisoformat(periode[k]) for k in ("start", "datum"))
    return round(((eind - begin).days + 1) / 7)


def lengteverschil(eerder, later):
    """Beide lengtes in weken als het ene boekjaar minstens een week langer is dan het andere, anders None. Zo'n groei is beperkt
    vergelijkbaar; AIMM rekent haar niet om. `eerder` en `later` hebben elk een start en datum."""
    was, nu = weken(eerder), weken(later)
    return {"van": was, "tot": nu} if was and nu and was != nu else None


def jaren_tekst(jaren):
    """Opeenvolgende boekjaren als bereik: 2017–2019, 2021."""
    delen = []
    for jaar in sorted(jaren):
        if delen and delen[-1][1] == jaar - 1:
            delen[-1][1] = jaar
        else:
            delen.append([jaar, jaar])
    return ", ".join(str(van) if van == tot else f"{van}–{tot}" for van, tot in delen)


def sluit_niet_aan(eerder, later):
    """Waarom twee opeenvolgende boekjaren niet op elkaar aansluiten, of None. Een wijziging van het boekjaareinde laat een
    overgangsperiode weg of telt haar dubbel, ook als de jaartallen doorlopen. Ook een jaar van 52 of 53 weken begint op de dag
    na het vorige; zijn andere lengte meldt `lengteverschil`."""
    if not eerder.get("datum") or not later.get("start"):
        return "Of de boekjaren op elkaar aansluiten, is niet vast te stellen: een begin- of einddatum ontbreekt."
    eind, begin = date.fromisoformat(eerder["datum"]), date.fromisoformat(later["start"])
    tussen = (begin - eind).days - 1
    if not tussen:
        return None
    dagen = "1 dag" if abs(tussen) == 1 else f"{abs(tussen)} dagen"
    wat = f"Daartussen {'ligt' if tussen == 1 else 'liggen'} {dagen}" if tussen > 0 else f"Zij overlappen {dagen}"
    return (f"De boekjaren sluiten niet aan: het ene loopt tot en met {eind:%d-%m-%Y}, het volgende begint op {begin:%d-%m-%Y}. "
            f"{wat}, dus dit is geen groei over één jaar.")


def _maatcontext(rij, naam, velden):
    perioden = rij["perioden"]
    aanwezig = sorted(velden & perioden.keys())
    if len(aanwezig) < 2:
        return
    context = perioden[aanwezig[0]]
    if any(perioden[k] != context for k in aanwezig):
        details = ", ".join(
            f"{k.replace('_', ' ')} in {perioden[k]['valuta']} van {perioden[k]['start']} "
            f"t/m {perioden[k]['datum']} ({', '.join(rij['bronnen'][k])})" for k in aanwezig)
        rij[naam + "_reden"] = f"De jaarbedragen zijn niet vergelijkbaar ({details})."
    elif any(context[k] != rij[k] for k in ("start", "datum", "valuta")):
        rij.setdefault("afwijkende_perioden", {})[naam] = context


def jaarcontext(rij, baten, **maten):
    """Koppel de periode en balans van de bronposten aan de maten van dit model."""
    rij = dict(rij)
    if not rij.get("perioden"):
        return rij
    for naam, velden in maten.items():
        _maatcontext(rij, naam, velden)
    if "batenbasis" in rij:
        rij["omloopbasis"] = rij.pop("batenbasis")
        periode = rij["perioden"][baten]
        rij.setdefault("afwijkende_perioden", {}).update({"omloop": periode, baten: periode})
    return rij


def procent(waarde, _valuta):
    return f"{Decimal(waarde):.2f}%".replace(".", ",")


def _vertekent(start, was, nu):
    """Alleen een herziening die het getoonde verloop voor minstens de helft bepaalt, raakt het oordeel."""
    start, was, nu = map(Decimal, (start, was, nu))
    herziening = abs(nu - was)
    return herziening >= abs(was) / 100 and herziening > 0 and herziening * 2 >= abs(nu - start)


def _uitleg(vorige, huidige, bereken, maten, posten):
    for veld, naam, toon in maten:
        if vorige.get(veld) is None or huidige.get(veld) is None:
            continue

        def periode(rij):
            return rij.get("afwijkende_perioden", {}).get(veld, rij)

        valuta = periode(huidige)["valuta"]
        munt = periode(vorige)["valuta"]
        if munt != valuta:
            yield veld, (f'{vorige["jaar"]} is gerapporteerd in {munt} en {huidige["jaar"]} in {valuta}. '
                         "De jaren zijn daardoor niet goed vergelijkbaar.")
            continue

        def basis(rij):
            return rij.get("omloopbasis", rij) if veld == "omloop" else rij

        oud, nieuw = basis(vorige), basis(huidige)
        bronnen = oud.get("bronnen", {})
        actueel = nieuw.get("bronnen", {})
        # De opening van het vorige jaar is al getoetst bij de jaarberekening.
        # Op dezelfde datum in dezelfde valuta bewijst een gedeelde balansbron
        # dat alle vereiste posten van slot en opening overeenkomen.
        samen = set.intersection(*(set(bronnen.get(k, ())) for k in posten[veld] if k != "begin"))
        if "begin" in posten[veld]:
            aansluiting = set(bronnen.get("eind", ())).intersection(actueel.get("begin", ()))
            slot, opening = oud["eind"], nieuw["begin"]
            if "voortgezet" in slot or "voortgezet" in opening:
                links, rechts = slot.get("voortgezet", slot), opening.get("voortgezet", opening)
                if not links or not rechts or any(Decimal(links[k]) != Decimal(rechts[k]) for k in ("activa", "kortlopend")):
                    aansluiting.clear()
            if not aansluiting or slot["datum"] != opening["datum"]:
                yield veld, (f"De eindbalans van {vorige['jaar']} en de openingsbalans van {huidige['jaar']} "
                             f"sluiten niet aantoonbaar aan voor {naam}.")
                continue
            # Alleen bij een aansluitende balans kan afzonderlijk bewijs
            # voor alle jaarbedragen de gezamenlijke publicatie vervangen.
            velden = set(posten[veld]) - {"begin", "eind"}
            bewijs = nieuw.get("zelfde_indeling", {})
            if velden and all(bewijs.get(k, {}).get("jaar") == vorige["jaar"] and bewijs[k]["bronnen"]
                              for k in velden):
                continue
            samen.intersection_update(aansluiting)
        if samen.intersection(*(actueel.get(k, ()) for k in posten[veld])):
            continue
        waarden = set()
        for opgave in huidige.get("opgaven", ()):
            if opgave["referentie"] in samen and all(
                    periode(opgave).get(k) == periode(huidige)[k] for k in ("start", "datum", "valuta")):
                waarde = bereken(opgave).get(veld)
                if waarde is not None:
                    waarden.add(Decimal(waarde))
        was = waarden.pop() if len(waarden) == 1 else None
        nu = huidige[veld]
        if was is None:
            yield veld, (f'Geen eenduidige gezamenlijke bevestiging van beide jaren voor {naam}. '
                         f'AIMM kan de vergelijkbaarheid van {vorige["jaar"]} en {huidige["jaar"]} niet vaststellen.')
        elif _vertekent(vorige[veld], was, nu):
            yield veld, (f'De verandering in {naam} komt vooral door een herziening van {huidige["jaar"]} '
                         f"(was {toon(was, valuta)}, nu {toon(nu, valuta)}). "
                         f"Vóór de herziening ging deze van {toon(vorige[veld], valuta)} naar {toon(was, valuta)}.")


def breuken(jaren, bereken, maten, posten):
    """Geef per maat de jaarovergang en de reden voor de waarschuwing."""
    for vorige, huidige in zip(jaren, jaren[1:]):
        if "jaar" in vorige and huidige["jaar"] == vorige["jaar"] + 1:
            for veld, uitleg in _uitleg(vorige, huidige, bereken, maten, posten):
                yield huidige, veld, {"van": vorige["jaar"], "tot": huidige["jaar"], "uitleg": uitleg}


def herzien_verloop(jaren, veld, naam):
    """De breuken in het verloop van een jaarbedrag zelf, met dezelfde drempels als bij de maten die erop rusten."""
    return [breuk for _, _, breuk in breuken(jaren, lambda opgave: opgave, [(veld, naam, miljoenen)], {veld: (veld,)})]


def eerdere_opgaven(rij, veld, publicaties):
    """Wat oudere verslagen over dezelfde periode in dezelfde valuta voor dit bedrag meldden, als zin met het geldende bedrag, of None.
    Normalisatie geeft alleen een bedrag als alle laatste opgaven het eens zijn; een afwijkende opgave is dan vervangen.
    `publicaties`: het grondslagbewijs, dat bij een ESEF-verslag het boekjaar noemt."""
    if rij.get(veld) is None or veld not in rij.get("perioden", {}):
        return None
    periode, per_bedrag = rij["perioden"][veld], {}
    boekjaren = {p["referentie"]: p["boekjaar"] for p in publicaties if p["verslag"] == "ESEF"}
    for opgave in rij.get("opgaven", ()):
        if opgave.get(veld) is not None and all(opgave[k] == periode[k] for k in ("start", "datum", "valuta")):
            jaar = boekjaren.get(opgave["referentie"])
            per_bedrag.setdefault(Decimal(opgave[veld]), set()).add(
                f"het jaarverslag over {jaar}" if jaar else f"het SEC-verslag van {opgave['publicatie']}")
    geldend = per_bedrag.pop(Decimal(rij[veld]), None)
    if not geldend or not per_bedrag:
        return None
    valuta = periode["valuta"]
    eerder = "; ".join(f"{miljoenen(bedrag, valuta)} in {opsomming(sorted(verslagen))}"
                       for bedrag, verslagen in sorted(per_bedrag.items(), key=lambda deel: min(deel[1])))
    return f"Eerder gemeld over {rij['jaar']}: {eerder}. Nu geldt {miljoenen(rij[veld], valuta)} uit {opsomming(sorted(geldend))}."


def markeer_breuken(jaren, bereken, maten, posten):
    """Bundel de uitleg voor een rapport met één gezamenlijke toelichting."""
    for rij, _, breuk in breuken(jaren, bereken, maten, posten):
        if "breuk" not in rij:
            rij["breuk"] = breuk
        elif rij["breuk"] != breuk:
            rij["breuk"]["uitleg"] += " " + breuk["uitleg"]
