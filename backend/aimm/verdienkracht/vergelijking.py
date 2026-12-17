"""Zijn twee opeenvolgende boekjaren uit verschillende jaarverslagen vergelijkbaar?"""

from decimal import Decimal


def procent(waarde, _valuta):
    return f"{Decimal(waarde):.2f}%".replace(".", ",")


def _vertekent(start, was, nu):
    """Alleen een herziening die het getoonde verloop voor minstens de helft bepaalt, raakt het oordeel."""
    start, was, nu = map(Decimal, (start, was, nu))
    herziening = abs(nu - was)
    return herziening >= abs(was) / 100 and herziening > 0 and herziening * 2 >= abs(nu - start)


def _uitleg(vorige, huidige, bereken, maten):
    opgave = huidige.get("eerdere_opgave") or {}
    eerder = None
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
        if vorige["referentie"] == huidige["referentie"]:
            continue
        was, nu = None, huidige[veld]
        if all(periode(opgave).get(k) == periode(huidige)[k] for k in ("start", "datum", "valuta")):
            if eerder is None:
                eerder = bereken(opgave)
            was = eerder.get(veld)
        if was is None:
            yield veld, (f'Het jaarverslag met de cijfers over {vorige["jaar"]} geeft geen bruikbare {naam} '
                         f'over {huidige["jaar"]}. AIMM kan daardoor niet nagaan of beide jaren vergelijkbaar zijn.')
        elif _vertekent(vorige[veld], was, nu):
            yield veld, (f'De verandering in {naam} komt vooral door een herziening van {huidige["jaar"]} '
                         f"(was {toon(was, valuta)}, nu {toon(nu, valuta)}). "
                         f"Vóór de herziening ging deze van {toon(vorige[veld], valuta)} naar {toon(was, valuta)}.")


def breuken(jaren, bereken, maten):
    """Geef per maat de jaarovergang en de reden voor de waarschuwing."""
    for vorige, huidige in zip(jaren, jaren[1:]):
        if "jaar" in vorige and huidige["jaar"] == vorige["jaar"] + 1:
            for veld, uitleg in _uitleg(vorige, huidige, bereken, maten):
                yield huidige, veld, {"van": vorige["jaar"], "tot": huidige["jaar"], "uitleg": uitleg}


def markeer_breuken(jaren, bereken, maten):
    """Bundel de uitleg voor een rapport met één gezamenlijke toelichting."""
    for rij, _, breuk in breuken(jaren, bereken, maten):
        if "breuk" not in rij:
            rij["breuk"] = breuk
        elif rij["breuk"] != breuk:
            rij["breuk"]["uitleg"] += " " + breuk["uitleg"]
