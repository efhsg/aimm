"""Geconsolideerde geldfeiten en relaties uit één SEC-indiening."""

import re
from collections import defaultdict
from decimal import Decimal, DecimalException
from io import BytesIO
from xml.etree import ElementTree as ET

_X = "{http://www.w3.org/1999/xlink}"
_I = "{http://www.xbrl.org/2003/instance}"
_L = "{http://www.xbrl.org/2003/linkbase}"


def _beste_feit(waarden):
    # XBRL OIM §6.2.1: alle afrondingsintervallen moeten elkaar overlappen.
    # Bij gelijke precisie moeten ook de gerapporteerde bedragen gelijk zijn.
    if len(waarden) == 1:
        return waarden[0]
    per_marge = {}
    for bedrag, marge in waarden:
        if bedrag is None or per_marge.setdefault(marge, bedrag) != bedrag:
            return None, None
    if max(b - m for m, b in per_marge.items()) > min(b + m for m, b in per_marge.items()):
        return None, None
    kleinste = min(per_marge)
    return per_marge[kleinste], kleinste


def _feiten(xml, cik):
    parser = ET.iterparse(BytesIO(xml), events=("start-ns", "end"))
    namen = {}
    for event, item in parser:
        if event == "start-ns":
            prefix, uri = item
            if namen.setdefault(prefix, uri) != uri:
                raise ValueError
    contexten, munten = {}, {}
    for context in parser.root.findall(_I + "context"):
        entiteit = context.find(_I + "entity")
        periode = context.find(_I + "period")
        if entiteit is None or periode is None or len(entiteit) != 1 or len(context) != 2:
            continue  # Geen segment of scenario.
        nummer = entiteit.findtext(_I + "identifier", "")
        if nummer.isdigit() and int(nummer) == cik:
            contexten[context.attrib["id"]] = (periode.findtext(_I + "startDate"), periode.findtext(_I + "endDate"))
    for unit in parser.root.findall(_I + "unit"):
        prefix, _, munt = unit.findtext(_I + "measure", "").partition(":")
        if len(unit) == 1 and namen.get(prefix) == "http://www.xbrl.org/2003/iso4217":
            munten[unit.attrib["id"]] = munt
    prefixes = {uri: p for p, uri in namen.items()}
    feiten = defaultdict(lambda: defaultdict(list))
    for feit in parser.root:
        start, eind = contexten.get(feit.get("contextRef"), (None, None))
        munt = munten.get(feit.get("unitRef"))
        if not (start and eind and munt):
            continue
        uri, naam = feit.tag[1:].split("}")
        prefix = prefixes[uri]
        if re.fullmatch(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/\d{4}(?:-\d\d-\d\d)?", uri):
            prefix = "us-gaap"
        elif prefix == "us-gaap":
            raise ValueError
        tag = prefix + ":" + naam
        waarden = feiten[start, eind, munt][tag]
        try:
            bedrag = Decimal(feit.text or "")
            decimalen = feit.get("decimals")
            marge = Decimal(0) if decimalen == "INF" else Decimal("0.5").scaleb(-int(decimalen))
            if not bedrag.is_finite() or not marge.is_finite():
                raise ValueError
            waarden.append((bedrag, marge))
        except (DecimalException, TypeError, ValueError):
            waarden.append((None, None))
    return {periode: {tag: _beste_feit(waarden) for tag, waarden in posten.items()}
            for periode, posten in feiten.items()}


def _relaties(xml, soort):
    rollen = defaultdict(lambda: defaultdict(list if soort == "presentation" else dict))
    ongeldig = set()
    for link in ET.fromstring(xml).iter(_L + soort + "Link"):
        rol = link.attrib[_X + "role"]
        staat = rollen[rol]
        namen = {}
        for loc in link.findall(_L + "loc"):
            label = loc.attrib[_X + "label"]
            schema, _, fragment = loc.attrib[_X + "href"].partition("#")
            tag = fragment.replace("_", ":", 1)
            if tag.startswith("us-gaap:") and not re.match(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/", schema):
                tag = "#" + fragment
            if namen.setdefault(label, tag) != tag:
                ongeldig.add(rol)
        for arc in link.findall(_L + soort + "Arc"):
            van, naar = (namen[arc.attrib[_X + k]] for k in ("from", "to"))
            waarde = Decimal(arc.attrib["weight"] if soort == "calculation" else arc.get("order", "1"))
            if not waarde.is_finite() or arc.get("use") == "prohibited":
                ongeldig.add(rol)
            elif soort == "presentation":
                staat[van].append((naar, waarde, arc.get("preferredLabel")))
            elif staat[van].setdefault(naar, waarde) != waarde:
                ongeldig.add(rol)
    return {rol: staat for rol, staat in rollen.items() if rol not in ongeldig}


def indiening(bestanden, nummer, cik):
    def lees(achtervoegsel, verwerk, argument):
        try:
            return verwerk(bestanden[nummer + achtervoegsel].inhoud, argument)
        except (ET.ParseError, LookupError, ValueError, DecimalException):
            return {}

    feiten = lees("_htm.xml", _feiten, cik)
    presentatie = lees("_pre.xml", _relaties, "presentation")
    sommen = lees("_cal.xml", _relaties, "calculation")
    return feiten, {rol: (presentatie.get(rol, {}), sommen.get(rol, {}))
                    for rol in presentatie.keys() | sommen.keys()}
