"""Het register geplaatst kapitaal van de AFM.

De bron levert alleen haar hele register. Terug komt elke vermelding die bij de gevraagde instelling kan horen, ongewijzigd, met de
vindplaats. Normalisatie beslist welke er werkelijk bij horen."""

import json
import re
from collections.abc import Collection
from dataclasses import replace
from xml.etree import ElementTree

from .web import Antwoord, haal

VINDPLAATS = "https://www.afm.nl/export.aspx?type=f25d2ca1-b93c-4331-b025-85df328cd505&format=xml"
# De AFM levert wisselend het volledige register en een uitgeklede versie zonder ISIN's (gezien op 2 januari 2027: 9,7 en 3,2 MB).
_POGINGEN = 4


def vermeldingen(isins: Collection[str]) -> Antwoord:
    """Elke vermelding met een van deze ISIN's, en elke andere die met zo'n vermelding de naam of het KvK-nummer deelt. Geen enkele is ook een antwoord."""
    for _ in range(_POGINGEN):
        antwoord = haal(VINDPLAATS, "Het AFM-register", accept="*/*")
        if antwoord.inhoud is None:
            return antwoord
        try:
            gevonden = _zoek(antwoord.inhoud, set(isins))
            break
        except (ElementTree.ParseError, ValueError):
            continue
    else:
        return replace(antwoord, inhoud=None, fout="Het AFM-register gaf een onvolledig of onleesbaar bestand")
    return replace(antwoord, inhoud=json.dumps({"vindplaats": VINDPLAATS, "gezocht": sorted(isins), "vermeldingen": gevonden}, ensure_ascii=False).encode())


def _zoek(inhoud, isins):
    register = ElementTree.fromstring(inhoud)
    gelezen = register.findall("vermelding")
    ruw = re.findall(r"<vermelding>.*?</vermelding>", inhoud.decode("utf-8-sig"), re.DOTALL)
    if register.tag != "register" or not gelezen or len(ruw) != len(gelezen) or register.find(".//ISIN") is None:
        raise ValueError("Geen volledig register.")
    kenmerken = [{(veld, tekst) for veld in ("statutairenaam", "kvk") if (tekst := (v.findtext(veld) or "").strip())} for v in gelezen]
    genoemd = [bool(isins & {(i.text or "").strip() for i in v.iter("ISIN")}) for v in gelezen]
    gezocht = {k for van, raak in zip(kenmerken, genoemd) if raak for k in van}
    return [tekst for van, raak, tekst in zip(kenmerken, genoemd, ruw) if raak or van & gezocht]
