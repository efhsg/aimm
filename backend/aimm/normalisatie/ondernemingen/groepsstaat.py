"""Gedeelde controle van bedragen en titels van groepsstaten."""

import re

from ..gedeeld import toelichtingsrol
from ..lezers.xbrl import rolnaam


def _bedrag(posten, tags):
    waarden = {v for tag in tags for v in posten.get(tag, ())}
    if len(waarden) == 1:
        return next(iter(waarden))


def _groepstitel(rol) -> bool | None:
    # Ook een toelichting kan de omzet en nettowinst van de groep bevatten.
    if toelichtingsrol(rol):
        return False
    naam = re.sub(r"[-_ ]", "", rolnaam(rol)).lower()
    # Een rolnummer kan voor of achter de titel staan. Toets de volledige
    # resterende titel zodat een samenvatting geen groepsstaat wordt.
    if not re.fullmatch(r"(?:role)?[0-9]+", naam):
        naam = re.sub(r"^(?:role)?[0-9]+|[0-9]+$", "", naam)
        resultaat = r"(?:income|operations|earnings|profit|profitloss|profitorloss|comprehensiveincome)"
        staat = rf"(?:statements?of(?:consolidated)?{resultaat}|{resultaat}statements?)"
        titel = rf"(?:consolidated{resultaat}|(?:consolidated)?{staat})"
        if re.fullmatch(titel + r"(?:and(?:other)?comprehensiveincome(?:loss)?)?", naam):
            return True

    return None  # Een onbekende titel laat de beoordeling aan de XBRL-relaties.
