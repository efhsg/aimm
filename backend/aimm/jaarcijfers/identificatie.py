"""Bedrijfsgroep en bronidentificatie uit de opgeslagen leveringen."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal


_REGULIER = {
    "Energy", "Materials", "Capital Goods", "Commercial & Professional Services", "Transportation",
    "Automobiles & Components", "Consumer Durables & Apparel", "Consumer Services",
    "Consumer Discretionary Distribution & Retail", "Consumer Staples Distribution & Retail",
    "Food, Beverage & Tobacco", "Household & Personal Products", "Health Care Equipment & Services",
    "Pharmaceuticals, Biotechnology & Life Sciences", "Software & Services", "Technology Hardware & Equipment",
    "Semiconductors & Semiconductor Equipment", "Telecommunication Services", "Media & Entertainment", "Utilities",
}


def cik(waarde):
    tekst = str(waarde).strip()
    if re.fullmatch(r"[0-9]{1,10}", tekst):
        return int(tekst) or None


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

    def model_gewijzigd(self, sleutel, vorige):
        return (not self.fout and self.onderneming == sleutel and bool(self.groep)
                and self.model != vorige["model"])

    @property
    def onderneming(self):
        if self.lei:
            return f"LEI:{self.lei}"
        return f"CIK:{self.cik}" if self.cik else None


def identificatie(bron, isin=None, code=None) -> Identificatie:
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")
    algemeen = bron.get("General")
    if not isinstance(algemeen, dict):
        return Identificatie("", None)
    groep = algemeen.get("GicGroup")
    groep = groep.strip() if isinstance(groep, str) else ""
    sector = algemeen.get("GicSector")
    if ((groep in ("Banks", "Insurance") and sector and sector != "Financials")
            or (groep in _REGULIER and sector in ("Financials", "Real Estate"))
            or algemeen.get("GicIndustry") == "Industrial Conglomerates"):
        groep = "onduidelijke indeling"
    if isin:
        nummers = {str(algemeen[k]).strip().upper() for k in ("ISIN", "Isin") if algemeen.get(k) is not None}
        nummers.discard("")
        if nummers and nummers != {isin}:
            return Identificatie(groep, None, "Het ISIN bij EODHD wijkt af van de registratie.")
        if not nummers and (not code or algemeen.get("PrimaryTicker") != code
                            or algemeen.get("Code") != code.rsplit(".", 1)[0]):
            return Identificatie(groep, None, "Het ISIN ontbreekt en EODHD bevestigt de notering niet.")
    return Identificatie(groep, cik(algemeen.get("CIK")))


def sec_bron(sec, verwacht):
    try:
        bron = json.loads(sec.inhoud, parse_float=Decimal)
        if verwacht and cik(bron.get("cik")) == verwacht:
            return bron
    except (ValueError, AttributeError):
        pass
    raise ValueError("De SEC-identificatie ontbreekt of wijkt af van EODHD.")
