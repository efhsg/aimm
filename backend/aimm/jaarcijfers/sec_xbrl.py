"""Geconsolideerde geldfeiten en relaties uit één SEC-indiening."""

import re
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, DecimalException
from io import BytesIO
from xml.etree import ElementTree as ET

from .xbrl import RESULTAATKOP, TOELICHTING, Publicatie, bereik, jaarperiode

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


def _segment(entiteit, namen, stroom=False):
    # De gewone bedrijfssegmenten kunnen een andere verdeling van bijvoorbeeld
    # goodwill hebben. Alleen de expliciete consolidatie-uitsplitsing telt.
    segment = entiteit.find(_I + "segment")
    if len(entiteit) != 2 or segment is None or len(segment) not in (1, 2):
        return

    def begrip(naam):
        prefix, _, lokaal = (naam or "").strip().partition(":")
        if re.fullmatch(r"https?://(?:xbrl\.)?fasb\.org/(?:us-gaap|srt)/\d{4}(?:-\d\d-\d\d)?", namen.get(prefix, "")):
            return lokaal

    assen = {}
    toegestaan = {"StatementBusinessSegmentsAxis", "StatementGeographicalAxis" if stroom else "ConsolidationItemsAxis"}
    for lid in segment:
        if lid.tag != "{http://xbrl.org/2006/xbrldi}explicitMember":
            return
        asnaam = begrip(lid.get("dimension"))
        if asnaam not in toegestaan or asnaam in assen:
            return
        assen[asnaam] = lid.text
    if stroom:
        if "StatementBusinessSegmentsAxis" not in assen:
            return
        leden = []
        for asnaam in ("StatementBusinessSegmentsAxis", "StatementGeographicalAxis"):
            if asnaam in assen:
                prefix, _, lokaal = (assen[asnaam] or "").strip().partition(":")
                if prefix not in namen or not lokaal:
                    return
                leden.append((namen[prefix], lokaal))
        return tuple(leden)
    soort = begrip(assen.get("ConsolidationItemsAxis"))
    if soort == "OperatingSegmentsMember":
        naam = assen.get("StatementBusinessSegmentsAxis") or ""
        prefix, _, lokaal = naam.strip().partition(":")
        if prefix in namen and lokaal:
            return soort, (namen[prefix], lokaal)
    elif len(assen) == 1 and soort in ("CorporateNonSegmentMember", "MaterialReconcilingItemsMember",
                                       "SegmentDiscontinuedOperationsMember"):
        return soort, ""


def _feiten(xml, cik, segmenten=None):
    parser = ET.iterparse(BytesIO(xml), events=("start-ns", "end"))
    namen = {}
    for event, item in parser:
        if event == "start-ns":
            prefix, uri = item
            if namen.setdefault(prefix, uri) != uri:
                raise ValueError
    contexten, munten, leden = {}, {}, {}
    for context in parser.root.findall(_I + "context"):
        entiteit = context.find(_I + "entity")
        periode = context.find(_I + "period")
        if entiteit is None or periode is None or len(context) != 2:
            continue
        if len(entiteit) != 1:
            if segmenten is None:
                continue
            lid = _segment(entiteit, namen, periode.find(_I + "instant") is None)
            if not lid:
                continue
            leden[context.attrib["id"]] = lid
        nummer = entiteit.findtext(_I + "identifier", "")
        if nummer.isdigit() and int(nummer) == cik:
            start = periode.findtext(_I + "startDate")
            einde = periode.findtext(_I + ("endDate" if start else "instant"))
            contexten[context.attrib["id"]] = start, einde
    for unit in parser.root.findall(_I + "unit"):
        prefix, _, munt = unit.findtext(_I + "measure", "").partition(":")
        if len(unit) == 1 and namen.get(prefix) == "http://www.xbrl.org/2003/iso4217":
            munten[unit.attrib["id"]] = munt
    prefixes = {uri: p for p, uri in namen.items()}
    feiten = defaultdict(lambda: defaultdict(list))
    delen = defaultdict(lambda: defaultdict(list))
    for feit in parser.root:
        start, eind = contexten.get(feit.get("contextRef"), (None, None))
        munt = munten.get(feit.get("unitRef"))
        if not (eind and munt):
            continue
        uri, naam = feit.tag[1:].split("}")
        prefix = prefixes[uri]
        if re.fullmatch(r"https?://(?:xbrl\.)?fasb\.org/us-gaap/\d{4}(?:-\d\d-\d\d)?", uri):
            prefix = "us-gaap"
        elif prefix == "us-gaap":
            raise ValueError
        tag = prefix + ":" + naam
        lid = leden.get(feit.get("contextRef"))
        if lid and start:
            if tag != "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment":
                continue
            waarden = delen[(start, eind, munt), tag][lid]
        elif lid:
            if tag not in ("us-gaap:Assets", "us-gaap:LiabilitiesCurrent"):
                continue
            waarden = delen[eind, munt, tag][lid]
        else:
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
    for sleutel, opgaven in delen.items():
        segmenten[sleutel] = {lid: _beste_feit(v)[0] for lid, v in opgaven.items()}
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


def indiening(bestanden, nummer, cik, segmenten=None):
    def lees(achtervoegsel, verwerk, *argumenten):
        try:
            return verwerk(bestanden[nummer + achtervoegsel].inhoud, *argumenten)
        except (ET.ParseError, LookupError, ValueError, DecimalException):
            return {}

    feiten = lees("_htm.xml", _feiten, cik, segmenten)
    presentatie = lees("_pre.xml" if nummer + "_pre.xml" in bestanden else ".xsd", _relaties, "presentation")
    sommen = lees("_cal.xml" if nummer + "_cal.xml" in bestanden else ".xsd", _relaties, "calculation")
    return feiten, {rol: (presentatie.get(rol, {}), sommen.get(rol, {}))
                    for rol in presentatie.keys() | sommen.keys()}


_JAAR = {"10-K", "10-K/A"}
_BIJLAGE = {"8-K", "8-K/A"}
_WINST = {"NetIncomeLoss", "ProfitLoss"}
_KAS = {"NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"}


def _regels(feiten):
    for tag, feit in feiten.items():
        for munt, regels in feit.get("units", {}).items():
            for r in regels:
                if r.get("accn") and r.get("filed") and r.get("end"):
                    yield tag, munt, r


def dossiers(feiten, jaarverslagen):
    # Companyfacts bevat ook de indieningen buiten submissions.recent.
    nummers = set()
    for tag, _, r in _regels(feiten):
        vorm = r.get("form")
        if ((jaarverslagen and vorm in _JAAR) or
                (vorm in _BIJLAGE and tag in _KAS and r.get("start")
                 and jaarperiode(r["start"], date.fromisoformat(r["end"])))):
            nummers.add(r["accn"])
    return sorted(nummers, reverse=True)


VOOR_BELASTING = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
VOOR_BELASTING_OUD = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"


def groepsstaten(staten):
    return {rol: gegevens for rol, gegevens in staten.items()
            if not TOELICHTING.search(re.sub("[-_ ]", "", rol))
            and not re.search("supplement|summary|parenthetical", rol, re.I)}


def _jaarstaten(staten):
    # De drie totalen moeten onder de kop van hun eigen groepsstaat staan.
    posten = set()
    for pre, _ in groepsstaten(staten).values():
        wortels = pre.keys() - {t for regels in pre.values() for t, _, _ in regels}
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items() if not TOELICHTING.search(t)}
        for kop in bereik(takken, wortels) & pre.keys():
            if kop == "us-gaap:StatementOfFinancialPositionAbstract":
                tags = {"Assets"}
            elif RESULTAATKOP.fullmatch(kop):
                tags = _WINST
            elif kop == "us-gaap:StatementOfCashFlowsAbstract":
                tags = _KAS
            else:
                continue
            regels = bereik(takken, [kop])
            posten.update(t for t in tags if "us-gaap:" + t in regels)
    return posten


def herzieningen(feiten, bestanden, cik, reeks):
    # Alleen eerder als boekjaar ingediende perioden van deze groep. Toets
    # de nettowinst en kasstroom in de instantie zonder dimensies aan Companyfacts.
    origineel = defaultdict(lambda: defaultdict(set))
    kandidaten = defaultdict(dict)
    totalen = _WINST | _KAS | {"Assets"}
    for tag, munt, r in _regels(feiten):
        if tag not in totalen:
            continue
        if tag != "Assets" and not r.get("start"):
            continue
        sleutel = r.get("start"), r["end"], munt
        if r.get("form") in _JAAR and tag in _WINST:
            origineel[sleutel, tag][r["filed"]].add(r.get("val"))
        elif r.get("form") in _BIJLAGE and (tag == "Assets" or jaarperiode(r["start"], date.fromisoformat(r["end"]))):
            posten = kandidaten[r["accn"], r["filed"]].setdefault(sleutel, defaultdict(set))
            posten[tag].add(r.get("val"))

    def sluit_aan(sleutel, datum, waarden):
        # Een herindeling mag geen gecorrigeerde nettowinst terugdraaien.
        ankers = []
        for tag in _WINST & waarden.keys():
            eerder = origineel[sleutel, tag]
            laatste = max((d for d in eerder if d < datum), default=None)
            if laatste:
                ankers.append(eerder[laatste] == {waarden[tag]})
        return bool(ankers) and all(ankers)

    geldig = {}
    ontbrekend = []
    for (nummer, datum), perioden in kandidaten.items():
        instantie, staten = indiening(bestanden, nummer, cik)
        if not instantie or not any(pre for pre, _ in staten.values()):
            for sleutel, posten in perioden.items():
                start, eind, munt = sleutel
                if not start or (None, eind, munt) not in perioden or _KAS.isdisjoint(posten):
                    continue
                if any(d < datum for t in _WINST & posten.keys() for d in origineel[sleutel, t]):
                    ontbrekend.append(nummer)
                    break
            continue
        gemeld = _jaarstaten(staten)
        bevestigd = set()
        balansen = set()
        for sleutel, posten in perioden.items():
            waarden = {}
            for tag, bedragen in posten.items():
                waarde = instantie.get(sleutel, {}).get("us-gaap:" + tag, (None,))[0]
                if tag in gemeld and waarde is not None and bedragen == {waarde}:
                    waarden[tag] = waarde
            if "Assets" in waarden and not sleutel[0]:
                balansen.add(sleutel[1:])
            if not _KAS.isdisjoint(waarden) and sluit_aan(sleutel, datum, waarden):
                bevestigd.add(sleutel)
        if any(s[1:] in balansen for s in bevestigd):
            datums = {(None, dag, munt) for start, eind, munt in bevestigd
                      for dag in (eind, (date.fromisoformat(start) - timedelta(days=1)).isoformat())}
            geldig[nummer, datum] = {k: instantie.get(k, {}) for k in bevestigd | datums}
    if ontbrekend:
        reeks["waarschuwing"] = (
            "Een mogelijke herziening kon niet worden gecontroleerd. Geen bruikbare XBRL-bijlagen voor "
            + ", ".join(sorted(ontbrekend)) + ". Haal de jaarcijfers opnieuw op.")
    return geldig


def sec(feiten, herzien):
    for tag, valuta, r in _regels(feiten):
        nummer, datum = r["accn"], r["filed"]
        waarde = r.get("val")
        if r.get("form") not in _JAAR:
            periode = r.get("start"), r["end"], valuta
            posten = herzien.get((nummer, datum), {}).get(periode)
            if r.get("form") not in _BIJLAGE or posten is None:
                continue
            if posten.get("us-gaap:" + tag, (None,))[0] != waarde:
                waarde = None
        publicatie = Publicatie("", datum, nummer, datum)
        yield publicatie, r.get("start"), r["end"], valuta, "us-gaap:" + tag, waarde
