"""Geconsolideerde feiten en rekenrelaties."""

import json
import posixpath
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as Compressiefout


class Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None
    ook_ongedateerd: bool = False


def esef(bestanden, lei, onderbouwing=None, *, per_rol=False, inline=None):
    bestand = bestanden["ESEF-register"]
    register = json.loads(bestand.inhoud)
    groepen = defaultdict(list)
    for item in register["data"]:
        p = item["attributes"]
        einde = date.fromisoformat(p["period_end"])
        groepen[einde, p.get("sha256") or p.get("json_url")].append(p)
    for (einde, _), versies in sorted(groepen.items(), key=lambda paar: paar[0][0], reverse=True):
        yield einde, _feiten(versies, bestanden, lei, einde, bestand.opgehaald_op.date(), onderbouwing, per_rol, inline)


def _feiten(versies, bestanden, lei, einde_verslag, peildatum, onderbouwing, per_rol, inline):
    # Het pakket onderbouwt afleidingen. Directe feiten blijven zelfstandig bruikbaar.
    beschikbaar = [r for r in versies if r.get("json_url") in bestanden]
    bron = max(beschikbaar, key=lambda r: r.get("package_url") in bestanden, default=None)
    if bron is None:
        raise ValueError(f"Noodzakelijk ESEF-verslag voor {einde_verslag} ontbreekt.")
    pad = bron["json_url"]
    verslag = json.loads(bestanden[pad].inhoud, parse_float=Decimal)
    # Hetzelfde pakket kan in meerdere landen zijn ingediend.
    gedateerd = [r for r in versies if r.get("published")]
    p = min(gedateerd or versies, key=lambda r: datetime.fromisoformat(r.get("published") or r["date_added"]))
    namen = verslag["documentInfo"]["namespaces"]
    datum = p.get("published") or None
    # Houd beschikbaarheid los van de gedateerde indieningen van hetzelfde pakket.
    bekend = min((datetime.fromisoformat(r.get("published") or r["date_added"]) for r in versies),
                 key=lambda tijd: tijd.date())
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum, len(gedateerd) < len(versies))
    if not pad.startswith(f"/{lei}/"):
        raise ValueError("Het verslag hoort bij een andere onderneming.")
    pakket = bestanden.get(bron.get("package_url")) if onderbouwing is not None else None
    staten, ankers = ({} if per_rol else []), set()
    if pakket:
        try:
            staten, ankers = berekeningen(pakket, namen, per_rol)
        except ValueError:
            pass
    marges = defaultdict(dict)
    if onderbouwing is not None:
        onderbouwing[publicatie] = staten, ankers, marges
    ids = {}
    if inline is not None and pakket:
        # De selectie van feit-ID’s hangt af van de JSON, de entiteit en het
        # verslagjaar. De publicatie en peildatum zijn hierboven al apart getoetst.
        inline[publicatie] = pakket, ids, (bestanden[pad].digest, lei, einde_verslag)
    eigen_feiten = False
    for feit_id, feit in verslag["facts"].items():
        d = feit["dimensions"]
        schema, _, nummer = d.get("entity", "").partition(":")
        if nummer != lei or namen.get(schema) != "http://standards.iso.org/iso/17442":
            continue
        eigen_feiten = True
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if set(d) != {"entity", "period", "concept", "unit"}:
            continue
        muntprefix, _, valuta = d["unit"].partition(":")
        eenheid = namen.get(muntprefix)
        if eenheid != "http://www.xbrl.org/2003/iso4217":
            continue
        start, _, grens = d["period"].rpartition("/")
        if (start and not start.endswith("T00:00:00")) or not grens.endswith("T00:00:00"):
            continue
        einde = date.fromisoformat(grens[:10]) - timedelta(days=1)
        if einde > einde_verslag:
            continue
        prefix, naam = d["concept"].split(":", 1)
        if re.fullmatch(r"https?://xbrl.ifrs.org/taxonomy/[^/]+/ifrs-full", namen[prefix]):
            tag = "ifrs-full:" + naam
        elif prefix in ("ifrs-full", "us-gaap"):
            continue
        else:
            tag = d["concept"]
        sleutel = start[:10], einde.isoformat(), valuta
        if inline is not None and pakket:
            ids[feit_id] = sleutel, tag, feit["value"]
        if onderbouwing is not None:
            periode = marges[sleutel]
            decimalen = feit.get("decimals")
            marge = Decimal("0.5").scaleb(-decimalen) if type(decimalen) is int else 0
            periode[tag] = min(marge, periode.get(tag, marge))
        yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]
    if not eigen_feiten:
        raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")


def boekjaar(eind):
    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    return eind.year - int(eind.month == 1 and eind.day <= 7)


def verslagnaam(pub):
    """Het verslag in gewone taal; het dossiernummer blijft bij de bronverwijzing."""
    if pub.verslagperiode:
        return f"het jaarverslag over {boekjaar(date.fromisoformat(pub.verslagperiode))}"
    return f"het SEC-verslag van {pub.gepubliceerd}" if pub.gepubliceerd else "een verslag zonder datum"


class _Pakket:
    """Lees een gedeeld, onveranderlijk ZIP-pakket zonder een volledige BytesIO-kopie."""

    def __init__(self, inhoud):
        self.inhoud = inhoud
        self.positie = 0

    def seekable(self):
        return True

    def tell(self):
        return self.positie

    def seek(self, offset, whence=0):
        plek = (0, self.positie, len(self.inhoud))[whence] + offset
        if plek < 0:
            raise OSError("Ongeldige positie in rapportpakket")
        self.positie = plek
        return plek

    def read(self, size=-1):
        begin = self.positie
        deel = self.inhoud[begin:] if size < 0 else self.inhoud[begin:begin + size]
        self.positie += len(deel)
        return bytes(deel)


_RIJ = "{http://www.w3.org/1999/xhtml}tr"
_GETAL = "{http://www.xbrl.org/2013/inlineXBRL}nonFraction"
_BLOK = "{http://www.w3.org/1999/xhtml}div"
_TABEL = "{http://www.w3.org/1999/xhtml}table"


def _positie(element):
    if element.tag != _BLOK:
        return None
    stijl = element.get("style", "").lower()
    if "absolute" not in stijl:
        return None
    css = {k.strip(): v.strip() for k, _, v in (deel.partition(":") for deel in stijl.split(";"))}
    if css.get("position") == "absolute" and all(
        re.fullmatch(r"[0-9]+(?:\.[0-9]+)?pt", css.get(k, "")) for k in ("top", "left")
    ):
        return Decimal(css["top"][:-2]), Decimal(css["left"][:-2])


class _Tabelbouwer(ElementTree.TreeBuilder):
    """Verwerk de parsergebeurtenissen direct, zonder wachtrij met alle XML-elementen."""

    def __init__(self, lees, vaste_regels):
        super().__init__()
        self.lees = lees
        self.vaste_regels = vaste_regels
        self.diepte = 0
        self.tabellen = []
        self.regels = []

    def start(self, tag, attrib):
        element = super().start(tag, attrib)
        if tag == _TABEL:
            self.tabellen.append({})
        if tag == _RIJ or (tag == _BLOK and _positie(element)):
            self.diepte += 1

    def data(self, tekst):
        if self.diepte:
            super().data(tekst)

    def end(self, tag):
        element = super().end(tag)
        cel = tag == _BLOK and _positie(element)
        if tag == _RIJ or cel:
            self.diepte -= 1
        if tag == _RIJ and self.tabellen and len(element) and element.find(".//" + _RIJ) is None:
            self.regels.append(self.lees(element, self.tabellen[-1], range(1, len(element))))
        elif tag == _TABEL:
            self.tabellen.pop()
        elif tag == _BLOK and len(element) > 1:
            self.regels.extend(self.vaste_regels(element))
        if not self.diepte and not cel:
            element.clear()


def tabelregels(inhoud, ids):
    """Koppel de omschrijving in de eerste kolom aan de feit-ID's in dezelfde iXBRL-rij."""
    try:
        return _regels(inhoud, ids)
    except (BadZipFile, Compressiefout, ElementTree.ParseError, ValueError, LookupError, RuntimeError, OSError):
        return None  # Een mislukte lezing is geen herbruikbaar bewijs.


def _regels(inhoud, ids):
    def tekst(cel):
        return " ".join("".join(cel.itertext()).split())

    def koppeling(feit, weergave):
        if feit.get("id") not in ids or feit.get("sign"):
            return None
        sleutel, tag, waarde = ids[feit.get("id")]
        if feit.get("format", "").endswith(":num-dot-decimal"):
            weergave = weergave.replace(",", "")
        elif feit.get("format"):
            return None
        try:
            if Decimal(weergave + "e" + feit.get("scale", "0")) == Decimal(waarde):
                return sleutel, tag
        except (InvalidOperation, TypeError):
            return None

    def kopperiode(waarde):
        jaar = re.fullmatch(r"(?:FY\s*)?((?:19|20)\d{2})(?:\s*\(restated\))?", waarde, re.I)
        if jaar:
            return int(jaar[1])
        weken = re.fullmatch(r"5[23] weeks ended\s*([a-z]+ \d{1,2}, \d{4})(?:, restated)?", waarde, re.I)
        if weken:
            try:
                return datetime.strptime(weken[1], "%B %d, %Y").date()
            except ValueError:
                return None

    def eenheid(titel):
        match = re.fullmatch(r"(€|[A-Z]{3})(?:\s+(THOUSAND|MILLION|BILLION))?", titel.upper())
        if match:
            valuta = "EUR" if match[1] == "€" else match[1]
            return valuta, {None: 0, "THOUSAND": 3, "MILLION": 6, "BILLION": 9}[match[2]]

    def lees(cellen, tabel, posities):
        titel = tekst(cellen[0])
        waarden = tuple(map(tekst, cellen[1:]))
        # Alleen gewone bedragregels behouden de indeling. Een nieuwe kop
        # moet zelf zowel de eenheid als de perioden onderbouwen.
        overspant = any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in cellen)
        if overspant or not waarden:
            tabel.clear()
            return titel, (), ()
        eenheid_kop = eenheid(titel)
        kopregel = (eenheid_kop
                    or any(c.tag == "{http://www.w3.org/1999/xhtml}th" for c in cellen)
                    or any(re.search(r"[^\d\s.,()€$£%+−–—-]", v) or kopperiode(v) for v in waarden))
        if kopregel and not any(cel.find(".//" + _GETAL) is not None for cel in cellen):
            tabel["kop"] = {x: (kopperiode(v), eenheid_kop) for x, v in zip(posities, waarden)}

        kop = tabel.get("kop")
        feiten = []
        kolommen = []
        for i, cel in enumerate(cellen[1:]):
            periode, munt = (kop or {}).get(posities[i], (None, None))
            kolommen.append((periode, munt, waarden[i]))
            for feit in cel.iter(_GETAL):
                waarde = tekst(feit)
                sleutel = koppeling(feit, waarde)
                einde = broneenheid = None
                if sleutel:
                    _, datum, valuta = sleutel[0]
                    einde = date.fromisoformat(datum)
                    broneenheid = valuta, int(feit.get("scale", "0"))
                    # Het gekoppelde feit draagt zelf de context. Een aanwezige
                    # tabelkop moet die bevestigen en kan hem niet vervangen.
                    if kop is not None and (periode not in (einde, boekjaar(einde)) or munt != broneenheid):
                        sleutel = einde = None
                feiten.append((sleutel, (einde, broneenheid, waarde)))
        return titel, tuple(kolommen), feiten

    def vaste_regels(element):
        # Bij vaste cellen bepalen de coördinaten de rij en kolom, niet de
        # XML-volgorde. Ook een kop over de volle breedte begrenst de tabel.
        regels = defaultdict(list)
        for cel in element:
            if plek := _positie(cel):
                boven, links = plek
                regels[boven].append((links, cel))
        tabel = {}
        for boven in sorted(regels):
            regel = sorted(regels[boven], key=lambda paar: paar[0])
            posities, cellen = zip(*regel)
            if posities[0] != 0 or len(set(posities)) != len(posities):
                tabel.clear()
                continue
            yield lees(cellen, tabel, posities[1:])

    with ZipFile(_Pakket(inhoud)) as archief:
        documenten = [i for i in archief.infolist() if i.filename.lower().endswith(".xhtml")]
        if len(documenten) != 1 or documenten[0].file_size > 256 * 1024 * 1024:
            return []
        with archief.open(documenten[0]) as document:
            bouwer = _Tabelbouwer(lees, vaste_regels)
            parser = ElementTree.XMLParser(target=bouwer)
            while deel := document.read(256 * 1024):
                parser.feed(deel)
            parser.close()
    return bouwer.regels


TOELICHTING = re.compile(r"segment|unconsolidated|parentonly|parentcompany|detail|disclosure|note|separate|proforma", re.I)
RESULTAATKOP = re.compile(r"ifrs-full:(IncomeStatement|StatementOf(ProfitOrLoss|ComprehensiveIncome).*)Abstract"
                  r"|us-gaap:(IncomeStatement|StatementOf(Income|Operations|Earnings|ComprehensiveIncome))Abstract")


def bereik(takken, wortels):
    # Alleen van ouder naar kind. Een gedeelde post verbindt geen twee staten.
    gezien = set()
    stapel = list(wortels)
    while stapel:
        post = stapel.pop()
        if post not in gezien:
            gezien.add(post)
            stapel.extend(takken.get(post, ()))
    return gezien


def jaarperiode(start, eind):
    return (eind - date.fromisoformat(start)).days in (363, 364, 365, 370)


def eigen_vermogen(stand, posten, ifrs):
    if ifrs:
        totaal = "ifrs-full:Equity"
        aandeelhouders = "ifrs-full:EquityAttributableToOwnersOfParent"
        activa, verplichtingen = "ifrs-full:Assets", "ifrs-full:Liabilities"
        passiva = "ifrs-full:EquityAndLiabilities"
        minderheid = "ifrs-full:NoncontrollingInterests"
    else:
        totaal = "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
        aandeelhouders = "us-gaap:StockholdersEquity"
        activa, verplichtingen = "us-gaap:Assets", "us-gaap:Liabilities"
        passiva = "us-gaap:LiabilitiesAndStockholdersEquity"
        minderheid = "us-gaap:MinorityInterest"

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    # Ook zonder sluitende afleiding is een gemelde balans geen lege opening.
    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if waarden:
            stand["bronposten"][tag] = ", ".join(sorted("onbekend" if v is None else str(v) for v in waarden))
        if len(waarden) == 1 and None not in waarden:
            bedragen[tag] = next(iter(waarden))
    if len(bedragen) != len(tags):
        return

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    if totaal not in posten:
        # Ook een sluitende afleiding doet een uitspraak over het groepstotaal.
        stand["afgeleid"] = {totaal: stand["vermogen"]}
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def controleer_bedragen(staat, volgorde, posten, feiten):
    # Elke post komt maar één keer voor. Van onder naar boven blijft per
    # subtotaal precies het interval over dat alle onderliggende posten toelaten.
    intervallen = {}
    for tag in reversed(volgorde):
        waarde, marge = feiten.get(tag, (None, None))
        if waarde is None or marge is None or (tag in posten and posten[tag] != {waarde}):
            return f"Ontbrekend of tegenstrijdig XBRL-bedrag voor {tag}."
        laag, hoog = waarde - marge, waarde + marge
        if tag in staat:
            minimum = maximum = 0
            for deel, gewicht in staat[tag].items():
                links, rechts = intervallen[deel]
                if gewicht < 0:
                    links, rechts = rechts, links
                minimum += gewicht * links
                maximum += gewicht * rechts
            laag, hoog = max(laag, minimum), min(hoog, maximum)
            if laag > hoog:
                return f"{tag} en de onderliggende posten sluiten niet tegelijk aan binnen de bronprecisie."
        intervallen[tag] = laag, hoog


def sluit_aan(staat, totaal, posten, waarden, marges):
    # Toets een gerapporteerde uitsplitsing binnen de afronding per XBRL-feit.
    delen = staat[totaal]
    if any(t in posten and t not in waarden for t in delen):
        return False
    if not delen.keys() <= waarden.keys():
        return True
    verschil = waarden[totaal] - sum(waarden[t] * w for t, w in delen.items())
    marge = marges.get(totaal, 0) + sum(marges.get(t, 0) * abs(w) for t, w in delen.items())
    return abs(verschil) <= marge


def _eigen_begrippen(zipbestand, namen):
    # De locator verwijst naar een XML-id. Alleen het schema bepaalt de
    # begripsnaam en namespace, het JSON-verslag kiest zijn eigen prefix.
    begrippen = {}
    for info in zipbestand.infolist():
        if not info.filename.lower().endswith(".xsd"):
            continue
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError("Te groot ESEF-schema.")
        schema = ElementTree.fromstring(zipbestand.read(info))
        prefixes = [p for p, uri in namen.items() if uri == schema.get("targetNamespace")]
        if len(prefixes) != 1 or prefixes[0] in ("ifrs-full", "us-gaap"):
            continue
        for element in schema.findall("{http://www.w3.org/2001/XMLSchema}element"):
            if element.get("id") and element.get("name"):
                begrippen[info.filename, element.get("id")] = prefixes[0] + ":" + element.get("name")
    return begrippen


def berekeningen(pakket, namespaces, per_rol=False):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden."""
    x = "{http://www.w3.org/1999/xlink}"
    linkbase = "{http://www.xbrl.org/2003/linkbase}"
    soorten = {linkbase + "calculationLink", linkbase + "definitionLink"}
    if per_rol:
        soorten.add(linkbase + "presentationLink")
    breder_smaller = "http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower"
    staten = {} if per_rol else []
    ankers = set()
    try:
        with ZipFile(BytesIO(pakket.inhoud)) as zipbestand:
            begrippen = _eigen_begrippen(zipbestand, namespaces)
            for info in zipbestand.infolist():
                if not info.filename.lower().endswith(".xml"):
                    continue
                if info.file_size > 32 * 1024 * 1024:
                    raise ValueError("Te grote ESEF-linkbase.")
                xml = zipbestand.read(info)
                if b"calculationLink" not in xml and b"wider-narrower" not in xml and (
                        not per_rol or b"presentationLink" not in xml):
                    continue
                for link in ElementTree.fromstring(xml).iter():
                    if link.tag not in soorten:
                        continue
                    namen = {}
                    for loc in link.findall("{*}loc"):
                        schema, _, tag = loc.attrib[x + "href"].partition("#")
                        if re.match(r"https?://xbrl.ifrs.org/taxonomy/", schema):
                            tag = tag.replace("ifrs-full_", "ifrs-full:", 1)
                        else:
                            pad = posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema))
                            tag = begrippen.get((pad, tag), f"#{pad}#{tag}")
                        namen[loc.attrib[x + "label"]] = tag
                    if link.tag.endswith("definitionLink"):
                        for arc in link.findall("{*}definitionArc"):
                            if arc.get("use") == "prohibited" or arc.get(x + "arcrole") != breder_smaller:
                                continue
                            paar = namen[arc.attrib[x + "from"]], namen[arc.attrib[x + "to"]]
                            if not any(tag.startswith("#") for tag in paar):
                                ankers.add(paar)
                        continue
                    if per_rol:
                        pre, staat = staten.setdefault(link.get(x + "role", ""), ({}, defaultdict(dict)))
                    else:
                        staat = defaultdict(dict)
                    if link.tag.endswith("presentationLink"):
                        for arc in link.findall("{*}presentationArc"):
                            if arc.get("use") != "prohibited":
                                van, naar = (namen[arc.attrib[x + k]] for k in ("from", "to"))
                                positie = Decimal(arc.get("order", "1"))
                                pre.setdefault(van, []).append((naar, positie, arc.get("preferredLabel")))
                        continue
                    for arc in link.findall("{*}calculationArc"):
                        if arc.get("use") == "prohibited":
                            continue
                        totaal = namen[arc.attrib[x + "from"]]
                        deel = namen[arc.attrib[x + "to"]]
                        gewicht = Decimal(arc.attrib["weight"])
                        if deel in staat[totaal] and staat[totaal][deel] != gewicht:
                            raise ValueError("Tegenstrijdige ESEF-rekenrelaties.")
                        staat[totaal][deel] = gewicht
                    if not per_rol:
                        staten.append(dict(staat))
    except (BadZipFile, ElementTree.ParseError, InvalidOperation, KeyError) as fout:
        raise ValueError("Onleesbare ESEF-rekenrelaties.") from fout
    return staten, ankers
