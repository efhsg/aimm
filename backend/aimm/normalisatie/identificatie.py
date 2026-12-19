"""Bedrijfsgroep en bronidentificatie uit de opgeslagen leveringen."""

from dataclasses import dataclass

from .lezers import identificatie as lezer
from .lezers.sec import companyfacts


_REGULIER = {
    "Energy", "Materials", "Capital Goods", "Commercial & Professional Services", "Transportation",
    "Automobiles & Components", "Consumer Durables & Apparel", "Consumer Services",
    "Consumer Discretionary Distribution & Retail", "Consumer Staples Distribution & Retail",
    "Food, Beverage & Tobacco", "Household & Personal Products", "Health Care Equipment & Services",
    "Pharmaceuticals, Biotechnology & Life Sciences", "Software & Services", "Technology Hardware & Equipment",
    "Semiconductors & Semiconductor Equipment", "Telecommunication Services", "Media & Entertainment", "Utilities",
}


@dataclass(frozen=True)
class Identificatie:
    groep: str
    cik: int | None
    fout: str | None = None
    lei: str | None = None

    @property
    def model(self):
        if self.groep == "Insurance":
            return "verzekeraar"
        if self.groep == "Banks":
            return "bank"
        if self.groep in _REGULIER:
            return "onderneming"
        return None

    @property
    def onderneming(self):
        if self.lei:
            return f"LEI:{self.lei}"
        return f"CIK:{self.cik}" if self.cik else None


def identificatie(algemeen: lezer.Eodhd | None, isin=None, code=None) -> Identificatie:
    if algemeen is None:
        return Identificatie("", None)
    groep = algemeen.groep
    sector = algemeen.sector
    if ((groep in ("Banks", "Insurance") and sector and sector != "Financials")
            or (groep in _REGULIER and sector in ("Financials", "Real Estate"))
            or algemeen.industrie == "Industrial Conglomerates"):
        groep = "onduidelijke indeling"
    if isin:
        nummers = algemeen.isins
        if nummers and nummers != {lezer.isin(isin)}:
            return Identificatie(groep, None, "Het ISIN bij EODHD wijkt af van de registratie.")
        if not nummers and (not code or algemeen.hoofdticker != code
                            or algemeen.code != lezer.noteringscode(code)):
            return Identificatie(groep, None, "Het ISIN ontbreekt en EODHD bevestigt de notering niet.")
    return Identificatie(groep, algemeen.cik)


def sec_bron(sec, verwacht):
    try:
        nummer, bron = companyfacts(sec.inhoud)
        if verwacht and nummer == verwacht:
            return bron
    except (ValueError, AttributeError):
        pass
    raise ValueError("De SEC-identificatie ontbreekt of wijkt af van EODHD.")
