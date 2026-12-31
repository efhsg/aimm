"""De verslaggevingsvaluta van een boekjaar dat een jaarverslag in parallelle valuta's geeft.

Sommige ondernemingen zetten naast hun jaarrekening een omrekening voor het gemak van de lezer. Beide staan als gelijkwaardige
XBRL-feiten in het verslag. Hier valt per verslag en boekjaar eenmaal de keuze; alle groepsbedragen, balansstanden en bedragen per
aandeel volgen haar. In volgorde beslist:

1. het verslag zelf, als het voor dat boekjaar precies één van deze valuta's als presentatievaluta noemt;
2. samenhangend bewijs over hetzelfde boekjaar: minstens twee groepsbedragen zijn exact gelijk aan die bij EODHD, of blijven gelijk in
   het verslag over een ander jaar, terwijl in elke andere valuta geen enkel bedrag dat doet. Een omrekening verandert met de wisselkoers.

Een notering, de volgorde van de feiten en het valutalabel van EODHD tellen niet. Wijst het bewijs geen valuta aan, of meer dan één, dan
blijft het boekjaar open met de reden. Een verslag dat zijn jaarrekening in één valuta geeft, valt hier buiten.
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
# Eén gelijk bedrag kan toeval zijn.
_SAMENHANG = 2
# EODHD dateert een jaarcijfer op het einde van de maand; een wekenjaar sluit enkele dagen eerder of later.
_JAAREINDE = timedelta(days=10)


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


def keuzes(verslagen, leverancier):
    """Per einddatum van een verslag de keuze voor elk boekjaar met parallelle valuta's. `verslagen`: per einddatum de feiten van elke
    indiening. `leverancier()` geeft per jaareinde de groepsbedragen bij EODHD en wordt alleen gevraagd als het nodig is."""
    boeken = {einde: _boek(indieningen) for einde, indieningen in verslagen.items()}
    parallel = {einde: uit for einde, boek in boeken.items() if (uit := {periode: munten for periode, per_munt in boek.items()
                                                                         if (munten := _parallel(per_munt))})}
    bedragen = leverancier() if parallel else {}
    uit = {einde: [] for einde in verslagen}
    for einde, perioden in parallel.items():
        for (start, eind), munten in sorted(perioden.items()):
            genoemd = _genoemd(verslagen[einde], eind)
            andere = {boekjaar(e): b[start, eind] for e, b in boeken.items() if e != einde and (start, eind) in b}
            valuta, reden = _kies(boeken[einde][start, eind], munten, genoemd, _bij(bedragen, eind), andere)
            namen = " en ".join(sorted(munten))
            uit[einde].append(Keuze(start, eind, munten, valuta, (
                f"Het jaarverslag over {boekjaar(einde)} geeft de cijfers over {boekjaar(date.fromisoformat(eind))} in {namen}. "
                + (f"{valuta} is de verslaggevingsvaluta: {reden}." if valuta else f"De verslaggevingsvaluta staat niet vast: {reden}."))))
    return uit


def _boek(indieningen):
    """Per boekjaar en valuta de bedragen van elke post voor de hele groep, met de balans op de laatste dag."""
    stromen, standen = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(dict))
    for feit in (f for feiten in indieningen for f in feiten):
        if not feit.zonder_dimensies or not feit.valuta or feit.periode is None or feit.begrip not in _POSTEN:
            continue
        start, eind = feit.periode
        if start and not jaarperiode(start, eind):
            continue
        plek = stromen[start, eind.isoformat()] if start else standen[eind.isoformat()]
        plek[feit.valuta].setdefault(feit.begrip, set()).add(_getal(feit.waarde))
    return {(start, eind): {munt: {**posten, **standen[eind].get(munt, {})} for munt, posten in per_munt.items()}
            for (start, eind), per_munt in stromen.items()}


def _getal(waarde):
    try:
        return Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
    except InvalidOperation:
        return None


def _parallel(per_munt):
    return frozenset(m for m, posten in per_munt.items()
                     if any(m != n and len(posten.keys() & andere.keys()) >= _SAMENHANG for n, andere in per_munt.items()))


def _genoemd(indieningen, eind):
    """Elke omschrijving van de presentatievaluta bij dit boekjaar."""
    return {str(f.waarde) for feiten in indieningen for f in feiten if f.begrip == PRESENTATIE and f.waarde
            and f.uitsplitsing.keys() <= {"language"} and f.periode and f.periode[1].isoformat() == eind}


def _bij(bedragen, eind):
    slot = date.fromisoformat(eind)
    dag = min(bedragen, key=lambda d: abs(d - slot), default=None)
    return bedragen[dag] if dag and abs(dag - slot) <= _JAAREINDE else {}


def _kies(per_munt, munten, genoemd, leverancier, andere):
    """(valuta, waarop zij rust), of (None, waarom de keuze openblijft)."""
    teksten = " en ".join(f"“{t}”" for t in sorted(genoemd))
    codes = set().union(*map(genoemde_valuta, genoemd)) & munten
    if len(codes) == 1:
        return codes.pop(), f"het verslag noemt {teksten} als presentatievaluta"
    if genoemd and not codes:
        return None, f"het verslag noemt {teksten} als presentatievaluta, en dat is geen van deze valuta's"
    gronden = {}
    gelijk = {m: [naam for begrip, (veld, naam) in _POSTEN.items() if veld in leverancier and per_munt[m].get(begrip) == {leverancier[veld]}]
              for m in munten}
    if m := _enige(gelijk):
        gronden.setdefault(m, []).append(f"{_opsomming(gelijk[m])} zijn exact gelijk aan de bedragen bij EODHD, de andere valuta niet")
    for jaar, ander in sorted(andere.items()):
        gelijk = {m: [naam for begrip, (_, naam) in _POSTEN.items() if (w := per_munt[m].get(begrip)) and None not in w and w != {0}
                      and w == ander.get(m, {}).get(begrip)] for m in munten}
        if munten <= ander.keys() and (m := _enige(gelijk)):
            gronden.setdefault(m, []).append(f"{_opsomming(gelijk[m])} zijn gelijk in het jaarverslag over {jaar}, de andere valuta is daar anders omgerekend")
    if len(gronden) == 1:
        (valuta, zinnen), = gronden.items()
        return valuta, "; ".join(zinnen)
    return None, "het bewijs wijst meer dan één valuta aan" if gronden else (
        "het verslag noemt haar niet, en EODHD en de andere jaarverslagen wijzen niet eenduidig één valuta aan")


def _enige(gelijk):
    """De valuta met samenhangend gelijke bedragen, als in geen andere valuta een bedrag gelijk is."""
    met = [m for m, posten in gelijk.items() if posten]
    return met[0] if len(met) == 1 and len(gelijk[met[0]]) >= _SAMENHANG else None


def _opsomming(namen):
    return f"{', '.join(namen[:-1])} en {namen[-1]}"
