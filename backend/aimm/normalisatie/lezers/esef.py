"""ESEF: het register, de xBRL-JSON-feiten, de linkbases en de iXBRL-tabellen uit het rapportpakket."""

import json
import posixpath
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import cached_property
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as Compressiefout

from .xbrl import IFRS, ISO4217, LEI, US_GAAP, boekjaar, samengesteld, ifrs_namespace, ifrs_schema


def register(inhoud):
    """De kenmerken van elke opgave in het ESEF-register."""
    return [item["attributes"] for item in json.loads(inhoud)["data"]]


def eigenaar(pad):
    """De LEI-map waaronder het register een verslag bewaart (`/<LEI>/…`), of None."""
    leeg, scheiding, rest = pad.partition("/")
    eerste, scheiding_rest, _ = rest.partition("/")
    return eerste if scheiding and not leeg and scheiding_rest else None


class Feit:
    """Eén xBRL-JSON-feit in de vorm van het OIM (§ 3.2). Elk onderdeel wordt pas bij gebruik ontleed."""

    _KERN = {"entity", "period", "concept", "unit"}

    def __init__(self, id, feit, namen):
        self.id = id
        self._feit = feit
        self._d = feit["dimensions"]
        self._namen = namen

    @cached_property
    def lei(self):
        """Het LEI van de entiteit, of None bij een ander identificatieschema."""
        schema, _, nummer = self._d.get("entity", "").partition(":")
        return nummer if self._namen.get(schema) == LEI else None

    @cached_property
    def zonder_dimensies(self):
        """Alleen begrip, entiteit, periode en eenheid, zonder uitsplitsing."""
        return set(self._d) == self._KERN

    @cached_property
    def valuta(self):
        """De ISO 4217-code van de eenheid, of None bij een andere eenheid."""
        voorvoegsel, _, code = self._d["unit"].partition(":")
        return code if self._namen.get(voorvoegsel) == ISO4217 else None

    @cached_property
    def periode(self):
        """Begindatum ('' bij een stand) en laatste dag, of None als de periode niet op hele dagen valt."""
        start, _, grens = self._d["period"].rpartition("/")
        if (start and not start.endswith("T00:00:00")) or not grens.endswith("T00:00:00"):
            return None
        return start[:10], date.fromisoformat(grens[:10]) - timedelta(days=1)

    @cached_property
    def begrip(self):
        """Het begrip; een IFRS-begrip onder zijn standaardvoorvoegsel.

        None als het voorvoegsel een standaardtaxonomie noemt die de namespace niet bevestigt.
        """
        voorvoegsel, naam = self._d["concept"].split(":", 1)
        if ifrs_namespace(self._namen[voorvoegsel]):
            return samengesteld(IFRS, naam)
        if voorvoegsel in (IFRS, US_GAAP):
            return None
        return self._d["concept"]

    @property
    def waarde(self):
        return self._feit["value"]

    @property
    def decimalen(self):
        return self._feit.get("decimals")


class Verslag:
    """Een xBRL-JSON-verslag: de namespaces en de feiten."""

    def __init__(self, inhoud):
        self._verslag = json.loads(inhoud, parse_float=Decimal)

    @property
    def namen(self):
        return self._verslag["documentInfo"]["namespaces"]

    @property
    def feiten(self):
        namen = self.namen
        for id, feit in self._verslag["facts"].items():
            yield Feit(id, feit, namen)


def opgave(versie):
    """Registratie- of publicatiemoment van één opgave."""
    return datetime.fromisoformat(versie.get("published") or versie["date_added"])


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


def bruto_kasinvesteringen(inhoud, ids):
    """Per feitsleutel de omschrijving waarmee het verslag een aankoopregel zelf als bruto kasinvestering definieert.

    None als het pakket niet te lezen is.
    """
    regels = tabelregels(inhoud, ids)
    return _bevestig_bruto(regels) if regels is not None else None


def _bevestig_bruto(tabel):
    """Het verslag kan de aankoopregel zelf expliciet als bruto kasinvestering definiëren."""
    bruto = r"gross (?:cash )?(?:capex|capital expenditures?)"
    definities, regels, aankopen, totalen = {}, {}, {}, {}
    for titel, cellen, feiten in tabel:
        definitie = re.fullmatch(bruto + r"\s*\(([^()]+)\)", titel, re.I)
        if definitie:
            definities.setdefault(definitie[1].casefold(), []).append((titel, cellen))
        omschrijving = re.fullmatch(r"(.+?) \((cash capital expenditures?)\)", titel.casefold())
        if omschrijving:
            naam, begrip = omschrijving.groups()
            if naam == "total cash capex":
                totalen.setdefault(begrip, []).append((titel, cellen))
            elif naam.startswith("purchase of "):
                aankopen.setdefault(naam, []).append((begrip, cellen))
        bedragen = tuple(waarde for _, waarde in feiten)
        for sleutel, _ in feiten:
            if sleutel:
                regels.setdefault(sleutel, set()).add((titel.casefold(), bedragen))

    def komt_overeen(cellen, bedragen, uitgaand=False):
        if len(cellen) < len(bedragen):
            return False
        for (kop, eenheid, tekst), (einde, bron_eenheid, waarde) in zip(cellen, bedragen):
            if not einde or not waarde or eenheid != bron_eenheid or kop not in (einde, boekjaar(einde)):
                return False
            if tekst != (f"({waarde})" if uitgaand else waarde):
                return False
        return True

    bevestigd = {}
    for sleutel, rijen in regels.items():
        if len(rijen) != 1:
            continue
        (naam, bedragen), = rijen
        bewijs = list(definities.get(naam, []))
        # Een tweede tabel kan de aankoopregel en het totaal met dezelfde
        # omschrijving verbinden. Controleer ook de uitgaande kasbedragen.
        if len(aankopen.get(naam, [])) == 1:
            (begrip, uitgaven), = aankopen[naam]
            if komt_overeen(uitgaven, bedragen, uitgaand=True):
                bewijs.extend(totalen.get(begrip, []))
        # Vergelijk ook de afgedrukte jaarbedragen in dezelfde volgorde.
        # Voor de berekening blijft uitsluitend het XBRL-feit leidend.
        if len(bewijs) == 1:
            titel, cellen = bewijs[0]
            if komt_overeen(cellen, bedragen):
                bevestigd[sleutel] = titel
    return bevestigd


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
        if len(prefixes) != 1 or prefixes[0] in (IFRS, US_GAAP):
            continue
        for element in schema.findall("{http://www.w3.org/2001/XMLSchema}element"):
            if element.get("id") and element.get("name"):
                begrippen[info.filename, element.get("id")] = samengesteld(prefixes[0], element.get("name"))
    return begrippen


def _ifrs_fragment(fragment):
    # Een locator in de IFRS-taxonomie verwijst naar `ifrs-full_<naam>`.
    voor, gevonden, naam = fragment.partition(IFRS + "_")
    return voor + samengesteld(IFRS, naam) if gevonden else fragment


def berekeningen(pakket, namespaces, per_rol=False):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden.

    Per rol (of als lijst) de presentatie- en rekenrelaties, en de paren breder-smaller
    uit de definitielinks. Een begrip dat het pakket niet verklaart, begint met `#`.
    """
    x = "{http://www.w3.org/1999/xlink}"
    linkbase = "{http://www.xbrl.org/2003/linkbase}"
    definitie, presentatie = linkbase + "definitionLink", linkbase + "presentationLink"
    soorten = {linkbase + "calculationLink", definitie}
    if per_rol:
        soorten.add(presentatie)
    breder_smaller = "http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower"
    staten = {} if per_rol else []
    ankers = set()
    try:
        with ZipFile(_Pakket(pakket.buffer)) as zipbestand:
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
                        if ifrs_schema(schema):
                            tag = _ifrs_fragment(tag)
                        else:
                            pad = posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema))
                            tag = begrippen.get((pad, tag), f"#{pad}#{tag}")
                        namen[loc.attrib[x + "label"]] = tag
                    if link.tag == definitie:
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
                    if link.tag == presentatie:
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
