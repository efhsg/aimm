"""Wat de aandeelhouders van de moedermaatschappij per boekjaar kregen: betaald dividend en bruto betaalde inkoop.

Beide komen uit het kasstroomoverzicht van het jaarverslag over dat jaar, en anders uit het vergelijkende cijfer van een later
verslag. Een rechtstreeks standaardbedrag gaat voor. Een totaal waarin ook dividend aan minderheidsaandeelhouders kan zitten,
is een bovengrens, tenzij het verslag zelf aanwijst welk deel van de moeder is. Een post die ontbreekt, is alleen nul als de
financieringskasstroom sluit en geen andere post de betaling kan bevatten.
"""

from decimal import Decimal, InvalidOperation
from typing import NamedTuple

from .. import koppeltabellen
from ..per_aandeel import _feit
from ..xbrl import verslagnaam
from .kasposten import _IFRS as _IFRS_KASPOSTEN, _IFRS_KAS, _US as _US_KASPOSTEN, _US_KAS, _kasstaat

_IFRS = koppeltabellen.ifrs("ondernemingen")["uitkering"]
_US = koppeltabellen.us_gaap("ondernemingen")["uitkering"]
_VERMOGEN = koppeltabellen.ifrs("gedeeld")["boekwaarde"]
# De as waarop een ESEF-verslag het dividend van de aandeelhouders van de moeder aanwijst.
AS = _VERMOGEN["as"]
_GEEN = {*_IFRS["geen_uitkering"], *_US["geen_uitkering"], *(_IFRS_KASPOSTEN[k] for k in ("leases", "aflossing_financiering", "rente_financiering")),
         _US_KASPOSTEN["leases"]}
_GEEN_VERSLAG = "Geen verslag meldt de kasstromen over dit boekjaar."
_NAAM = {"dividend": "dividend", "inkoop": "inkoop van eigen aandelen"}


class _Opgave(NamedTuple):
    """De kasstromen van één boekjaar in één publicatie."""
    posten: dict
    regels: dict | None   # begrip -> teken in de sluitende financieringskasstroom, of None
    delen: dict           # totaal -> onderdelen volgens die staat
    ankers: object
    leden: list           # feiten die het verslag alleen naar onderdelen van het eigen vermogen uitsplitst
    feit: object          # (begrip, bedrag, feit-id) -> feit met vindplaats
    tabel: dict
    financiering: str


def uitkeringen(jaren, kas, ankers, leden, bron):
    """Per boekjaar dividend en inkoop, elk met een waarde en zo nodig een grens, of met de reden waarom het open blijft."""
    uit = []
    for rij in jaren:
        # De uitkering staat tegenover de kas en betreft dus dezelfde periode en valuta.
        kern = next((r for r in (rij.get("kas", {}), rij) if "start" in r), None)
        if not kern:
            uit.append({"jaar": rij["jaar"], **dict.fromkeys(("dividend", "inkoop"), {"reden": _GEEN_VERSLAG})})
            continue
        periode = kern["start"], kern["datum"], kern["valuta"]
        opties = {pub: gegevens for (pub, sleutel), gegevens in kas[rij["jaar"]].items() if sleutel == periode}
        # Van oud naar nieuw: het verslag over het jaar zelf gaat voor een later vergelijkend cijfer.
        volgorde = sorted({_moment(p) for p in opties})
        groepen = [[_opgave(p, periode, *opties[p], ankers.get(p, ()), leden.get(p, ()), bron)
                    for p in sorted(opties, key=lambda p: p.referentie) if _moment(p) == moment] for moment in volgorde]
        namen = [verslagnaam(next(p for p in opties if _moment(p) == moment)) for moment in volgorde]
        uit.append({"jaar": rij["jaar"], "start": periode[0], "eind": periode[1], "valuta": periode[2],
                    **{soort: _kies([_samen([bepaal(o) for o in groep]) for groep in groepen], namen)
                       for soort, bepaal in (("dividend", _dividend), ("inkoop", _inkoop))}})
    return uit


def _moment(publicatie):
    return publicatie.verslagperiode or publicatie.gepubliceerd or ""


def _kies(uitkomsten, namen):
    for uitkomst, naam in zip(uitkomsten, namen):
        if "waarde" in uitkomst:
            return {**uitkomst, "verslag": naam}
    return {**uitkomsten[0], "verslag": namen[0]} if uitkomsten else {"reden": _GEEN_VERSLAG}


def _samen(uitkomsten):
    """Eén uitkomst uit alle indieningen van hetzelfde verslag."""
    if len({(Decimal(u["waarde"]), u.get("grens")) if "waarde" in u else None for u in uitkomsten}) > 1:
        return {"reden": "Meer indieningen van hetzelfde jaarverslag melden dit bedrag verschillend."}
    return uitkomsten[0]


def _opgave(pub, periode, posten, staten, feiten, ankers, leden, bron):
    ifrs = bool(pub.verslagperiode)
    tabel, stromen = (_IFRS, _IFRS_KAS) if ifrs else (_US, _US_KAS)
    # Companyfacts mist de eigen begrippen van een SEC-dossier; de bijlage van hetzelfde dossier bevat ze wel.
    posten = posten if ifrs else {**posten, **{t: {w} for t, (w, _) in feiten.items() if t not in posten}}
    betalingen = {*tabel["dividend"], tabel["dividend_totaal"], tabel["dividend_minderheid"], tabel["inkoop"]}
    regels, _, delen = _kasstaat(posten, staten, feiten, stromen, "financiering", betalingen) or (None, (), {})

    def feit(begrip, bedrag, id=None):
        return _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, periode[:2], begrip, bedrag, periode[2], id)

    return _Opgave(posten, regels or None, delen, ankers, [f for f in leden if f.periode and f.valuta == periode[2]
                   and (f.periode[0], f.periode[1].isoformat()) == periode[:2]], feit, tabel, stromen["financiering"])


def _bedrag(opgave, begrip):
    """Het gemelde bedrag, None als het ontbreekt; ValueError bij een tegenstrijdig of negatief bedrag."""
    if not (waarden := opgave.posten.get(begrip)):
        return None
    if len(waarden) != 1 or None in waarden or min(waarden) < 0:
        raise ValueError("Het verslag meldt een tegenstrijdig of ongeldig bedrag.")
    return next(iter(waarden)) + 0  # zonder minteken bij nul


def _uitkomst(opgave, bedragen, **extra):
    """`bedragen`: per begrip het bedrag met zijn teken in de som."""
    return {"waarde": str(sum(bedragen.values())), "feiten": [
        {**opgave.feit(b, abs(w)), **({"teken": -1} if w < 0 else {})} for b, w in bedragen.items()], **extra}


def _inkoop(opgave):
    begrip = opgave.tabel["inkoop"]
    try:
        bedrag = _bedrag(opgave, begrip)
    except ValueError as fout:
        return {"reden": str(fout)}
    return _afwezig(opgave, "inkoop") if bedrag is None else _uitkomst(opgave, {begrip: bedrag})


def _dividend(opgave):
    tabel = opgave.tabel
    totaal, minderheid = tabel["dividend_totaal"], tabel["dividend_minderheid"]
    try:
        moeder = {b: w for b in tabel["dividend"] if (w := _bedrag(opgave, b)) is not None}
        alles, ander = _bedrag(opgave, totaal), _bedrag(opgave, minderheid)
    except ValueError as fout:
        return {"reden": str(fout)}
    if moeder:
        return _uitkomst(opgave, moeder)
    if alles is None:
        return _afwezig(opgave, "dividend")
    if not alles:
        return _uitkomst(opgave, {totaal: alles})
    regels = opgave.regels or {}
    if ander is not None and minderheid in opgave.delen.get(totaal, ()) and ander <= alles:
        return _uitkomst(opgave, {totaal: alles, minderheid: -ander})
    if ander is not None and regels.get(totaal) == regels.get(minderheid) == -1:
        # Beide tellen los van elkaar mee in de financieringskasstroom; het ene zit dus niet in het andere.
        return _uitkomst(opgave, {totaal: alles}, uitleg=(
            "Het verslag trekt het dividend aan minderheidsaandeelhouders afzonderlijk af. Het zit niet in dit bedrag."))
    if lid := next((f for f in opgave.leden if f.begrip == tabel.get("dividend_vermogen") and _VERMOGEN["aandeelhouderslid"] in f.uitsplitsing.values()
                    and _getal(f.waarde) == alles), None):
        return _uitkomst(opgave, {totaal: alles}, uitleg=(
            "Het verloop van het eigen vermogen wijst hetzelfde bedrag volledig aan de aandeelhouders van de moedermaatschappij toe."),
            bevestiging=[{**opgave.feit(lid.begrip, alles, lid.id), "lid": _VERMOGEN["aandeelhouderslid"]}])
    return _uitkomst(opgave, {totaal: alles}, grens="hoogstens", grens_reden=(
        "Het verslag meldt alleen het totale dividend. Daarin kan dividend aan minderheidsaandeelhouders zitten."))


def _getal(waarde):
    try:
        return Decimal(waarde)
    except (InvalidOperation, TypeError):
        return None


def _afwezig(opgave, soort):
    """Geen post voor deze betaling: nul als alle andere posten haar naar hun aard uitsluiten, anders open. Ook een post met saldo
    nul telt mee: daarin kunnen een betaling en een ontvangst tegen elkaar wegvallen."""
    if opgave.regels is None:
        return {"reden": f"Het verslag meldt geen afzonderlijke post voor {_NAAM[soort]}, en de rekenrelaties van de "
                         "financieringskasstroom sluiten niet aantoonbaar."}
    tabel = opgave.tabel
    andere = {tabel["dividend_minderheid"], *((tabel["inkoop"],) if soort == "dividend" else (*tabel["dividend"], tabel["dividend_totaal"]))}
    zonder = _GEEN | andere
    mogelijk = [t for t in opgave.regels if t not in zonder
                and not any(smal == t and breed in zonder for breed, smal in opgave.ankers)]
    if mogelijk:
        feiten = [opgave.feit(t, next(iter(opgave.posten[t]))) for t in mogelijk]
        namen = ", ".join(f"“{f['naam'] or f['begrip']}”" for f in feiten)
        return {"reden": f"Het verslag meldt geen afzonderlijke post voor {_NAAM[soort]}. Die betaling kan in een andere post zitten: {namen}.",
                "mogelijk": feiten}
    return {"waarde": "0", "feiten": [], "uitleg": (
        f"Het verslag meldt geen {_NAAM[soort]}. De financieringskasstroom sluit en geen andere post kan de betaling bevatten."),
        "bevestiging": [opgave.feit(opgave.financiering, w) for w in opgave.posten.get(opgave.financiering, ())]}
