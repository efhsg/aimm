"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

import fcntl
import json
import mmap
import os
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from datetime import UTC, datetime
from errno import EISDIR, ENOTDIR
from functools import partial
from hashlib import file_digest, sha256
from pathlib import Path
from shutil import copyfile
from stat import S_ISDIR
from tempfile import NamedTemporaryFile
from typing import NamedTuple
from unicodedata import normalize

try:
    from psycopg import Connection
    from psycopg.rows import dict_row
    from psycopg.types.json import Jsonb
except ModuleNotFoundError:
    # De broncache heeft alleen de standaardbibliotheek nodig; de beheeropdracht draait zo op de host.
    Connection = dict_row = Jsonb = None

from .brondata import IDENTIFICATIE, KOPPELING, Bronbestand, Bronstand, Levering
from .noteringen import Notering


def bereikbaar(database):
    """Fout als de database niet antwoordt."""
    database.execute("SELECT 1")


# Compose koppelt hier de gedeelde broncache: voor de app op main met schrijfrecht, in de testomgeving van een
# worktree alleen-lezen. Die testomgeving noemt in AIMM_EIGEN_OPSLAG haar eigen, tijdelijke map om te bewaren.
BRONCACHE = Path("/broncache")
_MAPPEN = ("bronnen", "register", "selecties")


def broncache(voorlopig=None):
    """De broncache van deze omgeving."""
    return Broncache(BRONCACHE, os.environ.get("AIMM_EIGEN_OPSLAG"), voorlopig)


def _pad(digest, basis):
    if not isinstance(digest, str) or len(digest) != 64 or not set(digest) <= set("0123456789abcdef"):
        raise ValueError("Ongeldige bronverwijzing.")
    return basis / digest[:2] / digest


def _bestaat(pad, *, als_map=False):
    """Of het bestand er is, of de map met `als_map`. Alleen bevestigd ontbreken geeft False; elke andere fout gaat door
    naar de aanroeper, ook een map op de plaats van een bestand en omgekeerd.
    (Path.exists, is_file en is_dir geven ook bij geweigerde toegang False.)"""
    try:
        is_map = S_ISDIR(pad.stat().st_mode)
    except FileNotFoundError:
        return False
    if is_map != als_map:
        raise OSError(EISDIR if is_map else ENOTDIR, f"op deze plaats staat {'een' if is_map else 'geen'} map", str(pad))
    return True


def _inhoud(map_, *, optioneel=False):
    """Elk pad in de map. Een leesfout gaat door naar de aanroeper: een onleesbare map is nooit een lege map.
    Alleen een map die met `optioneel` mag ontbreken, telt dan als leeg. (Path.glob onderdrukt beide.)"""
    try:
        return sorted(map_ / naam for naam in os.listdir(map_))
    except FileNotFoundError:
        if optioneel:
            return []
        raise


@contextmanager
def _open_slot(pad):
    """Open een slotbestand alleen om te lezen: dat volstaat voor flock, wie het bestand ook maakte."""
    try:
        fd = os.open(pad, os.O_RDONLY)
    except FileNotFoundError:
        fd = os.open(pad, os.O_RDONLY | os.O_CREAT, 0o444)
    try:
        yield fd
    finally:
        os.close(fd)


def _klopt(pad, digest):
    """Of het bestand bestaat en de inhoud met deze SHA-256 heeft. Een leesfout gaat door naar de aanroeper."""
    try:
        with pad.open("rb") as bron:
            return file_digest(bron, "sha256").hexdigest() == digest
    except FileNotFoundError:
        return False


def _synchroniseer(map_):
    fd = os.open(map_, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _schrijf(doel, inhoud, *, overschrijf=False):
    """Maak een volledig, alleen-lezen bestand zichtbaar; zonder `overschrijf` alleen onder een nieuwe naam.

    Wie het mag lezen, bepalen de standaardrechten van de map (scripts/cacherechten.sh). De leesrechten op het
    bestand laten die toe: met 0400 zou het masker elke andere gebruiker uitsluiten."""
    if not _bestaat(doel.parent, als_map=True):
        doel.parent.mkdir(exist_ok=True)
        _synchroniseer(doel.parent.parent)
    tmp = NamedTemporaryFile(dir=doel.parent, prefix=".", delete=False)
    try:
        with tmp:
            tmp.write(inhoud)
            tmp.flush()
            os.fchmod(tmp.fileno(), 0o444)
            os.fsync(tmp.fileno())
        if overschrijf:
            os.replace(tmp.name, doel)
        else:
            os.link(tmp.name, doel)
        _synchroniseer(doel.parent)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _bewaar(inhoud, basis):
    """Leg een bronbestand eenmaal vast. Een bestaand bestand wijzigt nooit; het telt alleen met de juiste inhoud."""
    digest = sha256(inhoud).hexdigest()
    pad = _pad(digest, basis)
    with _lezen("het bewaarde bestand", digest):
        aanwezig = _bestaat(pad)
    if not aanwezig:
        try:
            _schrijf(pad, inhoud)
            return digest
        except FileExistsError:
            pass  # een andere omgeving bewaarde tegelijk dezelfde inhoud
    with _lezen("het bewaarde bestand", digest):
        bewaard = pad.read_bytes()
    if sha256(bewaard).hexdigest() != digest:
        raise ValueError(f"Beschadigd bronbestand {digest} in de broncache.")
    return digest


def _lees(rij, pad):
    digest = rij["sha256"]
    with pad.open("rb") as bron:
        # De opslag publiceert complete bestanden en vervangt of wijzigt ze nooit.
        # Alleen grote archieven profiteren van selectief lezen. De JSON- en
        # XML-lezers hebben het hele bestand nodig en zouden een kopie maken.
        if os.fstat(bron.fileno()).st_size >= 1024 * 1024 and bron.peek(4).startswith(b"PK\x03\x04"):
            venster = mmap.mmap(bron.fileno(), 0, access=mmap.ACCESS_READ, trackfd=False)
            bestand = Bronbestand(rij["opgehaald_op"], memoryview(venster))
        else:
            venster = None
            bestand = Bronbestand(rij["opgehaald_op"], bron.read())
    if bestand.digest != digest:
        raise ValueError("Beschadigd bronbestand.")
    if venster is not None:
        # Geef gelezen pagina's vrij. De ZIP-lezer gebruikt vaak alleen de rekenstaten.
        venster.madvise(mmap.MADV_DONTNEED)
    return bestand


class Ontbreekt(LookupError):
    """De broncache, de gevraagde selectie of een bestand daarvan is niet aanwezig."""


class Leesfout(ValueError):
    """De broncache is niet te lezen of te controleren. Dat zegt niets over wat er staat of over een koppeling."""


class Bronfout(Leesfout):
    """Wat de broncache noemt, is niet te lezen: het ontbreekt, is beschadigd of de toegang mislukt.

    `plek` wijst de levering aan, bij een bevestiging ook haar eigen verzoek, of een ander onderdeel van de broncache.
    `bestand` noemt de bron en het begin van de SHA-256 als het om een bronbestand gaat. `ontbreekt` geldt alleen bij
    bevestigde afwezigheid."""

    def __init__(self, plek, fout, digest=None, bron=None):
        self.plek = plek[0].upper() + plek[1:]
        self.bestand = " ".join(filter(None, [bron, digest and f"(bestand {digest[:12]})"]))
        self.ontbreekt = isinstance(fout, FileNotFoundError)
        self.oorzaak = ("Het bestand ontbreekt in de broncache." if self.ontbreekt
                        else f"Geen toegang ({fout.strerror or fout})." if isinstance(fout, PermissionError)
                        else f"Leesfout: {fout.strerror or fout}." if isinstance(fout, OSError) else str(fout))
        waar = (" · " if bron else " ").join(filter(None, [self.plek, self.bestand]))
        super().__init__(f"{waar} kon niet worden gelezen: {self.oorzaak}")


@contextmanager
def _lezen(plek, digest=None, bron=None):
    """Geef een leesfout door als Bronfout, met wat er werd gelezen."""
    try:
        yield
    except Bronfout:
        raise
    except (OSError, ValueError) as fout:
        raise Bronfout(plek, fout, digest, bron) from fout


@dataclass(frozen=True)
class Vermelding:
    """Een levering zoals het register (zonder `lijst`) of een vaste lijst van een broncache haar noemt."""
    cache: "Broncache"
    lijst: str | None
    item: dict
    pad: Path | None = None

    @property
    def kenmerk(self):
        return f"{self.lijst or 'register'} #{self.item['id']}"


def _moment(tekst):
    """Eén schrijfwijze voor een ophaaltijd, uit de database of uit een lijst."""
    return datetime.fromisoformat(tekst).astimezone(UTC).isoformat()


def _plek(item):
    """Hoe een melding de levering aanwijst. `plek` gaat voor: die noemt bij bewijs ook de hoofdlevering."""
    return item.get("plek") or f"levering {item.get('id') or item['onderneming']}"


def _delen(item):
    """De levering en zo nodig de levering die haar onderneming bevestigde, met haar eigen verzoek als plek."""
    yield item
    if bevestiging := item.get("bevestiging"):
        yield {**bevestiging, "plek": f"bevestiging {bevestiging['isin']} {bevestiging['code']} van {_plek(item)}"}


def _bestanden(item):
    """De bestanden van een levering en van de levering die haar onderneming bevestigde."""
    return [b for deel in _delen(item) for b in deel["bestanden"]]


def bewijs(item):
    """Alleen het verzoek en de identificatiebestanden van een levering, als bewijs voor haar onderneming."""
    return {"onderneming": item["onderneming"], "isin": item["isin"], "code": item["code"], "volledig": False,
            "bestanden": [b for b in item["bestanden"] if b["bron"] in IDENTIFICATIE]}


def kenmerk(item):
    """Hetzelfde kenmerk voor dezelfde levering in de database, het register en een lijst.

    Het volgt uit de onderneming, het verzoek, de ophaaltijden en de bestanden, ook die van de bevestiging."""
    def kern(i):
        return [i["onderneming"], i["isin"], i["code"],
                sorted([b["bron"], _moment(b["opgehaald_op"]), b["sha256"]] for b in i["bestanden"])]
    bevestiging = item.get("bevestiging")
    return sha256(json.dumps([kern(item), bevestiging and kern(bevestiging)]).encode()).hexdigest()


class Broncache:
    """De gedeelde broncache voor alle aandelen, zonder database. Alleen deze klasse kent haar indeling.

    - `bronnen/<eerste twee tekens>/<SHA-256>`: elk bronbestand eenmaal.
    - `register/<SHA-256 van de inhoud>.json`: één volledige levering per bestand, met haar oorspronkelijke
      verzoek, ophaaltijden en bestanden, zo nodig de levering die de onderneming bevestigde (`bevestiging`)
      en de vorige sleutels (`vervangt`). Gelijktijdig bewaren raakt daardoor nooit dezelfde vermelding.
    - `selecties/<naam>.json`: een vaste lijst van leveringen; `selecties/<naam>.sha256` bevat haar controles
      in de opmaak van sha256sum. Een gepubliceerde lijst wijzigt nooit.

    `eigen` is de tijdelijke map van een testomgeving: zij leest de gedeelde cache en bewaart alleen daar.
    `voorlopig(sleutel)` is het antwoord van Normalisatie, via de aanroeper, of een sleutel wijkt voor een andere bij
    hetzelfde ISIN. Elke opdracht die sleutels weegt, weigert zonder dat antwoord, ook als er maar één sleutel is.
    Wie alleen leest, heeft het niet nodig.
    """

    def __init__(self, map_, eigen=None, voorlopig=None):
        self.map = Path(map_)
        self.eigen = Path(eigen) if eigen else None
        self._voorlopig = voorlopig

    @property
    def _schrijfmap(self):
        return self.eigen or self.map

    def _bronpad(self, digest):
        """Waar het bestand staat. Alleen als het in de eigen map zeker ontbreekt, telt de gedeelde cache."""
        if self.eigen and _bestaat(pad := _pad(digest, self.eigen / "bronnen")):
            return pad
        return _pad(digest, self.map / "bronnen")

    def heeft(self, digest):
        return _bestaat(self._bronpad(digest))

    def _lijstpad(self, naam, soort=".json"):
        if not isinstance(naam, str) or not naam or "/" in naam or naam.startswith("."):
            raise ValueError(f"Ongeldige lijstnaam: {naam!r}")
        return self.map / "selecties" / f"{naam}{soort}"

    def selectie(self, naam, verwacht):
        """De leveringen van de selectie, na controle van haar SHA-256 en de aanwezigheid van elk bestand.

        Ontbreekt bij een afwezige lijst of afwezig bestand, ValueError bij een afwijkende of onleesbare lijst.
        Het `id` van een levering identificeert haar alleen binnen deze lijst.
        """
        pad = self.map / "selecties" / f"{naam}.json"
        if "/" in naam:
            raise Ontbreekt(f"Selectie {naam} ontbreekt.")
        with _lezen(f"selectie {naam}"):
            try:
                inhoud = pad.read_bytes()
            except FileNotFoundError:
                raise Ontbreekt(f"Selectie {naam} ontbreekt.") from None
        if sha256(inhoud).hexdigest() != verwacht:
            raise ValueError(f"Selectie {naam} wijkt af van de afgesproken SHA-256.")
        try:
            leveringen = json.loads(inhoud)["leveringen"]
        except (KeyError, TypeError, ValueError) as fout:
            raise ValueError(f"Selectie {naam} is ongeldig: {fout!r}") from fout
        return self._controleer(f"Selectie {naam}", leveringen)

    def _controleer(self, naam, leveringen, *, ook_bewijs=False, aanwezig=True):
        """Volledigheid, ophaaltijden en verwijzingen van de leveringen, en met `aanwezig` of elk bestand er is."""
        try:
            for levering in leveringen:
                if not ((levering["volledig"] or ook_bewijs) and isinstance(levering["onderneming"], str)
                        and levering["bestanden"]):
                    raise ValueError(f"Levering {levering['id']} is niet volledig.")
                bronnen = [b["bron"] for b in levering["bestanden"]]
                if len(set(bronnen)) != len(bronnen):
                    raise ValueError(f"Levering {levering['id']} noemt een bron dubbel.")
                kenmerk(levering)  # elk veld aanwezig, elke ophaaltijd geldig
                for b in _bestanden(levering):
                    _pad(b["sha256"], self.map)
        except (KeyError, TypeError, ValueError) as fout:
            raise ValueError(f"{naam} is ongeldig: {fout!r}") from fout
        if len({levering["id"] for levering in leveringen}) != len(leveringen):
            raise ValueError(f"{naam} noemt een levering dubbel.")
        if aanwezig and (gebreken := [g for levering in leveringen for g in self.gebreken(levering)]):
            soort = Ontbreekt if all(g.ontbreekt for g in gebreken) else Leesfout
            raise soort(f"{naam}: {' '.join(sorted({str(g) for g in gebreken}))}")
        return leveringen

    def gebreken(self, item):
        """Een Bronfout per bestand van de levering en haar bevestiging dat ontbreekt of niet te openen is.
        De inhoud blijft ongelezen."""
        uit = []
        for deel in _delen(item):
            for b in deel["bestanden"]:
                try:
                    with _lezen(_plek(deel), b["sha256"], b["bron"]):
                        if not self.heeft(b["sha256"]):
                            raise FileNotFoundError
                        self._bronpad(b["sha256"]).open("rb").close()  # de rechten van het bestand zelf blijken pas hier
                except Bronfout as fout:
                    uit.append(fout)
        return uit

    def _gelezen(self, deel):
        """Elk bestand met zijn bron, één tegelijk gelezen en tegen zijn SHA-256 gecontroleerd. Alleen hier beslist
        Opslag of een bestand leesbaar is, voor controle, cache en database. Bronfout noemt plek, bron en oorzaak."""
        for b in deel["bestanden"]:
            with _lezen(_plek(deel), b["sha256"], b["bron"]):
                bestand = self._bestand(b)
            yield b["bron"], bestand

    def _bestand(self, verwijzing):
        return _lees({**verwijzing, "opgehaald_op": datetime.fromisoformat(verwijzing["opgehaald_op"])},
                     self._bronpad(verwijzing["sha256"]))

    def lees(self, verwijzingen, lokaal=None):
        """Eén bestand uit `eerdere`, gecontroleerd en met zijn eigen ophaaltijd: het eerste intacte exemplaar. De SHA-256
        wijst het aan, niet de levering die het noemt: de gedeelde cache gaat voor, dan `lokaal`. None als elk exemplaar
        bevestigd ontbreekt. Is er geen intact exemplaar en is er een beschadigd of niet toegankelijk, dan volgt Bronfout."""
        onleesbaar = None
        for verwijzing in verwijzingen:
            for cache in filter(None, (self, lokaal)):
                try:
                    with _lezen("een eerdere levering", verwijzing["sha256"], verwijzing["bron"]):
                        return cache._bestand(verwijzing)
                except Bronfout as fout:
                    if not fout.ontbreekt:
                        onleesbaar = onleesbaar or fout
        if onleesbaar:
            raise onleesbaar
        return None

    def levering(self, item):
        """De levering met alle bestanden, elk bij het lezen gecontroleerd, en zo nodig haar bevestiging."""
        hoofd, *bevestiging = _delen(item)
        return Levering(item["onderneming"], item["isin"], item["code"], dict(self._gelezen(hoofd)),
                        self.levering(bevestiging[0]) if bevestiging else None)

    def identificatie(self, item):
        """De levering met haar verzoek en alleen haar identificatiebestanden, en zo nodig haar bevestiging."""
        bevestiging = {"bevestiging": item["bevestiging"]} if item.get("bevestiging") else {}
        return self.levering({**bewijs(item), **bevestiging, "plek": _plek(item)})

    def controleer(self, item):
        """Lees elk bestand van de levering en van haar bevestiging, zonder de levering in het geheugen te houden."""
        for deel in _delen(item):
            for _ in self._gelezen(deel):
                pass

    # ------------------------------------------------------------ zoeken in register en lijsten

    def _controlegetal(self, naam):
        """De SHA-256 van de lijst volgens haar eigen controlebestand."""
        try:
            regels = self._lijstpad(naam, ".sha256").read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            raise ValueError(f"Selectie {naam} heeft geen controlebestand.") from None
        for regel in regels:
            digest, _, pad = regel.partition("  ")
            if pad == f"selecties/{naam}.json":
                return digest
        raise ValueError(f"Het controlebestand van selectie {naam} noemt de lijst niet.")

    def lijsten(self, behalve=None):
        """De vermeldingen van elke vaste lijst, gecontroleerd tegen haar controlebestand."""
        self._vereis("selecties")
        with _lezen("de map met lijsten"):
            namen = [pad.name.removesuffix(".json") for pad in _inhoud(self.map / "selecties") if pad.name.endswith(".json")]
        uit = []
        for naam in namen:
            if naam != behalve and not naam.startswith("."):
                with _lezen(f"het controlebestand van selectie {naam}"):
                    digest = self._controlegetal(naam)
                uit += [Vermelding(self, naam, item) for item in self.selectie(naam, digest)]
        return uit

    def _vereis(self, *mappen, gevolg=""):
        """Ontbreekt als een map van de gedeelde cache er niet is, Bronfout als dat niet vast te stellen is."""
        for naam in mappen:
            with _lezen(f"de map {naam} van de broncache"):
                if not _bestaat(self.map / naam, als_map=True):
                    raise Ontbreekt(f"De gedeelde broncache {self.map} is niet bereikbaar.{gevolg}")

    def register(self, *, aanwezig=True):
        """De vermeldingen van elke afzonderlijk bewaarde levering, gecontroleerd tegen hun naam. Zonder `aanwezig` houdt een
        ontbrekend bronbestand van de ene onderneming de vermeldingen van de andere niet tegen."""
        self._vereis("bronnen")
        with _lezen("het register van de broncache"):
            paden = {pad.name: pad for map_ in (self.map, self.eigen) if map_
                     for pad in _inhoud(map_ / "register", optioneel=True)
                     if pad.name.endswith(".json") and not pad.name.startswith(".")}
        uit = []
        for naam, pad in sorted(paden.items()):
            with _lezen(f"levering {naam[:12]} in het register"):
                try:
                    inhoud = pad.read_bytes()
                except FileNotFoundError:
                    continue  # intussen opgeruimd
            digest = sha256(inhoud).hexdigest()
            if naam != f"{digest}.json":
                raise ValueError(f"De registervermelding {naam} is beschadigd.")
            uit.append(Vermelding(self, None, {"id": digest[:12], **json.loads(inhoud)}, pad))
        self._controleer("Het register", [v.item for v in uit], ook_bewijs=True, aanwezig=aanwezig)
        return uit

    def _vermeldingen(self, lijst=None, verwacht=None, lokaal=None):
        """Eerst een gekozen lijst, dan het register, de andere lijsten en een lokaal meegegeven cache."""
        vermeldingen = [Vermelding(self, lijst, item) for item in self.selectie(lijst, verwacht)] if lijst else []
        vermeldingen += self.register() + self.lijsten(lijst)
        return vermeldingen + (lokaal._vermeldingen() if lokaal else [])

    def _ondernemingen(self, vermeldingen, overgang=None):
        """Eén regel voor `beschikbaar` en `voorgangers`: per ISIN de bewaarde sleutels en de
        onderneming(en) waartoe ze nu behoren.

        Een vastgelegde `vervangt` verwijst een sleutel door naar de sleutel van die levering, bij
        elke notering. Een voorlopige sleutel wijkt voor een bevestigde onderneming bij
        hetzelfde ISIN; dat is een impliciete overgang. Meer dan één onderneming is tegenstrijdig.
        `overgang` voegt een bevestigde overgang toe die de cache nog niet noemt (oud → nieuw).
        """
        if self._voorlopig is None:
            raise TypeError("Opslag weegt geen sleutels zonder Normalisatie: geef `voorlopig` mee.")
        opvolgers, per_isin = {oud: {nieuw} for oud, nieuw in (overgang or {}).items()}, {}
        for v in vermeldingen:
            per_isin.setdefault(v.item["isin"], set()).add(v.item["onderneming"])
            for oud in v.item.get("vervangt", ()):
                opvolgers.setdefault(oud, set()).add(v.item["onderneming"])

        def huidig(sleutels):
            for _ in range(len(opvolgers)):  # begrensd, ook bij een kringverwijzing
                sleutels = {n for s in sleutels for n in opvolgers.get(s, {s})}
            return sleutels

        def bevestigd(sleutels):
            nu = huidig(sleutels)
            return {s for s in nu if not self._voorlopig(s)} or nu

        return {isin: (sleutels, bevestigd(sleutels)) for isin, sleutels in per_isin.items()}, bevestigd

    @staticmethod
    def _enige(isin, sleutels):
        """De onderneming bij het ISIN, of None. Meer dan één is tegenstrijdig (ValueError)."""
        if len(sleutels) > 1:
            raise ValueError(f"De leveringen voor {isin} noemen verschillende ondernemingen: "
                             f"{', '.join(sorted(sleutels))}.")
        return next(iter(sleutels), None)

    def beschikbaar(self, isin, lijst=None, verwacht=None, lokaal=None, *, registratie=None, vorige=(), alleen_huidig=False):
        """De onderneming bij het ISIN en de leveringen waaruit te kiezen is, volgens `_van`.

        De koppeling volgt `_ondernemingen`. `registratie` is de sleutel die de aanroeper zelf bij dit ISIN
        bewaart en `vorige` noemt haar bevestigde vorige sleutels. Noemen zij, het register en de lijsten
        verschillende ondernemingen, dan is de koppeling tegenstrijdig (ValueError), ook als de gekozen
        lijst er één noemt. Een onleesbaar register of onleesbare lijst geeft Ontbreekt of
        ValueError. Zonder onderneming ontbreekt een levering bevestigd.
        """
        vermeldingen = self._vermeldingen(lijst, verwacht, lokaal)
        per_isin, bevestigd = self._ondernemingen(vermeldingen, {s: registratie for s in vorige})
        onderneming = self._enige(isin, bevestigd(per_isin.get(isin, (set(), None))[0] | ({registratie} - {None})))
        return onderneming, self._van(vermeldingen, onderneming, bevestigd, lijst, alleen_huidig)

    def van(self, onderneming, lijst=None, verwacht=None, lokaal=None, *, vorige=(), alleen_huidig=False):
        """De leveringen van de onderneming waaruit te kiezen is, van elke notering, volgens `_van`."""
        vermeldingen = self._vermeldingen(lijst, verwacht, lokaal)
        return self._van(vermeldingen, onderneming, self._ondernemingen(
            vermeldingen, {s: onderneming for s in vorige})[1], lijst, alleen_huidig)

    def _van(self, vermeldingen, onderneming, bevestigd, lijst, alleen_huidig):
        """De volledige leveringen uit de eerste vindplaats die de onderneming kent: een uitdrukkelijk gekozen
        lijst, het register, de andere vaste lijsten en dan een lokaal meegegeven cache.

        Zo bepaalt een proeflijst nooit de keuze voor een onderneming in het register. Leveringen onder een vorige
        sleutel tellen mee, behalve met `alleen_huidig`.
        """
        groepen = {}
        for v in vermeldingen:
            sleutel = v.item["onderneming"]
            if v.item["volledig"] and (sleutel == onderneming if alleen_huidig else bevestigd({sleutel}) == {onderneming}):
                rang = (3 if v.cache is not self else 1 if v.lijst is None else 0 if v.lijst == lijst else 2)
                groepen.setdefault(rang, {}).setdefault(kenmerk(v.item), v)
        return list(groepen[min(groepen)].values()) if groepen else []

    def registerkeuze(self):
        """Per onderneming bij een ISIN in het register de leveringen waaruit `beschikbaar` voor dat ISIN laat kiezen,
        en de melding per ISIN in register of lijsten waarvoor zij stopt op een tegenstrijdige koppeling."""
        vermeldingen = self._vermeldingen()
        per_isin, bevestigd = self._ondernemingen(vermeldingen)
        register = {v.item["isin"] for v in vermeldingen if v.lijst is None and v.item["volledig"]}
        uit, strijdig = {}, []
        for isin, (_, sleutels) in per_isin.items():
            try:
                onderneming = self._enige(isin, sleutels)
            except ValueError as fout:
                strijdig.append(str(fout))
                continue
            if isin in register and onderneming not in uit:
                uit[onderneming] = self._van(vermeldingen, onderneming, bevestigd, None, False)
        return {onderneming: keuzes for onderneming, keuzes in uit.items() if keuzes}, strijdig

    def geregistreerd(self):
        """Per sleutel in het register haar volledige leveringen daarin, voor de bewaarregels van opruimen. Ook een
        voorlopige sleutel houdt hier haar eigen leveringen; `registerkeuze` bepaalt welke onderneming telt."""
        register = self.register()
        bevestigd = self._ondernemingen(register + self.lijsten())[1]
        uit = {}
        for v in register:
            if v.item["volledig"]:
                uit.setdefault(min(bevestigd({v.item["onderneming"]})), []).append(v)
        return uit

    def voorgangers(self, onderneming, lijst=None, verwacht=None, lokaal=None, bevestigd=()):
        """Alle vorige sleutels van de onderneming volgens dezelfde regel als `beschikbaar`, bij welke
        notering ook, zodat een nieuwe vermelding de koppeling zelf vastlegt.

        `bevestigd` noemt sleutels waarvan de opvraag zojuist heeft bevestigd dat ze dezelfde
        onderneming aanduiden (`Bronlevering.vervangt`). Opslag beoordeelt die nieuwe koppelingen
        samen met de bestaande, zodat ook de keten ervoor (zoals ISIN → CIK → LEI) behouden blijft.
        Een ISIN met tegenstrijdige ondernemingen draagt niets bij."""
        vermeldingen = self._vermeldingen(lijst, verwacht, lokaal)
        overgang = {s: onderneming for s in bevestigd if s != onderneming}
        per_isin, huidig = self._ondernemingen(vermeldingen, overgang)
        vorige = {s for sleutels, nu in per_isin.values() if nu == {onderneming} for s in sleutels}
        alle = {s for v in vermeldingen for s in v.item.get("vervangt", ())} | set(overgang)
        vorige |= {s for s in alle if huidig({s}) == {onderneming}}
        return sorted(vorige - {onderneming})

    def onderneming(self, sleutel, bevestigd, lijst=None, verwacht=None, lokaal=None):
        """De bestaande onderneming van een zojuist geïdentificeerde sleutel volgens dezelfde regel
        als `beschikbaar`, met de door de opvraag bevestigde sleutels erbij, of de sleutel zelf.

        Leiden ze naar meer dan één onderneming, dan is de koppeling tegenstrijdig (ValueError).
        """
        _, huidig = self._ondernemingen(self._vermeldingen(lijst, verwacht, lokaal),
                                        {s: sleutel for s in bevestigd if s != sleutel})
        nu = huidig({sleutel, *bevestigd})
        if len(nu) > 1:
            raise ValueError(f"De sleutels {', '.join(sorted({sleutel, *bevestigd}))} horen volgens de "
                             f"broncache bij verschillende ondernemingen: {', '.join(sorted(nu))}.")
        return nu.pop()

    def identificaties(self, lijst=None, verwacht=None, lokaal=None):
        """Per vermelding haar bewijs en vorige sleutels, en het bewijs van de levering die haar bevestigde.
        Normalisatie beoordeelt wat elk daarvan bevestigt."""
        uit = {}
        for v in self._vermeldingen(lijst, verwacht, lokaal):
            for deel in _delen(v.item):
                item = {**bewijs(deel), "plek": _plek(deel)}
                uit.setdefault(kenmerk(item), (v.cache, item, set()))[2].update(deel.get("vervangt", ()))
        return list(uit.values())

    def eerdere(self, ondernemingen, *zoek, ook=()):
        """Per levering onder deze sleutels haar verwijzingen per bron, de nieuwste eerst, uit elke vindplaats en uit
        `ook` (leveringen in de database). Hergebruik kan per bestand, ook uit een levering die niet is gekozen."""
        items = [*ook, *(v.item for v in self._vermeldingen(*zoek) if v.item["onderneming"] in ondernemingen)]
        uniek = {kenmerk(item): item["bestanden"] for item in items}.values()
        return [{b["bron"]: b for b in bestanden} for bestanden in sorted(
            uniek, key=lambda bestanden: max(_moment(b["opgehaald_op"]) for b in bestanden), reverse=True)]

    # ------------------------------------------------------------ bewaren

    @contextmanager
    def _slot(self):
        """Het gedeelde slot van de cache, voor elke omgeving en gebruiker; het vervalt vanzelf met het proces."""
        with _open_slot(self._schrijfmap / ".slot") as fd:
            yield fd

    def verzoeksloten(self):
        """Drie paden die elk ophaalproces deelt: de app, de beheeropdracht op de host en elke testomgeving. Ophalen begrenst er met flock de
        gelijktijdige verzoeken aan een bron mee. Het zijn de mappen van de gedeelde cache zelf: die zijn er altijd, en een testomgeving
        die alleen leest, kan er geen slotbestand bij zetten. Opslag vergrendelt deze mappen zelf nooit."""
        mappen = [self.map / naam for naam in _MAPPEN]
        if not self.eigen:
            for map_ in mappen:
                map_.mkdir(parents=True, exist_ok=True)
        return mappen

    @contextmanager
    def bewaren(self):
        """Omvat het bewaren, van vóór de eerste opvraag tot en met de keuze. Zolang ruimt niemand op.

        Een onbereikbare of niet-schrijfbare cache stopt hier (Ontbreekt). Meerdere omgevingen kunnen tegelijk
        bewaren. Is er zeker geen andere, dan verdwijnen eerst de half geschreven bestanden van een onderbreking.
        """
        self._vereis("bronnen", "selecties", gevolg=" Er is niets opgehaald.")
        try:
            for map_ in (self._schrijfmap / "bronnen", self._schrijfmap / "register"):
                map_.mkdir(exist_ok=True)
                if not os.access(map_, os.R_OK | os.W_OK | os.X_OK):
                    raise PermissionError(map_)
            slot = self._slot()
            fd = slot.__enter__()
        except OSError as fout:
            raise Ontbreekt(f"De broncache {self._schrijfmap} is niet leesbaar en schrijfbaar "
                            f"({fout.strerror or 'geen toegang'}). Er is niets opgehaald.") from fout
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with _lezen("de map bronnen van de broncache"):
                    mappen = [*_inhoud(self._schrijfmap / "bronnen"), self._schrijfmap / "register"]
                for map_ in mappen:
                    with _lezen(f"de map {map_.relative_to(self._schrijfmap)} van de broncache"):
                        for pad in _inhoud(map_):
                            if pad.name.startswith("."):
                                pad.unlink(missing_ok=True)
            except BlockingIOError:
                pass
            fcntl.flock(fd, fcntl.LOCK_SH)
            yield
        finally:
            slot.__exit__(None, None, None)

    def bewaar_inhoud(self, inhoud):
        (self._schrijfmap / "bronnen").mkdir(parents=True, exist_ok=True)
        if self.eigen:
            digest = sha256(inhoud).hexdigest()
            with _lezen("het bewaarde bestand", digest):
                if self.heeft(digest):
                    _lees({"sha256": digest, "opgehaald_op": None}, self._bronpad(digest))  # al bewaard, met de juiste inhoud
                    return digest
        return _bewaar(inhoud, self._schrijfmap / "bronnen")

    def bewaar_bestand(self, naam, bestand):
        """Leg één bronbestand vast. Pas een vermelding maakt het deel van een levering."""
        return {"bron": naam, "opgehaald_op": bestand.opgehaald_op.isoformat(),
                "sha256": self.bewaar_inhoud(bestand.buffer)}

    def registreer(self, levering, bevestigd=()):
        """Zet een levering waarvan alle bestanden vaststaan in het register; opnieuw registreren wijzigt niets.

        De vermelding noemt ook alle vorige sleutels van de onderneming, met de zojuist `bevestigd`e erbij."""
        vorige = self.voorgangers(levering["onderneming"], bevestigd=bevestigd)

        def bestanden(item):
            return sorted(({"bron": b["bron"], "opgehaald_op": _moment(b["opgehaald_op"]), "sha256": b["sha256"]}
                           for b in item["bestanden"]), key=lambda b: b["bron"])

        item = {"onderneming": levering["onderneming"], "isin": levering["isin"], "code": levering["code"],
                "volledig": levering.get("volledig", True), "bestanden": bestanden(levering)}
        if bevestiging := levering.get("bevestiging"):
            item["bevestiging"] = {**bewijs(bevestiging), "bestanden": bestanden(bewijs(bevestiging))}
        if vorige:
            item["vervangt"] = vorige
        if any(kenmerk(v.item) == kenmerk(item) and set(vorige) <= set(v.item.get("vervangt", ()))
               for v in self.register()):
            return
        self.controleer(item)  # elk bestand gelezen en tegen zijn SHA-256 gecontroleerd
        inhoud = json.dumps(item, ensure_ascii=False, indent=2).encode() + b"\n"
        try:
            _schrijf(self._schrijfmap / "register" / f"{sha256(inhoud).hexdigest()}.json", inhoud)
        except FileExistsError:
            pass

    def neem_over(self, vermelding):
        """De bestanden van een levering uit een andere cache, met hun oorspronkelijke ophaaltijden."""
        if vermelding.cache is self:
            return vermelding.item["bestanden"]
        for deel in _delen(vermelding.item):
            for _, bestand in vermelding.cache._gelezen(deel):
                self.bewaar_inhoud(bestand.buffer)
        return vermelding.item["bestanden"]

    def richt_in(self):
        """Maak de mappen en het slot van een nieuwe of bestaande cache; wat er staat, blijft."""
        for naam in _MAPPEN:
            (self.map / naam).mkdir(parents=True, exist_ok=True)
        with self._slot():
            pass

    # ------------------------------------------------------------ opruimen, alleen door de app op main

    @contextmanager
    def opruimen(self):
        """Geeft None als er mag worden opgeruimd, en anders de reden waarom niet: bewaren gaat voor."""
        if self.eigen:
            raise ValueError("Een testomgeving ruimt de gedeelde broncache niet op.")
        with _lezen("het register van de broncache"):
            aanwezig = _bestaat(self.map / "register", als_map=True)
        if not aanwezig:
            raise Ontbreekt(f"Het register van de broncache {self.map} ontbreekt. Er is niets opgeruimd.")
        with self._slot() as fd:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                yield "Een andere omgeving bewaart op dit moment een levering."
            else:
                yield None

    def verwijder_vermeldingen(self, kenmerken):
        """Haal deze leveringen uit het register. Hun bestanden blijven tot `verwijder_bestanden`."""
        for v in self.register():
            if kenmerk(v.item) in kenmerken:
                v.pad.unlink(missing_ok=True)
        _synchroniseer(self._schrijfmap / "register")

    def verwijder_bestanden(self, elders):
        """Verwijder en noem de bronbestanden die register, lijsten en `elders` (SHA-256's) niet gebruiken."""
        gebruikt = set(elders)
        for v in self.lijsten() + self.register():
            gebruikt.update(b["sha256"] for b in _bestanden(v.item))
        paden = [pad for map_ in _inhoud(self.map / "bronnen") for pad in _inhoud(map_)
                 if not pad.name.startswith(".") and pad.name not in gebruikt]
        for pad in paden:
            pad.unlink(missing_ok=True)
        return paden

    # ------------------------------------------------------------ back-up en herstel

    def maak_back_up(self, doel, nodig):
        """Vul de back-up in `doel` aan en controleer dat elke levering daaruit te herstellen is.

        De back-up bewaart bronbestanden onder `documents/`, en `register/` en `selecties/` zoals de cache. `nodig`
        noemt de SHA-256's waarnaar de databasedump verwijst. Elk bestand dat de cache bevat, of dat het register, een
        lijst of de dump noemt, heeft na afloop een goede kopie; een goede kopie wordt nooit overschreven. Een
        testomgeving bewaart alleen wat zij zelf toevoegde en wat haar dump nodig heeft.

        Geeft het aantal nieuwe kopieën, de afwijkingen in de cache waarvoor een goede kopie bestaat, en wat niet te
        herstellen is. Een onleesbare map of een onleesbaar bestand is een fout van de aanroeper.
        """
        doel, bron = Path(doel), self._schrijfmap
        nieuw, afwijkingen, verloren = 0, [], []

        def zeker(van, naar, digest, naam):
            """Zorg voor een goede kopie, en meld het als de cache dit vereiste bestand niet zelf goed bevat."""
            nonlocal nieuw
            goed, bron_goed = _klopt(naar, digest), _klopt(van, digest)
            if not goed and bron_goed:
                naar.parent.mkdir(parents=True, exist_ok=True)
                tijdelijk = naar.parent / ".kopie.tmp"
                copyfile(van, tijdelijk)
                if _klopt(tijdelijk, digest):
                    os.replace(tijdelijk, naar)
                    nieuw, goed = nieuw + 1, True
            if not goed:
                verloren.append(naam)
            elif not bron_goed:
                afwijkingen.append(naam)
            return goed

        # Zolang ruimt de app niets op. In een testomgeving ruimt niemand op.
        with nullcontext() if self.eigen else self._slot() as fd:
            if fd is not None:
                fcntl.flock(fd, fcntl.LOCK_SH)
            items = []
            for pad in _inhoud(bron / "register", optioneel=True):
                if not pad.name.startswith("."):
                    kopie = doel / "register" / pad.name
                    if zeker(pad, kopie, pad.stem, f"registervermelding {pad.stem}"):
                        items.append((f"register #{pad.stem[:12]}", json.loads(kopie.read_bytes())))
            if not self.eigen:
                # Een lijst wijzigt of verdwijnt nooit. Een lijst die de back-up al kent, hoort dus ook in de cache.
                namen = {pad.name.rpartition(".")[0] for map_ in (bron, doel)
                         for pad in _inhoud(map_ / "selecties", optioneel=map_ == doel)
                         if not pad.name.startswith(".")}
                for naam in sorted(namen):
                    controles = [map_ / "selecties" / f"{naam}.sha256" for map_ in (doel, bron)]
                    bekend = next((pad for pad in controles if _bestaat(pad)), None)
                    try:
                        digest = Broncache(bekend.parents[1])._controlegetal(naam) if bekend else None
                    except ValueError:
                        digest = None
                    kopie = doel / "selecties" / f"{naam}.json"
                    if digest is None:
                        verloren.append(f"controlebestand van lijst {naam}")
                    elif zeker(bron / "selecties" / f"{naam}.json", kopie, digest, f"lijst {naam}"):
                        zeker(controles[1], controles[0], sha256(bekend.read_bytes()).hexdigest(), f"controlebestand van lijst {naam}")
                        items += [(f"{naam} #{i['id']}", i) for i in json.loads(kopie.read_bytes())["leveringen"]]
            genoemd = {b["sha256"]: f"{naam} · {b['bron']}" for naam, item in items for b in _bestanden(item)}
            aanwezig = {pad.name for map_ in _inhoud(bron / "bronnen", optioneel=bool(self.eigen))
                        for pad in _inhoud(map_) if not pad.name.startswith(".")}
            for digest in sorted({*genoemd, *aanwezig, *nodig}):
                zeker(self._bronpad(digest), _pad(digest, doel / "documents"), digest,
                      f"bronbestand {digest} ({genoemd.get(digest, 'genoemd door de database' if digest in nodig else 'zonder vermelding')})")
        return nieuw, afwijkingen, verloren

    def zet_terug(self, back_up):
        """Herstel de cache uit een back-up van `maak_back_up`, of een oudere zonder register. Geeft het aantal
        bronbestanden. Een beschadigde kopie stopt het herstel; `controleer_alles` toetst daarna elke levering."""
        back_up, aantal = Path(back_up), 0
        self.richt_in()
        for map_ in _inhoud(back_up / "documents"):
            for pad in (p for p in _inhoud(map_) if not p.name.startswith(".")):
                doel = _pad(pad.name, self.map / "bronnen")
                doel.parent.mkdir(exist_ok=True)
                copyfile(pad, doel)
                if not _klopt(doel, pad.name):
                    raise ValueError(f"Beschadigd bronbestand in de back-up: {pad.name}.")
                aantal += 1
        for naam in ("register", "selecties"):
            for pad in (p for p in _inhoud(back_up / naam, optioneel=True) if not p.name.startswith(".")):
                copyfile(pad, self.map / naam / pad.name)
        return aantal

    def controleer_alles(self):
        """Lees elke levering uit register en lijsten met al haar bestanden; geeft hun aantal. Een afwijking is een fout."""
        vermeldingen = self.register() + self.lijsten()
        for v in vermeldingen:
            self.controleer(v.item)
        return len(vermeldingen)

    # ------------------------------------------------------------ vaste lijsten

    def publiceer(self, naam, lijst, verwacht, levering, vervang=(), vervangt=()):
        """Publiceer lijst `naam`: de gekozen lijst met `levering` in plaats van die van dezelfde onderneming.

        `levering` noemt onderneming, isin, code en bestanden, eventueel met herkomst; `vervang` noemt
        ondernemingen waarvan de levering ook vervalt, zoals een eerdere registratie; `vervangt` noemt
        de bevestigde vorige sleutels uit `voorgangers`. De levering legt elke afwijkende vorige sleutel
        vast als `vervangt`, zodat de nieuwe lijst de bevestigde overgang zelfstandig draagt, ook zonder
        de lijst of lokale cache waar die eerder stond. Leveringen onder een vorige sleutel vervallen,
        ook bij een andere notering: één levering per onderneming. Pas na controle
        van de volledigheid, de ophaaltijden en de SHA-256 van elk bestand van de levering volgen eerst
        de bestandscontroles en dan de lijst. Een bestaande lijst wordt nooit overschreven.
        Geeft de SHA-256 van de nieuwe lijst.
        """
        pad, controles = self._lijstpad(naam), self._lijstpad(naam, ".sha256")
        basis = self.selectie(lijst, verwacht)
        vorige = sorted({*levering.get("vervangt", ()), *vervang, *vervangt} - {levering["onderneming"]})
        vervalt = {levering["onderneming"], *vorige}
        levering = {**levering, **({"vervangt": vorige} if vorige else {})}
        nieuw = {"id": max((item["id"] for item in basis), default=0) + 1, **levering, "volledig": True,
                 "bestanden": sorted(levering["bestanden"], key=lambda b: b["bron"])}
        # Eén levering per aandeel: ook een eerdere levering voor hetzelfde ISIN onder een andere sleutel vervalt.
        leveringen = [item for item in basis
                      if item["onderneming"] not in vervalt and item["isin"] != levering["isin"]] + [nieuw]
        self._controleer(f"Selectie {naam}", leveringen)
        self.controleer(nieuw)  # elk bestand gelezen en tegen zijn SHA-256 gecontroleerd
        inhoud = json.dumps({"project": "AIMM", "basis": lijst, "basis_sha256": verwacht,
                             "gemaakt_op": datetime.now(UTC).isoformat(), "leveringen": leveringen},
                            ensure_ascii=False, indent=2).encode() + b"\n"
        digest = sha256(inhoud).hexdigest()
        bestanden = sorted({b["sha256"] for item in leveringen for b in _bestanden(item)})
        regels = [f"{digest}  selecties/{naam}.json"] + [f"{d}  bronnen/{d[:2]}/{d}" for d in bestanden]
        pad.parent.mkdir(exist_ok=True)
        # Tijdelijk werk blijft verborgen. De lijst wordt als laatste zichtbaar, en alleen als nieuwe naam.
        # Het slot houdt de naamcontrole en beide stappen samen; het vervalt vanzelf met het proces.
        with _open_slot(pad.parent / ".publiceren") as slot:
            fcntl.flock(slot, fcntl.LOCK_EX)
            with _lezen(f"selectie {naam}"):
                bestaat = _bestaat(pad)
            if bestaat:
                raise ValueError(f"Selectie {naam} bestaat al; een lijst wordt nooit overschreven.")
            _schrijf(controles, ("\n".join(regels) + "\n").encode(), overschrijf=True)
            _schrijf(pad, inhoud)
        return digest


# Per tabel haar sleutel en de kolom waarvan `kern` het korte deel is dat de lijst leest. De eigenaar van de gegevens bepaalt de kern;
# Opslag bewaart haar als geheel, in dezelfde opdracht als het origineel, zodat zij nooit achterloopt.
_KERNEN = {"leveringen": (("id",), "reeks"), "uitkomsten": (("levering", "naam"), "uitkomst"), "prijsgegevens": (("aandeel", "code"), "gegevens"),
           "prijzen": (("aandeel", "code"), "uitkomst"), "prijsbronnen": (("aandeel", "code", "bron"), "inhoud")}


def vul_kernen(database, *, reeks, uitkomst, gegevens, prijs, bron):
    """Maak bij de start elke kern opnieuw uit het bewaarde origineel: voor rijen van een eerdere versie en na een andere bepaling van de kern.
    Elk argument is de functie waarmee de eigenaar van die gegevens de kern bepaalt: `uitkomst` krijgt ook de naam van de analyse, `bron` die van
    de prijsbron. Geeft per mislukte kern waarvan zij is en de fout; zij blijft leeg en lezen meldt dat."""
    maak = {"leveringen": lambda r: reeks(r["reeks"]), "uitkomsten": lambda r: uitkomst(r["naam"], r["uitkomst"]),
            "prijsgegevens": lambda r: gegevens(r["gegevens"]), "prijzen": lambda r: prijs(r["uitkomst"]),
            "prijsbronnen": lambda r: bron(r["bron"], Bronbestand(r["opgehaald_op"], r["inhoud"]))}
    db, mislukt = database.cursor(row_factory=dict_row), []
    for tabel, (sleutel, kolom) in _KERNEN.items():
        waar = " AND ".join(f"{k} = %s" for k in sleutel)
        for rij in db.execute(f"SELECT {', '.join(sleutel)} FROM {tabel} WHERE {kolom} IS NOT NULL").fetchall():
            plek = tuple(rij.values())
            try:
                kern = maak[tabel](db.execute(f"SELECT * FROM {tabel} WHERE {waar}", plek).fetchone())
            except Exception as fout:  # noqa: BLE001 - één onleesbare rij houdt de start niet tegen
                kern = None
                mislukt.append((f"{tabel} {plek}", fout))
            nieuw = None if kern is None else Jsonb(kern)
            db.execute(f"UPDATE {tabel} SET kern = %s WHERE {waar} AND kern IS DISTINCT FROM %s", (nieuw, *plek, nieuw))
    return mislukt


def _deel(rij, kolom, kern):
    """Het origineel, of met `kern` alleen de kern, van een rij gelezen met `_kolommen`. None zonder rij of origineel."""
    if rij and kern and rij["deel"] is None and rij["aanwezig"]:
        raise Leesfout(f"Van {kolom} is geen kern bewaard.")
    return rij["deel"] if rij else None


def _kolommen(kolom, kern):
    return f"{'kern' if kern else kolom} AS deel, {kolom} IS NOT NULL AS aanwezig"


class Aandelen:
    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        with self.db.connection.transaction():
            self._schema()

    def _schema(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS aandelen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                isin text NOT NULL UNIQUE,
                naam text NOT NULL,
                ticker text NOT NULL,
                beurs text NOT NULL,
                valuta text NOT NULL,
                code text NOT NULL
            )
        """)

        # `bevestigt`: de sleutels die de identificatie van de levering bevestigt, NULL zolang dat niet is beoordeeld.
        # `bevestiging`: de levering die de LEI bevestigde van een notering die zelf alleen een CIK opleverde.
        # `opvolger`: de sleutel duidt dezelfde onderneming aan als haar opvolger.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS leveringen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                onderneming text NOT NULL, isin text, code text, volledig boolean NOT NULL, reeks jsonb,
                bevestigt text[], bevestiging bigint REFERENCES leveringen
            );
            CREATE TABLE IF NOT EXISTS bestanden (
                levering bigint REFERENCES leveringen, bron text,
                opgehaald_op timestamptz NOT NULL, sha256 text NOT NULL,
                PRIMARY KEY (levering, bron)
            );
            CREATE TABLE IF NOT EXISTS ondernemingen (
                sleutel text PRIMARY KEY, actueel bigint REFERENCES leveringen, opvolger text REFERENCES ondernemingen
            );
            CREATE TABLE IF NOT EXISTS registraties (
                aandeel bigint PRIMARY KEY REFERENCES aandelen ON DELETE CASCADE,
                onderneming text NOT NULL REFERENCES ondernemingen,
                identificatie bigint REFERENCES leveringen
            );
            CREATE TABLE IF NOT EXISTS uitkomsten (
                levering bigint REFERENCES leveringen, naam text, uitkomst jsonb NOT NULL,
                PRIMARY KEY (levering, naam)
            );
        """)
        # `indeling`: de sector en industrie die Normalisatie uit de levering las, NULL zolang dat niet is beoordeeld.
        self.db.execute("ALTER TABLE leveringen ADD COLUMN IF NOT EXISTS indeling jsonb")
        # Een beoordeling van vóór FinanceDatabase noemt haar bron en rekenmodel niet.
        self.db.execute("UPDATE leveringen SET indeling = NULL WHERE indeling IS NOT NULL AND NOT indeling ? 'model'")
        # `bijwerken_mislukt`: het laatste bijwerken van de jaarcijfers en analyses uit de opgeslagen leveringen is mislukt.
        self.db.execute("ALTER TABLE ondernemingen ADD COLUMN IF NOT EXISTS bijwerken_mislukt boolean NOT NULL DEFAULT false")
        # De tabellen van vóór de leveringen verdwijnen alleen als zij leeg zijn.
        self.db.execute("""
            DO $$
            BEGIN
                IF to_regclass('bronbestanden') IS NOT NULL AND to_regclass('verdienkracht') IS NOT NULL THEN
                    LOCK TABLE verdienkracht, bronbestanden;
                    IF NOT EXISTS (SELECT FROM verdienkracht) AND NOT EXISTS (SELECT FROM bronbestanden) THEN
                        DROP TABLE bronbestanden, verdienkracht;
                    END IF;
                END IF;
            END $$;
        """)

        # Koers, splitsingen, wisselkoers en CFI-code horen bij de notering, los van de jaarcijfers en de broncache.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS prijsbronnen (
                aandeel bigint REFERENCES aandelen ON DELETE CASCADE, code text, bron text,
                opgehaald_op timestamptz NOT NULL, inhoud bytea NOT NULL,
                PRIMARY KEY (aandeel, code, bron)
            );
            CREATE TABLE IF NOT EXISTS prijsgegevens (
                aandeel bigint REFERENCES aandelen ON DELETE CASCADE, code text, gegevens jsonb NOT NULL,
                PRIMARY KEY (aandeel, code)
            );
            CREATE TABLE IF NOT EXISTS prijzen (
                aandeel bigint REFERENCES aandelen ON DELETE CASCADE, code text, uitkomst jsonb NOT NULL,
                PRIMARY KEY (aandeel, code)
            );
        """)
        for tabel in _KERNEN:
            self.db.execute(f"ALTER TABLE {tabel} ADD COLUMN IF NOT EXISTS kern jsonb")
        # De rente hoort bij een valuta: elk aandeel met kas in die valuta gebruikt hetzelfde bestand.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS rentebronnen (bron text PRIMARY KEY, opgehaald_op timestamptz NOT NULL, inhoud bytea NOT NULL)
        """)

    def lijst(self, *, op_naam=False):
        """In de volgorde van toevoegen, of `op_naam` zoals Mijn aandelen sorteert."""
        return self.db.execute("SELECT * FROM aandelen ORDER BY " + ('naam COLLATE "nl-x-icu", ' if op_naam else "") + "id").fetchall()

    def lees(self, id: int, *, vergrendel=False):
        # Houdt elke andere vergrendeling, wijziging en verwijdering tegen, maar niet de indeling op lijsten: verwerken kan lang duren.
        slot = " FOR NO KEY UPDATE" if vergrendel else ""
        return self.db.execute("SELECT * FROM aandelen WHERE id = %s" + slot, (id,)).fetchone()

    def voeg_toe(self, n: Notering):
        nieuw = self.db.execute("""
            INSERT INTO aandelen (isin, naam, ticker, beurs, valuta, code)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (isin) DO NOTHING RETURNING *
        """, (n.isin, n.naam, n.ticker, n.beurs, n.valuta, n.code)).fetchone()
        if nieuw:
            return nieuw, True
        # Een apart statement ziet onder READ COMMITTED ook de zojuist
        # vastgelegde rij waarop de unieke index ons liet wachten.
        bestaand = self.db.execute("SELECT * FROM aandelen WHERE isin = %s", (n.isin,)).fetchone()
        return bestaand, False

    def wijzig(self, id: int, n: Notering):
        return self.db.execute("""
            UPDATE aandelen SET naam = %s, ticker = %s, beurs = %s, valuta = %s, code = %s
            WHERE id = %s AND isin = %s AND code <> %s RETURNING *
        """, (n.naam, n.ticker, n.beurs, n.valuta, n.code, id, n.isin, n.code)).fetchone()

    def verwijder(self, id: int):
        return self.db.execute("DELETE FROM aandelen WHERE id = %s", (id,)).rowcount


class Lijsten:
    """De persoonlijke lijsten van de belegger en welke aandelen erop staan. Een lijst verwijderen laat de aandelen staan;
    een aandeel verwijderen haalt het van elke lijst. Een andere notering is hetzelfde aandeel en houdt zijn lijsten."""

    # De keuzes van het filter die geen lijst zijn.
    _GERESERVEERD = ("alle lijsten", "zonder lijst")

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        """Alleen wie nog nooit lijsten had, krijgt de twee eerste. Zo keert een verwijderde lijst niet terug."""
        with self.db.connection.transaction():
            if self.db.execute("SELECT to_regclass('lijsten') IS NOT NULL AS bestaat").fetchone()["bestaat"]:
                return
            self.db.execute("""
                CREATE TABLE lijsten (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, naam text NOT NULL);
                CREATE TABLE lidmaatschappen (
                    lijst bigint REFERENCES lijsten ON DELETE CASCADE, aandeel bigint REFERENCES aandelen ON DELETE CASCADE,
                    PRIMARY KEY (lijst, aandeel)
                );
                INSERT INTO lijsten (naam) VALUES ('Kooplijst'), ('Kijklijst');
            """)

    def alle(self):
        """Elke lijst met de nummers van haar aandelen, in de volgorde van aanmaken, en in `aandelen` alle nummers waarvoor dit geldt.
        Eén opdracht leest beide: een nummer dat niet in `aandelen` staat, was er toen niet en is dus niet zonder lijst."""
        rijen = self.db.execute("""
            SELECT bekend, id, naam, ARRAY(SELECT aandeel FROM lidmaatschappen WHERE lijst = lijsten.id ORDER BY aandeel) AS aandelen
            FROM (SELECT ARRAY(SELECT id FROM aandelen ORDER BY id) AS bekend) b LEFT JOIN lijsten ON true ORDER BY id
        """).fetchall()
        return {"aandelen": rijen[0]["bekend"],
                "lijsten": [{veld: r[veld] for veld in ("id", "naam", "aandelen")} for r in rijen if r["id"] is not None]}

    def _naam(self, naam, eigen=None):
        """De naam zoals zij wordt bewaard. ValueError met uitleg als zij leeg, gereserveerd of al in gebruik is; hoofdletters en
        extra spaties maken geen verschil. Het slot houdt een gelijktijdige wijziging tegen tot deze is vastgelegd."""
        def gelijk(tekst):
            return normalize("NFC", tekst).casefold()

        naam = " ".join(naam.split())
        if not naam:
            raise ValueError("Vul een naam in.")
        if gelijk(naam) in self._GERESERVEERD:
            raise ValueError("Deze naam is gereserveerd voor het filter. Kies een andere naam.")
        self.db.execute("LOCK TABLE lijsten IN SHARE ROW EXCLUSIVE MODE")
        if any(gelijk(lijst["naam"]) == gelijk(naam) for lijst in self.alle()["lijsten"] if lijst["id"] != eigen):
            raise ValueError("Er is al een lijst met deze naam. Kies een andere naam.")
        return naam

    def maak(self, naam):
        return self.db.execute("INSERT INTO lijsten (naam) VALUES (%s)", (self._naam(naam),)).rowcount

    def hernoem(self, id, naam):
        return self.db.execute("UPDATE lijsten SET naam = %s WHERE id = %s", (self._naam(naam, id), id)).rowcount

    def verwijder(self, id):
        return self.db.execute("DELETE FROM lijsten WHERE id = %s", (id,)).rowcount

    def deel_in(self, aandeel, op, af):
        """Zet het aandeel op de lijsten `op` en haal het van de lijsten `af`; andere lijsten blijven zoals zij zijn.
        False, zonder wijziging, als een lijst uit `op` niet meer bestaat."""
        gevonden = self.db.execute("SELECT id FROM lijsten WHERE id = ANY(%s) FOR KEY SHARE", (op,)).fetchall()
        if len(gevonden) < len(set(op)):
            return False
        self.db.execute("DELETE FROM lidmaatschappen WHERE aandeel = %s AND lijst = ANY(%s)", (aandeel, af))
        self.db.execute("""
            INSERT INTO lidmaatschappen (lijst, aandeel) SELECT unnest(%s::bigint[]), %s ON CONFLICT DO NOTHING
        """, (op, aandeel))
        return True

    def haal_af(self, aandeel):
        """Haal het aandeel van elke lijst."""
        self.db.execute("DELETE FROM lidmaatschappen WHERE aandeel = %s", (aandeel,))


class Bezit:
    """De boekingen van de belegger per aandeel, zijn rekeningen en of hij een aandeel blijft volgen, met de uitkomst die Analyse
    daaruit bepaalde. De boekingen houden een aandeel vast: zolang zij bestaan, is het niet te verwijderen."""

    BROKERS = ("DEGIRO", "ING")
    _VELDEN = ("soort", "datum", "volgorde", "rekening", "naar", "aantal", "deler", "bedrag", "valuta", "code")

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        # Een aantal is `aantal` gedeeld door `deler`, zodat ook een derde stuk precies te boeken is. Bij een splitsing zijn het nieuw en oud.
        # `versie` telt elke wijziging: zo komt een boeking zonder antwoord nooit ongemerkt een tweede keer binnen.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS rekeningen (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, broker text NOT NULL, naam text NOT NULL);
            CREATE TABLE IF NOT EXISTS bezit (
                aandeel bigint PRIMARY KEY REFERENCES aandelen ON DELETE CASCADE, volgen boolean NOT NULL DEFAULT true, versie bigint NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS boekingen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, aandeel bigint NOT NULL REFERENCES bezit,
                soort text, datum date, volgorde int, rekening bigint REFERENCES rekeningen, naar bigint REFERENCES rekeningen,
                aantal numeric, deler numeric, bedrag numeric, valuta text, code text
            );
            ALTER TABLE bezit ADD COLUMN IF NOT EXISTS uitkomst jsonb, ADD COLUMN IF NOT EXISTS grondslag text;
            CREATE INDEX IF NOT EXISTS boekingen_aandeel ON boekingen (aandeel);
        """)
        # Een bronregel uit een export van de broker, met de boekingen die eruit volgen of haar verklaren. `open`: waarom zij nog te controleren is.
        # `onzeker`: zij wijzigt stukken; zolang geen boeking haar verklaart, staat de stand van haar rekening niet vast.
        # `naast`: de kenmerken van gelijkende regels die met haar in één export stonden en dus aparte uitvoeringen zijn.
        # `isin`: uit de bron, of het aandeel dat de belegger bij een regel zonder ISIN aanwees. Zolang dat ontbreekt noemt `kandidaten` de mogelijke
        # aandelen en of de zoekactie volledig was, met hun ISIN's in `mogelijk`; ook hun stand staat dan niet vast. Na de keuze blijven zij bewaard voor een latere regel met dezelfde omschrijving.
        # Verdwijnt een boeking, dan blijft de koppeling zonder nummer staan: zo komt een verwijderde importboeking niet vanzelf terug.
        # `exportperioden`: waarover de belegger bij een bevestigde import een export aanbood. Ook een export zonder regels dekt haar periode.
        # `kenmerk` in rekeningkenmerken: waaraan een export zijn rekening herkent, na een bevestigde import.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS bronregels (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, rekening bigint NOT NULL REFERENCES rekeningen, isin text, datum date,
                bestand text NOT NULL, regel jsonb NOT NULL, open text, onzeker boolean NOT NULL
            );
            ALTER TABLE bronregels ADD COLUMN IF NOT EXISTS naast jsonb NOT NULL DEFAULT '[]', ADD COLUMN IF NOT EXISTS kandidaten jsonb, ADD COLUMN IF NOT EXISTS mogelijk text[];
            CREATE TABLE IF NOT EXISTS koppelingen (
                bronregel bigint REFERENCES bronregels ON DELETE CASCADE, post int, boeking bigint REFERENCES boekingen ON DELETE SET NULL, aangemaakt boolean NOT NULL,
                PRIMARY KEY (bronregel, post)
            );
            CREATE INDEX IF NOT EXISTS koppelingen_boeking ON koppelingen (boeking);
            CREATE TABLE IF NOT EXISTS rekeningkenmerken (broker text, kenmerk text, rekening bigint NOT NULL REFERENCES rekeningen, PRIMARY KEY (broker, kenmerk));
            CREATE TABLE IF NOT EXISTS exportperioden (rekening bigint NOT NULL REFERENCES rekeningen, overzicht text, van date, tot date, PRIMARY KEY (rekening, overzicht, van, tot));
        """)
        # Een bevestigde administratieve wissel geldt voor één rekening: haar boekingen staan sindsdien bij `naar`. `kenmerken`: de afboeking en de bijboeking
        # in de export, in die volgorde. `bron`: het adres van het beursbericht. `beursberichten`: per dag de openbare pagina's zelf, zonder iets over de belegger.
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS isinwissels (
                rekening bigint NOT NULL REFERENCES rekeningen, datum date NOT NULL, van text NOT NULL, naar text NOT NULL,
                bron text NOT NULL, titel text NOT NULL, kenmerken jsonb NOT NULL, PRIMARY KEY (rekening, van)
            );
            CREATE TABLE IF NOT EXISTS beursberichten (dag date PRIMARY KEY, opgehaald_op timestamptz NOT NULL, inhoud bytea NOT NULL);
        """)

    def alle(self, aandeel=None):
        """Per aandeel de volgkeuze, de versie, de boekingen, de bronregels die op stukken wijzen (open met `tekst`, of gekoppeld aan een `boeking`, leeg als die is verwijderd) en de vastgelegde uitkomst. Zonder eigen keuze volgt de belegger het aandeel.
        De uitkomst ontbreekt als zij niet bij precies deze boekingen hoort. Zij staat alleen in de eerste rij van een aandeel; één opdracht
        houdt haar gelijk met de boekingen."""
        rijen = self.db.execute("""
            SELECT a.id AS van, coalesce(z.volgen, true) AS volgen, coalesce(z.versie, 0) AS versie, z.grondslag, b.*,
                   CASE WHEN row_number() OVER (PARTITION BY a.id ORDER BY b.id) = 1 THEN z.uitkomst END AS uitkomst
            FROM aandelen a LEFT JOIN bezit z ON z.aandeel = a.id LEFT JOIN boekingen b ON b.aandeel = a.id
            WHERE a.id = coalesce(%s, a.id) ORDER BY a.id, b.id
        """, (aandeel,)).fetchall()
        uit = {}
        for r in rijen:
            deze = uit.setdefault(r["van"], {"volgen": r["volgen"], "versie": r["versie"], "boekingen": [], "bronregels": [], "uitkomst": r["uitkomst"], "grondslag": r["grondslag"]})
            if r["id"] is not None:
                deze["boekingen"].append({veld: r[veld] for veld in ("id", *self._VELDEN)})
        for r in self.db.execute("""
            SELECT a.id AS van, r.id, r.rekening, r.datum, r.regel, r.open AS tekst, k.boeking
            FROM bronregels r JOIN aandelen a ON a.isin = r.isin OR r.isin IS NULL AND a.isin = ANY(r.mogelijk)
            LEFT JOIN koppelingen k ON k.bronregel = r.id AND k.post = 0
            WHERE r.onzeker AND a.id = coalesce(%s, a.id) ORDER BY r.datum, r.id
        """, (aandeel,)):
            if deze := uit.get(r.pop("van")):
                deze["bronregels"].append(r)
        for deze in uit.values():
            if deze.pop("grondslag") != self._grondslag(deze["boekingen"], deze["bronregels"]):
                deze["uitkomst"] = None
        return uit

    @staticmethod
    def _grondslag(boekingen, bronregels):
        return sha256(json.dumps([boekingen, bronregels], default=str, sort_keys=True).encode()).hexdigest()

    def leg_uitkomst_vast(self, aandeel, boekingen, bronregels, uitkomst):
        """Bewaar wat Analyse uit deze boekingen bepaalde, onder `vergrendel`."""
        self.db.execute("UPDATE bezit SET uitkomst = %s, grondslag = %s WHERE aandeel = %s", (Jsonb(uitkomst), self._grondslag(boekingen, bronregels), aandeel))

    def rekeningen(self):
        """Per nummer de broker en de naam."""
        return {r["id"]: {"broker": r["broker"], "naam": r["naam"]} for r in self.db.execute("SELECT * FROM rekeningen ORDER BY broker, naam, id")}

    def gebruikte_rekeningen(self):
        """De nummers van de rekeningen waarop bij enig aandeel iets is geboekt, een bronregel openstaat of een export is bevestigd."""
        return {r["id"] for r in self.db.execute("SELECT rekening AS id FROM boekingen WHERE rekening IS NOT NULL UNION SELECT naar FROM boekingen WHERE naar IS NOT NULL "
                                                    "UNION SELECT rekening FROM bronregels UNION SELECT rekening FROM exportperioden")}

    def vergrendel(self, aandeel):
        """Houd elke andere wijziging van deze registratie tegen tot deze is vastgelegd. De versie, of None als het aandeel er niet meer is.
        Een eigen rij, zodat boeken niet wacht op het verwerken van jaarcijfers, dat het aandeel zelf vasthoudt."""
        self.db.execute("INSERT INTO bezit (aandeel) SELECT id FROM aandelen WHERE id = %s ON CONFLICT DO NOTHING", (aandeel,))
        rij = self.db.execute("SELECT versie FROM bezit WHERE aandeel = %s FOR UPDATE", (aandeel,)).fetchone()
        return rij and rij["versie"]

    def vergrendel_alles(self):
        """Houd elke andere wijziging van boekingen tegen. Die begint altijd bij `vergrendel` en wacht daar."""
        self.db.execute("LOCK TABLE bezit IN SHARE ROW EXCLUSIVE MODE")

    def zoek_rekening(self, broker, naam):
        """Het nummer van een bestaande rekening, of None. Hoofdletters en extra spaties maken geen verschil."""
        naam = " ".join(normalize("NFC", naam).split()).casefold()
        return next((id for id, r in self.rekeningen().items() if r["broker"] == broker and r["naam"].casefold() == naam), None)

    def rekening(self, broker, naam):
        """Het nummer van de rekening, zo nodig nieuw."""
        naam = " ".join(normalize("NFC", naam).split())
        if broker not in self.BROKERS:
            raise ValueError("Kies DEGIRO of ING.")
        if not naam:
            raise ValueError("Geef de rekening een herkenbare naam.")
        self.db.execute("LOCK TABLE rekeningen IN SHARE ROW EXCLUSIVE MODE")
        if id := self.zoek_rekening(broker, naam):
            return id
        return self.db.execute("INSERT INTO rekeningen (broker, naam) VALUES (%s, %s) RETURNING id", (broker, naam)).fetchone()["id"]

    def bewaar(self, aandeel, boekingen, volgen=None):
        """Leg de hele reeks van een aandeel in één keer vast, onder `vergrendel`. Een boeking met nummer 0 is nieuw; wat ontbreekt, verdwijnt.
        Een nieuwe boeking kan ook een negatief nummer hebben; de uitkomst geeft per zo'n nummer het vastgelegde. Zonder `volgen` blijft de volgkeuze
        zoals zij was."""
        nummers = {}
        self.db.execute("DELETE FROM boekingen WHERE aandeel = %s AND id <> ALL(%s)", (aandeel, [b["id"] for b in boekingen]))
        velden, plaatsen = ", ".join(self._VELDEN), ", ".join(["%s"] * len(self._VELDEN))
        for b in boekingen:
            waarden = [b[veld] for veld in self._VELDEN]
            if b["id"] > 0:
                self.db.execute(f"UPDATE boekingen SET ({velden}) = ({plaatsen}) WHERE id = %s AND aandeel = %s", (*waarden, b["id"], aandeel))
            else:
                nummers[b["id"]] = self.db.execute(f"INSERT INTO boekingen (aandeel, {velden}) VALUES (%s, {plaatsen}) RETURNING id", (aandeel, *waarden)).fetchone()["id"]
        self.db.execute("UPDATE bezit SET versie = versie + 1, volgen = coalesce(%s, volgen) WHERE aandeel = %s", (volgen, aandeel))
        return nummers

    def verplaats(self, boeking, aandeel):
        """Hang een boeking aan een ander aandeel, onder `vergrendel` van beide. Haar nummer blijft, en daarmee de koppeling met de bronregels."""
        self.db.execute("UPDATE boekingen SET aandeel = %s WHERE id = %s", (aandeel, boeking))

    def losse_bronregels(self):
        """De gekoppelde bronregels die op stukken wijzen en waarvan het aandeel niet meer in Mijn aandelen staat."""
        return self.db.execute("""
            SELECT r.id, r.rekening, r.datum, r.regel, r.open AS tekst, k.boeking FROM bronregels r LEFT JOIN koppelingen k ON k.bronregel = r.id AND k.post = 0
            WHERE r.onzeker AND r.open IS NULL AND NOT EXISTS (SELECT FROM aandelen a WHERE a.isin = r.isin) ORDER BY r.id
        """).fetchall()

    def bronregels(self, broker):
        """De bronregels van eerdere imports bij een broker, met hun koppelingen."""
        return self.db.execute("""
            SELECT b.id, b.rekening, b.bestand, b.regel, b.onzeker, b.naast, b.open, b.kandidaten,
                   coalesce((SELECT jsonb_agg(jsonb_build_object('post', k.post, 'boeking', k.boeking, 'aangemaakt', k.aangemaakt) ORDER BY k.post)
                             FROM koppelingen k WHERE k.bronregel = b.id), '[]') AS koppelingen
            FROM bronregels b JOIN rekeningen r ON r.id = b.rekening WHERE r.broker = %s ORDER BY b.id
        """, (broker,)).fetchall()

    def herkomst(self, aandeel):
        """Per boeking de bronregels waaruit zij komt of die zij verklaart."""
        uit = {}
        for r in self.db.execute("""
            SELECT k.boeking, k.post, k.aangemaakt, b.bestand, b.regel, r.id AS rekening, r.broker, r.naam FROM koppelingen k JOIN boekingen g ON g.id = k.boeking
            JOIN bronregels b ON b.id = k.bronregel JOIN rekeningen r ON r.id = b.rekening WHERE g.aandeel = %s ORDER BY b.id, k.post
        """, (aandeel,)):
            uit.setdefault(r.pop("boeking"), []).append(r)
        return uit

    def bewaar_bronregels(self, rekening, regels, weg):
        """Leg de bronregels van een import vast, met `id` als vervanging van een eerdere, en haal weg wat door een andere regel is verklaard."""
        self.db.execute("DELETE FROM bronregels WHERE id = ANY(%s)", (weg,))
        for r in regels:
            waarden = (rekening, r["regel"]["isin"], r["regel"]["datum"], r["bestand"], Jsonb(r["regel"]), r["open"], r["onzeker"], Jsonb(r["naast"]), r["kandidaten"] and Jsonb(r["kandidaten"]),
                       r["kandidaten"] and [k["isin"] for k in r["kandidaten"]["aandelen"]])
            if id := r["id"]:
                self.db.execute("UPDATE bronregels SET (rekening, isin, datum, bestand, regel, open, onzeker, naast, kandidaten, mogelijk) = (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) WHERE id = %s", (*waarden, id))
                self.db.execute("DELETE FROM koppelingen WHERE bronregel = %s", (id,))
            else:
                id = self.db.execute("INSERT INTO bronregels (rekening, isin, datum, bestand, regel, open, onzeker, naast, kandidaten, mogelijk) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id", waarden).fetchone()["id"]
            for k in r["koppelingen"]:
                self.db.execute("INSERT INTO koppelingen (bronregel, post, boeking, aangemaakt) VALUES (%s, %s, %s, %s)", (id, k["post"], k["boeking"], k["aangemaakt"]))

    def open_rekeningen(self, heropend):
        """Per rekening hoeveel bronregels nog openstaan, met de nummers die Analyse `heropend` heeft, en hoeveel daarvan stukken wijzigen zonder dat het aandeel in Mijn aandelen staat."""
        return self.db.execute("""
            SELECT r.id, r.broker, r.naam, count(*) AS open, count(*) FILTER (WHERE s.onzeker AND a.id IS NULL) AS zonder_aandeel
            FROM bronregels s JOIN rekeningen r ON r.id = s.rekening LEFT JOIN aandelen a ON a.isin = s.isin
            WHERE s.open IS NOT NULL OR s.id = ANY(%s) GROUP BY r.id ORDER BY r.broker, r.naam
        """, (heropend,)).fetchall()

    def regels_zonder_aandeel(self):
        """De open bronregels waarvan het aandeel niet vaststaat, met hun kandidaten."""
        return self.db.execute("SELECT rekening, regel, kandidaten FROM bronregels WHERE isin IS NULL AND open IS NOT NULL AND kandidaten IS NOT NULL ORDER BY id").fetchall()

    def exportperioden(self):
        """Per rekening de perioden waarover een export is bevestigd, per overzicht."""
        uit = {}
        for r in self.db.execute("SELECT rekening, overzicht, van, tot FROM exportperioden ORDER BY rekening, overzicht, van, tot"):
            uit.setdefault(r.pop("rekening"), []).append(r)
        return uit

    def bewaar_periode(self, rekening, overzicht, van, tot):
        self.db.execute("INSERT INTO exportperioden VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING", (rekening, overzicht, van, tot))

    def rekeningkenmerken(self, broker):
        """Per rekeningkenmerk uit een bevestigde import het nummer van de rekening."""
        return {r["kenmerk"]: r["rekening"] for r in self.db.execute("SELECT kenmerk, rekening FROM rekeningkenmerken WHERE broker = %s", (broker,))}

    def koppel_kenmerk(self, broker, kenmerk, rekening):
        self.db.execute("INSERT INTO rekeningkenmerken VALUES (%s, %s, %s) ON CONFLICT DO NOTHING", (broker, kenmerk, rekening))

    def isinwissels(self, rekening=None):
        """De bevestigde wissels, de oudste eerst, van één of elke rekening."""
        return [{**w, "datum": w["datum"].isoformat()} for w in self.db.execute(
            "SELECT * FROM isinwissels WHERE rekening = coalesce(%s, rekening) ORDER BY datum, rekening, van", (rekening,))]

    def bewaar_isinwissel(self, rekening, w):
        self.db.execute("INSERT INTO isinwissels (rekening, datum, van, naar, bron, titel, kenmerken) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (rekening, w["datum"], w["van"], w["naar"], w["bron"], w["titel"], Jsonb(w["kenmerken"])))

    def bronregels_op(self, rekening, datum):
        """De bronregels van één dag op een rekening, met het bestand waarin zij stonden."""
        return self.db.execute("SELECT bestand, regel FROM bronregels WHERE rekening = %s AND datum = %s ORDER BY id", (rekening, datum)).fetchall()

    def beursberichten(self, dagen):
        return {r["dag"]: Bronbestand(r["opgehaald_op"], r["inhoud"]) for r in self.db.execute("SELECT * FROM beursberichten WHERE dag = ANY(%s)", (list(dagen),))}

    def bewaar_beursberichten(self, dag, bestand):
        """Vervang het bestand van deze dag, behalve als intussen een nieuwer bestand is bewaard."""
        self.db.execute("""
            INSERT INTO beursberichten VALUES (%s, %s, %s) ON CONFLICT (dag) DO UPDATE SET opgehaald_op = excluded.opgehaald_op, inhoud = excluded.inhoud
            WHERE beursberichten.opgehaald_op <= excluded.opgehaald_op
        """, (dag, bestand.opgehaald_op, bestand.inhoud))

    def volg(self, aandeel, volgen):
        self.db.execute("UPDATE bezit SET volgen = %s WHERE aandeel = %s", (volgen, aandeel))


class Prijzen:
    """Per notering de laatst geslaagde bestanden van haar prijsbronnen, de genormaliseerde gegevens en de uitkomst
    van Prijs, elk afzonderlijk bewaard en leesbaar, ook alleen als kern."""

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def bronnen(self, aandeel, code):
        rijen = self.db.execute("""
            SELECT bron, opgehaald_op, inhoud FROM prijsbronnen WHERE aandeel = %s AND code = %s
        """, (aandeel, code))
        return {r["bron"]: Bronbestand(r["opgehaald_op"], r["inhoud"]) for r in rijen}

    def bronstanden(self, aandeel, code):
        """Als `bronnen`, maar de inhoud volgt pas als een regel erom vraagt, zolang de verbinding open is."""
        def lees(bron):
            return self.db.execute("SELECT inhoud FROM prijsbronnen WHERE aandeel = %s AND code = %s AND bron = %s", (aandeel, code, bron)).fetchone()["inhoud"]

        rijen = self.db.execute("SELECT bron, opgehaald_op, kern FROM prijsbronnen WHERE aandeel = %s AND code = %s", (aandeel, code)).fetchall()
        return {r["bron"]: Bronstand(r["opgehaald_op"], r["kern"], partial(lees, r["bron"])) for r in rijen}

    def bewaar_bron(self, aandeel, code, bron, bestand, kern):
        """Vervang het bestand van deze bron, behalve als intussen een nieuwer bestand is bewaard."""
        self.db.execute("""
            INSERT INTO prijsbronnen (aandeel, code, bron, opgehaald_op, inhoud, kern) VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (aandeel, code, bron) DO UPDATE SET opgehaald_op = excluded.opgehaald_op, inhoud = excluded.inhoud, kern = excluded.kern
            WHERE prijsbronnen.opgehaald_op <= excluded.opgehaald_op
        """, (aandeel, code, bron, bestand.opgehaald_op, bestand.inhoud, None if kern is None else Jsonb(kern)))

    def bewaar_gegevens(self, aandeel, code, gegevens, kern):
        self.db.execute("""
            INSERT INTO prijsgegevens (aandeel, code, gegevens, kern) VALUES (%s, %s, %s, %s)
            ON CONFLICT (aandeel, code) DO UPDATE SET gegevens = excluded.gegevens, kern = excluded.kern
        """, (aandeel, code, Jsonb(gegevens), Jsonb(kern)))

    def gegevens(self, aandeel, code, *, kern=False):
        return _deel(self.db.execute(f"""
            SELECT {_kolommen("gegevens", kern)} FROM prijsgegevens WHERE aandeel = %s AND code = %s
        """, (aandeel, code)).fetchone(), "gegevens", kern)

    def uitkomst(self, aandeel, code, *, kern=False):
        return _deel(self.db.execute(f"""
            SELECT {_kolommen("uitkomst", kern)} FROM prijzen WHERE aandeel = %s AND code = %s
        """, (aandeel, code)).fetchone(), "uitkomst", kern)

    def bewaar_uitkomst(self, aandeel, code, uitkomst, kern):
        self.db.execute("""
            INSERT INTO prijzen (aandeel, code, uitkomst, kern) VALUES (%s, %s, %s, %s)
            ON CONFLICT (aandeel, code) DO UPDATE SET uitkomst = excluded.uitkomst, kern = excluded.kern
        """, (aandeel, code, Jsonb(uitkomst), Jsonb(kern)))


class Renten:
    """Per valuta het laatst geslaagde bestand met de rente op staatsleningen, los van noteringen, jaarcijfers en broncache."""

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def bronnen(self):
        return {r["bron"]: Bronbestand(r["opgehaald_op"], r["inhoud"]) for r in self.db.execute("SELECT * FROM rentebronnen")}

    def bewaar(self, bron, bestand):
        """Vervang het bestand, behalve als intussen een nieuwer bestand is bewaard."""
        self.db.execute("""
            INSERT INTO rentebronnen VALUES (%s, %s, %s)
            ON CONFLICT (bron) DO UPDATE SET opgehaald_op = excluded.opgehaald_op, inhoud = excluded.inhoud
            WHERE rentebronnen.opgehaald_op <= excluded.opgehaald_op
        """, (bron, bestand.opgehaald_op, bestand.inhoud))


class Ophaalstand(NamedTuple):
    """De stand van de laatste ophaalactie van één notering. Zonder ophaalactie gelden deze waarden ook."""
    bezig: bool = False
    fout: str | None = None
    begonnen_op: datetime | None = None
    seconden: float | None = None  # hoelang geleden zij begon, volgens de klok van de database
    verslagbericht: str | None = None
    klikken: tuple | list = ()     # de verzoeken om te verversen die al zijn verwerkt


class Ophaalacties:
    """Per notering de stand van de laatste ophaalactie, los van de opgeslagen gegevens. De applicatie bepaalt de meldingen."""

    _STAND = "bezig, fout, begonnen_op, extract(epoch FROM now() - begonnen_op)::float AS seconden, verslagbericht, klikken"

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS opvragen (
                aandeel bigint, code text, bezig boolean NOT NULL, fout text,
                klikken uuid[] NOT NULL DEFAULT '{}',
                begonnen_op timestamptz,
                PRIMARY KEY (aandeel, code)
            )
        """)
        self.db.execute("ALTER TABLE opvragen ADD COLUMN IF NOT EXISTS begonnen_op timestamptz")
        self.db.execute("ALTER TABLE opvragen ADD COLUMN IF NOT EXISTS verslagbericht text")

    def onderbreek(self, fout):
        """Sluit elke lopende ophaalactie af met deze fout."""
        self.db.execute("UPDATE opvragen SET bezig = false, fout = %s WHERE bezig", (fout,))

    def lees(self, aandeel, code):
        """De stand, of None als er voor deze notering geen ophaalactie is geweest."""
        rij = self.db.execute(f"SELECT {self._STAND} FROM opvragen WHERE aandeel = %s AND code = %s", (aandeel, code)).fetchone()
        return rij and Ophaalstand(**rij)

    def standen(self):
        """Elke stand, op aandeel en code."""
        rijen = self.db.execute(f"SELECT aandeel, code, {self._STAND} FROM opvragen").fetchall()
        return {(r.pop("aandeel"), r.pop("code")): Ophaalstand(**r) for r in rijen}

    def begin(self, aandeel, code):
        """Begin een ophaalactie. Fout en bericht van de vorige vervallen; de verwerkte klikken blijven."""
        self.db.execute("""
            INSERT INTO opvragen (aandeel, code, bezig, begonnen_op) VALUES (%s, %s, true, now())
            ON CONFLICT (aandeel, code) DO UPDATE SET bezig = true, fout = NULL, verslagbericht = NULL, begonnen_op = now()
        """, (aandeel, code))

    def voeg_klik_toe(self, aandeel, code, klik):
        self.db.execute("UPDATE opvragen SET klikken = array_append(klikken, %s) WHERE aandeel = %s AND code = %s", (klik, aandeel, code))

    def rond_af(self, aandeel, code, *, fout=None, verslagbericht=None):
        self.db.execute("""
            UPDATE opvragen SET bezig = false, fout = %s, verslagbericht = %s WHERE aandeel = %s AND code = %s
        """, (fout, verslagbericht, aandeel, code))

    def vergeet(self, aandeel):
        """Verwijder de stand van elke notering van dit aandeel."""
        self.db.execute("DELETE FROM opvragen WHERE aandeel = %s", (aandeel,))


class Waarderingen:
    """De bewaarde berekeningen van de belegger per beursnotering. Elke keer bewaren is een nieuwe rij met de grondslag van dat
    moment, de invoer en de uitkomst; een bestaande rij wijzigt nooit. Verversen, opruimen of verwijderen raakt haar niet."""

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS waarderingen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, isin text NOT NULL, code text NOT NULL,
                bewaard_op timestamptz NOT NULL DEFAULT now(), basis text NOT NULL, invoer jsonb NOT NULL, uitkomst jsonb NOT NULL
            )
        """)

    def lijst(self, isin, code, vat_samen):
        """De nieuwste eerst: het nummer, het moment van bewaren en wat `vat_samen` van de eigenaar uit grondslag, invoer en uitkomst maakt."""
        rijen = self.db.execute("SELECT * FROM waarderingen WHERE isin = %s AND code = %s ORDER BY id DESC", (isin, code)).fetchall()
        return [(r["id"], r["bewaard_op"], vat_samen(r["basis"], r["invoer"], r["uitkomst"])) for r in rijen]

    def lees(self, id, isin, code):
        """Alleen bij de eigen notering: een berekening komt nooit bij een ander aandeel terecht."""
        return self.db.execute("SELECT * FROM waarderingen WHERE id = %s AND isin = %s AND code = %s", (id, isin, code)).fetchone()

    def bewaar(self, isin, code, basis, invoer, uitkomst):
        return self.db.execute("""
            INSERT INTO waarderingen (isin, code, basis, invoer, uitkomst) VALUES (%s, %s, %s, %s, %s) RETURNING id
        """, (isin, code, basis, Jsonb(invoer), Jsonb(uitkomst))).fetchone()["id"]


class Beslissingen:
    """De besluiten van de belegger per beursnotering. Elk besluit is een nieuwe rij die niet wijzigt; het nieuwste is actief.
    `verloop` bewaart wat latere jaarcijfers over dat besluit zeggen en staat stil zodra een volgend besluit het vervangt.
    De rijen verwijzen niet naar de aandelenlijst, leveringen of broncache, zodat verwijderen, verversen en opruimen ze niet raken."""

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS beslissingen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, isin text NOT NULL, code text NOT NULL,
                bewaard_op timestamptz NOT NULL DEFAULT now(), besluit jsonb NOT NULL, verloop jsonb,
                waardering bigint REFERENCES waarderingen
            )
        """)

    def lijst(self, isin, code):
        """De nieuwste eerst."""
        return self.db.execute("SELECT * FROM beslissingen WHERE isin = %s AND code = %s ORDER BY id DESC", (isin, code)).fetchall()

    def actief(self, isin, code):
        return self.db.execute("""
            SELECT * FROM beslissingen WHERE isin = %s AND code = %s ORDER BY id DESC LIMIT 1
        """, (isin, code)).fetchone()

    def bewaar(self, isin, code, besluit, verloop, waardering):
        self.db.execute("""
            INSERT INTO beslissingen (isin, code, besluit, verloop, waardering) VALUES (%s, %s, %s, %s, %s)
        """, (isin, code, Jsonb(besluit), Jsonb(verloop), waardering))

    def bewaar_verloop(self, id, verloop):
        self.db.execute("UPDATE beslissingen SET verloop = %s WHERE id = %s", (Jsonb(verloop), id))


class Jaarcijfers:
    """Levering, reeks, uitkomst per analyse en keuze, elk afzonderlijk bewaard.

    De actuele levering blijft onafhankelijk van de aandelenlijst bestaan. Na een bevestigde overgang
    (`leg_overgang_vast`) horen de leveringen van de vorige sleutel bij de gegevensbasis van haar opvolger.
    De bronbestanden zelf staan in de broncache; de database verwijst ernaar met hun SHA-256.
    """

    def __init__(self, database: Connection, cache: Broncache | None = None):
        self.db = database.cursor(row_factory=dict_row)
        self.cache = cache or broncache()

    def _verwijzingen(self):
        """De zojuist gevraagde rijen zoals de broncache bestanden vermeldt."""
        return [{**b, "opgehaald_op": b["opgehaald_op"].isoformat()} for b in self.db]

    def onderneming(self, aandeel):
        rij = self.db.execute("SELECT onderneming FROM registraties WHERE aandeel = %s",
                              (aandeel,)).fetchone()
        return rij["onderneming"] if rij else None

    def noteringen(self, sleutel):
        """ISIN en code van elk aandeel in de lijst dat bij deze onderneming hoort."""
        rijen = self.db.execute("""
            SELECT a.isin, a.code FROM registraties r JOIN aandelen a ON a.id = r.aandeel WHERE r.onderneming = %s ORDER BY a.id
        """, (sleutel,)).fetchall()
        return [(r["isin"], r["code"]) for r in rijen]

    def vergrendel(self, sleutel):
        self.db.execute("INSERT INTO ondernemingen VALUES (%s) ON CONFLICT DO NOTHING", (sleutel,))
        self.db.execute("SELECT sleutel FROM ondernemingen WHERE sleutel = %s FOR UPDATE", (sleutel,))

    def koppel(self, aandeel, sleutel, levering):
        self.db.execute("""
            INSERT INTO registraties VALUES (%s, %s, %s)
            ON CONFLICT (aandeel) DO UPDATE SET onderneming = excluded.onderneming,
                                                identificatie = excluded.identificatie
        """, (aandeel, sleutel, levering))

    def actuele_levering(self, sleutel):
        rij = self.db.execute("SELECT actueel FROM ondernemingen WHERE sleutel = %s", (sleutel,)).fetchone()
        return rij["actueel"] if rij else None

    def meld_bijwerken(self, sleutel, *, mislukt):
        """Leg vast of het laatste bijwerken van deze onderneming is mislukt."""
        self.db.execute("UPDATE ondernemingen SET bijwerken_mislukt = %s WHERE sleutel = %s AND bijwerken_mislukt <> %s", (mislukt, sleutel, mislukt))

    def bijwerken_mislukt(self, sleutel):
        rij = self.db.execute("SELECT bijwerken_mislukt FROM ondernemingen WHERE sleutel = %s", (sleutel,)).fetchone()
        return bool(rij and rij["bijwerken_mislukt"])

    def opgehaald_op(self, id):
        """De ophaaltijd van de levering volgens haar bestanden, ook als zij nog geen reeks heeft, of None als die onbekend is."""
        return self.db.execute("SELECT max(opgehaald_op) AS op FROM bestanden WHERE levering = %s", (id,)).fetchone()["op"]

    def leesbare_levering(self, sleutel):
        """De actuele levering, pas nadat elk bestand is gelezen en gecontroleerd."""
        levering = self.actuele_levering(sleutel)
        if levering is not None:
            self.cache.controleer(self.item(levering))
        return levering

    def nieuwe_levering(self, sleutel, isin, code, volledig=True, bevestiging=None):
        return self.db.execute("""
            INSERT INTO leveringen (onderneming, isin, code, volledig, bevestiging)
            VALUES (%s, %s, %s, %s, %s) RETURNING id
        """, (sleutel, isin, code, volledig, bevestiging)).fetchone()["id"]

    def bewaar_levering(self, sleutel, isin, code, bestanden, *, volledig=True, bevestiging=None):
        levering = self.nieuwe_levering(sleutel, isin, code, volledig, bevestiging)
        self._verwijs(levering, [self.cache.bewaar_bestand(naam, b) for naam, b in bestanden.items()])
        return levering

    def koppel_levering(self, levering, sleutel, bestanden, bevestiging=None):
        """Breng een levering met alleen de eerste bestanden van dezelfde opvraag bij haar getoetste onderneming. `bestanden` is alles van nu."""
        self.db.execute("DELETE FROM bestanden WHERE levering = %s", (levering,))
        self._verwijs(levering, [self.cache.bewaar_bestand(naam, b) for naam, b in bestanden.items()])
        self.db.execute("""
            UPDATE leveringen SET onderneming = %s, bevestiging = %s, indeling = NULL, bevestigt = NULL WHERE id = %s
        """, (sleutel, bevestiging, levering))

    def maak_volledig(self, levering, bestanden, bijlagen=()):
        """Vul een levering voor identificatie met de rest van dezelfde opvraag aan tot een volledige levering.
        `bijlagen` noemt al vastgelegde bestanden, zoals `Broncache.bewaar_bestand` ze teruggeeft."""
        self._vul_aan(levering, bestanden, bijlagen)
        self.db.execute("UPDATE leveringen SET volledig = true WHERE id = %s", (levering,))

    def _vul_aan(self, levering, bestanden, bijlagen=()):
        aanwezig = {b["bron"] for b in self.item(levering)["bestanden"]}
        nieuw = [self.cache.bewaar_bestand(naam, b) for naam, b in bestanden.items() if naam not in aanwezig]
        self._verwijs(levering, [*nieuw, *bijlagen])

    def _verwijs(self, levering, bestanden):
        self.db.executemany("INSERT INTO bestanden VALUES (%s,%s,%s,%s)",
                            [(levering, b["bron"], b["opgehaald_op"], b["sha256"]) for b in bestanden])

    def item(self, id):
        """De levering zoals de broncache haar vermeldt."""
        rij = self.db.execute("""
            SELECT id, onderneming, isin, code, volledig, bevestiging FROM leveringen WHERE id = %s
        """, (id,)).fetchone()
        self.db.execute("SELECT bron, opgehaald_op, sha256 FROM bestanden WHERE levering = %s ORDER BY bron", (id,))
        bestanden = self._verwijzingen()
        bevestiging = rij.pop("bevestiging")
        return {**rij, "bestanden": bestanden,
                **({"bevestiging": bewijs(self.item(bevestiging))} if bevestiging is not None else {})}

    def neem_op(self, item):
        """Leg een levering uit de broncache vast met haar eigen verzoek en ophaaltijden, zonder kopie.
        Staat zij er al, dan volgt haar bestaande id."""
        zelfde = self.db.execute("""
            SELECT id FROM leveringen WHERE onderneming = %s AND isin = %s AND code = %s ORDER BY id
        """, (item["onderneming"], item["isin"], item["code"])).fetchall()
        for r in zelfde:
            if kenmerk(self.item(r["id"])) == kenmerk(item):
                return r["id"]
        bevestiging = self.neem_op(item["bevestiging"]) if item.get("bevestiging") else None
        levering = self.nieuwe_levering(item["onderneming"], item["isin"], item["code"], item["volledig"], bevestiging)
        self._verwijs(levering, item["bestanden"])
        return levering

    def bestaat(self, id):
        return self.db.execute("SELECT 1 FROM leveringen WHERE id = %s", (id,)).fetchone() is not None

    def gebreken(self, id):
        """Een Bronfout per bestand van de levering en haar bevestiging dat ontbreekt of niet te controleren is."""
        return self.cache.gebreken(self.item(id))

    def leveringen(self, sleutel):
        """De volledige leveringen van de onderneming, ook onder een vorige sleutel. Een levering voor
        identificatie telt niet mee."""
        return list(self.reeksen(sleutel))

    def levering(self, id):
        """De levering met haar bestanden en bevestiging, gelezen en gecontroleerd door de broncache."""
        return self.cache.levering(self.item(id))

    def identificatie(self, id):
        """De levering met haar verzoek en alleen haar identificatiebestanden."""
        return self.cache.identificatie(self.item(id))

    def zonder_register(self, id, *registers):
        """De levering met haar verzoek en haar identificatiebestanden, zonder die van deze registers."""
        item = bewijs(self.item(id))
        return self.cache.levering({**item, "bestanden": [b for b in item["bestanden"] if b["bron"] not in registers]})

    def onbeoordeeld(self):
        """Per levering waarvan nog niet vastligt welke sleutels haar identificatie bevestigt, haar id en onderneming."""
        rijen = self.db.execute("SELECT id, onderneming FROM leveringen WHERE bevestigt IS NULL ORDER BY id").fetchall()
        return [(r["id"], r["onderneming"]) for r in rijen]

    def bewaar_bevestigt(self, id, sleutels):
        self.db.execute("UPDATE leveringen SET bevestigt = %s WHERE id = %s", (sleutels, id))

    def bevestigingen(self):
        """Per bevestigende levering haar id, onderneming en de sleutels die haar identificatie bevestigt."""
        rijen = self.db.execute("""
            SELECT id, onderneming, bevestigt FROM leveringen WHERE cardinality(bevestigt) > 0 ORDER BY id
        """).fetchall()
        return [(r["id"], r["onderneming"], r["bevestigt"]) for r in rijen]

    def neem_register_op(self):
        """Leg van elke levering die alleen het register kent het verzoek en de identificatiebestanden vast, zoals na de
        beheeropdracht. De koppeling bij EODHD met haar ophaaltijd wijst haar aan. Alleen als bewijs: jaarcijfers, registraties
        en keuzes wijzigen niet. Een onleesbaar register is een fout; een ontbrekend bronbestand blijkt pas bij het lezen."""
        def koppelingen(bestanden):
            return {(b["sha256"], _moment(b["opgehaald_op"])) for b in bestanden if b["bron"] in KOPPELING}

        register = [v.item for v in self.cache.register(aanwezig=False)]
        self.db.execute("SELECT bron, opgehaald_op, sha256 FROM bestanden WHERE bron = ANY(%s)", (list(KOPPELING),))
        bekend = koppelingen(self._verwijzingen())
        for item in register:
            if koppelingen(item["bestanden"]) - bekend:
                self.neem_op({**bewijs(item), "bevestiging": item.get("bevestiging")})

    def met_koppeling(self):
        """Per levering met een koppeling bij EODHD haar id en of haar indeling al is beoordeeld."""
        return [(r["id"], r["beoordeeld"]) for r in self.db.execute("""
            SELECT id, indeling IS NOT NULL AS beoordeeld FROM leveringen l
            WHERE EXISTS (SELECT FROM bestanden WHERE levering = l.id AND bron = ANY(%s)) ORDER BY id
        """, (list(KOPPELING),)).fetchall()]

    def bewaar_indeling(self, id, indeling):
        self.db.execute("UPDATE leveringen SET indeling = %s WHERE id = %s", (Jsonb(indeling), id))

    def indelingen(self, nu={}):
        """Per aandeel in de lijst elke levering met een koppeling bij EODHD van zijn onderneming, met `id`, `opgehaald_op` van
        die koppeling, `indeling`, `eigen` (gevraagd voor het ISIN van dit aandeel) en `koppelt` (alleen zij verbindt dit
        aandeel met de onderneming). `nu` noemt per levering de indeling die nu in plaats van de bewaarde geldt. Ook een levering
        voor alleen identificatie telt, en een aandeel zonder registratie vindt haar op zijn ISIN. Een bevestigde sleutel verwijst door, ook als de overgang nog niet is vastgelegd.
        Alleen een bevestigde levering brengt een aandeel zonder registratie bij de andere leveringen van haar onderneming."""
        rijen, nieuwer = self._gekoppeld(nu)
        uit = {}
        for a in self.db.execute("""
            SELECT a.id, a.isin, r.onderneming FROM aandelen a LEFT JOIN registraties r ON r.aandeel = a.id
        """).fetchall():
            sleutels = {nieuwer.get(a["onderneming"], a["onderneming"])} | {
                r["onderneming"] for r in rijen if r["isin"] == a["isin"] and r["indeling"] and r["indeling"]["bevestigd"]}
            uit[a["id"]] = [{**r, "eigen": r["isin"] == a["isin"], "koppelt": a["onderneming"] is None and r["isin"] == a["isin"]
                             and bool(r["indeling"] and r["indeling"]["bevestigd"])}
                            for r in rijen if r["isin"] == a["isin"] or r["onderneming"] in sleutels]
        return uit

    def indelingen_van(self, isin, sleutels, nu={}):
        """Zoals `indelingen`, voor een ISIN en de bevestigde sleutels van zijn onderneming, ook vóór de registratie."""
        rijen, nieuwer = self._gekoppeld(nu)
        sleutels = {nieuwer.get(s, s) for s in sleutels}
        return [{**r, "eigen": r["isin"] == isin} for r in rijen if r["isin"] == isin or r["onderneming"] in sleutels]

    def _gekoppeld(self, nu):
        """Elke levering met een koppeling bij EODHD onder haar nieuwste sleutel, en per vervangen sleutel de nieuwere."""
        rijen = self.db.execute("""
            SELECT l.id, coalesce(o.opvolger, l.onderneming) AS onderneming, l.isin, l.bevestigt, l.indeling, b.opgehaald_op
            FROM leveringen l JOIN bestanden b ON b.levering = l.id AND b.bron = ANY(%s)
            LEFT JOIN ondernemingen o ON o.sleutel = l.onderneming ORDER BY l.id
        """, (list(KOPPELING),)).fetchall()
        nieuwer = {oud: r["onderneming"] for r in rijen for oud in r["bevestigt"] or ()}
        for r in rijen:
            r["onderneming"] = nieuwer.get(r["onderneming"], r["onderneming"])
            r["indeling"] = nu.get(r["id"], r["indeling"])
        return rijen, nieuwer

    def leg_overgang_vast(self, sleutel, voorgangers):
        """Laat elk aandeel van de bevestigde voorgangers `sleutel` volgen, zodat alle noteringen van de
        onderneming dezelfde gegevensbasis tonen. De aanroeper heeft de koppeling getoetst."""
        for oud in sorted(voorgangers):
            self.vergrendel(oud)
            self.db.execute("UPDATE ondernemingen SET opvolger = %s WHERE sleutel = %s", (sleutel, oud))
            self.db.execute("UPDATE registraties SET onderneming = %s WHERE onderneming = %s", (sleutel, oud))

    def voorgangers(self, sleutel):
        """De bevestigde vorige sleutels van de onderneming."""
        rijen = self.db.execute("SELECT sleutel FROM ondernemingen WHERE opvolger = %s ORDER BY 1", (sleutel,))
        return [r["sleutel"] for r in rijen]

    def bewaar_reeks(self, id, reeks, kern):
        self.db.execute("UPDATE leveringen SET reeks = %s, kern = %s WHERE id = %s", (Jsonb(reeks), Jsonb(kern), id))

    def reeks(self, id):
        return self.db.execute("SELECT reeks FROM leveringen WHERE id = %s", (id,)).fetchone()["reeks"]

    def reeksen(self, sleutel, *, kern=False):
        rijen = self.db.execute(f"""
            SELECT l.id, {_kolommen("reeks", kern)} FROM leveringen l LEFT JOIN ondernemingen o ON o.sleutel = l.onderneming
            WHERE (l.onderneming = %s OR o.opvolger = %s) AND l.volledig ORDER BY l.id
        """, (sleutel, sleutel)).fetchall()
        return {r["id"]: _deel(r, "reeks", kern) for r in rijen}

    def bewaar_uitkomst(self, levering, analyse, uitkomst, kern):
        self.db.execute("""
            INSERT INTO uitkomsten (levering, naam, uitkomst, kern) VALUES (%s, %s, %s, %s)
            ON CONFLICT (levering, naam) DO UPDATE SET uitkomst = excluded.uitkomst, kern = excluded.kern
        """, (levering, analyse, Jsonb(uitkomst), Jsonb(kern)))

    def uitkomst(self, levering, analyse, *, kern=False):
        return _deel(self.db.execute(f"""
            SELECT {_kolommen("uitkomst", kern)} FROM uitkomsten WHERE levering = %s AND naam = %s
        """, (levering, analyse)).fetchone(), "uitkomst", kern)

    def kies(self, sleutel, id):
        self.db.execute("UPDATE ondernemingen SET actueel = %s WHERE sleutel = %s", (id, sleutel))

    # ------------------------------------------------------------ opruimen

    def overzicht(self):
        """Elke levering met haar huidige onderneming, wat ernaar verwijst en wat de bewaarregels wegen."""
        return self.db.execute("""
            SELECT l.id, l.onderneming, coalesce(o.opvolger, l.onderneming) AS huidig, l.isin, l.code, l.volledig,
                   l.bevestiging, l.bevestigt,
                   coalesce((SELECT max(opgehaald_op) FROM bestanden WHERE levering = l.id), to_timestamp(0))
                       AS opgehaald_op,
                   (SELECT actueel FROM ondernemingen WHERE sleutel = coalesce(o.opvolger, l.onderneming)) = l.id
                       AS actueel,
                   EXISTS (SELECT FROM registraties WHERE identificatie = l.id) AS registratie,
                   EXISTS (SELECT FROM registraties WHERE onderneming = coalesce(o.opvolger, l.onderneming)) AS in_lijst
            FROM leveringen l LEFT JOIN ondernemingen o ON o.sleutel = l.onderneming ORDER BY l.id
        """).fetchall()

    def vergrendel_alles(self):
        self.db.execute("SELECT sleutel FROM ondernemingen ORDER BY sleutel FOR UPDATE").fetchall()

    def verwijder(self, ids):
        """Verwijder leveringen met hun jaarcijfers en analyses."""
        self.db.execute("UPDATE ondernemingen SET actueel = NULL WHERE actueel = ANY(%s)", (ids,))
        self.db.execute("DELETE FROM uitkomsten WHERE levering = ANY(%s)", (ids,))
        self.db.execute("DELETE FROM bestanden WHERE levering = ANY(%s)", (ids,))
        self.db.execute("DELETE FROM leveringen WHERE id = ANY(%s)", (ids,))

    def beperk_tot_bewijs(self, ids):
        """Houd van deze leveringen alleen het verzoek en de identificatiebestanden."""
        self.db.execute("UPDATE ondernemingen SET actueel = NULL WHERE actueel = ANY(%s)", (ids,))
        self.db.execute("DELETE FROM uitkomsten WHERE levering = ANY(%s)", (ids,))
        self.db.execute("DELETE FROM bestanden WHERE levering = ANY(%s) AND NOT bron = ANY(%s)",
                        (ids, list(IDENTIFICATIE)))
        self.db.execute("UPDATE leveringen SET volledig = false, reeks = NULL, kern = NULL WHERE id = ANY(%s)", (ids,))

    def bronbestanden(self):
        """De SHA-256 van elk bestand waarnaar de database verwijst."""
        return {r["sha256"] for r in self.db.execute("SELECT DISTINCT sha256 FROM bestanden")}


# Zolang een beurt loopt, geeft het werkproces vaker dan dit een teken van leven.
_STILTE = "interval '30 seconds'"
ONDERBROKEN = "De uitvoering viel weg. Wat al binnen was, blijft staan."


class Gesprekken:
    """De gesprekken van Duiding per beursnotering: per beurt de vraag, de modelinvoer, de gebruikte cijfers en het antwoord.

    Een `basis` is de vastgelegde uitkomst van de analyses met haar herkomst, eenmaal per inhoud en als letterlijke tekst
    met SHA-256. Zij staat los van leveringen, prijzen en broncache, zodat verversen en opruimen haar niet raken.
    Een beurt is `wacht`, `bezig`, `klaar`, `gestopt`, `mislukt` of `onderbroken`. Per gesprek is er één `wacht` of `bezig`.
    """

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
        with self.db.connection.transaction():
            self.db.execute("""
                CREATE TABLE IF NOT EXISTS gespreksbases (
                    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, sha256 text NOT NULL UNIQUE, inhoud text NOT NULL
                );
                CREATE TABLE IF NOT EXISTS gesprekken (
                    id uuid PRIMARY KEY, isin text NOT NULL, code text NOT NULL, onderwerp text NOT NULL, dienst text NOT NULL,
                    sessie text, sessie_verloren boolean NOT NULL DEFAULT false
                );
                CREATE TABLE IF NOT EXISTS beurten (
                    id uuid PRIMARY KEY, gesprek uuid NOT NULL REFERENCES gesprekken, nummer int NOT NULL,
                    poging_van uuid REFERENCES beurten, antwoord_op uuid REFERENCES beurten,
                    inhoud jsonb NOT NULL, schemaversie int NOT NULL, vraag text NOT NULL,
                    rol text NOT NULL, instructieversie text NOT NULL, kaarten jsonb NOT NULL,
                    basis bigint NOT NULL REFERENCES gespreksbases, periode int NOT NULL,
                    pakket text NOT NULL, modelinvoer text NOT NULL,
                    status text NOT NULL DEFAULT 'wacht', stoppen boolean NOT NULL DEFAULT false,
                    sessie text, model text, antwoord text NOT NULL DEFAULT '', tegenvraag jsonb, fout text,
                    gemaakt_op timestamptz NOT NULL DEFAULT now(), gewijzigd_op timestamptz NOT NULL DEFAULT now(),
                    UNIQUE (gesprek, nummer)
                );
                -- Per link die de specialist bij deze beurt kreeg het cijfer dat zij aanwijst. Leeg bij beurten van vóór de cijferverwijzingen.
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS verwijzingen jsonb;
                -- Waarop de specialist zocht en welke pagina's zij opende. Leeg bij beurten van vóór het raadplegen van bronnen.
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS raadpleging jsonb;
                -- Wat AIMM de dienst vroeg. Leeg bij beurten van vóór de keuze; een leeg model bij een denktijd is het standaardmodel, tot de
                -- beurt begint. `model` is alleen wat de dienst zelf meldde.
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS gevraagd_model text;
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS gevraagde_denktijd text;
                -- De laatst opgehaalde modellenlijst per dienst, of waarom die er niet is.
                CREATE TABLE IF NOT EXISTS modellenlijsten (dienst text PRIMARY KEY, modellen jsonb, fout text);
                -- De vragen die de specialist na haar antwoord voorstelt en hoeveel van het geheugen van het gesprek de laatste stap gebruikte.
                -- Leeg als de dienst ze niet gaf, zoals bij elke beurt van vóór de vernieuwde dialoog.
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS vervolg jsonb;
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS context jsonb;
                -- Wat de specialist het laatst over haar onderzoek meldde. Geen deel van het antwoord; leeg als de dienst dat niet apart geeft.
                ALTER TABLE beurten ADD COLUMN IF NOT EXISTS mededeling text;
                -- De laatst gemelde stand van het abonnement per dienst: per duur van een limiet het gebruik, het herstartmoment en het meetmoment.
                CREATE TABLE IF NOT EXISTS dienstverbruik (dienst text PRIMARY KEY, limieten jsonb NOT NULL);
                CREATE UNIQUE INDEX IF NOT EXISTS een_actieve_beurt ON beurten (gesprek) WHERE status IN ('wacht', 'bezig');
            """)

    # ------------------------------------------------------------ de gebruikte cijfers

    def bewaar_basis(self, inhoud: str):
        """Dezelfde inhoud herstelt ook een beschadigde kopie: het controlegetal bewijst dat zij gelijk is."""
        self.db.execute("""
            INSERT INTO gespreksbases (sha256, inhoud) VALUES (%s, %s) ON CONFLICT (sha256) DO UPDATE SET inhoud = EXCLUDED.inhoud
        """, (sha256(inhoud.encode()).hexdigest(), inhoud))

    def zoek_basis(self, digest):
        rij = self.db.execute("SELECT id FROM gespreksbases WHERE sha256 = %s", (digest,)).fetchone()
        return rij and rij["id"]

    def basis(self, id):
        """De vastgelegde tekst, gecontroleerd. None als zij niet bestaat, ValueError als zij is beschadigd."""
        rij = self.db.execute("SELECT sha256, inhoud FROM gespreksbases WHERE id = %s", (id,)).fetchone()
        if rij and sha256(rij["inhoud"].encode()).hexdigest() != rij["sha256"]:
            raise ValueError("De vastgelegde cijfers zijn beschadigd: de inhoud past niet meer bij haar controlegetal.")
        return rij["inhoud"] if rij else None

    # ------------------------------------------------------------ gesprekken en beurten

    def onderbreek(self, alles=False):
        """Markeer beurten waarvan de uitvoering wegviel: na te lange stilte, of `alles` als het werkproces opnieuw begint."""
        self.db.execute(f"""
            UPDATE beurten SET status = 'onderbroken', fout = %s, gewijzigd_op = now()
            WHERE status = 'bezig' AND (%s OR gewijzigd_op < now() - {_STILTE})
        """, (ONDERBROKEN, alles))

    def lijst(self, isin, code):
        """De gesprekken van de notering, het laatst gebruikte eerst, met hun eerste vraag en de stand van de laatste beurt."""
        return self.db.execute("""
            SELECT g.id, g.onderwerp, eerste.vraag, laatste.gewijzigd_op AS activiteit, laatste.status,
                   laatste.status = 'klaar' AND laatste.tegenvraag IS NOT NULL AS wacht_op_jou
            FROM gesprekken g
            JOIN LATERAL (SELECT vraag FROM beurten WHERE gesprek = g.id ORDER BY nummer LIMIT 1) eerste ON true
            JOIN LATERAL (SELECT * FROM beurten WHERE gesprek = g.id ORDER BY nummer DESC LIMIT 1) laatste ON true
            WHERE g.isin = %s AND g.code = %s ORDER BY activiteit DESC
        """, (isin, code)).fetchall()

    def gesprek(self, id, *, vergrendel=False):
        slot = " FOR UPDATE" if vergrendel else ""
        return self.db.execute("SELECT * FROM gesprekken WHERE id = %s" + slot, (id,)).fetchone()

    def begin(self, id, isin, code, onderwerp, dienst):
        """Leg het gesprek vast als het nog niet bestaat."""
        self.db.execute("""
            INSERT INTO gesprekken (id, isin, code, onderwerp, dienst) VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING
        """, (id, isin, code, onderwerp, dienst))

    def beurten(self, gesprek):
        """De beurten op volgorde. `basiskenmerk` wijst precies de vastgelegde cijfers aan waarop een beurt rust."""
        return self.db.execute("""
            SELECT b.*, g.sha256 AS basiskenmerk FROM beurten b JOIN gespreksbases g ON g.id = b.basis WHERE b.gesprek = %s ORDER BY b.nummer
        """, (gesprek,)).fetchall()

    def voeg_toe(self, **velden):
        """Een nieuwe beurt in de wachtrij. De aanroeper houdt het gesprek vergrendeld."""
        waarden = {k: Jsonb(v) if v is not None and k in ("inhoud", "kaarten", "verwijzingen") else v for k, v in velden.items()}
        self.db.execute(f"INSERT INTO beurten ({', '.join(waarden)}) VALUES ({', '.join(['%s'] * len(waarden))})", tuple(waarden.values()))

    def vraag_stop(self, id):
        """Een wachtende beurt stopt meteen, een lopende zodra het werkproces dit leest."""
        self.db.execute("""
            UPDATE beurten SET stoppen = true, gewijzigd_op = CASE status WHEN 'wacht' THEN now() ELSE gewijzigd_op END,
                               status = CASE status WHEN 'wacht' THEN 'gestopt' ELSE status END
            WHERE id = %s AND status IN ('wacht', 'bezig')
        """, (id,))

    def voortgang(self, id, vanaf):
        """De stand van de beurt, haar antwoord na teken `vanaf`, de laatste mededeling en wat zij raadpleegde."""
        return self.db.execute("""
            SELECT status, length(antwoord) AS lengte, substr(antwoord, %s + 1) AS tekst, mededeling, raadpleging FROM beurten WHERE id = %s
        """, (vanaf, id)).fetchone()

    def modellen(self, dienst):
        """De modellenlijst van de dienst met een eventuele fout, of None als zij nog nooit is gevraagd."""
        return self.db.execute("SELECT modellen, fout FROM modellenlijsten WHERE dienst = %s", (dienst,)).fetchone()

    def verbruik(self, dienst):
        """De laatst gemelde limieten van de dienst per duur, of None als zij nog nooit iets meldde."""
        rij = self.db.execute("SELECT limieten FROM dienstverbruik WHERE dienst = %s", (dienst,)).fetchone()
        return rij and rij["limieten"]

    # ------------------------------------------------------------ uitvoering door het werkproces

    def neem_volgende(self):
        """De oudste wachtende beurt met de dienst en de sessie van haar gesprek, nu `bezig`, of None."""
        return self.db.execute("""
            UPDATE beurten b SET status = 'bezig', gewijzigd_op = now() FROM gesprekken g
            WHERE g.id = b.gesprek AND b.id = (SELECT id FROM beurten WHERE status = 'wacht' ORDER BY gemaakt_op LIMIT 1 FOR UPDATE SKIP LOCKED)
            RETURNING b.id, b.gesprek, b.modelinvoer, b.gevraagd_model, b.gevraagde_denktijd, g.dienst, g.sessie
        """).fetchone()

    def koppel_sessie(self, beurt, sessie, gevraagd_model, gevraagde_denktijd):
        """De sessie van de beurt en wat er werkelijk aan de dienst is gevraagd."""
        self.db.execute("""
            WITH b AS (UPDATE beurten SET sessie = %s, gevraagd_model = %s, gevraagde_denktijd = %s WHERE id = %s RETURNING gesprek)
            UPDATE gesprekken SET sessie = %s FROM b WHERE id = b.gesprek
        """, (sessie, gevraagd_model, gevraagde_denktijd, beurt, sessie))

    def leg_model_vast(self, beurt, model):
        """Het model dat volgens de dienst zelf antwoordt."""
        self.db.execute("UPDATE beurten SET model = %s WHERE id = %s", (model, beurt))

    def bewaar_modellen(self, dienst, modellen, fout):
        self.db.execute("""
            INSERT INTO modellenlijsten (dienst, modellen, fout) VALUES (%s, %s, %s)
            ON CONFLICT (dienst) DO UPDATE SET modellen = EXCLUDED.modellen, fout = EXCLUDED.fout
        """, (dienst, modellen and Jsonb(modellen), fout))

    def bewaar_verbruik(self, dienst, limieten):
        """Een limiet die de dienst nu niet noemt, houdt haar vorige melding met het tijdstip daarvan."""
        if limieten:
            self.db.execute("""
                INSERT INTO dienstverbruik (dienst, limieten) VALUES (%s, %s)
                ON CONFLICT (dienst) DO UPDATE SET limieten = dienstverbruik.limieten || EXCLUDED.limieten
            """, (dienst, Jsonb(limieten)))

    def vul_aan(self, beurt, tekst):
        """Voeg tekst toe als teken van leven. False als de beurt moet stoppen of niet meer van het werkproces is."""
        rij = self.db.execute("""
            UPDATE beurten SET antwoord = antwoord || %s, gewijzigd_op = now() WHERE id = %s AND status = 'bezig' RETURNING stoppen
        """, (tekst, beurt)).fetchone()
        return rij is not None and not rij["stoppen"]

    def leg_raadpleging_vast(self, beurt, raadpleging):
        """Alles wat de specialist tot nu toe zocht en opende, zodat het ook bij een afgebroken beurt blijft staan."""
        self.db.execute("UPDATE beurten SET raadpleging = %s WHERE id = %s AND status = 'bezig'", (Jsonb(raadpleging), beurt))

    def leg_mededeling_vast(self, beurt, mededeling):
        """De nieuwste mededeling vervangt de vorige."""
        self.db.execute("UPDATE beurten SET mededeling = %s WHERE id = %s AND status = 'bezig'", (mededeling, beurt))

    def rond_af(self, beurt, status, *, fout=None, tegenvraag=None, sessie_verloren=False, vervolg=None, context=None):
        self.db.execute("""
            WITH b AS (UPDATE beurten SET status = %s, fout = %s, tegenvraag = %s, vervolg = %s, context = %s, gewijzigd_op = now()
                       WHERE id = %s AND status = 'bezig' RETURNING gesprek)
            UPDATE gesprekken SET sessie_verloren = sessie_verloren OR %s FROM b WHERE id = b.gesprek
        """, (status, fout, tegenvraag and Jsonb(tegenvraag), vervolg and Jsonb(vervolg), context and Jsonb(context), beurt, sessie_verloren))
