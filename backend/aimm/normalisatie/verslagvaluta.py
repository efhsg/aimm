"""De verslaggevingsvaluta van een boekjaar dat een jaarverslag in parallelle valuta's geeft.

Sommige ondernemingen zetten naast hun jaarrekening een omrekening voor het gemak van de lezer. Beide staan als gelijkwaardige
XBRL-feiten in het verslag. Hier valt per verslag en boekjaar eenmaal de keuze; alle groepsbedragen, balansstanden en bedragen per
aandeel volgen haar. In volgorde beslist:

1. het verslag zelf, als het voor dat boekjaar precies één van deze valuta's als presentatievaluta noemt;
2. samenhangend bewijs over hetzelfde boekjaar: minstens twee groepsbedragen blijven exact gelijk in het verslag over een ander jaar,
   terwijl dezelfde posten in elke andere valuta aantoonbaar verschillen en daar geen enkel bedrag gelijk is. Een omrekening verandert
   met de wisselkoers. Een post die in een van de valuta's ontbreekt, bewijst geen verschil;
3. de andere boekjaren in hetzelfde verslag: een jaarrekening heeft één verslaggevingsvaluta. Wijzen zij naar één valuta, dan geldt die
   ook voor een boekjaar zonder eigen bewijs.

Een notering en de volgorde van de feiten tellen niet. Wijst het bewijs geen valuta aan, of meer dan één, dan
blijft het boekjaar open met de reden. Elk rapportpakket krijgt zijn eigen keuze, ook naast een ander pakket over hetzelfde jaar: welk
pakket geldt, beslist daarna de publicatievolgorde. Een verslag dat zijn jaarrekening in één valuta geeft, valt hier buiten.
"""

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from typing import NamedTuple

from . import koppeltabellen
from .lezers.xbrl import boekjaar, genoemde_valuta, jaarperiode

_GEDEELD = koppeltabellen.ifrs("gedeeld")
_IFRS = _GEDEELD["verslagvaluta"]
PRESENTATIE = _IFRS["presentatie"]
# De groepsbedragen die de keuze dragen, met de naam voor de belegger.
_POSTEN = {_IFRS["omzet"]: ("omzet", "omzet"), _GEDEELD["voor_belasting"]: ("voor_belasting", "winst vóór belasting"),
           _GEDEELD["activa"]: ("activa", "balanstotaal"),
           _GEDEELD["eigen_vermogen"]["aandeelhouders"]: ("aandeelhouders", "eigen vermogen van de aandeelhouders"),
           _IFRS["operationeel"]: ("operationeel", "operationele kasstroom")}
KERNPOSTEN = _POSTEN.keys()
# Eén gelijk bedrag kan toeval zijn.
_SAMENHANG = 2


class Keuze(NamedTuple):
    start: str
    eind: str
    parallel: frozenset   # de valuta's waarin het verslag de jaarrekening van dit boekjaar geeft
    valuta: str | None    # None als de keuze niet vaststaat
    reden: str            # waarop de keuze rust, of waarom zij openblijft


def telt(keuzes, feit):
    """Of een feit in de verslaggevingsvaluta staat. Een balansstand hoort bij het jaar dat op die dag sluit en bij het jaar dat erna begint."""
    munt = feit.valuta_per_aandeel or feit.valuta
    if munt is None or feit.periode is None or not keuzes:
        return True
    start, eind = feit.periode
    raakt = [k for k in keuzes if munt in k.parallel and eind <= date.fromisoformat(k.eind)
             and (date.fromisoformat(start) if start else eind + timedelta(days=1)) >= date.fromisoformat(k.start)]
    return not raakt or any(k.valuta == munt for k in raakt)


def keuzes(verslagen, geldig=None):
    """Per verslag de keuze voor elk boekjaar met parallelle valuta's. `verslagen`: per publicatie (einddatum, feiten).
    Alleen de publicaties in `geldig` bewijzen iets voor een ander verslag; standaard doen ze dat allemaal."""
    boeken = {pub: _boek(feiten) for pub, (_, feiten) in verslagen.items()}
    parallel = {pub: uit for pub, boek in boeken.items() if (uit := _parallel(boek))}
    uit = {pub: [] for pub in verslagen}
    for pub, perioden in parallel.items():
        einde, feiten = verslagen[pub]
        gekozen = {}
        for (start, eind), munten in sorted(perioden.items()):
            andere = [(boekjaar(e), boeken[p][start, eind]) for p, (e, _) in verslagen.items()
                      if e != einde and (geldig is None or p in geldig) and (start, eind) in boeken[p]]
            gekozen[start, eind] = _kies(boeken[pub][start, eind], munten, _genoemd(feiten, eind), andere)
        bewezen = {eind: valuta for (_, eind), (valuta, _) in gekozen.items() if valuta}
        for (start, eind), (valuta, reden) in gekozen.items():
            munten = perioden[start, eind]
            if reden is None:
                valuta, reden = _uit_het_verslag(bewezen, munten)
            namen = " en ".join(sorted(munten))
            uit[pub].append(Keuze(start, eind, munten, valuta, (
                f"Het jaarverslag over {boekjaar(einde)} geeft de cijfers over {boekjaar(date.fromisoformat(eind))} in {namen}. "
                + (f"{valuta} is de verslaggevingsvaluta: {reden}." if valuta else f"De verslaggevingsvaluta staat niet vast: {reden}."))))
    return uit


def _uit_het_verslag(bewezen, munten):
    """(valuta, reden) voor een boekjaar zonder eigen bewijs. `bewezen`: per jaareinde de valuta die hetzelfde verslag wel bewijst."""
    valutas = set(bewezen.values())
    if len(valutas) > 1:
        return None, "het verslag wijst voor zijn andere boekjaren verschillende valuta's aan"
    if not valutas & munten:
        return None, "het verslag noemt haar niet, en de andere jaarverslagen wijzen niet eenduidig één valuta aan"
    jaren = _opsomming([str(boekjaar(date.fromisoformat(eind))) for eind in sorted(bewezen)])
    return valutas.pop(), f"hetzelfde verslag bewijst haar voor {jaren}, en een jaarrekening heeft één verslaggevingsvaluta"


def _boek(feiten):
    """Per boekjaar en valuta van elke post voor de hele groep de bedragen met hun marge, met de balans op de laatste dag."""
    stromen, standen = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(dict))
    for feit in feiten:
        if not feit.zonder_dimensies or not feit.valuta or feit.periode is None or feit.begrip not in _POSTEN:
            continue
        start, eind = feit.periode
        if start and not jaarperiode(start, eind):
            continue
        plek = stromen[start, eind.isoformat()] if start else standen[eind.isoformat()]
        bedragen, waarde = plek[feit.valuta].setdefault(feit.begrip, {}), _getal(feit.waarde)
        bedragen[waarde] = min(feit.marge, bedragen.get(waarde, feit.marge))
    return {(start, eind): {munt: {**posten, **standen[eind].get(munt, {})} for munt, posten in per_munt.items()}
            for (start, eind), per_munt in stromen.items()}


def _getal(waarde):
    try:
        getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
    except InvalidOperation:
        return None
    return getal if getal is not None and getal.is_finite() else None


def _parallel(boek):
    """Per boekjaar de parallelle valuta's die erin voorkomen, als het er meer dan één zijn. Het verslag toont ze met dezelfde posten in
    enig boekjaar. In een vergelijkingsjaar kunnen de posten over de valuta's verdeeld zijn; ook daar moet de keuze vallen."""
    munten = {m for per_munt in boek.values() for m, posten in per_munt.items()
              if any(m != n and len(posten.keys() & andere.keys()) >= _SAMENHANG for n, andere in per_munt.items())}
    return {periode: frozenset(aanwezig) for periode, per_munt in boek.items() if len(aanwezig := munten & per_munt.keys()) > 1}


def _genoemd(feiten, eind):
    """Elke omschrijving van de presentatievaluta bij dit boekjaar."""
    return {str(f.waarde) for f in feiten if f.begrip == PRESENTATIE and f.waarde
            and f.uitsplitsing.keys() <= {"language"} and f.periode and f.periode[1].isoformat() == eind}


def _kies(per_munt, munten, genoemd, andere):
    """(valuta, waarop zij rust), (None, waarom de keuze openblijft), of (None, None) zonder eigen bewijs voor dit boekjaar."""
    teksten = " en ".join(f"“{t}”" for t in sorted(genoemd))
    codes = set().union(*map(genoemde_valuta, genoemd)) & munten
    if len(codes) == 1:
        return codes.pop(), f"het verslag noemt {teksten} als presentatievaluta"
    if genoemd and not codes:
        return None, f"het verslag noemt {teksten} als presentatievaluta, en dat is geen van deze valuta's"
    gronden = {}
    for jaar, ander in sorted(andere, key=lambda paar: paar[0]):
        if gevonden := _gelijk_in_een_valuta(per_munt, {m: ander.get(m, {}) for m in munten}):
            valuta, posten = gevonden
            zin = f"{posten} zijn gelijk in het jaarverslag over {jaar}, in de andere valuta zijn zij daar anders omgerekend"
            if zin not in gronden.setdefault(valuta, []):
                gronden[valuta].append(zin)
    if len(gronden) == 1:
        (valuta, zinnen), = gronden.items()
        return valuta, "; ".join(zinnen)
    return None, "het bewijs wijst meer dan één valuta aan" if gronden else None


def _gelijk_in_een_valuta(per_munt, naast):
    """(valuta, posten) als samenhangende bedragen alleen in die valuta gelijk zijn aan die in `naast`, anders None."""
    gelijk = {m: {b for b, bedragen in posten.items() if _gelijk(per_munt[m].get(b), bedragen)} for m, posten in naast.items()}
    met = [m for m, posten in gelijk.items() if posten]
    if len(met) != 1:
        return None
    # Alleen een post die ook in elke andere valuta aan beide kanten staat, laat zien dat zij daar verschilt.
    dragend = [naam for begrip, (_, naam) in _POSTEN.items() if begrip in gelijk[met[0]]
               and all(_verschilt(per_munt[m].get(begrip), naast[m].get(begrip)) for m in naast if m != met[0])]
    return (met[0], _opsomming(dragend)) if len(dragend) >= _SAMENHANG else None


def _gelijk(links, rechts):
    return bool(links and rechts) and None not in links and links.keys() == rechts.keys() != {0}


def _verschilt(links, rechts):
    """Of beide kanten de post melden en geen afronding het verschil verklaart."""
    return bool(links and rechts) and all(None not in (a, b) and abs(a - b) > marge + ruimte
                                          for a, marge in links.items() for b, ruimte in rechts.items())


def _opsomming(namen):
    return " en ".join(filter(None, [", ".join(namen[:-1]), namen[-1]]))
