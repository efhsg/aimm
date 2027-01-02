"""Het register geplaatst kapitaal van de AFM.

De bron levert alleen haar hele register. Terug komt elke vermelding van de gevraagde instelling, ongewijzigd, met de vindplaats."""

import json
import re
from collections.abc import Collection
from dataclasses import replace
from xml.etree import ElementTree

from .web import Antwoord, haal

VINDPLAATS = "https://www.afm.nl/export.aspx?type=f25d2ca1-b93c-4331-b025-85df328cd505&format=xml"


def vermeldingen(isins: Collection[str]) -> Antwoord:
    """Elke vermelding, ook een oudere, van een instelling waarvan een melding een van deze ISIN's noemt. Geen enkele is ook een antwoord."""
    antwoord = haal(VINDPLAATS, "Het AFM-register", accept="*/*")
    if antwoord.inhoud is None:
        return antwoord
    try:
        gevonden = _zoek(antwoord.inhoud, set(isins))
    except (ElementTree.ParseError, ValueError):
        return replace(antwoord, inhoud=None, fout="Het AFM-register gaf een onleesbaar bestand")
    return replace(antwoord, inhoud=json.dumps({"vindplaats": VINDPLAATS, "gezocht": sorted(isins), "vermeldingen": gevonden}, ensure_ascii=False).encode())


def _zoek(inhoud, isins):
    register = ElementTree.fromstring(inhoud)
    gelezen = register.findall("vermelding")
    ruw = re.findall(r"<vermelding>.*?</vermelding>", inhoud.decode("utf-8-sig"), re.DOTALL)
    if register.tag != "register" or not gelezen or len(ruw) != len(gelezen):
        raise ValueError("Geen volledig register.")
    instellingen = [(v.findtext("statutairenaam"), v.findtext("kvk")) for v in gelezen]
    gezocht = {wie for wie, v in zip(instellingen, gelezen) if isins & {i.text for i in v.iter("ISIN")}}
    return [tekst for wie, tekst in zip(instellingen, ruw) if wie in gezocht]
