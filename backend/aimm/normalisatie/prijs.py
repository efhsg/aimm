"""De gegevens bij een beursnotering: slotkoers, wisselkoers, splitsingen, dividend per aandeel en de verhandelde eenheid.

Zij staan los van de jaarcijfers. De applicatie haalt de bronnen op die `bronnen` noemt en bewaart ze per notering.
"""

from datetime import date
from decimal import Decimal

from ..noteringen import hoofdvaluta
from . import historie, koersreeks
from .lezers import identificatie as lezer
from .lezers.prijs import dagkoersen, dividenden, slotkoersen, splitsingen

# Het antwoord zelf zegt niet vanaf welke dag de splitsingen zijn opgevraagd; de naam van de bron legt dat vast.
_SPLITSINGEN_VANAF, _EERDER_VANAF = "1900-01-01", "1990-01-01"
KOERS, SPLITSINGEN, DIVIDEND, EENHEID, HANDEL = "koers", f"splitsingen {_SPLITSINGEN_VANAF}", "dividend", "eenheid", "handel"
_EERDERE_SPLITSINGEN = "splitsingen"


def bronnen(reeks, isin, code, valuta):
    """Per bron van deze notering haar soort en identificatie."""
    uit = {KOERS: ("koersen", code), SPLITSINGEN: ("splitsingen", (code, _SPLITSINGEN_VANAF)),
           DIVIDEND: ("dividenden", code), HANDEL: ("handel", isin), EENHEID: ("effect", isin)}
    if paar := _paar(reeks, valuta):
        uit[_wisselbron(paar)] = ("koersen", f"{''.join(paar)}.FOREX")
    return uit


def _paar(reeks, valuta):
    """(koersvaluta, winstvaluta) als die verschillen: de wisselkoers geeft één koersvaluta in de winstvaluta. Zonder
    winst per aandeel telt de valuta van de boekwaarde."""
    van, reeks = hoofdvaluta(valuta)[0], reeks or {}
    naar = (reeks.get("per_aandeel") or {}).get("winst", {}).get("valuta") or (reeks.get("boekwaarde") or {}).get("valuta")
    return (van, naar) if naar and naar != van else None


def _wisselbron(paar):
    # Met het valutapaar in de naam telt een bewaarde koers nooit voor een andere valuta.
    return f"wisselkoers {''.join(paar)}"


def onvolledig(bron, bestanden, vandaag):
    """Of een bewaarde koersreeks hooguit een maand beslaat, zoals eerdere versies haar ophaalden, of de nieuwste dag mist:
    vandaag, buiten het weekend, en voor een wisselkoers ook de koersdatum. De bron kan die dag later alsnog leveren."""
    if bron in (SPLITSINGEN, DIVIDEND):
        # Een nieuwe koers kan al gesplitst of ex-dividend zijn; deze bronnen moeten dan even nieuw zijn.
        bron = KOERS
    if bron in (EENHEID, HANDEL) or not {KOERS, bron} <= bestanden.keys():
        return False
    dagen, koersdagen = (slotkoersen(bestanden[b].inhoud) for b in (bron, KOERS))
    kort = (date.fromisoformat(max(dagen)) - date.fromisoformat(min(dagen))).days <= 31
    return kort or max(koersdagen) not in dagen or vandaag.weekday() < 5 and max(dagen) < vandaag.isoformat()


# Hoeveel FIRDS over het begin van de notering bevestigt.
_ZEKERHEID = {"onbevestigd": 0, "vervangen": 1, "wisseling": 1, "beurs": 2}


def controleer(soort, bestand, vorige, isin, code):
    """ValueError als een zojuist opgehaald bestand niet bruikbaar is of een eerdere bevestiging van FIRDS mist; het
    vervangt dan het vorige bestand niet."""
    if soort == "koersen":
        if not slotkoersen(bestand.inhoud):
            raise ValueError("EODHD noemt geen slotkoers.")
    elif soort == "splitsingen":
        splitsingen(bestand.inhoud)
    elif soort == "dividenden":
        # Een lege of ingekorte reeks bewijst niet dat eerdere dividenden zijn vervallen.
        tot = vorige and vorige.opgehaald_op.date().isoformat()
        nu, eerder = (len({d[0] for d in dividenden(b.inhoud) if not tot or d[0] <= tot}) if b else 0 for b in (bestand, vorige))
        if nu < eerder:
            raise ValueError(f"EODHD noemt nu {nu} van de {eerder} eerder geleverde dividenden.")
    elif soort == "handel":
        nu, eerder = (_ZEKERHEID[koersreeks.begin(lezer.handel(b.inhoud), isin, lezer.beurscode(code))["soort"]] if b else 0
                      for b in (bestand, vorige))
        if nu < eerder:
            raise ValueError("ESMA FIRDS bevestigt het begin van de notering nu niet.")
    elif not lezer.cfi(bestand.inhoud) and vorige and lezer.cfi(vorige.inhoud):
        raise ValueError("ESMA FIRDS noemt de CFI-code nu niet.")


def normaliseer(bestanden, reeks, isin, code, valuta):
    """De bewaarde bestanden van één notering in één vorm. Wat ontbreekt, heeft een reden."""
    koers = _koers(bestanden.get(KOERS), valuta)
    paar, splits = _paar(reeks, valuta), _splitsingen(bestanden)
    begin = _begin(bestanden.get(HANDEL), isin, code, ((reeks or {}).get("per_aandeel") or {}).get("vervanging"))
    dagen = dagkoersen(bestanden[KOERS].inhoud) if KOERS in bestanden else {}
    hoofd, deler = hoofdvaluta(valuta)
    verloop = koersreeks.vergelijkbaar(dagen, deler, begin, splits)

    def wisselkoersen(naar):
        return bestanden.get(_wisselbron((hoofd, naar)))

    return {"notering": {"isin": isin, "code": code, "valuta": valuta}, "koers": koers,
            "wisselkoers": _wisselkoers(bestanden.get(_wisselbron(paar)), koers, paar, reeks["per_aandeel"]["winst"]["eind"]) if paar else None,
            "splitsingen": splits, "begin": begin,
            "reeks": verloop, "dividend": _dividend(bestanden.get(DIVIDEND), verloop["punten"], splits.get("lijst", []), dagen),
            "historie": historie.normaliseer(reeks, dagen, deler, begin, verloop["grenzen"], splits, wisselkoersen),
            "tussentijds": historie.tussentijds(reeks, dagen, deler, splits),
            "eenheid": _eenheid(bestanden.get(EENHEID), isin)}


def _koers(bestand, valuta):
    if bestand is None:
        return {"reden": "Er is nog geen slotkoers opgehaald."}
    datum, bron = max(slotkoersen(bestand.inhoud).items())
    hoofd, deler = hoofdvaluta(valuta)
    return {"waarde": str(bron / deler), "valuta": hoofd, "bronwaarde": str(bron), "bronvaluta": valuta,
            "datum": datum, "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _begin(bestand, isin, code, vervanging):
    """Wat FIRDS over het begin zegt; zwijgt FIRDS, dan telt een vervanging van aandelen uit het opgeslagen jaarverslag."""
    if bestand is None:
        begin = {"soort": "onbevestigd", "reden": "ESMA FIRDS heeft nog geen gegevens geleverd, dus ook een eerdere ISIN is niet uitgesloten."}
    else:
        begin = {**koersreeks.begin(lezer.handel(bestand.inhoud), isin, lezer.beurscode(code)),
                 "opgehaald_op": bestand.opgehaald_op.isoformat()}
    return koersreeks.na_vervanging(begin, vervanging) if vervanging and begin["soort"] == "onbevestigd" else begin


def _wisselkoers(bestand, koers, paar, boekjaareinde):
    if "reden" in koers:
        return {"reden": koers["reden"]}
    van, naar = paar
    dagen = slotkoersen(bestand.inhoud) if bestand else {}
    waarde = dagen.get(koers["datum"])
    stand = {"van": van, "naar": naar, "datum": koers["datum"]}
    if waarde is None:
        # Alleen dan zoekt de analyse een eerdere dag met een koers en een wisselkoers, na het boekjaar van de winst.
        eerder = {dag: str(w) for dag, w in dagen.items() if boekjaareinde < dag < koers["datum"]}
        return {**stand, "reden": f"De wisselkoers van {van} naar {naar} op de koersdatum ontbreekt.", "eerder": eerder,
                **({"opgehaald_op": bestand.opgehaald_op.isoformat()} if bestand else {})}
    return {**stand, "waarde": str(waarde), "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _splitsingen(bestanden):
    vanaf, bestand = _SPLITSINGEN_VANAF, bestanden.get(SPLITSINGEN)
    if bestand is None:
        # Een bestand van een eerdere versie blijft bruikbaar voor de periode die het dekt.
        vanaf, bestand = _EERDER_VANAF, bestanden.get(_EERDERE_SPLITSINGEN)
    if bestand is None:
        return {"reden": "De splitsingshistorie is niet opgehaald."}
    return {"vanaf": vanaf, "tot": bestand.opgehaald_op.date().isoformat(), "opgehaald_op": bestand.opgehaald_op.isoformat(),
            # Een regel van 1 voor 1 verandert het aantal aandelen niet en is voor geen enkele uitkomst een splitsing.
            "lijst": [{"datum": datum, "nieuw": str(nieuw), "oud": str(oud)}
                      for datum, nieuw, oud in splitsingen(bestand.inhoud) if nieuw != oud]}


def _dividend(bestand, punten, splits, dagen):
    """Elk dividend per aandeel met een ex-datum na de eerste en tot en met de laatste dag van de lijn, op de aandelenbasis van de lijn,
    en in `ontbreekt` de dagen waarop de reeks aantoonbaar onvolledig is."""
    if bestand is None:
        return {"reden": "De dividendreeks is niet opgehaald."}
    lijst = []
    # Een splitsing na de laatste koers zit nog niet in de lijn.
    later = _factor(splits, lambda s: s["datum"] > punten[-1][0])
    for datum, bedrag, destijds, bronvaluta in dividenden(bestand.inhoud) if punten else ():
        if not punten[0][0] < datum <= punten[-1][0]:
            continue
        valuta, deler = hoofdvaluta(bronvaluta)
        # EODHD rekent het bedrag om naar het aandeel van nu; samen met de splitsingen moet het bedrag van destijds dat bevestigen.
        # Is de ex-datum ook de dag van de splitsing, dan zegt de reeks niet op welke basis het bedrag van destijds staat.
        verwacht = [(bedrag if destijds is None else destijds) * _factor(splits, telt)
                    for telt in (lambda s: s["datum"] > datum, lambda s: s["datum"] >= datum)]
        lijst.append({"datum": datum, "waarde": str(bedrag / later / deler), "valuta": valuta,
                      **({} if any(abs(v - bedrag) <= max(Decimal("0.00001"), bedrag / 200) for v in verwacht) else {"onzeker": True})})
    gemist = _gemist(dagen, punten, splits, [d["datum"] for d in lijst])
    return {"lijst": lijst, "ontbreekt": gemist, "tot": bestand.opgehaald_op.date().isoformat(), "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _gemist(dagen, punten, splits, exdagen):
    """De dagen waarop de gecorrigeerde koers een dividend verwerkt dat niet in de dividendreeks staat.

    EODHD verlaagt de gecorrigeerde koersen vóór elke ex-datum. Zo volgt uit de koersreeks zelf of de dividendreeks volledig is,
    ook als die leeg is. Zonder gecorrigeerde koers is dat niet na te gaan."""
    stappen, vrij = [], sorted(exdagen)
    reeks = [(p[0], *dagen[p[0]]) for p in punten]
    for (vorige, koers, gecorrigeerd), (dag, koers_na, gecorrigeerd_na) in zip(reeks, reeks[1:]):
        if any(vorige < s["datum"] <= dag for s in splits):
            continue
        if not gecorrigeerd or not gecorrigeerd_na:
            stappen.append((dag, None))
        # De gecorrigeerde koers heeft vier decimalen; een kleinere stap kan afronding zijn.
        elif 1 - (stap := (gecorrigeerd / koers) / (gecorrigeerd_na / koers_na)) > Decimal("0.0002") * (1 / gecorrigeerd + 1 / gecorrigeerd_na):
            if eigen := [x for x in vrij if vorige < x <= dag]:
                vrij = [x for x in vrij if x not in eigen]
            else:
                stappen.append((dag, stap))
    gemist = []
    for dag, stap in stappen:
        def afstand(ander):
            return abs(date.fromisoformat(ander) - date.fromisoformat(dag)).days

        # De koersreeks kan hetzelfde dividend of dezelfde splitsing op een andere dag verwerken.
        if stap and any(afstand(s["datum"]) <= 31 and abs(stap * Decimal(s["nieuw"]) / Decimal(s["oud"]) - 1) < Decimal("0.01") for s in splits):
            continue
        if stap and vrij and afstand(dichtbij := min(vrij, key=afstand)) <= 31:
            vrij.remove(dichtbij)
        else:
            gemist.append(dag)
    return gemist


def _factor(splits, telt):
    """Waarmee een bedrag per aandeel van vóór deze splitsingen op de basis van erna komt."""
    uit = Decimal(1)
    for s in filter(telt, splits):
        uit = uit * Decimal(s["oud"]) / Decimal(s["nieuw"])
    return uit


def _eenheid(bestand, isin):
    if bestand is None:
        return {"isin": isin, "soort": None, "reden": "De CFI-code is niet opgehaald bij ESMA FIRDS."}
    stand = {"isin": isin, "opgehaald_op": bestand.opgehaald_op.isoformat()}
    try:
        codes = lezer.cfi(bestand.inhoud, isin)
    except (KeyError, TypeError, ValueError):
        return {**stand, "soort": None, "reden": "ESMA FIRDS gaf geen eenduidig antwoord bij dit ISIN."}
    soorten = {lezer.effectsoort(code) for code in codes}
    if not codes:
        reden = "ESMA FIRDS noemt geen CFI-code bij dit ISIN."
    elif len(soorten) > 1:
        reden = "ESMA FIRDS noemt verschillende soorten effecten bij dit ISIN."
    elif soorten == {None}:
        reden = "De CFI-code wijst geen gewoon aandeel, preferent aandeel of certificaat aan."
    else:
        return {**stand, "cfi": codes, "soort": soorten.pop()}
    return {**stand, "cfi": codes, "soort": None, "reden": reden}
