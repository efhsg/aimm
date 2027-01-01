"""SEC: Companyfacts en de XBRL-instantie en linkbases van één indiening."""

import json
import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, DecimalException
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree as ET

from .identificatie import cik
from .xbrl import DEI, IFRS, ISO4217, SRT, US_GAAP, beste_feit, dei_namespace, fasb_namespace, fasb_schema, ifrs_namespace, labelregels, samengesteld, voorvoegsel

_X = "{http://www.w3.org/1999/xlink}"
_I = "{http://www.xbrl.org/2003/instance}"
_L = "{http://www.xbrl.org/2003/linkbase}"
_NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"


def companyfacts(inhoud):
    """Het CIK en de inhoud van Companyfacts."""
    bron = json.loads(inhoud, parse_float=Decimal)
    return cik(bron.get("cik")), bron


def regels(feiten):
    """Elke gedateerde opgave per begripsnaam en eenheid uit Companyfacts."""
    for tag, feit in feiten.items():
        for munt, opgaven in feit.get("units", {}).items():
            for r in opgaven:
                if r.get("accn") and r.get("filed") and r.get("end"):
                    yield tag, munt, r


class Lid(NamedTuple):
    """Een expliciet lid van een dimensie in de context."""
    as_: str | None           # de as als begrip uit US GAAP of SRT (voorvoegsel:naam), anders None
    standaardlid: str | None  # het lid als begrip uit US GAAP of SRT (voorvoegsel:naam), anders None
    lid: tuple[str, str] | None  # namespace en naam van het lid, of None als de context die niet verklaart


def _qnaam(tekst, namen):
    """(namespace, naam) van een QName. Zonder voorvoegsel geldt de standaardnamespace van het bestand."""
    prefix, _, naam = (tekst or "").strip().rpartition(":")
    return namen.get(prefix, ""), naam


def _eenheid(unit, namen):
    """De eenheid in de schrijfwijze van Companyfacts (`USD`, `shares` of `USD/shares`), of None bij een andere eenheid."""
    def maat(ouder):
        maten = ouder.findall(_I + "measure") if ouder is not None else []
        return _qnaam(maten[0].text, namen) if len(maten) == len(ouder if ouder is not None else ()) == 1 else (None, None)

    breuk, aandelen = unit.find(_I + "divide"), (_I[1:-1], "shares")
    if breuk is None:
        uri, naam = maat(unit)
        return naam if uri == ISO4217 or (uri, naam) == aandelen else None
    uri, naam = maat(breuk.find(_I + "unitNumerator"))
    return f"{naam}/shares" if uri == ISO4217 and maat(breuk.find(_I + "unitDenominator")) == aandelen else None


def _leden(entiteit, namen):
    """De expliciete leden van het segment, of None bij een andere opbouw van de entiteit."""
    segment = entiteit.find(_I + "segment")
    if len(entiteit) != 2 or segment is None:
        return None

    def standaard(naam):
        # De namespace van deze publicatie bepaalt de taxonomie, niet het voorvoegsel.
        uri, lokaal = _qnaam(naam, namen)
        for taxonomie in (US_GAAP, SRT):
            if lokaal and fasb_namespace(uri, taxonomie):
                return samengesteld(taxonomie, lokaal)

    leden = []
    for lid in segment:
        if lid.tag != "{http://xbrl.org/2006/xbrldi}explicitMember":
            return None
        uri, lokaal = _qnaam(lid.text, namen)
        leden.append(Lid(standaard(lid.get("dimension")), standaard(lid.text), (uri, lokaal) if uri and lokaal else None))
    return leden


def _feiten(xml, cik, segmenten=None, segmentregels=None):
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
            kies_lid, _ = segmentregels
            lid = kies_lid(_leden(entiteit, namen), periode.find(_I + "instant") is None)
            if not lid:
                continue
            leden[context.attrib["id"]] = lid
        nummer = entiteit.findtext(_I + "identifier", "")
        if nummer.isdigit() and int(nummer) == cik:
            start = periode.findtext(_I + "startDate")
            einde = periode.findtext(_I + ("endDate" if start else "instant"))
            contexten[context.attrib["id"]] = start, einde
    for unit in parser.root.findall(_I + "unit"):
        if eenheid := _eenheid(unit, namen):
            munten[unit.attrib["id"]] = eenheid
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
        if fasb_namespace(uri, US_GAAP):
            prefix = US_GAAP
        elif prefix == US_GAAP:
            raise ValueError
        tag = samengesteld(prefix, naam)
        lid = leden.get(feit.get("contextRef"))
        if lid:
            _, telt = segmentregels
            if not telt(tag, bool(start)):
                continue
        if lid and start:
            waarden = delen[(start, eind, munt), tag][lid]
        elif lid:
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
        segmenten[sleutel] = {lid: beste_feit(v)[0] for lid, v in opgaven.items()}
    return {periode: {tag: beste_feit(waarden) for tag, waarden in posten.items()}
            for periode, posten in feiten.items()}


def _begrip(schema, fragment):
    """Het begrip waarnaar een verwijzing in een linkbase wijst. Een us-gaap-naam buiten het schema van FASB blijft herkenbaar."""
    prefix, scheiding, naam = fragment.partition("_")
    tag = samengesteld(prefix, naam) if scheiding else fragment
    return "#" + fragment if voorvoegsel(tag) == US_GAAP and not fasb_schema(schema) else tag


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
            tag = _begrip(schema, fragment)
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


def indiening(bestanden, nummer, cik, segmenten=None, segmentregels=None):
    """Feiten en per rol de presentatie- en rekenrelaties van één indiening.

    Met `segmenten` vult de lezer ook de feiten per segment. `segmentregels` is dan een paar
    functies van de modelcode: welk lid een context vertegenwoordigt (uit de leden en of het
    een stroom betreft) en of een begrip bij een stroom of stand per segment telt.
    """
    def lees(achtervoegsel, verwerk, *argumenten):
        try:
            return verwerk(bestanden[nummer + achtervoegsel].inhoud, *argumenten)
        except (ET.ParseError, LookupError, ValueError, DecimalException):
            return {}

    feiten = lees("_htm.xml", _feiten, cik, segmenten, segmentregels)
    presentatie = lees("_pre.xml" if nummer + "_pre.xml" in bestanden else ".xsd", _relaties, "presentation")
    sommen = lees("_cal.xml" if nummer + "_cal.xml" in bestanden else ".xsd", _relaties, "calculation")
    return feiten, {rol: (presentatie.get(rol, {}), sommen.get(rol, {}))
                    for rol in presentatie.keys() | sommen.keys()}


def opgeslagen_instanties(bestanden):
    """Het dossiernummer van elke indiening waarvan de levering de XBRL-instantie bevat, waarvoor die ook is opgehaald."""
    return {naam.removesuffix("_htm.xml") for naam in bestanden if naam.endswith("_htm.xml")}


def gebruikte_begrippen(bestanden, nummer, volledig):
    """Wat de bijlagen van één indiening bewijzen: elk US GAAP-begrip, de einddatums van haar feiten en of er een gat is.

    Een begrip kan van een feit komen (ook zonder bedrag), een as of lid, de presentatie of de rekenrelaties. De
    einddatums zijn None als de instantie ze hoort te geven en dat niet doet. Een gat is een bijlage die onleesbaar is,
    geen US GAAP-begrip bevat zoals zij hoort of een onbruikbare verwijzing heeft, en een ontbrekende als de indiening
    `volledig` hoort te zijn. Een gat wist nooit wat de rest wel bewijst."""
    begrippen, einden, gat = set(), set(), False
    instantie = bestanden.get(nummer + "_htm.xml")
    if instantie or volledig:
        begrippen, einden = _uit_instantie(instantie.inhoud) if instantie else (set(), None)
        gat = einden is None
    for achtervoegsel, soort in (("_pre.xml", "presentation"), ("_cal.xml", "calculation")):
        bijlage = bestanden.get(nummer + achtervoegsel) or bestanden.get(nummer + ".xsd")
        if bijlage or volledig:
            verwezen, toereikend = _uit_linkbase(bijlage.inhoud, soort) if bijlage else (set(), False)
            begrippen |= verwezen
            gat = gat or not toereikend
    return begrippen, einden, gat


def _uit_instantie(inhoud):
    """De US GAAP-begrippen en de einddatums van alle feiten buiten het voorblad, ook van uitgesplitste, of niets en None."""
    namen, begrippen, contexten = {}, set(), set()
    try:
        parser = ET.iterparse(BytesIO(inhoud), events=("start-ns", "end"))
        for gebeurtenis, item in parser:
            if gebeurtenis == "start-ns" and namen.setdefault(*item) != item[1]:
                return set(), None
    except (ET.ParseError, LookupError):
        return set(), None
    for element in parser.root.iter():
        uri, _, naam = element.tag.removeprefix("{").partition("}")
        paren = [(uri, naam)]
        if uri == "http://xbrl.org/2006/xbrldi":
            paren = [_qnaam(element.get("dimension"), namen), _qnaam(element.text, namen)]
        begrippen.update(samengesteld(US_GAAP, n) for u, n in paren if n and fasb_namespace(u, US_GAAP))
        if not dei_namespace(uri):
            contexten.add(element.get("contextRef"))
    einden = {dag.text.strip()[:10] for context in parser.root.iter(_I + "context") if context.get("id") in contexten
              for soort in ("endDate", "instant") for dag in context.iter(_I + soort) if dag.text}
    return begrippen, einden if begrippen and einden else None


def _xml_naam(tekst):
    """Of dit volgens de XML-lezer zelf een geldige naam is; alleen dan kan een schema een begrip zo noemen."""
    try:
        return ET.fromstring(f"<{tekst}/>").tag == tekst
    except ET.ParseError:
        return False


def _uit_linkbase(inhoud, soort):
    """De leesbare US GAAP-begrippen in relaties van deze soort, en of die er zijn en elke verwijzing een begrip aanwijst."""
    try:
        wortel = ET.fromstring(inhoud)
    except (ET.ParseError, LookupError):
        return set(), False
    begrippen, toereikend = set(), True
    for link in wortel.iter(_L + soort + "Link"):
        labels = set()
        for loc in link.iter(_L + "loc"):
            labels.add(loc.get(_X + "label"))
            schema, _, fragment = loc.get(_X + "href", "").strip().partition("#")
            prefix, _, naam = fragment.partition("_")
            geldig = _xml_naam(prefix) and _xml_naam(naam)
            if geldig and fasb_schema(schema):
                begrippen.add(samengesteld(US_GAAP, naam))
            elif not geldig or prefix == US_GAAP:
                # Zonder geldige naam, of met een us-gaap-naam buiten het schema van FASB, staat niet vast welk begrip dit is.
                toereikend = False
        einden = {arc.get(_X + kant) for arc in link.iter(_L + soort + "Arc") for kant in ("from", "to")}
        toereikend = toereikend and None not in einden and einden <= labels
    return begrippen, toereikend and bool(begrippen)


class Aandelenfeit(NamedTuple):
    """Een feit over aandelen uit een SEC-instantie; `bedrag` en `marge` zijn None als het bedrag onleesbaar is."""
    begrip: str
    start: str | None
    eind: str | None
    eenheid: str | None
    onderneming: str | None  # het nummer van de rechtspersoon in de context
    leden: tuple[tuple[str | None, str], ...]  # per uitsplitsing de as (None buiten US GAAP) en het lid; leeg is zonder uitsplitsing
    bedrag: Decimal | None
    marge: Decimal | None


def aandelenfeiten(inhoud, begrippen):
    """Elk feit met een van deze begrippen uit US GAAP of het voorblad (dei), ook met een uitsplitsing."""
    namen = {}
    parser = ET.iterparse(BytesIO(inhoud), events=("start-ns", "end"))
    for gebeurtenis, item in parser:
        if gebeurtenis == "start-ns" and namen.setdefault(*item) != item[1]:
            namen[item[0]] = ""  # een voorvoegsel met twee betekenissen bewijst geen standaardbegrip

    def standaard(uri, naam):
        return samengesteld(US_GAAP, naam) if fasb_namespace(uri, US_GAAP) else samengesteld(DEI, naam) if dei_namespace(uri) else None

    contexten = {}
    for c in parser.root.findall(_I + "context"):
        leden = tuple((standaard(*_qnaam(lid.get("dimension"), namen)), (lid.text or "").strip()) for lid in c.iter()
                      if lid.tag in ("{http://xbrl.org/2006/xbrldi}explicitMember", "{http://xbrl.org/2006/xbrldi}typedMember"))
        start, eind, dag = (c.findtext(f"{_I}period/{_I}{soort}") for soort in ("startDate", "endDate", "instant"))
        contexten[c.get("id")] = start, eind or dag, c.findtext(f"{_I}entity/{_I}identifier"), leden
    eenheden = {u.get("id"): _eenheid(u, namen) for u in parser.root.findall(_I + "unit")}
    uit = []
    for feit in parser.root:
        uri, _, lokaal = feit.tag.removeprefix("{").partition("}")
        if (begrip := standaard(uri, lokaal)) in begrippen:
            start, eind, onderneming, leden = contexten.get(feit.get("contextRef"), (None, None, None, ()))
            uit.append(Aandelenfeit(begrip, start, eind, eenheden.get(feit.get("unitRef")), onderneming, leden, *_opgave(feit)))
    return uit


def _opgave(feit):
    """(bedrag, marge) van een feit, of None voor beide als het bedrag of zijn nauwkeurigheid onleesbaar is."""
    try:
        bedrag, decimalen = Decimal(feit.text or ""), feit.get("decimals")
        marge = Decimal(0) if decimalen == "INF" else Decimal("0.5").scaleb(-int(decimalen))
    except (DecimalException, TypeError, ValueError):
        return None, None
    return (bedrag, marge) if bedrag.is_finite() else (None, None)


def standaardfeiten(inhoud, begrippen):
    """(begrip, start, eind, waarde) van elk feit met een van deze US GAAP-begrippen, ook met een uitsplitsing; leeg als de
    instantie onleesbaar is."""
    # De meeste verslagen melden er geen; dan hoeft de hele instantie niet te worden ontleed.
    if not any(begrip.rpartition(":")[2].encode() in inhoud for begrip in begrippen):
        return []
    try:
        wortel = ET.fromstring(inhoud)
    except ET.ParseError:
        return []
    contexten = {c.get("id"): c.find(_I + "period") for c in wortel.findall(_I + "context")}
    uit = []
    for feit in wortel:
        uri, _, lokaal = feit.tag.removeprefix("{").partition("}")
        begrip, periode = samengesteld(US_GAAP, lokaal), contexten.get(feit.get("contextRef"))
        if begrip in begrippen and fasb_namespace(uri, US_GAAP) and periode is not None:
            start = periode.findtext(_I + "startDate")
            uit.append((begrip, start, periode.findtext(_I + ("endDate" if start else "instant")), (feit.text or "").strip()))
    return uit


def verwijzingen(inhoud, begrippen):
    """Per (begrip, einddatum) de US GAAP-begrippen waarnaar een keuzelijst van de indiening verwijst, zoals de balanspost waarin
    een lease zit. Een verslag noemt ze als `us-gaap:Naam` of als adres in de taxonomie (`http://fasb.org/us-gaap/2025#Naam`)."""
    uit = defaultdict(set)
    for begrip, _, eind, tekst in standaardfeiten(inhoud, begrippen):
        for verwijzing in tekst.split():
            schema, hek, naam = verwijzing.rpartition("#")
            if fasb_namespace(schema, US_GAAP) if hek else voorvoegsel(verwijzing) == US_GAAP:
                uit[begrip, eind].add(samengesteld(US_GAAP, naam) if hek else verwijzing)
    return dict(uit)


def labels(feiten):
    """Per US GAAP-begrip het taxonomielabel uit Companyfacts."""
    return {samengesteld(US_GAAP, tag): feit["label"] for tag, feit in feiten.items()
            if isinstance(feit, dict) and isinstance(feit.get("label"), str) and feit["label"]}


def verslaglabels(bestanden, nummer):
    """Per begrip alle labels die de indiening zelf geeft: (soort, taal, tekst); leeg als de levering haar labelbestand mist."""
    bestand, gevonden = bestanden.get(nummer + "_lab.xml") or bestanden.get(nummer + ".xsd"), defaultdict(list)
    try:
        for tag, *label in labelregels(ET.fromstring(bestand.inhoud), _begrip) if bestand else ():
            gevonden[tag].append(label)
    except (ET.ParseError, KeyError, LookupError):
        return {}
    return dict(gevonden)


class Indiening(NamedTuple):
    """Een indiening zoals SEC submissions haar noemt; `periode` is het einde van de verslagperiode, of leeg."""
    nummer: str
    vorm: str
    ingediend: str
    periode: str
    xbrl: bool
    document: str | None
    inline: bool


def indieningen(inhoud):
    """De recente indieningen van één onderneming (SEC submissions), of de oudere uit een vervolglijst."""
    lijst = json.loads(inhoud)
    recent = lijst["filings"]["recent"] if "filings" in lijst else lijst
    velden = ("accessionNumber", "form", "filingDate", "reportDate", "isXBRL", "primaryDocument", "isInlineXBRL")
    return [Indiening(nummer, vorm, ingediend, periode, bool(xbrl), document or None, bool(inline))
            for nummer, vorm, ingediend, periode, xbrl, document, inline in zip(*(recent[v] for v in velden), strict=True)]


# Vóór 2009 vroeg de SEC geen XBRL; een vervolglijst die eerder eindigt, kan geen XBRL-jaarverslag noemen.
_XBRL_SINDS = "2009-01-01"


def oudere_lijsten(inhoud):
    """De bestandsnaam van elke vervolglijst die een XBRL-jaarverslag kan noemen. De SEC verdeelt een lange lijst met indieningen."""
    return [f["name"] for f in json.loads(inhoud)["filings"].get("files", ()) if f["filingTo"] >= _XBRL_SINDS]


def hoofddocumenten(inhoud):
    """Per dossiernummer het hoofddocument en of het inline XBRL is."""
    return {i.nummer: (i.document, i.inline) for i in indieningen(inhoud)}


# Rechtsvormen aan het einde van een naam; de SEC schrijft ze anders dan de andere bronnen.
_RECHTSVORM = re.compile(r"(?:PLC|NV|SA|SE|AG|AS|ASA|AB|SPA|OYJ|KGAA|LTD|LIMITED|INC|CORP)$")


def _naam(tekst):
    # De SEC zet soms een landcode achter de naam (`/FI`) en spaties tussen losse letters (`N V`).
    kaal = unicodedata.normalize("NFKD", re.sub(r"\s/\w+/?$", "", tekst)).upper()
    return _RECHTSVORM.sub("", re.sub(r"[^A-Z0-9]", "", kaal))


def naamgenoten(inhoud, namen):
    """De CIK van elke onderneming in de naamlijst van de SEC met een van deze namen. Een naam bewijst niets."""
    gezocht = {_naam(n) for n in namen} - {""}
    return sorted({r["cik_str"] for r in json.loads(inhoud).values() if _naam(r["title"]) in gezocht})


class Verslagfeit(NamedTuple):
    """Een bedrag over een periode uit een XBRL-instantie, met de as en het lid van elke uitsplitsing."""
    begrip: str
    start: str
    eind: str
    valuta: str
    per_aandeel: bool
    uitsplitsing: tuple[tuple[str, str], ...]


def verslagfeiten(inhoud, cik, volledig=False):
    """Per feit in een standaardbegrip het bedrag, of None als de opgaven elkaar tegenspreken. ValueError als de
    instantie onleesbaar is of een andere onderneming betreft. Met `volledig`
    staan ook de standen erin, met een lege start, en eigen begrippen als `#naam`; een feit dat uitdrukkelijk geen bedrag heeft (nil) valt dan weg."""
    namen = {}
    try:
        parser = ET.iterparse(BytesIO(inhoud), events=("start-ns", "end"))
        for gebeurtenis, item in parser:
            if gebeurtenis == "start-ns" and namen.setdefault(*item) != item[1]:
                raise ValueError("Een voorvoegsel verwijst naar twee taxonomieën.")
        wortel = parser.root
    except ET.ParseError as fout:
        raise ValueError("Onleesbare XBRL-instantie.") from fout

    def standaard(uri, naam):
        if ifrs_namespace(uri):
            return samengesteld(IFRS, naam)
        return samengesteld(US_GAAP, naam) if fasb_namespace(uri, US_GAAP) else None

    def begrip(tekst):
        return standaard(*_qnaam(tekst, namen)) or f"#{(tekst or '').strip()}"

    contexten, eigen = {}, False
    for context in wortel.findall(_I + "context"):
        entiteit, periode = context.find(_I + "entity"), context.find(_I + "period")
        if entiteit is None or periode is None:
            continue
        nummer = entiteit.findtext(_I + "identifier", "").strip()
        if not nummer.isdigit() or int(nummer) != cik:
            continue
        eigen = True
        start, eind = (periode.findtext(_I + soort, "").strip()[:10] for soort in ("startDate", "endDate"))
        if volledig and not (start or eind):
            eind = periode.findtext(_I + "instant", "").strip()[:10]
        if eind and (start or volledig):
            contexten[context.get("id")] = start, eind, tuple(sorted(
                (begrip(lid.get("dimension")), begrip(lid.text)) for deel in (_I + "segment", _I + "scenario")
                for vak in context.iter(deel) for lid in vak))
    if not eigen:
        raise ValueError("De XBRL-instantie hoort bij een andere onderneming.")

    eenheden = {}
    for unit in wortel.findall(_I + "unit"):
        munt, _, per_stuk = (_eenheid(unit, namen) or "shares").partition("/")
        if munt != "shares":
            eenheden[unit.get("id")] = munt, bool(per_stuk)

    opgaven = defaultdict(list)
    for feit in wortel:
        context, eenheid = contexten.get(feit.get("contextRef")), eenheden.get(feit.get("unitRef"))
        uri, _, naam = feit.tag.removeprefix("{").partition("}")
        if not (context and eenheid and (tag := standaard(uri, naam) or (f"#{naam}" if volledig else None))):
            continue
        start, eind, leden = context
        if volledig and feit.get(_NIL) in ("true", "1"):
            continue
        opgaven[Verslagfeit(tag, start, eind, *eenheid, leden)].append(_opgave(feit))
    return {feit: beste_feit(waarden)[0] for feit, waarden in opgaven.items()}


_ARCHIEF = "https://www.sec.gov/Archives/edgar/data"


def link(cik, nummer, document=None, inline=False):
    """Het hoofddocument in de Inline XBRL Viewer of het EDGAR-archief, anders de indexpagina."""
    pad = f"{_ARCHIEF}/{cik}/{nummer.replace('-', '')}/"
    if not document:
        return pad + f"{nummer}-index.htm"
    if inline:
        return "https://www.sec.gov/ix?doc=" + pad.removeprefix("https://www.sec.gov") + document
    return pad + document
