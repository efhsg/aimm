"""De gegevens bij een beursnotering: slotkoers, wisselkoers, splitsingen, dividend per aandeel en de verhandelde eenheid.

Zij staan los van de jaarcijfers. De applicatie haalt de bronnen op die `bronnen` noemt en bewaart ze per notering.
"""

from bisect import bisect_left
from datetime import date, timedelta
from decimal import Decimal
from functools import cache

from ..brondata import Bronstand
from ..noteringen import hoofdvaluta
from . import historie, koersreeks, rente, wissel
from .lezers import identificatie as lezer
from .lezers.prijs import dagkoersen, dividenden, slotkoersen, splitsingen

# Het antwoord zelf zegt niet vanaf welke dag de splitsingen zijn opgevraagd; de naam van de bron legt dat vast.
_SPLITSINGEN_VANAF, _EERDER_VANAF = "1900-01-01", "1990-01-01"
KOERS, SPLITSINGEN, DIVIDEND, EENHEID, HANDEL = "koers", f"splitsingen {_SPLITSINGEN_VANAF}", "dividend", "eenheid", "handel"
_EERDERE_SPLITSINGEN = "splitsingen"
# Wie een gegeven leverde. Analyse zet deze naam in de herkomst van elk cijfer dat erop rust.
_KOERSDIENST, _REGISTER = {"bron": "EODHD"}, {"bron": "ESMA FIRDS"}


def bronnen(reeks, isin, code, valuta):
    """Per bron van deze notering haar soort en identificatie."""
    uit = {KOERS: ("koersen", code), SPLITSINGEN: ("splitsingen", (code, _SPLITSINGEN_VANAF)),
           DIVIDEND: ("dividenden", code), HANDEL: ("handel", isin), EENHEID: ("effect", isin)}
    if paar := _paar(reeks, valuta):
        uit[_wisselbron(paar)] = ("koersen", _wisselcode(paar))
    return uit


def koersbegin(bestanden):
    """De eerste dag waarvan een slotkoers is geleverd, of None. De lijn op Prijs kan later beginnen, nooit eerder."""
    return min(slotkoersen(bestanden[KOERS].inhoud)) if KOERS in bestanden else None


def _paar(reeks, valuta):
    """(koersvaluta, winstvaluta) als die verschillen: de wisselkoers geeft één koersvaluta in de winstvaluta. Zonder
    winst per aandeel telt de valuta van de boekwaarde."""
    van, reeks = hoofdvaluta(valuta)[0], reeks or {}
    naar = (reeks.get("per_aandeel") or {}).get("winst", {}).get("valuta") or (reeks.get("boekwaarde") or {}).get("valuta")
    return (van, naar) if naar and naar != van else None


def _wisselbron(paar):
    # Met het valutapaar in de naam telt een bewaarde koers nooit voor een andere valuta.
    return f"wisselkoers {''.join(paar)}"


def _wisselcode(paar):
    return f"{''.join(paar)}.FOREX"


def loopt_achter(bron, bestanden):
    """Of dit een splitsings- of dividendreeks is die vóór het koersbestand is opgevraagd. Een later koersbestand kan voor elke dag, ook een
    eerdere handelsdag, een splitsing of dividend verwerken die de reeks nog niet noemt. De reeks bevestigt dan geen enkele dag."""
    return bron in (SPLITSINGEN, _EERDERE_SPLITSINGEN, DIVIDEND) and {KOERS, bron} <= bestanden.keys() and bestanden[bron].opgehaald_op < bestanden[KOERS].opgehaald_op


def bronkern(bron, bestand):
    """De eerste en laatste dag met een slotkoers van het koersbestand, die Opslag ernaast bewaart zodat `onvolledig` het niet hoeft te lezen."""
    return _bereik(bestand) if bron == KOERS else None


def _bereik(bestand):
    if isinstance(bestand, Bronstand) and bestand.kern:
        return bestand.kern
    dagen = slotkoersen(bestand.inhoud)
    return [min(dagen), max(dagen)]


def onvolledig(bron, bestanden, vandaag):
    """Of een bewaarde koersreeks hooguit een maand beslaat, zoals eerdere versies haar ophaalden, of de nieuwste dag mist:
    vandaag, buiten het weekend, en voor een wisselkoers ook de koersdatum. De bron kan die dag later alsnog leveren.
    FIRDS is onvolledig zonder de namen van de effecten, die eerdere versies niet opvroegen; `wissel` koppelt daarmee de soorten."""
    if bron == HANDEL:
        return not any(r.naam for r in lezer.handel(bestanden[bron].inhoud))
    if bron in (SPLITSINGEN, DIVIDEND, EENHEID) or rente.is_rente(bron) or not {KOERS, bron} <= bestanden.keys():
        return False
    eerste, laatste = _bereik(bestanden[bron])
    kort = (date.fromisoformat(laatste) - date.fromisoformat(eerste)).days <= 31
    mist_koersdag = bron != KOERS and _bereik(bestanden[KOERS])[1] not in slotkoersen(bestanden[bron].inhoud)
    return kort or mist_koersdag or vandaag.weekday() < 5 and laatste < vandaag.isoformat()


# Hoeveel FIRDS over het begin van de notering bevestigt.
_ZEKERHEID = {"onbevestigd": 0, "vervangen": 1, "wisseling": 1, "beurs": 2}


def controleer(soort, bestand, vorige, isin, code, valuta, bestanden):
    """ValueError als een zojuist opgehaald bestand niet bruikbaar is of een eerdere bevestiging van FIRDS mist; het
    vervangt dan het vorige bestand niet. `bestanden` zijn de geldende bestanden van deze notering: aan de koers en splitsingen
    daarin blijkt of een verdwenen dividend een correctie van de bron is."""
    if soort == "koersen":
        if not slotkoersen(bestand.inhoud):
            raise ValueError("EODHD noemt geen slotkoers.")
    elif soort == "splitsingen":
        splitsingen(bestand.inhoud)
    elif soort == "dividenden":
        nu, eerder = dividenden(bestand.inhoud), _leesbaar(vorige) if vorige else None
        if not eerder:
            return
        tot = vorige.opgehaald_op.date().isoformat()
        weg = _weggevallen(_per_dag(eerder, tot), _per_dag(nu, tot))
        if weg and (dag := _onbevestigd_weg(weg, nu, eerder, tot, bestanden, valuta)):
            raise ValueError(f"EODHD noemt een eerder geleverd dividend niet of niet volledig meer (ex-datum {dag}).")
    elif soort == "handel":
        nu, eerder = (_ZEKERHEID[koersreeks.begin(lezer.handel(b.inhoud), isin, lezer.beurscode(code))["soort"]] if b else 0
                      for b in (bestand, vorige))
        if nu < eerder:
            raise ValueError("ESMA FIRDS bevestigt het begin van de notering nu niet.")
        if vorige and (weg := koersreeks.verdwenen(*(lezer.handel(b.inhoud) for b in (vorige, bestand)), lezer.beurscode(code))):
            raise ValueError(f"ESMA FIRDS noemt {' en '.join(weg)} op deze beurs nu niet.")
    elif not lezer.cfi(bestand.inhoud) and vorige and lezer.cfi(vorige.inhoud):
        raise ValueError("ESMA FIRDS noemt de CFI-code nu niet.")


def normaliseer(bestanden, reeks, isin, code, valuta):
    """De bewaarde bestanden van één notering, met de rente in de valuta van de kas, in één vorm. Wat ontbreekt, heeft een reden."""
    koers = _koers(bestanden.get(KOERS), valuta)
    paar = _paar(reeks, valuta)
    dagen = dagkoersen(bestanden[KOERS].inhoud) if KOERS in bestanden else {}
    splits = _splitsingen(bestanden, dagen)
    begin = _begin(bestanden.get(HANDEL), isin, code, (reeks or {}).get("per_aandeel") or {}, splits)
    hoofd, deler = hoofdvaluta(valuta)
    verloop = koersreeks.vergelijkbaar(dagen, deler, begin, splits)

    def wisselkoersen(naar):
        return bestanden.get(_wisselbron((hoofd, naar)))

    boekjaren = historie.normaliseer(reeks, dagen, deler, begin, verloop["grenzen"], splits, wisselkoersen)
    jaarwinsten = historie.jaarwinsten(reeks, dagen, begin, verloop["grenzen"], splits)

    return {"notering": {"isin": isin, "code": code, "valuta": valuta}, "koers": koers,
            "wisselkoers": _wisselkoers(bestanden.get(_wisselbron(paar)), koers, paar, reeks["per_aandeel"]["winst"]["eind"]) if paar else None,
            "splitsingen": splits, "begin": begin,
            "reeks": verloop, "dividend": {**_KOERSDIENST, "reden": "De dividendreeks is ouder dan de koers en kan een dividend missen.",
                                          "opgehaald_op": bestanden[DIVIDEND].opgehaald_op.isoformat()} if loopt_achter(DIVIDEND, bestanden)
            else _dividend(bestanden.get(DIVIDEND), verloop["punten"], splits.get("lijst", []), dagen),
            "historie": boekjaren,
            "jaarwinsten": jaarwinsten, "wisselkoersen": _dagwisselkoersen(jaarwinsten, verloop["punten"], hoofd, wisselkoersen),
            "wisselbronnen": _wisselbronnen((*boekjaren, *(j["voor"] for j in boekjaren if "voor" in j), *jaarwinsten), hoofd, wisselkoersen),
            "tussentijds": historie.tussentijds(reeks, dagen, deler, splits),
            "eenheid": _eenheid(bestanden.get(EENHEID), isin), "rente": rente.normaliseer(reeks, bestanden)}


def _koers(bestand, valuta):
    if bestand is None:
        return {**_KOERSDIENST, "reden": "Er is nog geen slotkoers opgehaald."}
    datum, bron = max(slotkoersen(bestand.inhoud).items())
    hoofd, deler = hoofdvaluta(valuta)
    return {**_KOERSDIENST, "waarde": str(bron / deler), "valuta": hoofd, "bronwaarde": str(bron), "bronvaluta": valuta,
            "datum": datum, "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _begin(bestand, isin, code, aandeel, splitsingen):
    """Wat FIRDS over het begin zegt; zwijgt FIRDS, dan telt een vervanging van aandelen uit het opgeslagen jaarverslag.
    Kreeg het aandeel op deze beurs een nieuwe ISIN, dan beslist `wissel` of de reeks doorloopt."""
    vervanging = aandeel.get("vervanging")
    if bestand is None:
        begin = {"soort": "onbevestigd", "reden": "ESMA FIRDS heeft nog geen gegevens geleverd, dus ook een eerdere ISIN is niet uitgesloten."}
    else:
        regels, beurs = lezer.handel(bestand.inhoud), lezer.beurscode(code)
        begin = {**wissel.begin(koersreeks.begin(regels, isin, beurs), regels, isin, beurs, aandeel, splitsingen),
                 "opgehaald_op": bestand.opgehaald_op.isoformat()}
    return {**_REGISTER, **(koersreeks.na_vervanging(begin, vervanging) if vervanging and begin["soort"] == "onbevestigd" else begin)}


def _wisselkoers(bestand, koers, paar, boekjaareinde):
    if "reden" in koers:
        return {"reden": koers["reden"]}
    van, naar = paar
    dagen = slotkoersen(bestand.inhoud) if bestand else {}
    waarde = dagen.get(koers["datum"])
    stand = {**_KOERSDIENST, "van": van, "naar": naar, "datum": koers["datum"]}
    if waarde is None:
        # Alleen dan zoekt de analyse een eerdere dag met een koers en een wisselkoers, na het boekjaar van de winst.
        eerder = {dag: str(w) for dag, w in dagen.items() if boekjaareinde < dag < koers["datum"]}
        return {**stand, "reden": f"De wisselkoers van {van} naar {naar} op de koersdatum ontbreekt.", "eerder": eerder,
                **({"opgehaald_op": bestand.opgehaald_op.isoformat()} if bestand else {})}
    return {**stand, "waarde": str(waarde), "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _dagwisselkoersen(jaarwinsten, punten, hoofd, wisselkoersen):
    """Per winstvaluta de wisselkoers op elke koersdag vanaf het eerste bekende jaarverslag, voor zover geleverd."""
    vanaf = min((j["bekend"]["op"] for j in jaarwinsten), default=None)
    uit = {}
    for valuta in {b["valuta"] for j in jaarwinsten for b in j.get("bedragen", {}).values()} - {hoofd}:
        if bestand := wisselkoersen(valuta):
            dagen = slotkoersen(bestand.inhoud)
            uit[valuta] = {dag: str(dagen[dag]) for dag, _ in punten if dag >= vanaf and dag in dagen}
    return uit


def _wisselbronnen(jaren, hoofd, wisselkoersen):
    """Per winstvaluta wie de wisselkoersen leverde, onder welke code en wanneer."""
    valutas = {b["valuta"] for j in jaren for b in j.get("bedragen", {}).values()} - {hoofd}
    return {valuta: {**_KOERSDIENST, "code": _wisselcode((hoofd, valuta)), "opgehaald_op": bestand.opgehaald_op.isoformat()}
            for valuta in sorted(valutas) if (bestand := wisselkoersen(valuta))}


def _splitsingen(bestanden, dagen, dividendreeks=None):
    # Een bestand van een eerdere versie blijft bruikbaar voor de periode die het dekt.
    vanaf, bron = (_SPLITSINGEN_VANAF, SPLITSINGEN) if SPLITSINGEN in bestanden else (_EERDER_VANAF, _EERDERE_SPLITSINGEN)
    if (bestand := bestanden.get(bron)) is None:
        return {**_KOERSDIENST, "reden": "De splitsingshistorie is niet opgehaald."}
    # Een regel van 1 voor 1 verandert het aantal aandelen niet en is voor geen enkele uitkomst een splitsing.
    # Een letterlijk herhaalde regel is dezelfde melding.
    lijst = [{"datum": datum, "nieuw": str(nieuw), "oud": str(oud)}
             for datum, nieuw, oud in dict.fromkeys(splitsingen(bestand.inhoud)) if nieuw != oud]
    if dividendreeks is None and DIVIDEND in bestanden:
        dividendreeks = _leesbaar(bestanden[DIVIDEND])
    exdagen = {d[0] for d in dividendreeks or ()}
    # Wat de lijst noemt, blijft bekend; wat zij dekt, staat alleen vast als zij niet achterloopt.
    dekking = ({"reden": "De splitsingshistorie is ouder dan de koers en kan een splitsing missen."} if loopt_achter(bron, bestanden)
               else {"vanaf": vanaf, "tot": bestand.opgehaald_op.date().isoformat()})
    return {**_KOERSDIENST, **dekking, "opgehaald_op": bestand.opgehaald_op.isoformat(), "lijst": koersreeks.overgangen(dagen, lijst, exdagen)}


def _dividend(bestand, punten, splits, dagen):
    """Elk dividend per aandeel met een ex-datum na de eerste en tot en met de laatste dag van de lijn, op de aandelenbasis van de lijn,
    en in `onbevestigd` vanaf welke begindagen de koers niet bevestigt dat de reeks volledig is."""
    if bestand is None:
        return {**_KOERSDIENST, "reden": "De dividendreeks is niet opgehaald."}
    if (geleverd := _leesbaar(bestand)) is None:
        return {**_KOERSDIENST, "reden": "De dividendreeks van EODHD is onleesbaar."}
    lijst = _dividendlijst(geleverd, punten, splits)
    return {**_KOERSDIENST, "lijst": lijst, "onbevestigd": _onbevestigd(dagen, punten, lijst),
            "tot": bestand.opgehaald_op.date().isoformat(), "opgehaald_op": bestand.opgehaald_op.isoformat()}


def _dividendlijst(geleverd, punten, splits):
    lijst = []
    # Een splitsing na de laatste koers zit nog niet in de lijn.
    later = _factor(splits, lambda s: s["datum"] > punten[-1][0])
    for datum, bedrag, destijds, bronvaluta in geleverd if punten else ():
        if not punten[0][0] < datum <= punten[-1][0]:
            continue
        valuta, deler = hoofdvaluta(bronvaluta)
        # EODHD rekent het bedrag om naar het aandeel van nu; samen met de splitsingen moet het bedrag van destijds dat bevestigen.
        # Is de ex-datum ook de dag van de splitsing, dan zegt de reeks niet op welke basis het bedrag van destijds staat.
        verwacht = [(bedrag if destijds is None else destijds) * _factor(splits, telt)
                    for telt in (lambda s: s["datum"] > datum, lambda s: s["datum"] >= datum)]
        lijst.append({"datum": datum, "waarde": str(bedrag / later / deler), "valuta": valuta,
                      **({} if any(abs(v - bedrag) <= max(Decimal("0.00001"), bedrag / 200) for v in verwacht) else {"onzeker": True})})
    return lijst


def _leesbaar(bestand):
    """Elk geleverd dividend, of None als het bestand niet te lezen is."""
    try:
        return dividenden(bestand.inhoud)
    except (KeyError, TypeError, ValueError):
        return None


def _per_dag(geleverd, tot):
    """Per ex-datum tot en met `tot` elke betaling per aandeel, in het bedrag van destijds: een latere splitsing wijzigt dat niet."""
    uit = {}
    for datum, bedrag, destijds, _ in geleverd:
        if datum <= tot:
            uit.setdefault(datum, []).append(bedrag if destijds is None else destijds)
    return uit


def _weggevallen(eerder, nu):
    """Per eerdere ex-datum waarvan een verversing een betaling mist (minder betalingen én samen een lager bedrag) de nieuwe ex-datum binnen
    een maand die haar kan vervangen, of None. Of dat zo is, beslist de koers. Een samengevoegde of bijgestelde betaling is er nog."""
    def compleet(dag, nieuw):
        return len(nu[nieuw]) >= len(eerder[dag]) or sum(nu[nieuw]) >= sum(eerder[dag])

    def afstand(een, ander):
        return abs(date.fromisoformat(een) - date.fromisoformat(ander)).days

    weg, vrij = {}, sorted(nu.keys() - eerder.keys())
    for dag in eerder:
        if dag in nu:
            if not compleet(dag, dag):
                weg[dag] = None
        elif verschoven := [x for x in sorted(vrij, key=lambda x: afstand(x, dag)) if afstand(x, dag) <= 31 and compleet(dag, x)]:
            vrij.remove(verschoven[0])
            weg[dag] = verschoven[0]
        else:
            weg[dag] = None
    return weg


def _onbevestigd_weg(weg, geleverd, vorige, tot, bestanden, valuta):
    """De laatste van deze weggevallen ex-datums waarvan de koers de vorige betaling niet terzijde schuift, of None.

    Een betaling van vóór de eerste geleverde slotkoers telt niet mee: de koers kan haar niet toetsen en geen enkele periode bevat haar.
    Zonder vervanging moet de koers de correctie bevestigen: de nieuwe reeks klopt vanaf de dag vóór de ex-datum, en met de verdwenen betaling
    erbij niet. Anders zou een betaling die kleiner is dan de afronding van de koers ongemerkt kunnen verdwijnen. Een verschoven betaling is
    er nog. Zij vervangt de vorige niet als de koers de vorige reeks bevestigt en de nieuwe tegenspreekt; kan de koers dat niet uitwijzen, dan
    verliest de belegger geen bevestigde periode. EODHD levert koers en dividend onder dezelfde code; het begin van de handel onder dit ISIN
    beperkt deze vergelijking daarom niet."""
    dagen = dagkoersen(bestanden[KOERS].inhoud) if KOERS in bestanden else {}
    weg = {dag: verschoven for dag, verschoven in weg.items() if dag >= min(dagen, default=dag)}
    if not weg:
        return None
    splits = _splitsingen(bestanden, dagen, geleverd)
    punten = koersreeks.vergelijkbaar(dagen, hoofdvaluta(valuta)[1], {"soort": "onbevestigd"}, splits)["punten"]
    if not punten:
        return max((dag for dag, verschoven in weg.items() if not verschoven), default=None)
    nu, eerder = (_dividendlijst(reeks, punten, splits.get("lijst", [])) for reeks in (geleverd, vorige))
    onbevestigd = _onbevestigd(dagen, punten, nu)

    @cache
    def eerder_onbevestigd():
        # Wat na de vorige levering kwam, kon zij niet noemen; de koers verwerkt het wel.
        aangevuld = [d for d in eerder if d["datum"] <= tot] + [d for d in nu if d["datum"] > tot]
        return _onbevestigd(dagen, punten, aangevuld)

    def klopt(onbevestigd, dag):
        return not any(o["van"] <= dag <= o["tot"] for o in onbevestigd)

    def ervoor(dag):
        return max((d for d, _ in punten if d < dag), default=punten[0][0])

    def terecht(dag, verschoven):
        if verschoven:
            # Een maand eerder is een afwijking die alleen van de datum komt voorbij.
            toets = ervoor((date.fromisoformat(min(dag, verschoven)) - timedelta(days=31)).isoformat())
            return klopt(onbevestigd, toets) or not klopt(eerder_onbevestigd(), toets)
        verschil = sum(Decimal(d["waarde"]) * teken for reeks, teken in ((eerder, 1), (nu, -1)) for d in reeks if d["datum"] == dag)
        return (verschil > 0 and klopt(onbevestigd, ervoor(dag))
                and not klopt(_onbevestigd(dagen, punten, [*nu, {"datum": dag, "waarde": str(verschil)}]), ervoor(dag)))

    return next((dag for dag in sorted(weg, reverse=True) if not terecht(dag, weg[dag])), None)


# EODHD rondt een gecorrigeerde koers in stappen af op vier decimalen en een omgerekend dividend op vijf.
_KOERSAFRONDING, _DIVIDENDAFRONDING = Decimal("0.0001"), Decimal("0.000005")


def _onbevestigd(dagen, punten, lijst):
    """De begindagen, als bereik met een reden, vanaf waar de koers de dividenden tot de laatste dag niet bevestigt.

    EODHD verlaagt alle gecorrigeerde koersen vóór een ex-datum met het dividend als deel van de slotkoers van de dag ervoor. De
    verhouding tussen gecorrigeerde koers en slotkoers op de begindag moet dus precies uit de genoemde dividenden volgen: lager wijst op
    een ontbrekende betaling, hoger op een betaling te veel. Beide kunnen elkaar over een periode opheffen. Daarom telt ook elke dag
    ertussen: alleen een afwijking van hooguit een maand, zoals bij een dividend dat de koersreeks op een andere dag zet, is geen fout."""
    if not punten:
        return []
    per_dag, slot = {}, [(dag, Decimal(waarde), dagen[dag][1]) for dag, waarde in punten]
    for d in lijst:
        dag = slot[bisect_left(slot, (d["datum"],))][0]
        per_dag.setdefault(dag, []).append(Decimal(d["waarde"]))
    uit, deel, speling, (_, eindkoers, eind) = [], Decimal(1), Decimal(0), slot[-1]
    afwijkend_tot, blijvend = None, False
    # Van achter naar voren: `deel` is wat er volgens de reeks na aftrek van latere dividenden van een koers overblijft.
    for (dag, koers, gecorrigeerd), (volgende, *_) in reversed([*zip(slot, slot[1:])]):
        betaald = per_dag.get(volgende, [])
        deel *= 1 - sum(betaald) / koers
        speling += len(betaald) * _DIVIDENDAFRONDING / koers
        reden = None
        if eind and gecorrigeerd:
            verschil = abs(gecorrigeerd / koers / (eind / eindkoers) - deel)
            if verschil > abs(deel) * (speling + _KOERSAFRONDING * (1 / gecorrigeerd + 1 / eind)):
                afwijkend_tot = afwijkend_tot or date.fromisoformat(dag)
                blijvend = blijvend or (afwijkend_tot - date.fromisoformat(dag)).days > 31
            else:
                afwijkend_tot = None
        if afwijkend_tot or blijvend:
            reden = "Niet bevestigd dat de dividendreeks klopt: de gecorrigeerde koers van EODHD wijst op andere dividenden dan de reeks noemt."
        elif not eind or not gecorrigeerd:
            reden = "Niet te toetsen of de dividendreeks volledig is: EODHD geeft voor de eerste of laatste dag geen gecorrigeerde koers."
        if reden and uit and uit[-1]["reden"] == reden and uit[-1]["van"] == volgende:
            uit[-1]["van"] = dag
        elif reden:
            uit.append({"van": dag, "tot": dag, "reden": reden})
    return uit


def _factor(splits, telt):
    """Waarmee een bedrag per aandeel van vóór deze splitsingen op de basis van erna komt."""
    uit = Decimal(1)
    for s in filter(telt, splits):
        uit = uit * Decimal(s["oud"]) / Decimal(s["nieuw"])
    return uit


def _eenheid(bestand, isin):
    if bestand is None:
        return {**_REGISTER, "isin": isin, "soort": None, "reden": "De CFI-code is niet opgehaald bij ESMA FIRDS."}
    stand = {**_REGISTER, "isin": isin, "opgehaald_op": bestand.opgehaald_op.isoformat()}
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
