"""ESEF: het register, de xBRL-JSON-feiten en de linkbases uit het rapportpakket."""

import json
import posixpath
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import cached_property
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as Zlibfout

from .xbrl import (IFRS, INSTANTIE, ISO4217, LEI, STANDAARDLABEL, US_GAAP, fasb_namespace, ifrs_namespace, ifrs_schema, ifrs_versie,
                   labelregels, samengesteld)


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
    _TEKST = {"entity", "period", "concept", "language"}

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
    def tekstblok(self):
        """Een tekst van de groep zonder uitsplitsing; een getal heeft een eenheid in plaats van een taal."""
        return set(self._d) == self._TEKST

    @property
    def taal(self):
        """De taalcode van een tekst, of None bij een getal."""
        return self._d.get("language")

    @cached_property
    def valuta(self):
        """De ISO 4217-code van de eenheid, of None bij een andere eenheid."""
        voorvoegsel, _, code = self._d.get("unit", "").partition(":")
        return code if self._namen.get(voorvoegsel) == ISO4217 else None

    @cached_property
    def valuta_per_aandeel(self):
        """De ISO 4217-code van een bedrag per aandeel, of None bij een andere eenheid."""
        teller, _, noemer = self._d.get("unit", "").partition("/")
        munt, _, code = teller.partition(":")
        deler, _, naam = noemer.partition(":")
        gedeeld = naam == "shares" and self._namen.get(deler) == INSTANTIE
        return code if gedeeld and self._namen.get(munt) == ISO4217 else None

    @cached_property
    def in_aandelen(self):
        """Of de eenheid een aantal aandelen is."""
        voorvoegsel, _, naam = self._d.get("unit", "").partition(":")
        return naam == "shares" and self._namen.get(voorvoegsel) == INSTANTIE

    @cached_property
    def uitsplitsing(self):
        """Per dimensie haar lid, met IFRS-begrippen onder hun standaardvoorvoegsel. Leeg voor de hele groep."""
        def standaard(begrip):
            verklaard = isinstance(begrip, str) and begrip.partition(":")[0] in self._namen and ":" in begrip
            return self._standaard(begrip) if verklaard else begrip

        return {standaard(as_): standaard(lid) for as_, lid in self._d.items() if as_ not in self._KERN}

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
        return self._standaard(self._d["concept"])

    def _standaard(self, begrip):
        voorvoegsel, naam = begrip.split(":", 1)
        if ifrs_namespace(self._namen[voorvoegsel]):
            return samengesteld(IFRS, naam)
        return None if voorvoegsel in (IFRS, US_GAAP) else begrip

    @cached_property
    def taxonomie(self):
        """De standaardtaxonomie van het begrip volgens de namespace: ifrs-full, us-gaap of None."""
        namespace = self._namen[self._d["concept"].split(":", 1)[0]]
        return IFRS if ifrs_namespace(namespace) else US_GAAP if fasb_namespace(namespace, US_GAAP) else None

    @property
    def waarde(self):
        return self._feit["value"]

    @property
    def decimalen(self):
        return self._feit.get("decimals")

    @property
    def marge(self):
        """Hoeveel het bedrag volgens de opgegeven nauwkeurigheid door afronding kan afwijken; zonder opgave niets."""
        return Decimal("0.5").scaleb(-self.decimalen) if type(self.decimalen) is int else Decimal(0)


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


def open_pakket(inhoud):
    """Het rapportpakket als ZIP met een volledige inhoudsopgave. De lezers kiezen bestanden op naam en slaan de rest over. Een naam die
    afwijkt van die bij het bestand zelf, of een inhoudsopgave die bestanden mist, maakt het pakket daarom onleesbaar."""
    zipbestand = ZipFile(_Pakket(inhoud))
    slot = bytes(inhoud[-65557:]).rpartition(b"PK\5\6")[2]
    if int.from_bytes(slot[6:8], "little") not in (len(zipbestand.infolist()), 0xFFFF):  # 0xFFFF: het aantal staat elders (ZIP64)
        raise BadZipFile("De inhoudsopgave van het pakket is niet volledig.")
    for info in zipbestand.infolist():
        zipbestand.open(info).close()  # vergelijkt de naam met de kop van het bestand
    return zipbestand


def _eigen_begrippen(zipbestand, namen):
    # De locator verwijst naar een XML-id. Alleen het schema bepaalt de
    # begripsnaam en namespace, het JSON-verslag kiest zijn eigen prefix. Een begrip
    # uit een namespace zonder eigen prefix in het verslag begint met `#`.
    begrippen = {}
    schemas = [info for info in zipbestand.infolist() if info.filename.lower().endswith(".xsd")]
    if not schemas:
        raise BadZipFile("Het pakket mist zijn schema.")
    for info in schemas:
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError("Te groot ESEF-schema.")
        schema = ElementTree.fromstring(zipbestand.read(info))
        # Een linkbase waarnaar het schema verwijst en die het pakket mist, maakt de relaties onvolledig.
        for verwijzing in schema.iter("{http://www.xbrl.org/2003/linkbase}linkbaseRef"):
            plek = verwijzing.get("{http://www.w3.org/1999/xlink}href", "")
            if "://" not in plek:
                zipbestand.getinfo(posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), plek)))
        prefixes = [p for p, uri in namen.items() if uri == schema.get("targetNamespace")]
        eigen = len(prefixes) == 1 and prefixes[0] not in (IFRS, US_GAAP)
        for element in schema.findall("{http://www.w3.org/2001/XMLSchema}element"):
            if element.get("id") and element.get("name"):
                begrippen[info.filename, element.get("id")] = (
                    samengesteld(prefixes[0], element.get("name")) if eigen else f"#{info.filename}#{element.get('id')}")
    return begrippen


def _ifrs_fragment(fragment):
    # Een locator in de IFRS-taxonomie verwijst naar `ifrs-full_<naam>`.
    voor, gevonden, naam = fragment.partition(IFRS + "_")
    return voor + samengesteld(IFRS, naam) if gevonden else fragment


# Wat een beschadigd pakket bij het uitpakken en ontleden kan geven.
ONLEESBAAR = (BadZipFile, Zlibfout, EOFError, OSError, RuntimeError, NotImplementedError, ElementTree.ParseError, InvalidOperation, KeyError)


def berekeningen(pakket, namespaces, per_rol=False):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden.

    Per rol (of als lijst) de presentatie- en rekenrelaties, en de paren breder-smaller
    uit de definitielinks. Een begrip uit een andere taxonomie begint met `#`.
    """
    x = "{http://www.w3.org/1999/xlink}"
    linkbase = "{http://www.xbrl.org/2003/linkbase}"
    definitie, presentatie = linkbase + "definitionLink", linkbase + "presentationLink"
    soorten = {linkbase + "calculationLink", definitie}
    if per_rol:
        soorten.add(presentatie)
    breder_smaller = "http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower"
    staten = {} if per_rol else []
    ankers, gerekend = set(), False
    try:
        with open_pakket(pakket.buffer) as zipbestand:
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
                    gerekend |= link.tag == linkbase + "calculationLink"
                    namen = {}
                    for loc in link.findall("{*}loc"):
                        schema, _, tag = loc.attrib[x + "href"].partition("#")
                        if ifrs_schema(schema):
                            tag = _ifrs_fragment(tag)
                        elif "://" in schema:
                            tag = f"#{schema}#{tag}"
                        else:
                            # Verklaart het pakket een eigen begrip niet, dan staat niet vast waarover de relatie gaat: onleesbaar.
                            tag = begrippen[posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema)), tag]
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
    except ONLEESBAAR as fout:
        raise ValueError("Onleesbare ESEF-rekenrelaties.") from fout
    if not gerekend:
        raise ValueError("ESEF-rapportpakket zonder rekenbestand.")
    return staten, ankers


def labels(pakket, namespaces):
    """Per begrip alle labels uit de labelbestanden van het rapportpakket: (soort, taal, tekst). Een begrip zonder label in
    het pakket ontbreekt."""
    gevonden = defaultdict(list)
    try:
        with open_pakket(pakket.buffer) as zipbestand:
            begrippen = _eigen_begrippen(zipbestand, namespaces)
            for info in zipbestand.infolist():
                if not info.filename.lower().endswith(".xml") or info.file_size > 64 * 1024 * 1024:
                    continue
                xml = zipbestand.read(info)
                if b"labelLink" not in xml:
                    continue

                def begrip(schema, fragment):
                    if ifrs_schema(schema):
                        return _ifrs_fragment(fragment)
                    return begrippen.get((posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema)), fragment))

                for tag, *label in labelregels(ElementTree.fromstring(xml), begrip):
                    gevonden[tag].append(label)
    except (*ONLEESBAAR, ValueError):
        return {}
    return dict(gevonden)


def taxonomielabels(bestanden, namespaces):
    """Per IFRS-begrip het Engelse standaardlabel uit de taxonomie waarnaar het verslag verwijst; leeg als de levering die mist."""
    versie = next(filter(None, map(ifrs_versie, namespaces.values())), None)
    if not (bestand := bestanden.get(f"IFRS-labels {versie}")):
        return {}
    try:
        return {tag: tekst for tag, soort, _, tekst in labelregels(
            ElementTree.fromstring(bestand.inhoud), lambda _, fragment: _ifrs_fragment(fragment)) if soort == STANDAARDLABEL}
    except (ElementTree.ParseError, KeyError):
        return {}


_REGISTER = "https://filings.xbrl.org"


def viewer(url, id=None):
    """De iXBRL-viewer van filings.xbrl.org, met het feit geselecteerd als het id bekend is."""
    if not url:
        return None
    adres = url if url.startswith("http") else _REGISTER + url
    return f"{adres}#f-{id}" if id else adres
