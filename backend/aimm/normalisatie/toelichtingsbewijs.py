"""Wat de toelichtingen van een bank bewijzen, getoetst aan de XBRL-feiten van hetzelfde verslag.

Alleen voor Europese banken en alleen over winst en eigen vermogen. De lezer geeft het bedrag dat de bank zelf aanwijst; hier
telt het pas als groep, jaar, valuta en teken kloppen en het binnen de afronding aansluit. De winst per aandeel controleert
de teller en wijst hem nooit aan. Elke indiening van hetzelfde verslag telt mee: spreekt een taalversie, een tweede tabel of
een XBRL-feit het bedrag tegen, dan geeft de toelichting geen bedrag, met de reden.
"""

from datetime import date
from decimal import Decimal
from itertools import product
from typing import NamedTuple

from . import koppeltabellen, xbrl
from .lezers import banktoelichting as lezer
from .lezers.xbrl import beste_feit
from .per_aandeel import TOELICHTING, _IFRS as _AANDEEL, _feit, _getal, _jaarlang

_IFRS = koppeltabellen.ifrs("gedeeld")["boekwaarde"]
_MOEDERWINST = koppeltabellen.ifrs("gedeeld")["winst_aandeelhouders"]
_AANDEELHOUDERS = koppeltabellen.ifrs("gedeeld")["eigen_vermogen"]["aandeelhouders"]
WINST, VERMOGEN = _IFRS["toelichting_winst"], (*_IFRS["toelichting_vermogen"], TOELICHTING)
_HALF = Decimal("0.5")


class Winstbewijs(NamedTuple):
    """De teller van de gewone winst per aandeel, met per indiening waar zij hem aanwijst, of de reden waarom die ontbreekt.
    `genoemd`: elke teller die een toelichting aanwijst, ook als hij niet als bewijs telt."""
    waarde: Decimal | None
    marge: Decimal | None
    toelichtingen: dict
    reden: str | None = None
    genoemd: tuple = ()


def _marge(feit):
    return _HALF.scaleb(-feit.decimalen) if type(feit.decimalen) is int else Decimal(0)


def _feiten(verzameling, pub, begrip, start, eind):
    """De feiten zonder uitsplitsing van dit begrip over het boekjaar."""
    return [f for f in verzameling["uitsplitsingen"][None].get(pub, ())
            if f.begrip == begrip and f.periode and (f.periode[0], f.periode[1].isoformat()) == (start, eind)]


def _sluit(teller, per_aandeel, marge):
    """Of winst ÷ gewogen aantal binnen alle afrondingen de gerapporteerde winst per aandeel geeft."""
    winst, aantal = teller.winst, teller.aantal
    if aantal.waarde <= aantal.stap / 2:
        return False
    uitkomsten = [(winst.waarde + a * winst.stap / 2) / (aantal.waarde + b * aantal.stap / 2) for a, b in product((-1, 1), repeat=2)]
    return min(uitkomsten) <= per_aandeel + marge and max(uitkomsten) >= per_aandeel - marge


def winst(publicaties, verzameling, boeken, eind, bron, bestanden):
    """`Winstbewijs` uit alle indieningen van het verslag samen. `boeken`: per publicatie de bedragen per (begrip, start, eind,
    valuta, kolom)."""
    gelezen = [(pub, blok, lezer.winst(html, taal, date.fromisoformat(eind).year, valuta)) for pub in publicaties
               for valuta in {k[3] for k in boeken[pub] if (k[0], k[2], k[4]) == (_MOEDERWINST, eind, None)}
               for blok, taal, html in verzameling["toelichtingen"][WINST].get(pub, ())]
    bewijs = _bewijs(publicaties, verzameling, boeken, eind, bron, bestanden, gelezen)
    genoemd = tuple(t.winst for *_, g in gelezen for t in g.tellers)
    return (Winstbewijs(None, None, {}, bewijs) if isinstance(bewijs, str) else bewijs)._replace(genoemd=genoemd)


def _bewijs(publicaties, verzameling, boeken, eind, bron, bestanden, gelezen):
    """Het bewijs, of de reden waarom de toelichtingen de teller niet eenduidig aanwijzen."""
    if any(b["eind"] == eind for b in xbrl.onbereikbaar(bestanden, pakketten=False)):
        return "Een andere indiening van dit jaarverslag was niet op te halen. Of zij hetzelfde bedrag noemt, staat niet vast."
    tellers, toelichtingen = [], {}
    for pub in publicaties:
        moeder = [(k, w) for k, w in boeken[pub].items() if (k[0], k[2], k[4]) == (_MOEDERWINST, eind, None) and k[1] and _jaarlang(k[1], eind)]
        if len(moeder) != 1 or moeder[0][1][0] is None:
            return "De winst van de moedermaatschappij staat niet eenduidig als XBRL-bedrag in elke indiening van het verslag."
        ((_, start, _, valuta, _), (moederwinst, marge, _)), = moeder
        if any(f.begrip == _IFRS["winst_per_aandeel"] and f.uitsplitsing and f.uitsplitsing != {_AANDEEL["soortas"]: _AANDEEL["gewoon"]}
               and f.periode and f.periode[1].isoformat() == eind for f in verzameling["per_aandeel"].get(pub, ())):
            return "Het verslag meldt de gewone winst per aandeel per soort aandelen. Eén teller bewijst dan niet het totaal."
        gemeld = [f for f in _feiten(verzameling, pub, _IFRS["winst_per_aandeel"], start, eind) if f.valuta_per_aandeel == valuta]
        per_aandeel, ruimte = beste_feit([(_getal(f.waarde), _marge(f)) for f in gemeld]) if gemeld else (None, None)
        if per_aandeel is None:
            return "De gewone winst per aandeel ontbreekt als XBRL-bedrag of spreekt zichzelf tegen."
        aantallen = [(_getal(f.waarde), _marge(f)) for f in _feiten(verzameling, pub, _IFRS["gewogen_aantal"], start, eind)]
        blokken = [(blok, g) for p, blok, g in gelezen if p == pub]
        if not blokken:
            return "Het verslag bevat geen gemarkeerde toelichting op de winst per aandeel."
        for blok, toelichting in blokken:
            if toelichting.reden:
                return toelichting.reden
            if not all(b.past(moederwinst, marge) for b in toelichting.moederwinst):
                return "De toelichting op de winst per aandeel noemt een andere winst van de moedermaatschappij dan de XBRL-feiten."
            for teller in toelichting.tellers:
                verschil = None if teller.winst.past(moederwinst, marge) else moederwinst - teller.winst.waarde
                verklaring = teller.aanwijzing if teller.aanpassingen else toelichting.verschil
                # Een tag kan preciezer heten dan het verslag drukt; de deling sluit dan op het gedrukte bedrag.
                if not _sluit(teller, per_aandeel, max(ruimte, teller.per_aandeel.stap / 2)) or not teller.per_aandeel.past(per_aandeel, ruimte) or not all(
                        w is not None and teller.aantal.past(w, m) for w, m in aantallen):
                    return "De teller in de toelichting sluit niet aan op de gerapporteerde gewone winst per aandeel en het gewogen aantal aandelen."
                if verschil is not None and (verschil < 0 or not verklaring):
                    return "De toelichting verklaart het verschil tussen haar teller en de winst van de moedermaatschappij niet."
                # Bij een gelijk bedrag blijft het XBRL-feit de bron; de toelichting bewijst dan alleen de betekenis.
                tellers.append((teller.winst.waarde if verschil is not None else moederwinst,
                                teller.winst.stap / 2 if verschil is not None else marge))
                toelichtingen.setdefault(pub, {
                    **_vindplaats(bron, pub, "Toelichting op de winst per aandeel", WINST, blok, teller.winst), "aanwijzing": teller.aanwijzing,
                    "aantal": _gedrukt(teller.aantal), "per_aandeel": _gedrukt(teller.per_aandeel),
                    "aansluiting": _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start, eind), _IFRS["winst_per_aandeel"],
                                         per_aandeel, valuta, gemeld[0].id),
                    **({"verschil": {"waarde": f"{verschil:f}", "verklaring": verklaring,
                                     "regels": [_gedrukt(b) for b in teller.aanpassingen]}} if verschil is not None else {})})
    waarde, marge = beste_feit(tellers)
    if waarde is None:
        return "De tabellen of taalversies van het verslag wijzen verschillende bedragen als teller aan."
    return Winstbewijs(waarde, marge, {pub: {**t, "versies": [
        {k: ander[k] for k in ("referentie", "gedrukt", "regel", "link")} for p, ander in toelichtingen.items() if p != pub]}
        for pub, t in toelichtingen.items()})


def instrumenten(publicaties, verzameling, boeken, staten, eind, bron):
    """Per publicatie de eigen begrippen van het verslag die aantoonbaar een ander instrument dan een gewoon aandeel zijn.

    De tabel in de toelichting noemt het instrument met zijn stand op de balansdatum, binnen een optelling die sluit op het eigen
    vermogen van de aandeelhouders. Het begrip is het enige onderdeel met dat bedrag in de rekenrelaties van hetzelfde totaal.
    Noemt een toelichting, taalversie of XBRL-feit een andere stand of valuta, dan bewijzen zij samen niets."""
    munten = {k[3] for pub in publicaties for k in boeken[pub] if (k[0], k[2], k[4]) == (_AANDEELHOUDERS, eind, None)}
    if len(munten) != 1:
        return {}
    valuta, = munten
    gevonden, genoemd = {}, []
    for pub in publicaties:
        for begrip in VERMOGEN:
            for blok, taal, html in verzameling["toelichtingen"][begrip].get(pub, ()):
                gelezen = lezer.andere_instrumenten(html, taal, eind, valuta)
                if not gelezen.leesbaar:
                    return {}
                gevonden.setdefault(pub, []).extend((begrip, blok, r) for r in gelezen.instrumenten)
                genoemd += gelezen.genoemd
    standen_van = {r.bedrag.waarde for regels in gevonden.values() for *_, r in regels}
    if len(standen_van) != 1:
        return {}
    stand = next(r.bedrag for regels in gevonden.values() for *_, r in regels)
    if not all(stand.past(b.waarde, b.stap / 2) for b in genoemd):
        return {}
    bekend = {b for groep in ("gewoon_kapitaal", "algemeen_kapitaal", "reserves", "andere_instrumenten") for b in _IFRS[groep]}
    standen = {pub: {b: (w, m) for (b, start, dag, munt, lid), (w, m, _) in boeken[pub].items()
                     if (start, dag, munt, lid) == ("", eind, valuta, None)} for pub in publicaties}
    uit = {}
    for pub, regels in gevonden.items():
        hier = {b: s for b, s in standen[pub].items() if s[0] is not None}
        if not regels or _AANDEELHOUDERS not in hier or not all(r.totaal.past(*hier[_AANDEELHOUDERS]) for *_, r in regels):
            continue
        begripblok, blok, regel = regels[0]
        delen = {d: w for staat in staten[pub][0] for d, w in staat.get(_AANDEELHOUDERS, {}).items()}
        zelfde = [d for d in delen if d in hier and stand.past(*hier[d])]
        if len(zelfde) == 1 and zelfde[0] not in bekend and delen[zelfde[0]] == 1:
            uit[pub] = {zelfde[0]: {**_vindplaats(bron, pub, "Toelichting op het eigen vermogen", begripblok, blok, regel.bedrag),
                                    "totaal": _gedrukt(regel.totaal)}}
    # Een indiening die hetzelfde begrip met een andere stand meldt, spreekt het bewijs van alle indieningen tegen.
    if any(s[b][0] is None or not stand.past(*s[b]) for s in standen.values() for t in uit.values() for b in t if b in s):
        return {}
    return uit


def _gedrukt(bedrag):
    return {"regel": bedrag.regel, "kolom": bedrag.kolom, "gedrukt": bedrag.gedrukt, "waarde": f"{bedrag.waarde:f}"}


def _vindplaats(bron, pub, naam, begrip, blok, bedrag):
    """Verslag, tekstblok en tabelregel van een bedrag, zodat het als tabelbedrag herkenbaar blijft."""
    _, _, link, reden = bron.feit(pub.referentie, None, pub.verslagperiode, None, begrip, blok=blok)
    return {"naam": naam, "begrip": begrip, "referentie": pub.referentie, "link": link, "link_reden": reden, **_gedrukt(bedrag)}
