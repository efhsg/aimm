"""De sector, de industrie en de bedrijfsgroep van een onderneming, en het rekenmodel dat daaruit volgt.

De indeling komt uit FinanceDatabase. Noemt die geen bedrijfsgroep of antwoordde zij niet, dan geldt de laatst bevestigde indeling uit een eerdere
levering: dezelfde regels, of de GICS-indeling uit een eerder opgehaald Fundamentals-bestand van EODHD, met hun eigen ophaaldatum (`EERDER`).
"""

from collections import Counter
from datetime import datetime
from typing import NamedTuple
from zoneinfo import ZoneInfo

from .lezers import financedatabase, identificatie as lezer

BRON = "FinanceDatabase"
_TIJDZONE = ZoneInfo("Europe/Amsterdam")
# De naam in een levering van een indeling uit een eerdere levering, per naam die zij daar had.
EERDER = {BRON: f"{BRON} eerder", "EODHD": "EODHD eerder"}
# Per bron haar bedrijfsgroepen met hun rekenmodel. Een groep die hier ontbreekt, heeft er geen.
_MODELLEN = {
    # GICS, zoals EODHD Fundamentals de groep noemde
    "EODHD": {"Banks": "bank", "Insurance": "verzekeraar", **dict.fromkeys((
        "Energy", "Materials", "Capital Goods", "Commercial & Professional Services", "Transportation",
        "Automobiles & Components", "Consumer Durables & Apparel", "Consumer Services",
        "Consumer Discretionary Distribution & Retail", "Consumer Staples Distribution & Retail",
        "Food, Beverage & Tobacco", "Household & Personal Products", "Health Care Equipment & Services",
        "Pharmaceuticals, Biotechnology & Life Sciences", "Software & Services", "Technology Hardware & Equipment",
        "Semiconductors & Semiconductor Equipment", "Telecommunication Services", "Media & Entertainment", "Utilities",
    ), "onderneming")},
    BRON: {"Banking": "bank", "Insurance": "verzekeraar", **dict.fromkeys((
        "Basic Materials", "Industrial Goods", "Pharma, Biotech & Life Sciences", "Software & IT Services", "Energy Production & Services",
        "Hardware & Electronics", "Health Care Equipment & Providers", "Food, Drinks & Tobacco", "Consumer Goods & Apparel",
        "Media, Entertainment & Internet", "Leisure & Consumer Services", "Transport & Logistics", "Business Services", "Utilities", "Retail",
        "Automotive", "Semiconductors", "Telecommunications", "Staples Retail", "Household & Personal Care",
    ), "onderneming")},
}
# De twee regels op industrie bij FinanceDatabase: een conglomeraat heeft nooit een rekenmodel, een betaalbedrijf alleen binnen deze groep
# dat van een onderneming (besluit Erwin, 2 januari 2027).
_CONGLOMERAAT = "Conglomerates"
_BETAALBEDRIJF = ("Investing, Lending & Payments", "Payments & Specialty Finance")


class Indeling(NamedTuple):
    bron: str
    opgehaald_op: datetime
    groep: str                       # leeg zonder bedrijfsgroep
    model: str | None = None         # het rekenmodel, of None als het openblijft
    sector: str | None = None
    industrie: str | None = None
    fout: str | None = None          # waarom de keuze van het rekenmodel openblijft
    open: str | None = None          # waarom de sector openblijft
    sleutel: str | None = None       # waarop FinanceDatabase de groep gaf
    waarschuwing: str | None = None


def indeling(bestanden):
    """De indeling die voor deze levering geldt, of None als zij geen bestand met een indeling heeft."""
    nu = _financedatabase(bestanden[BRON]) if BRON in bestanden else None
    if nu and (nu.groep or nu.fout):
        return nu
    for naam, lees in ((EERDER[BRON], _financedatabase), (EERDER["EODHD"], _eodhd)):
        if naam in bestanden:
            waarom = "noemt geen bedrijfsgroep voor deze onderneming" if nu else "antwoordde niet bij het ophalen"
            eerder = lees(bestanden[naam])
            return eerder._replace(waarschuwing=f"{BRON} {waarom}. AIMM gebruikt de laatst bevestigde indeling, van {eerder.bron}, "
                                              f"opgehaald op {eerder.opgehaald_op.astimezone(_TIJDZONE):%d-%m-%Y}.")
    return _eodhd(bestanden["EODHD"]) if nu is None and "EODHD" in bestanden else nu


def eerdere(bestanden):
    """De indeling waarmee een eerdere levering haar rekenmodel koos, onder de naam voor een nieuwe levering; leeg zonder rekenmodel."""
    gebruikt = indeling(bestanden)
    if not gebruikt or not gebruikt.model:
        return {}
    return {EERDER[gebruikt.bron]: next(b for n in (gebruikt.bron, EERDER[gebruikt.bron]) if (b := bestanden.get(n)) and b.opgehaald_op == gebruikt.opgehaald_op)}


def vraag(isin, lei, cik):
    """Waarop FinanceDatabase deze onderneming zoekt."""
    return {"isin": isin, "lei": lei, "cik": cik and financedatabase.cik(cik)}


def andere_lei(bestanden, lei):
    """Of de groep niet op het ISIN is gevonden en FinanceDatabase nog niet op deze LEI is gevraagd."""
    if BRON not in bestanden or not lei:
        return False
    return _financedatabase(bestanden[BRON]).sleutel != "isin" and financedatabase.regels(bestanden[BRON].inhoud).gezocht["lei"] != lei


def isins(bestanden):
    """Elk ISIN dat FinanceDatabase bij deze onderneming noemt."""
    return {r["isin"] for r in financedatabase.regels(bestanden[BRON].inhoud).rijen if r["isin"]} if BRON in bestanden else set()


def _financedatabase(bestand):
    """De eerste sleutel met een ingevulde bedrijfsgroep telt, in de volgorde ISIN, LEI en CIK."""
    gezocht, rijen = financedatabase.regels(bestand.inhoud)
    for sleutel in financedatabase.SLEUTELS:
        if gevonden := [(r["sector"], r["industry_group"], r["industry"]) for r in rijen
                        if gezocht[sleutel] and r[sleutel] == gezocht[sleutel] and r["industry_group"]]:
            return Indeling(BRON, bestand.opgehaald_op, *_weeg(gevonden), sleutel=sleutel)
    return Indeling(BRON, bestand.opgehaald_op, "")


def _weeg(rijen):
    """(groep, model, sector, industrie, fout, open): de meest genoemde indeling, als alle regels hetzelfde rekenmodel geven."""
    groepen, modellen = sorted({_groep(rij) for rij in rijen}), {_model(rij) for rij in rijen}
    (meest, keer), *rest = Counter(rijen).most_common()
    fout = (f"{BRON} wijst deze onderneming aan verschillende rekenmodellen toe ({', '.join(groepen)})."
            if len(modellen) > 1 else None)
    model = None if fout else modellen.pop()
    if any(k == keer for _, k in rest):
        return groepen[0], model, None, None, fout, f"{BRON} noemt meer indelingen even vaak."
    sector, _, industrie = meest
    return _groep(meest), model, sector or None, industrie or None, fout, None


def _groep(rij):
    """De bedrijfsgroep zoals de belegger haar ziet, of de industrie als die over het rekenmodel beslist."""
    _, groep, industrie = rij
    return industrie if industrie == _CONGLOMERAAT or (groep, industrie) == _BETAALBEDRIJF else groep


def _model(rij):
    _, groep, industrie = rij
    if industrie == _CONGLOMERAAT:
        return None
    return "onderneming" if (groep, industrie) == _BETAALBEDRIJF else _MODELLEN[BRON].get(groep)


def _eodhd(bestand):
    """De GICS-indeling uit een eerder opgehaald Fundamentals-bestand."""
    algemeen = lezer.eodhd(bestand.inhoud)
    sector, industrie = lezer.gics(bestand.inhoud)
    groep = algemeen.groep if algemeen else ""
    model = _MODELLEN["EODHD"].get(groep)
    strijdig = (groep in ("Banks", "Insurance") and sector and sector != "Financials" or model == "onderneming" and sector in ("Financials", "Real Estate")
                or industrie == "Industrial Conglomerates")
    return Indeling("EODHD", bestand.opgehaald_op, groep, None if strijdig else model, sector, industrie,
                    "De GICS-indeling is onduidelijk." if strijdig else None)
