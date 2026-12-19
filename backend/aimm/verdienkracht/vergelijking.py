"""Zijn twee opeenvolgende boekjaren uit verschillende jaarverslagen vergelijkbaar?"""

from decimal import Decimal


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
            # De balans sluit aan. Eén herzien verslag kan beide tellers
            # onder dezelfde kostenindeling bevestigen zonder beide balansen.
            if veld == "rendement" and "resultaat" in posten[veld]:
                links, rechts = (r.get("onderbouwing", {}).get("resultaat", {}) for r in (oud, nieuw))
                if (links.get("van") and links["van"] == rechts.get("van")
                        and links["herindeling"].keys() == rechts["herindeling"].keys()
                        and set(links["bevestigd_in"]).intersection(rechts["bevestigd_in"])):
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


def markeer_breuken(jaren, bereken, maten, posten):
    """Bundel de uitleg voor een rapport met één gezamenlijke toelichting."""
    for rij, _, breuk in breuken(jaren, bereken, maten, posten):
        if "breuk" not in rij:
            rij["breuk"] = breuk
        elif rij["breuk"] != breuk:
            rij["breuk"]["uitleg"] += " " + breuk["uitleg"]
