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
    zinnen = []
    onbekend = []
    for veld, naam, toon in maten:
        def periode(rij):
            return rij.get("afwijkende_perioden", {}).get(veld, rij)

        valuta = periode(huidige)["valuta"]
        munt = periode(vorige)["valuta"]
        if munt != valuta:
            zin = (f'{vorige["jaar"]} is gerapporteerd in {munt} en {huidige["jaar"]} in {valuta}. '
                   "De jaren zijn daardoor niet goed vergelijkbaar.")
            if zin not in zinnen:
                zinnen.append(zin)
            continue
        if vorige["referentie"] == huidige["referentie"]:
            continue
        was, nu = None, huidige[veld]
        if all(periode(opgave).get(k) == periode(huidige)[k] for k in ("start", "datum", "valuta")):
            if eerder is None:
                eerder = bereken(opgave)
            was = eerder.get(veld)
        if was is None:
            onbekend.append(naam)
        elif _vertekent(vorige[veld], was, nu):
            zinnen.append(f'De verandering in {naam} komt vooral door een herziening van {huidige["jaar"]} '
                          f"(was {toon(was, valuta)}, nu {toon(nu, valuta)}). "
                          f"Vóór de herziening ging deze van {toon(vorige[veld], valuta)} naar {toon(was, valuta)}.")
    if onbekend:
        zinnen.append(f'Het jaarverslag met de cijfers over {vorige["jaar"]} geeft geen bruikbare {" en ".join(onbekend)} '
                      f'over {huidige["jaar"]}. AIMM kan daardoor niet nagaan of beide jaren vergelijkbaar zijn.')
    return " ".join(zinnen) or None


def markeer_breuken(jaren, bereken, maten):
    """Zet bij een jaar waarom het niet zomaar met het voorgaande jaar te vergelijken is.

    `bereken` leidt de maten af uit een opgave; `maten` zijn (veld, naam, weergave).
    """
    for vorige, huidige in zip(jaren, jaren[1:]):
        bekend = [m for m in maten if vorige.get(m[0]) is not None and huidige.get(m[0]) is not None]
        if bekend and "jaar" in vorige and huidige["jaar"] == vorige["jaar"] + 1:
            if uitleg := _uitleg(vorige, huidige, bereken, bekend):
                huidige["breuk"] = {"van": vorige["jaar"], "tot": huidige["jaar"], "uitleg": uitleg}
