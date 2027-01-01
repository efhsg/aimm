"""Het rendement op het aangewend kapitaal zonder de kas, en of extra kapitaal zonder kas evenveel opleverde als het kapitaal dat er al was.

De kas is die van Weerbaarheid, met dezelfde inhoud en grenzen; het bedrijfsresultaat en het kapitaal zijn die van het rendement. Een kasmaximum
geeft een grens. De conclusie geldt alleen als vier vergelijkingen hetzelfde zeggen, bij elke kas die het verslag toelaat."""

from decimal import Decimal
from fractions import Fraction
from itertools import product

from .cijfer import cijfer
from .herkomst import formule
from .kerncijfers import PERIODEN, maatwaarde
from .notatie import getal, jarenreeks, klein, miljoen, opsomming, zonder_punt
from .ontbrekend import ontbrekend_boekjaar
from .vaststelling import BEREKEND

# De conclusie gaat over zoveel laatste boekjaren, ook als het scherm er meer toont, en vraagt minstens zoveel aansluitende jaren.
_VENSTER, _MINSTENS_JAREN = 5, 4
_PLEK = "kapitaal.zonder_kas"
_NAAM = "Rendement zonder kas"
_KAS = {"begin": "Kas aan het begin", "eind": "Kas aan het eind"}
_GEDAALD, _GESTEGEN, _GEEN_EXTRA = "gedaald", "gestegen", "geen extra kapitaal"
_ONBESLIST = "is niet te zeggen of extra kapitaal meer opleverde"
_KASMAXIMUM = "Het verslag meldt de kas alleen samen met geblokkeerde kas en dus als maximum."
_ANDERE_BALANS = "De balans telt alleen de voortgezette activiteiten, de kas is van de hele groep."
_LET_OP = "pas toegevoegd kapitaal kan later nog resultaat opleveren."
_UITLEG = ("Zonder kas = hetzelfde kapitaal, zonder de kas en kortlopende beleggingen die ook tellen bij “Kan het bedrijf een klap aan?”. "
           "Langlopende beleggingen blijven in het kapitaal. De omloop rekent met kas.")


def met_zonder_kas(analyse):
    """Zet bij elk boekjaar de kas aan begin en eind, het gemiddelde kapitaal zonder kas en het rendement, en bij de analyse de conclusie."""
    if not analyse.get("kerncijfers"):
        return analyse
    w, basis, jaren = analyse.get("weerbaarheid") or {"jaren": ()}, analyse["kapitaal"]["basis"], analyse["jaren"]
    kas = {j["jaar"]: j for j in (*([w["ervoor"]] if w.get("ervoor") else ()), *w["jaren"])}
    # Beide rendementen rusten op hetzelfde bedrijfsresultaat. De langste periode omvat alle boekjaren.
    voorbehoud = analyse["kerncijfers"]["perioden"][str(max(PERIODEN))]["rendement"].get("voorbehoud") or {"jaren": ()}
    for rij in jaren:
        rij["cijfers"] |= {f"{_PLEK}.{veld}": c for veld, c in _cijfers(rij, kas, basis).items()}
        if rij["jaar"] in voorbehoud["jaren"] and "waarde" in (c := _rendement(rij)):
            c |= {"voorbehoud": [voorbehoud["tekst"]], "kort": ["met voorbehoud"]}
    if grenzen := analyse.get("jaargrenzen", {}).get("bedragen", {}).get("kapitaal.rendement"):
        # Wat de jaren van het rendement begrenst, begrenst ook die van het rendement zonder kas.
        analyse["jaargrenzen"]["bedragen"][f"{_PLEK}.rendement"] = grenzen
    return {**analyse, "zonder_kas": _conclusie(jaren[-_VENSTER:])}


def eindkapitaal(rij):
    """Het kapitaal zonder kas op de balans aan het einde van dit boekjaar, met de kas en de grens van het rendement zonder kas, of de reden
    waarom het openblijft. Is de kas een maximum, dan is het kapitaal minstens dit bedrag."""
    kapitaal, kas = rij["kapitaal"], rij["cijfers"][f"{_PLEK}.kas_eind"]
    if reden := (ontbrekend_boekjaar(rij) or kapitaal["herkomst"]["eind"]["reden"] if "eind" not in kapitaal
                 else _ANDERE_BALANS if "voortgezet" in rij["eind"] else None if "waarde" in kas else kas["reden"]):
        return {"reden": reden}
    return {"waarde": str(Decimal(kapitaal["eind"]) - Decimal(kas["waarde"])), "valuta": rij["eind"].get("valuta") or rij["valuta"],
            "eind": str(kapitaal["eind"]), "kas": kas["waarde"], "datum": rij["eind"].get("datum"),
            **({"grens": "minstens", "grens_reden": _KASMAXIMUM} if _is_maximum(kas) else {})}


# ---------------------------------------------------------------- per boekjaar


def _cijfers(rij, kas, basis):
    periode = {"jaar": rij["jaar"]}
    standen = {kant: _kasstand(rij, kant, kas.get(rij["jaar"] - (kant == "begin"))) for kant in _KAS}
    uit = {f"kas_{kant}": c for kant, c in standen.items()}
    gemiddeld_naam = f"Gemiddeld {basis} zonder kas"
    reden, gemiddeld = _open(rij, standen), None
    if not reden:
        gemiddeld = Decimal(rij["kapitaal"]["gemiddeld"]) - sum(Decimal(c["waarde"]) for c in standen.values()) / 2
        if gemiddeld <= 0:
            reden = f"Het gemiddelde {basis} zonder kas is niet positief."
    if reden:
        return {**uit, "gemiddeld": cijfer(begrip=gemiddeld_naam, periode=periode, reden=reden), "rendement": cijfer(begrip=_NAAM, periode=periode, reden=reden)}
    maximum, resultaat = any(_is_maximum(c) for c in standen.values()), Decimal(rij["resultaat"])
    teller = "Bedrijfsresultaat"
    grens = ("hoogstens" if resultaat > 0 else "minstens") if maximum and resultaat else None
    kasreden = _KASMAXIMUM
    return {**uit,
            "gemiddeld": cijfer(begrip=gemiddeld_naam, periode=periode, waarde=str(gemiddeld), eenheid=rij["valuta"], status=BEREKEND,
                                **({"grens": "minstens", "reden": kasreden} if maximum else {}),
                                herkomst=_met_reden(formule(f"gemiddeld {basis} − (kas aan het begin + kas aan het eind) / 2",
                                                            (f"Gemiddeld {basis}", ["kapitaal", "gemiddeld"]),
                                                            *((naam, ["cijfers", f"{_PLEK}.kas_{kant}"]) for kant, naam in _KAS.items())), maximum and kasreden)),
            "rendement": cijfer(begrip=_NAAM, periode=periode, waarde=str(100 * resultaat / gemiddeld), eenheid="%", status=BEREKEND,
                                **({"grens": grens, "reden": (kasreden := f"{kasreden} Het rendement zonder kas is daardoor {grens} dit percentage.")} if grens else {}),
                                herkomst=_met_reden(formule(f"100 × {klein(teller)} / {klein(gemiddeld_naam)}", (teller, ["resultaat"]),
                                                            (gemiddeld_naam, ["cijfers", f"{_PLEK}.gemiddeld"])), grens and kasreden))}


def _met_reden(herkomst, reden):
    return {**herkomst, **({"reden": reden} if reden else {})}


def _is_maximum(c):
    return "grens" in c and Decimal(c["waarde"]) > 0


def _open(rij, standen):
    """Waarom dit jaar geen rendement zonder kas heeft, of None."""
    if reden := maatwaarde(rij, "rendement")[1]:
        return reden
    if any("voortgezet" in rij[kant] for kant in standen):
        return _ANDERE_BALANS
    redenen = dict.fromkeys(f"{c['begrip']}: {klein(zonder_punt(c['reden']))}." for c in standen.values() if "waarde" not in c)
    return " ".join(redenen) or None


def _kasstand(rij, kant, jaar):
    """De kas van Weerbaarheid op de dag en in de valuta van deze balans."""
    stand, deelt = rij.get(kant) or {}, {"begrip": _KAS[kant], "periode": {"jaar": rij["jaar"]}}
    if not jaar:
        return cijfer(**deelt, reden="Van het vorige boekjaar is geen balans verwerkt.")
    kas, dag, valuta = jaar["cijfers"]["kas"], stand.get("datum"), stand.get("valuta") or rij.get("valuta")
    if "waarde" in kas and dag and (jaar["eind"], jaar["valuta"]) != (dag, valuta):
        return cijfer(**deelt, reden=f"De kas is van {jaar['eind']} in {jaar['valuta']}, de balans van {dag} in {valuta}.")
    return {**kas, **deelt, **({"peildatum": jaar["eind"]} if "eind" in jaar else {})}


# ---------------------------------------------------------------- de conclusie over de laatste boekjaren


def _conclusie(rijen):
    """`conclusie`: de uitkomst in de vorm van `cijfer`. `zinnen`: `kop` en `tekst` boven de grafiek als het rendement aantoonbaar daalde of steeg,
    anders `onder` met de ene regel onder de grafiek."""
    reeks = _aansluitend(rijen)
    deelt = {"begrip": f"{_NAAM} bij extra kapitaal"}
    if len(reeks) < _MINSTENS_JAREN:
        waarom = _te_weinig(rijen)
        return _uitkomst(cijfer(**deelt, periode=_periode(rijen), reden=waarom), onder=f"Zonder kas {_ONBESLIST}: {waarom}")
    combinaties = list(_combinaties(reeks))
    uitkomsten = {_oordeel(reeks, kapitaal) for kapitaal in combinaties}
    [oordeel] = uitkomsten if len(uitkomsten) == 1 else [None]
    if not oordeel:
        waarom = ("het hangt af van het gekozen jaar." if len(uitkomsten) == 1
                  else "de kas is alleen als maximum bekend, en binnen die grens kan het antwoord verschillen.")
        return _uitkomst(cijfer(**deelt, periode=_periode(reeks), reden=waarom), onder=f"Zonder kas {_ONBESLIST}: {waarom}")
    groei = [kapitaal[-1] / kapitaal[0] - 1 for kapitaal in combinaties]
    kapitaal, resultaat = _verandering(min(groei), max(groei)), _resultaat(reeks)
    # Gaan beide dezelfde kant op, dan staat het werkwoord er één keer.
    werkwoord = f"{kapitaal.partition(' ')[0]} met "
    bedragen = f"Het kapitaal zonder kas {kapitaal}, het bedrijfsresultaat {resultaat.replace(werkwoord, 'met ', 1)}."
    begin, eind = reeks[0], reeks[-1]
    if oordeel == _GEEN_EXTRA:
        zin = f"Zonder kas kwam er van {begin['jaar']} tot {eind['jaar']} geen extra kapitaal bij. {bedragen}"
        return _uitkomst(cijfer(**deelt, periode=_periode(reeks), woorden=oordeel, betekenis=zin), onder=zin)
    kop = _kop(begin, eind, oordeel)
    tekst = f"{bedragen} Een jaar later beginnen of een jaar eerder stoppen geeft hetzelfde beeld."
    return _uitkomst(cijfer(**deelt, periode=_periode(reeks), woorden=oordeel, betekenis=f"{kop} {tekst}"), kop=kop, tekst=tekst,
                     **({"let_op": _LET_OP} if oordeel == _GEDAALD else {}))


def _uitkomst(conclusie, **zinnen):
    return {"conclusie": conclusie, "zinnen": {**zinnen, "uitleg": _UITLEG}}


def _periode(rijen):
    return {"van": {"jaar": rijen[0]["jaar"]}, "tot": {"jaar": rijen[-1]["jaar"]}}


def _rendement(rij):
    return rij["cijfers"][f"{_PLEK}.rendement"]


def _beperkt(rij):
    """Of de kaart de overgang naar dit jaar voor het rendement beperkt vergelijkbaar noemt."""
    return "breuk" in rij["kapitaal"]["rendement"]


def _aansluitend(rijen):
    """De opeenvolgende jaren met een rendement zonder kas tot en met het nieuwste, zonder beperkt vergelijkbare overgang."""
    reeks = []
    for rij in reversed(rijen):
        if "waarde" not in _rendement(rij):
            break
        reeks.insert(0, rij)
        if _beperkt(rij):
            break
    return reeks


def _te_weinig(rijen):
    open_ = [r["jaar"] for r in rijen if "waarde" not in _rendement(r)]
    beperkt = [f"{r['jaar'] - 1}–{r['jaar']}" for r in rijen[1:] if _beperkt(r)]
    return " ".join([f"daarvoor zijn vier aansluitende jaren tot en met {rijen[-1]['jaar']} nodig.",
                     *([f"{jarenreeks(open_)} {'is' if len(open_) == 1 else 'zijn'} open."] if open_ else []),
                     *([f"{opsomming(beperkt)} {'is' if len(beperkt) == 1 else 'zijn'} beperkt vergelijkbaar."] if beperkt else []),
                     *([f"Het aantal beschikbare boekjaren is {len(rijen)}."] if len(rijen) < _MINSTENS_JAREN else [])])


def _combinaties(reeks):
    """Het gemiddelde kapitaal zonder kas per jaar, voor elke combinatie van nul en het maximum op de balansdata met een kasmaximum. Elke
    vergelijking is lineair in elk van die kasstanden, dus wat voor deze hoekpunten geldt, geldt ook voor alles ertussen."""
    standen = [[rij["cijfers"][f"{_PLEK}.kas_{kant}"] for kant in _KAS] for rij in reeks]
    maxima = {c["peildatum"]: Fraction(c["waarde"]) for paar in standen for c in paar if _is_maximum(c)}
    for keuze in product((0, 1), repeat=len(maxima)):
        telt = dict(zip(maxima, keuze))
        yield [Fraction(rij["kapitaal"]["gemiddeld"]) - sum(Fraction(c["waarde"]) * telt.get(c["peildatum"], 1) for c in paar) / 2
               for rij, paar in zip(reeks, standen)]


def _oordeel(reeks, kapitaal):
    """Wat alle vier vergelijkingen zeggen: eerste met laatste jaar, een jaar later beginnen, een jaar eerder stoppen, en de eerste twee met de
    laatste twee jaren. None als zij verschillen of geen richting geven."""
    resultaat = [Fraction(r["resultaat"]) for r in reeks]
    delen = ((slice(0, 1), slice(-1, None)), (slice(1, 2), slice(-1, None)), (slice(0, 1), slice(-2, -1)), (slice(0, 2), slice(-2, None)))
    oordelen = {_vergelijk(*(sum(lijst[deel]) for deel in paar for lijst in (resultaat, kapitaal))) for paar in delen}
    return oordelen.pop() if len(oordelen) == 1 else None


def _vergelijk(resultaat_begin, kapitaal_begin, resultaat_eind, kapitaal_eind):
    if kapitaal_eind <= kapitaal_begin:
        return _GEEN_EXTRA
    verschil = resultaat_eind / kapitaal_eind - resultaat_begin / kapitaal_begin
    return _GESTEGEN if verschil > 0 else _GEDAALD if verschil < 0 else None


# ---------------------------------------------------------------- de zinnen


def _afgerond(waarden, decimalen, genoeg):
    """De waarden met evenveel decimalen, en met meer als de afronding de betekenis wegneemt."""
    while True:
        teksten = [getal(Decimal(w.numerator) / w.denominator, decimalen, decimalen) for w in waarden]
        if decimalen >= 6 or genoeg(teksten):
            return teksten
        decimalen += 1


def _kop(begin, eind, oordeel):
    cijfers, met_kas = [_rendement(r) for r in (begin, eind)], [Decimal(r["kapitaal"]["rendement"]["waarde"]) for r in (begin, eind)]
    van, naar = (f"{c['grens']} {tekst}%" if "grens" in c else f"{tekst}%" for c, tekst in zip(
        cijfers, _afgerond([Fraction(c["waarde"]) for c in cijfers], 1, lambda t: t[0] != t[1])))
    ook = met_kas[1] > met_kas[0] if oordeel == _GESTEGEN else met_kas[1] < met_kas[0]
    return (f"{'Ook zonder' if ook else 'Zonder'} kas {'steeg' if oordeel == _GESTEGEN else 'daalde'} het rendement van {van} in {begin['jaar']} "
            f"naar {naar} in {eind['jaar']}.")


def _verandering(laag, hoog):
    """Een groei of krimp in procenten, met beide grenzen als zij verschillen."""
    if laag == hoog == 0:
        return "bleef gelijk"
    grenzen = sorted({abs(laag), abs(hoog)})
    teksten = _afgerond([100 * w for w in grenzen], 0, lambda t: t[-1].strip("0,") and len(set(t)) == len(t))
    return f"{'groeide' if hoog > 0 else 'kromp'} met {' tot '.join(f'{t}%' for t in dict.fromkeys(teksten))}"


def _resultaat(reeks):
    begin, eind = (Decimal(r["resultaat"]) for r in (reeks[0], reeks[-1]))
    if min(begin, eind) > 0:
        groei = Fraction(eind) / Fraction(begin) - 1
        return _verandering(groei, groei)
    return f"ging van {miljoen(begin)} naar {miljoen(eind)} miljoen {reeks[-1]['valuta']}"
