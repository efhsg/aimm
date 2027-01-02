"""De herkenning van de notering en de onderneming uit de opgeslagen leveringen."""

from dataclasses import dataclass

from . import bedrijfsindeling
from .lezers import identificatie as lezer
from .lezers.sec import companyfacts

# Zoeken en ID Mapping van EODHD, gevraagd op het ISIN.
ZOEKEN, KOPPELING = "EODHD-zoeken", "EODHD-koppeling"


@dataclass(frozen=True)
class Identificatie:
    groep: str
    cik: int | None
    fout: str | None = None
    lei: str | None = None
    modelfout: str | None = None   # waarom de keuze van het rekenmodel openblijft
    waarschuwing: str | None = None   # dat een eerdere indeling geldt
    naam: str | None = None

    @property
    def model(self):
        return None if self.modelfout else bedrijfsindeling.model(self.groep)

    @property
    def onderneming(self):
        if self.lei:
            return f"LEI:{self.lei}"
        return f"CIK:{self.cik}" if self.cik else None


def identificatie(bestanden, isin=None, code=None) -> Identificatie:
    """De notering volgens EODHD en de bedrijfsgroep. ValueError of KeyError als een bestand ontbreekt of onleesbaar is."""
    gevonden = bedrijfsindeling.indeling(bestanden)
    groep, modelfout, waarschuwing = (gevonden.groep, gevonden.fout, gevonden.waarschuwing) if gevonden else ("", None, None)
    cik, fout = _notering(bestanden, isin, code)
    return Identificatie(groep, cik, fout, modelfout=modelfout, waarschuwing=waarschuwing, naam=notering(bestanden, code)[0])


def _notering(bestanden, isin, code):
    """(CIK, fout): of EODHD deze notering aan dit ISIN koppelt."""
    if KOPPELING in bestanden:
        koppeling = lezer.koppeling(bestanden[KOPPELING].inhoud, code)
        if koppeling is None:
            return None, f"EODHD noemt de notering {code} niet bij dit ISIN."
        if koppeling.isin and koppeling.isin != lezer.isin(isin):
            return None, "Het ISIN bij EODHD wijkt af van de registratie."
        return koppeling.cik, None
    # Een levering van vóór Zoeken en ID Mapping: het Fundamentals-bestand van de notering.
    algemeen = lezer.eodhd(bestanden["EODHD"].inhoud)
    if algemeen is None:
        return None, None
    if isin:
        nummers = algemeen.isins
        if nummers and nummers != {lezer.isin(isin)}:
            return None, "Het ISIN bij EODHD wijkt af van de registratie."
        if not nummers and (not code or algemeen.hoofdticker != code
                            or algemeen.code != lezer.noteringscode(code)):
            return None, "Het ISIN ontbreekt en EODHD bevestigt de notering niet."
    return algemeen.cik, None


def noemt_isin(bestanden, isin, code):
    """Of EODHD foutloos precies dit ISIN aan deze notering koppelt, los van elk ander register."""
    if _notering(bestanden, isin, code)[1]:
        return False
    return KOPPELING in bestanden or bool(algemeen := lezer.eodhd(bestanden["EODHD"].inhoud)) and algemeen.isins == {lezer.isin(isin)}


def gekoppelde_lei(bestanden, code):
    """De LEI die ID Mapping bij deze notering noemt, of None. Zij dient alleen om op te zoeken; GLEIF en FIRDS bevestigen de onderneming."""
    koppeling = lezer.koppeling(bestanden[KOPPELING].inhoud, code)
    return koppeling and koppeling.lei


def notering(bestanden, code):
    """Naam en noteringsvaluta bij EODHD; None voor wat ontbreekt."""
    if ZOEKEN in bestanden:
        return lezer.zoekresultaat(bestanden[ZOEKEN].inhoud, code)
    return lezer.notering(bestanden["EODHD"].inhoud) if "EODHD" in bestanden else (None, None)


def opgehaald_op(bestanden):
    """Wanneer de notering bij EODHD is opgezocht."""
    return bestanden[KOPPELING if KOPPELING in bestanden else "EODHD"].opgehaald_op


def sec_bron(sec, verwacht):
    try:
        nummer, bron = companyfacts(sec.inhoud)
        if verwacht and nummer == verwacht:
            return bron
    except (ValueError, AttributeError):
        pass
    raise ValueError("De SEC-identificatie ontbreekt of wijkt af van EODHD.")
