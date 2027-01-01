"""Wat de aandeelhouders van de moedermaatschappij per boekjaar kregen: betaald dividend en bruto betaalde inkoop.

Beide komen uit het kasstroomoverzicht van het jaarverslag over dat jaar, en anders uit het vergelijkende cijfer van een later
verslag. Een rechtstreeks standaardbedrag gaat voor. Een totaal waarin ook dividend aan minderheidsaandeelhouders kan zitten,
is een bovengrens, tenzij het verslag zelf aanwijst welk deel van de moeder is, het verloop van het eigen vermogen geen deel voor de
minderheid kent, of de betaling exact aansluit op het toegekende dividend en de balansstanden. Een post die ontbreekt, is alleen nul als de
financieringskasstroom sluit en geen andere post de betaling kan bevatten.
"""

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.sec import gebruikte_begrippen, verslagfeiten
from ..lezers.xbrl import beste_feit, boekjaar
from ..per_aandeel import _feit, _jaarlang
from ..publicaties import verslagmoment
from ..xbrl import verslagnaam, zonder_pakket
from .kasposten import alle_posten, kasstaat, stromen

_IFRS = koppeltabellen.ifrs("ondernemingen")["uitkering"]
_US = koppeltabellen.us_gaap("ondernemingen")["uitkering"]
_IFRS_KASPOSTEN = koppeltabellen.ifrs("ondernemingen")["kasposten"]
_US_KASPOSTEN = koppeltabellen.us_gaap("ondernemingen")["kasposten"]
_VERMOGEN = koppeltabellen.ifrs("gedeeld")["boekwaarde"]
# De as waarop een ESEF-verslag het dividend van de aandeelhouders van de moeder aanwijst.
AS = _VERMOGEN["as"]
_AS_US = koppeltabellen.us_gaap("gedeeld")["boekwaarde"]["as"]
_GEEN = {*_IFRS["geen_uitkering"], *_US["geen_uitkering"], *(_IFRS_KASPOSTEN[k] for k in ("leases", "aflossing_financiering", "rente_financiering")),
         _US_KASPOSTEN["leases"]}
_GEEN_VERSLAG = "Geen verslag meldt de kasstromen over dit boekjaar."
_NAAM = {"dividend": "dividend", "inkoop": "inkoop van eigen aandelen"}


class Verloop(NamedTuple):
    """Wat één publicatie in één valuta meldt: per (begrip, start of '', eind, kolom van het eigen vermogen of None) het bedrag, of None als
    de opgaven elkaar tegenspreken. Een uitsplitsing van de minderheid telt bij haar kolom, ook met een tweede as."""
    bedragen: dict
    ids: dict
    minderheid: bool   # of het verslag ergens een begrip voor een minderheidsbelang gebruikt, of dat niet vaststaat


class _Opgave(NamedTuple):
    """De kasstromen van één boekjaar in één publicatie."""
    posten: dict
    regels: dict | None   # begrip -> teken in de sluitende financieringskasstroom, of None
    delen: dict           # totaal -> onderdelen volgens die staat
    ankers: object
    leden: list           # feiten die het verslag alleen naar onderdelen van het eigen vermogen uitsplitst
    feit: object          # (begrip, bedrag, feit-id, balansdatum) -> feit met vindplaats; zonder balansdatum over het boekjaar
    tabel: dict
    financiering: str
    pakketreden: str | None = None   # waarom regels, delen en ankers onbekend zijn
    periode: tuple = ()
    verloop: object = None           # () -> Verloop; alleen gelezen als de bestaande regels een bovengrens laten


def verloop_esef(feiten, gebruikt, valuta):
    """`feiten`: zonder uitsplitsing of alleen naar het eigen vermogen. `gebruikt`: elk begrip en lid in het verslag."""
    opgaven = defaultdict(list)
    for f in feiten:
        if f.begrip and f.periode and f.valuta == valuta and (waarde := _getal(f.waarde)) is not None:
            opgaven[f.begrip, f.periode[0], f.periode[1].isoformat(), next(iter(f.uitsplitsing.values()), None)].append((waarde, f.marge, f.id))
    bedragen = {k: beste_feit([g[:2] for g in gemeld])[0] for k, gemeld in opgaven.items()}
    return Verloop(bedragen, {k: next((id for w, _, id in gemeld if w == bedragen[k]), None) for k, gemeld in opgaven.items()},
                   _kent_minderheid(_IFRS, gebruikt))


def verloop_sec(bestanden, nummer, cik, perioden, valuta):
    """`perioden`: de feiten van de indiening zonder uitsplitsing. Zonder leesbare instantie is er geen verloop."""
    tabel = _US["dividend_verloop"]
    try:
        feiten = verslagfeiten(bestanden[nummer + "_htm.xml"].inhoud, cik, leeg=False)
    except (LookupError, ValueError):
        return Verloop({}, {}, True)
    bedragen = {(begrip, "", eind, None): waarde for (start, eind, munt), posten in perioden.items() if not start and munt == valuta
                for begrip, (waarde, _) in posten.items()}
    for f, waarde in feiten.items():
        leden = [lid for _, lid in f.uitsplitsing]
        kolom = tabel["minderheid"] if tabel["minderheid"] in leden else leden[0] if leden else None
        if f.valuta != valuta or f.per_aandeel or kolom != tabel["minderheid"] and [as_ for as_, _ in f.uitsplitsing] not in ([], [_AS_US]):
            continue
        sleutel = f.begrip, f.start, f.eind, kolom
        bedragen[sleutel] = waarde if bedragen.get(sleutel, waarde) == waarde else None
    begrippen, _, gat = gebruikte_begrippen(bestanden, nummer, True)
    return Verloop(bedragen, {}, gat or _kent_minderheid(_US, begrippen))


def _kent_minderheid(tabel, gebruikt):
    verloop = tabel["dividend_verloop"]
    return not {verloop["minderheid"], tabel["dividend_minderheid"], *verloop["dividend_minderheid"], *verloop["minderheidsbelang"]}.isdisjoint(gebruikt)


def uitkeringen(jaren, kas, ankers, leden, verloop, bron):
    """`verloop`: (publicatie, valuta) -> `Verloop`. Per boekjaar dividend en inkoop, elk met een waarde en zo nodig een grens, of met de reden waarom het open blijft."""
    uit = []
    for rij in jaren:
        # De uitkering staat tegenover de kas en betreft dus dezelfde periode en valuta.
        kern = next((r for r in (rij.get("kas", {}), rij) if "start" in r), None)
        if not kern:
            uit.append({"jaar": rij["jaar"], **dict.fromkeys(("dividend", "inkoop"), {"reden": rij.get("valutareden", _GEEN_VERSLAG)})})
            continue
        periode = kern["start"], kern["datum"], kern["valuta"]
        opties = {pub: gegevens for (pub, sleutel), gegevens in kas[rij["jaar"]].items() if sleutel == periode}
        # Van oud naar nieuw: het verslag over het jaar zelf gaat voor een later vergelijkend cijfer.
        volgorde = sorted({verslagmoment(p) for p in opties})
        groepen = [[_opgave(p, periode, *opties[p], ankers.get(p, ()), leden.get(p, ()), verloop, bron)
                    for p in sorted(opties, key=lambda p: p.referentie) if verslagmoment(p) == moment] for moment in volgorde]
        namen = [verslagnaam(next(p for p in opties if verslagmoment(p) == moment)) for moment in volgorde]
        uit.append({"jaar": rij["jaar"], "start": periode[0], "eind": periode[1], "valuta": periode[2],
                    **{soort: _kies([_samen([bepaal(o) for o in groep]) for groep in groepen], namen)
                       for soort, bepaal in (("dividend", _dividend), ("inkoop", _inkoop))}})
    return uit


def _kies(uitkomsten, namen):
    for uitkomst, naam in zip(uitkomsten, namen):
        if "waarde" in uitkomst:
            return {**uitkomst, "verslag": naam}
        if "zonder_pakket" in uitkomst:
            # Dit verslag gaat voor; een later verslag kan een ander bedrag noemen.
            return {"reden": uitkomst["reden"], "verslag": naam}
    return {**uitkomsten[0], "verslag": namen[0]} if uitkomsten else {"reden": _GEEN_VERSLAG}


def _samen(uitkomsten):
    """Eén uitkomst uit alle indieningen van hetzelfde verslag."""
    if zonder := next((u for u in uitkomsten if "zonder_pakket" in u), None):
        return zonder
    if len({(Decimal(u["waarde"]), u.get("grens")) if "waarde" in u else None for u in uitkomsten}) > 1:
        return {"reden": "Meer indieningen van hetzelfde jaarverslag melden dit bedrag verschillend."}
    return uitkomsten[0]


def _opgave(pub, periode, posten, staten, feiten, ankers, leden, verloop, bron):
    tabel, totalen = _IFRS if pub.verslagperiode else _US, stromen(pub)
    posten = alle_posten(pub, posten, feiten)
    betalingen = {*tabel["dividend"], tabel["dividend_totaal"], tabel["dividend_minderheid"], tabel["inkoop"]}
    regels, _, delen = kasstaat(posten, staten, feiten, totalen, "financiering", betalingen) or (None, (), {})

    def feit(begrip, bedrag, id=None, dag=None):
        return _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, ("", dag) if dag else periode[:2], begrip, bedrag, periode[2], id)

    return _Opgave(posten, regels or None, delen, ankers, [f for f in leden if f.periode and f.valuta == periode[2]
                   and (f.periode[0], f.periode[1].isoformat()) == periode[:2]], feit, tabel, totalen["financiering"], zonder_pakket(staten),
                   periode, lambda: verloop(pub, periode[2]))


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
    if ander is not None and opgave.pakketreden:
        return _open_pakket(opgave)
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
    # Een afzonderlijk gemeld minderheidsdividend dat hierboven niet te plaatsen was, spreekt tegen dat het totaal van de moeder is.
    if not ander and (bewijs := _verdeling(opgave, alles) or _aansluiting(opgave, alles)):
        return _uitkomst(opgave, {totaal: alles}, **bewijs)
    return _uitkomst(opgave, {totaal: alles}, grens="hoogstens", grens_reden=(
        "Het verslag meldt alleen het totale dividend. Daarin kan dividend aan minderheidsaandeelhouders zitten."))


def _verdeling(opgave, alles):
    """Het verloop verdeelt hetzelfde totaal over onderdelen van het vermogen van de moeder en kent geen dividend aan de minderheid."""
    verloop, tabel, (start, eind, _) = opgave.verloop(), opgave.tabel["dividend_verloop"], opgave.periode
    kolom = any(lid == tabel["minderheid"] for *_, lid in verloop.bedragen)
    if verloop.minderheid and not kolom or _aan_minderheid(verloop, tabel, start, eind):
        return None
    for begrip in tabel["dividend"]:
        rij = {lid: w for (b, *periode, lid), w in verloop.bedragen.items() if b == begrip and periode == [start, eind]}
        delen = {lid: rij[lid] for lid in tabel["onderdelen"] if rij.get(lid)}
        if None not in rij.values() and rij.get(None) == alles == sum(delen.values()) == rij.get(tabel["moeder"], alles) and min(delen.values()) > 0:
            return {"uitleg": "Het verloop van het eigen vermogen verdeelt hetzelfde bedrag volledig over het vermogen van de aandeelhouders van de "
                              "moedermaatschappij en meldt geen dividend aan minderheidsaandeelhouders.",
                    "bevestiging": [{**opgave.feit(begrip, w, verloop.ids.get((begrip, start, eind, lid))), "lid": lid} for lid, w in delen.items()]}
    return None


def _aansluiting(opgave, alles):
    """De betaling is exact het te betalen dividend aan het begin, plus wat de moeder toekende, min het te betalen dividend aan het einde. Dat de
    beginschuld geheel van de moeder was, bewijst dit niet: dat blijft een aanname, ook als het verslag over twee jaar geen dividend aan de
    minderheid meldt."""
    verloop, tabel, (start, eind, _) = opgave.verloop(), opgave.tabel["dividend_verloop"], opgave.periode
    bedragen, moeder, schuld = verloop.bedragen, tabel["moeder"], tabel["te_betalen"]
    begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    toegekend = {b: bedragen[b, start, eind, moeder] for b in tabel["dividend"] if (b, start, eind, moeder) in bedragen}
    voor, na = (bedragen.get((schuld, "", dag, None)) for dag in (begin, eind))
    vorige = {van for _, van, tot, lid in bedragen if lid == moeder and van and tot == begin and _jaarlang(van, tot)}
    if len(toegekend) != 1 or None in (voor, na, *toegekend.values()) or len(vorige) != 1 or min(voor, na) < 0:
        return None
    (begrip, bedrag), (vorig,) = *toegekend.items(), vorige
    if voor + bedrag - na != alles or _aan_minderheid(verloop, tabel, vorig, eind) or any(
            _ander_dividend(bedragen, tabel, b, *jaar) for b in tabel["dividend"] for jaar in ((vorig, begin), (start, eind))):
        return None
    jaren = [boekjaar(date.fromisoformat(dag)) for dag in (begin, eind)]
    uitleg = ("De betaling is exact het te betalen dividend aan het begin van het jaar, plus het dividend dat het verloop van het eigen vermogen aan "
              "de aandeelhouders van de moedermaatschappij toekent, min het te betalen dividend aan het einde. Over "
              f"{jaren[0]} en {jaren[1]} meldt dat verloop geen afzonderlijk dividend aan minderheidsaandeelhouders.")
    aanname = {"aanname": {"jaren": jaren, "beginschuld": str(voor)}} if voor else {}
    return {"uitleg": uitleg + (f" AIMM neemt aan dat het te betalen dividend aan het begin van {jaren[1]} geheel van de eigen aandeelhouders was."
                                if aanname else ""), **aanname,
            "bevestiging": [opgave.feit(schuld, voor, verloop.ids.get((schuld, "", begin, None)), begin),
                            {**opgave.feit(begrip, bedrag, verloop.ids.get((begrip, start, eind, moeder))), "lid": moeder},
                            opgave.feit(schuld, na, verloop.ids.get((schuld, "", eind, None)), eind)]}


def _aan_minderheid(verloop, tabel, van, tot):
    """Of het verslag tussen deze dagen dividend aan de minderheid meldt. Een tegenstrijdige opgave telt als gemeld; nul niet."""
    return any(w != 0 and start and van <= start and eind <= tot and (
        b in tabel["dividend_minderheid"] or b in tabel["dividend"] and lid == tabel["minderheid"]) for (b, start, eind, lid), w in verloop.bedragen.items())


def _ander_dividend(bedragen, tabel, begrip, start, eind):
    """Of het verloop over dit jaar dividend meldt dat niet aantoonbaar van de moeder is: een afwijkend totaal, of zonder totaal een onbekende kolom."""
    rij = {lid: w for (b, *periode, lid), w in bedragen.items() if b == begrip and periode == [start, eind]}
    if None in rij:
        return rij[None] != rij.get(tabel["moeder"], 0)
    return any(w != 0 for lid, w in rij.items() if lid not in (tabel["moeder"], *tabel["onderdelen"]))


def _open_pakket(opgave):
    return {"reden": opgave.pakketreden + ".", "zonder_pakket": True}


def _getal(waarde):
    try:
        return Decimal(waarde)
    except (InvalidOperation, TypeError):
        return None


def _afwezig(opgave, soort):
    """Geen post voor deze betaling: nul als alle andere posten haar naar hun aard uitsluiten, anders open. Ook een post met saldo
    nul telt mee: daarin kunnen een betaling en een ontvangst tegen elkaar wegvallen."""
    if opgave.pakketreden:
        return _open_pakket(opgave)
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
