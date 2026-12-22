"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

import fcntl
import json
import mmap
import os
import stat
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

try:
    from psycopg import Connection
    from psycopg.rows import dict_row
    from psycopg.types.json import Jsonb
except ModuleNotFoundError:
    # De broncache heeft alleen de standaardbibliotheek nodig; de beheeropdracht draait zo op de host.
    Connection = dict_row = Jsonb = None

from .brondata import Bronbestand, Levering
from .noteringen import Notering


BRONNEN = Path("/app/bronnen")
# Alleen in de testomgeving van een worktree koppelt Compose hier de gedeelde broncache, alleen-lezen.
BRONCACHE = Path("/broncache")


def _pad(digest, basis=None):
    if not isinstance(digest, str) or len(digest) != 64 or not all(c in "0123456789abcdef" for c in digest):
        raise ValueError("Ongeldige bronverwijzing.")
    return (basis or BRONNEN) / digest[:2] / digest


@contextmanager
def _schrijfbaar(map_):
    """Hef de schrijfbeveiliging van een eigen map op voor één schrijfactie en herstel haar daarna."""
    modus = stat.S_IMODE(map_.stat().st_mode)
    if modus & stat.S_IWUSR:
        yield
        return
    os.chmod(map_, modus | stat.S_IWUSR)
    try:
        yield
    finally:
        os.chmod(map_, modus)


def _synchroniseer(map_):
    fd = os.open(map_, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _schrijf(doel, inhoud, *, overschrijf):
    """Maak een volledig, alleen-lezen bestand zichtbaar; zonder `overschrijf` alleen onder een nieuwe naam."""
    tmp = NamedTemporaryFile(dir=doel.parent, prefix=".", delete=False)
    try:
        with tmp:
            tmp.write(inhoud)
            tmp.flush()
            os.fchmod(tmp.fileno(), 0o400)
            os.fsync(tmp.fileno())
        if overschrijf:
            os.replace(tmp.name, doel)
        else:
            os.link(tmp.name, doel)
        _synchroniseer(doel.parent)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _bewaar(inhoud, basis=None, modus=0o644):
    digest = sha256(inhoud).hexdigest()
    pad = _pad(digest, basis)
    # Een bestaand bestand wordt nooit geopend of gewijzigd; gelijke inhoud wordt hergebruikt.
    if not pad.exists():
        if not pad.parent.is_dir():
            with _schrijfbaar(pad.parent.parent):
                pad.parent.mkdir(exist_ok=True)
        # Alleen complete bestanden zijn zichtbaar, ook bij gelijktijdige leveringen.
        with _schrijfbaar(pad.parent), NamedTemporaryFile(dir=pad.parent, prefix=".") as tmp:
            tmp.write(inhoud)
            tmp.flush()
            os.fchmod(tmp.fileno(), modus)
            os.fsync(tmp.fileno())
            try:
                os.link(tmp.name, pad)
            except FileExistsError:
                pass
            _synchroniseer(pad.parent)
    return digest


def _lees(rij, basis=None):
    digest = rij["sha256"]
    with _pad(digest, basis).open("rb") as bron:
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


def _verplaats_bronnen(db, tabel):
    if not db.execute("""
        SELECT 1 FROM pg_attribute WHERE attrelid = %s::regclass
        AND attname = 'inhoud' AND NOT attisdropped
    """, (tabel,)).fetchone():
        return
    db.execute(f"LOCK TABLE {tabel} IN ACCESS EXCLUSIVE MODE")
    # Eén bestand tegelijk. Pas na controle vervalt de oude inhoud bij commit.
    with db.connection.cursor(name="bronmigratie", binary=True) as cursor:
        cursor.itersize = 1
        cursor.execute(f"SELECT inhoud FROM {tabel}")
        for (inhoud,) in cursor:
            if _pad(_bewaar(inhoud)).read_bytes() != inhoud:
                raise ValueError("Bronbestand wijkt af tijdens migratie.")
    db.execute(f"ALTER TABLE {tabel} ALTER COLUMN inhoud TYPE text USING encode(sha256(inhoud), 'hex')")
    db.execute(f"ALTER TABLE {tabel} RENAME COLUMN inhoud TO sha256")


class Ontbreekt(LookupError):
    """De gevraagde selectie of een bestand daarvan is niet in de broncache aanwezig."""


@dataclass(frozen=True)
class Vermelding:
    """Een levering zoals een gepubliceerde lijst van een broncache haar noemt."""
    cache: "Broncache"
    lijst: str
    item: dict

    @property
    def kenmerk(self):
        return f"{self.lijst} #{self.item['id']}"


class Broncache:
    """De gedeelde broncache voor alle aandelen, zonder database.

    Een lijst `selecties/<naam>.json` noemt de leveringen met hun oorspronkelijke verzoek,
    ophaaltijden en bestanden. Elk bestand staat eenmaal onder `bronnen/<eerste twee tekens>/<SHA-256>`.
    `selecties/<naam>.sha256` bevat de controles van de lijst en haar bestanden, in de opmaak van
    sha256sum. Lezen kan altijd; alleen de beheeropdracht schrijft. Een gepubliceerde lijst wijzigt nooit.
    """

    def __init__(self, map_):
        self.map = Path(map_)

    def _lijstpad(self, naam, soort=".json"):
        if not isinstance(naam, str) or not naam or "/" in naam or naam.startswith("."):
            raise ValueError(f"Ongeldige lijstnaam: {naam!r}")
        return self.map / "selecties" / f"{naam}{soort}"

    def selectie(self, naam, verwacht):
        """De leveringen van de selectie, na controle van haar SHA-256 en de aanwezigheid van elk bestand.

        Ontbreekt bij een afwezige lijst of afwezig bestand, ValueError bij een afwijkende lijst.
        Het `id` van een levering identificeert haar alleen binnen deze lijst.
        """
        pad = self.map / "selecties" / f"{naam}.json"
        if "/" in naam or not pad.is_file():
            raise Ontbreekt(f"Selectie {naam} ontbreekt.")
        inhoud = pad.read_bytes()
        if sha256(inhoud).hexdigest() != verwacht:
            raise ValueError(f"Selectie {naam} wijkt af van de afgesproken SHA-256.")
        try:
            leveringen = json.loads(inhoud)["leveringen"]
        except (KeyError, TypeError, ValueError) as fout:
            raise ValueError(f"Selectie {naam} is ongeldig: {fout!r}") from fout
        return self._controleer(naam, leveringen)

    def _controleer(self, naam, leveringen):
        """Volledigheid, ophaaltijden, verwijzingen en aanwezigheid van elk bestand van de leveringen."""
        try:
            for levering in leveringen:
                if not (levering["volledig"] and isinstance(levering["onderneming"], str)
                        and levering["bestanden"]):
                    raise ValueError(f"Levering {levering['id']} is niet volledig.")
                bronnen = [b["bron"] for b in levering["bestanden"]]
                if len(set(bronnen)) != len(bronnen):
                    raise ValueError(f"Levering {levering['id']} noemt een bron dubbel.")
                for b in levering["bestanden"]:
                    datetime.fromisoformat(b["opgehaald_op"])
                    _pad(b["sha256"], self.map / "bronnen")
        except (KeyError, TypeError, ValueError) as fout:
            raise ValueError(f"Selectie {naam} is ongeldig: {fout!r}") from fout
        if len({levering["id"] for levering in leveringen}) != len(leveringen):
            raise ValueError(f"Selectie {naam} noemt een levering dubbel.")
        afwezig = sorted({f"levering {levering['id']} · {b['bron']}" for levering in leveringen
                          for b in levering["bestanden"]
                          if not _pad(b["sha256"], self.map / "bronnen").is_file()})
        if afwezig:
            raise Ontbreekt(f"{len(afwezig)} bestanden van selectie {naam} ontbreken: " + "; ".join(afwezig))
        return leveringen

    def levering(self, levering):
        """De levering uit de selectie met alle bestanden, elk bij het lezen gecontroleerd."""
        basis = self.map / "bronnen"
        bestanden = {}
        for b in levering["bestanden"]:
            try:
                bestanden[b["bron"]] = _lees({**b, "opgehaald_op": datetime.fromisoformat(b["opgehaald_op"])},
                                             basis)
            except ValueError as fout:
                raise ValueError(f"{fout} Levering {levering['id']} · {b['bron']}") from fout
        return Levering(levering["onderneming"], levering["isin"], levering["code"], bestanden)

    # ------------------------------------------------------------ zoeken over alle lijsten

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

    def _lijsten(self, behalve=None):
        """Elke gepubliceerde lijst, gecontroleerd tegen haar controlebestand."""
        map_ = self.map / "selecties"
        if not map_.is_dir():
            raise Ontbreekt(f"De broncache {self.map} heeft geen selecties.")
        for pad in sorted(map_.glob("*.json")):
            naam = pad.name.removesuffix(".json")
            if naam != behalve and not naam.startswith("."):
                yield naam, self.selectie(naam, self._controlegetal(naam))

    def _vermeldingen(self, lijst, verwacht, lokaal):
        """Eerst de gekozen lijst, dan de andere lijsten van de cache, dan een lokaal meegegeven cache."""
        vermeldingen = [Vermelding(self, lijst, item) for item in self.selectie(lijst, verwacht)]
        for cache, behalve in ((self, lijst), (lokaal, None)):
            if cache is not None:
                vermeldingen += [Vermelding(cache, naam, item) for naam, items in cache._lijsten(behalve)
                                 for item in items]
        return vermeldingen

    def _eerste(self, vermeldingen, lijst, onderneming, verzoek=None):
        """De levering van de onderneming uit de gekozen lijst; anders bij voorkeur hetzelfde verzoek."""
        kandidaten = [v for v in vermeldingen if v.item["onderneming"] == onderneming]
        return min(kandidaten, default=None, key=lambda v: (
            (v.cache, v.lijst) != (self, lijst), (v.item["isin"], v.item["code"]) != verzoek))

    @staticmethod
    def _ondernemingen(vermeldingen, overgang=None):
        """Eén regel voor `beschikbaar` en `voorgangers`: per ISIN de bewaarde sleutels en de
        onderneming(en) waartoe ze nu behoren.

        Een vastgelegde `vervangt` verwijst een sleutel door naar de sleutel van die levering, bij
        elke notering. Een geïsoleerde `ISIN:`-sleutel wijkt voor een bevestigde onderneming bij
        hetzelfde ISIN; dat is een impliciete overgang. Meer dan één onderneming is tegenstrijdig.
        `overgang` voegt een zojuist bevestigde, nog niet gepubliceerde overgang toe (oud → nieuw).
        """
        opvolgers, per_isin = {oud: {nieuw} for oud, nieuw in (overgang or {}).items()}, {}
        for v in vermeldingen:
            per_isin.setdefault(v.item["isin"], set()).add(v.item["onderneming"])
            for oud in v.item.get("vervangt", ()):
                opvolgers.setdefault(oud, set()).add(v.item["onderneming"])

        def huidig(sleutels):
            for _ in range(len(opvolgers)):  # begrensd, ook bij een kringverwijzing
                sleutels = {n for s in sleutels for n in opvolgers.get(s, {s})}
            return sleutels

        uitkomst = {}
        for isin, sleutels in per_isin.items():
            nu = huidig(sleutels)
            uitkomst[isin] = sleutels, {s for s in nu if not s.startswith("ISIN:")} or nu
        return uitkomst, huidig

    def beschikbaar(self, isin, code, lijst, verwacht, lokaal=None):
        """De registratie van het verzoek en een bruikbare levering van die onderneming, of None.

        De koppeling volgt `_ondernemingen`. Oudere lijsten blijven ongewijzigd bestaan. Noemen de
        lijsten bij dit ISIN verschillende ondernemingen, dan is de koppeling tegenstrijdig
        (ValueError), ook als de gekozen lijst er één noemt. Een onleesbare of beschadigde lijst, of
        een beschadigd bestand van de gekozen levering, geeft Ontbreekt, OSError of ValueError.
        Zonder registratie ontbreekt een levering bevestigd.
        """
        vermeldingen = self._vermeldingen(lijst, verwacht, lokaal)
        _, sleutels = self._ondernemingen(vermeldingen)[0].get(isin, (set(), set()))
        if len(sleutels) > 1:
            raise ValueError(f"De leveringen voor {isin} noemen verschillende ondernemingen: "
                             f"{', '.join(sorted(sleutels))}.")
        registratie = next(iter(sleutels), None)
        return registratie, registratie and self._gecontroleerd(
            self._eerste(vermeldingen, lijst, registratie, (isin, code)))

    def voorgangers(self, onderneming, lijst, verwacht, lokaal=None, bevestigd=()):
        """Alle vorige sleutels van de onderneming volgens dezelfde regel als `beschikbaar`, bij welke
        notering ook, zodat een nieuwe lijst de koppeling zelf vastlegt; voor `publiceer`.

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

    def onderneming(self, sleutel, bevestigd, lijst, verwacht, lokaal=None):
        """De bestaande onderneming van een zojuist geïdentificeerde sleutel volgens dezelfde regel
        als `beschikbaar`, met de door de opvraag bevestigde sleutels erbij, of de sleutel zelf.

        Leiden ze naar meer dan één onderneming, dan is de koppeling tegenstrijdig (ValueError).
        """
        _, huidig = self._ondernemingen(self._vermeldingen(lijst, verwacht, lokaal),
                                        {s: sleutel for s in bevestigd if s != sleutel})
        nu = huidig({sleutel, *bevestigd})
        nu = {s for s in nu if not s.startswith("ISIN:")} or nu
        if len(nu) > 1:
            raise ValueError(f"De sleutels {', '.join(sorted({sleutel, *bevestigd}))} horen volgens de "
                             f"broncache bij verschillende ondernemingen: {', '.join(sorted(nu))}.")
        return nu.pop()

    def van(self, onderneming, lijst, verwacht, lokaal=None):
        """Een bruikbare levering van de onderneming, ook van een andere notering, of None."""
        return self._gecontroleerd(self._eerste(self._vermeldingen(lijst, verwacht, lokaal), lijst, onderneming))

    @staticmethod
    def _gecontroleerd(vermelding):
        """De gekozen levering pas na controle van elk bestand bij het lezen; een beschadiging stopt hier."""
        if vermelding is not None:
            try:
                vermelding.cache.levering(vermelding.item)
            except ValueError as fout:
                raise ValueError(f"{fout} ({vermelding.kenmerk}).") from fout
        return vermelding

    # ------------------------------------------------------------ aanvullen en publiceren

    def bewaar_bestand(self, naam, bestand):
        """Leg één bronbestand vast. Pas een gecontroleerde lijst maakt het deel van een levering."""
        (self.map / "bronnen").mkdir(parents=True, exist_ok=True)
        return {"bron": naam, "opgehaald_op": bestand.opgehaald_op.isoformat(),
                "sha256": _bewaar(bestand.buffer, self.map / "bronnen", 0o400)}

    def verwijs(self, levering):
        """Leg de bestanden van een levering uit deze cache vast in de lokale opslag als verwijzing, zonder kopie.

        Een bestand dat er al staat, blijft ongewijzigd; bij het lezen telt alleen de SHA-256. Geeft per bestand
        bron, ophaaltijd en SHA-256, voor `Jaarcijfers.bewaar_levering`.
        """
        for b in levering["bestanden"]:
            pad = _pad(b["sha256"])
            if os.path.lexists(pad):
                continue
            if not pad.parent.is_dir():
                with _schrijfbaar(pad.parent.parent):
                    pad.parent.mkdir(exist_ok=True)
            with _schrijfbaar(pad.parent):
                try:
                    os.symlink(_pad(b["sha256"], self.map / "bronnen"), pad)
                except FileExistsError:
                    pass
        return [(b["bron"], datetime.fromisoformat(b["opgehaald_op"]), b["sha256"]) for b in levering["bestanden"]]

    def neem_over(self, vermelding):
        """De bestanden van een levering uit een andere cache, met hun oorspronkelijke ophaaltijden."""
        if vermelding.cache.map == self.map:
            return vermelding.item["bestanden"]
        levering = vermelding.cache.levering(vermelding.item)
        (self.map / "bronnen").mkdir(parents=True, exist_ok=True)
        for b in vermelding.item["bestanden"]:
            if _bewaar(levering.bestanden[b["bron"]].buffer, self.map / "bronnen", 0o400) != b["sha256"]:
                raise ValueError(f"Bronbestand wijkt af tijdens overname. {vermelding.kenmerk} · {b['bron']}")
        return vermelding.item["bestanden"]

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
        self._controleer(naam, leveringen)
        self.levering(nieuw)  # elk bestand gelezen en tegen zijn SHA-256 gecontroleerd
        inhoud = json.dumps({"project": "AIMM", "basis": lijst, "basis_sha256": verwacht,
                             "gemaakt_op": datetime.now(timezone.utc).isoformat(), "leveringen": leveringen},
                            ensure_ascii=False, indent=2).encode() + b"\n"
        digest = sha256(inhoud).hexdigest()
        bestanden = sorted({b["sha256"] for item in leveringen for b in item["bestanden"]})
        regels = [f"{digest}  selecties/{naam}.json"] + [f"{d}  bronnen/{d[:2]}/{d}" for d in bestanden]
        pad.parent.mkdir(exist_ok=True)
        # Tijdelijk werk blijft verborgen. De lijst wordt als laatste zichtbaar, en alleen als nieuwe naam.
        # Het slot houdt de naamcontrole en beide stappen samen; het vervalt vanzelf met het proces.
        with _schrijfbaar(pad.parent), open(pad.parent / ".publiceren", "a") as slot:
            fcntl.flock(slot, fcntl.LOCK_EX)
            if pad.exists():
                raise ValueError(f"Selectie {naam} bestaat al; een lijst wordt nooit overschreven.")
            _schrijf(controles, ("\n".join(regels) + "\n").encode(), overschrijf=True)
            _schrijf(pad, inhoud, overschrijf=False)
        return digest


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

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS verdienkracht (
                aandeel bigint REFERENCES aandelen(id) ON DELETE CASCADE,
                code text,
                opgehaald_op timestamptz NOT NULL,
                reeks jsonb,
                uitkomst jsonb,
                PRIMARY KEY (aandeel, code)
            )
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS bronbestanden (
                aandeel bigint, code text, bron text,
                opgehaald_op timestamptz NOT NULL,
                inhoud bytea NOT NULL,
                PRIMARY KEY (aandeel, code, bron),
                FOREIGN KEY (aandeel, code) REFERENCES verdienkracht ON DELETE CASCADE
            )
        """)
        # Eénmalige overgang van de oude kolommen, binnen dezelfde transactie.
        self.db.execute("""
            DO $$
            BEGIN
                IF EXISTS (SELECT FROM pg_attribute WHERE attrelid = 'verdienkracht'::regclass
                           AND attname = 'levering' AND NOT attisdropped) THEN
                    INSERT INTO bronbestanden
                        SELECT aandeel, code, 'EODHD', opgehaald_op, levering FROM verdienkracht;
                    ALTER TABLE verdienkracht ADD COLUMN IF NOT EXISTS sec bytea,
                                              ADD COLUMN IF NOT EXISTS sec_op timestamptz;
                    INSERT INTO bronbestanden
                        SELECT aandeel, code, 'SEC', sec_op, sec FROM verdienkracht WHERE sec IS NOT NULL;
                    ALTER TABLE verdienkracht DROP COLUMN levering, DROP COLUMN sec, DROP COLUMN sec_op;
                END IF;
            END $$;
            CREATE TABLE IF NOT EXISTS leveringen (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                onderneming text NOT NULL, isin text, code text, volledig boolean NOT NULL, reeks jsonb
            );
            CREATE TABLE IF NOT EXISTS bestanden (
                levering bigint REFERENCES leveringen, bron text,
                opgehaald_op timestamptz NOT NULL, sha256 text NOT NULL,
                PRIMARY KEY (levering, bron)
            );
            CREATE TABLE IF NOT EXISTS ondernemingen (
                sleutel text PRIMARY KEY, actueel bigint REFERENCES leveringen
            );
            CREATE TABLE IF NOT EXISTS registraties (
                aandeel bigint PRIMARY KEY REFERENCES aandelen ON DELETE CASCADE,
                onderneming text NOT NULL REFERENCES ondernemingen,
                identificatie bigint REFERENCES leveringen
            );
        """)

        # Het verzoek bij de levering, en de uitkomst per reeks en per analyse.
        self.db.execute("""
            ALTER TABLE leveringen ADD COLUMN IF NOT EXISTS isin text,
                                   ADD COLUMN IF NOT EXISTS code text,
                                   ADD COLUMN IF NOT EXISTS volledig boolean;
            CREATE TABLE IF NOT EXISTS uitkomsten (
                levering bigint REFERENCES leveringen, naam text, uitkomst jsonb NOT NULL,
                PRIMARY KEY (levering, naam)
            );
            DO $$
            BEGIN
                IF EXISTS (SELECT FROM pg_attribute WHERE attrelid = 'leveringen'::regclass
                           AND attname = 'uitkomst' AND NOT attisdropped) THEN
                    INSERT INTO uitkomsten
                        SELECT id, 'verdienkracht', uitkomst FROM leveringen WHERE uitkomst IS NOT NULL;
                    -- Alleen een levering voor identificatie bleef tot nu toe zonder reeks.
                    -- Het verzoek van oudere leveringen is niet vastgelegd en blijft open.
                    UPDATE leveringen SET volledig = reeks IS NOT NULL;
                    ALTER TABLE leveringen DROP COLUMN uitkomst, ALTER COLUMN volledig SET NOT NULL;
                END IF;
            END $$;
        """)

        # Een bevestigde overgang: de sleutel duidt dezelfde onderneming aan als haar opvolger.
        self.db.execute("""
            ALTER TABLE ondernemingen ADD COLUMN IF NOT EXISTS opvolger text REFERENCES ondernemingen,
                                      ADD COLUMN IF NOT EXISTS bevestiging bigint REFERENCES leveringen
        """)

        _verplaats_bronnen(self.db, "bronbestanden")
        _verplaats_bronnen(self.db, "bestanden")

    def lijst(self):
        return self.db.execute("SELECT * FROM aandelen ORDER BY id").fetchall()

    def lees(self, id: int, *, vergrendel=False):
        slot = " FOR UPDATE" if vergrendel else ""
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


# De sleutel en elke sleutel die via vastgelegde overgangen naar haar leidt.
_KETEN = """
    WITH RECURSIVE keten(sleutel) AS (
        SELECT %s::text
        UNION SELECT o.sleutel FROM ondernemingen o JOIN keten k ON o.opvolger = k.sleutel
    )
"""


class Jaarcijfers:
    """Levering, reeks, uitkomst per analyse en keuze, elk afzonderlijk bewaard.

    De actuele levering blijft onafhankelijk van de aandelenlijst bestaan. Na een bevestigde overgang
    (`leg_overgang_vast`) horen de leveringen van de vorige sleutel bij de gegevensbasis van haar opvolger.
    """

    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def oude_leveringen(self):
        rijen = self.db.execute("""
            SELECT DISTINCT a.id, a.isin, b.code FROM bronbestanden b
            JOIN aandelen a ON a.id = b.aandeel
            LEFT JOIN registraties r ON r.aandeel = a.id
            WHERE r.aandeel IS NULL ORDER BY a.id, b.code
        """)
        oud = {}
        for r in rijen:
            oud.setdefault((r["id"], r["isin"]), []).append(r["code"])
        return oud

    def oude_levering(self, aandeel, code):
        self.db.execute("""
            SELECT bron, opgehaald_op, sha256 FROM bronbestanden
            WHERE aandeel = %s AND code = %s
        """, (aandeel, code))
        return {r["bron"]: _lees(r) for r in self.db}

    def neem_over(self, sleutel, aandeel, code, isin):
        levering = self.nieuwe_levering(sleutel, isin, code)
        self.db.execute("""
            INSERT INTO bestanden SELECT %s, bron, opgehaald_op, sha256 FROM bronbestanden
            WHERE aandeel = %s AND code = %s
        """, (levering, aandeel, code))
        return levering

    def onderneming(self, aandeel):
        rij = self.db.execute("SELECT onderneming FROM registraties WHERE aandeel = %s",
                              (aandeel,)).fetchone()
        return rij["onderneming"] if rij else None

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

    def nieuwe_levering(self, sleutel, isin, code, volledig=True):
        return self.db.execute("""
            INSERT INTO leveringen (onderneming, isin, code, volledig) VALUES (%s, %s, %s, %s) RETURNING id
        """, (sleutel, isin, code, volledig)).fetchone()["id"]

    @staticmethod
    def bewaar_bestand(naam, bestand):
        """Leg de inhoud vast zonder een gedeeltelijke levering zichtbaar te maken."""
        return naam, bestand.opgehaald_op, _bewaar(bestand.buffer)

    def bewaar_levering(self, sleutel, isin, code, bestanden, *, volledig=True, bijlagen=()):
        """`bijlagen` noemt al vastgelegde bestanden als (bron, ophaaltijd, SHA-256)."""
        levering = self.nieuwe_levering(sleutel, isin, code, volledig)
        bronnen = [self.bewaar_bestand(naam, b) for naam, b in bestanden.items()]
        bronnen.extend(bijlagen)
        self.db.executemany("INSERT INTO bestanden VALUES (%s,%s,%s,%s)",
                            [(levering, *bron) for bron in bronnen])
        return levering

    def leveringen(self, sleutel):
        """De volledige leveringen van de onderneming, ook onder een vorige sleutel. Een levering voor
        identificatie telt niet mee."""
        rijen = self.db.execute(_KETEN + """
            SELECT id FROM leveringen WHERE onderneming IN (SELECT sleutel FROM keten) AND volledig ORDER BY id
        """, (sleutel,)).fetchall()
        return [r["id"] for r in rijen]

    def levering(self, id, bronnen=None):
        """De levering met haar bestanden, elk bij het lezen gecontroleerd; met `bronnen` alleen die bestanden."""
        rij = self.db.execute("SELECT onderneming, isin, code FROM leveringen WHERE id = %s", (id,)).fetchone()
        self.db.execute("SELECT * FROM bestanden WHERE levering = %s AND (%s::text[] IS NULL OR bron = ANY(%s))",
                        (id, bronnen and list(bronnen), bronnen and list(bronnen)))
        return Levering(rij["onderneming"], rij["isin"], rij["code"], {r["bron"]: _lees(r) for r in self.db})

    def opvolger(self, sleutel):
        """De huidige sleutel van de onderneming volgens de vastgelegde overgangen."""
        gezien = set()
        while sleutel not in gezien:
            gezien.add(sleutel)
            rij = self.db.execute("SELECT opvolger FROM ondernemingen WHERE sleutel = %s", (sleutel,)).fetchone()
            if not rij or rij["opvolger"] is None:
                return sleutel
            sleutel = rij["opvolger"]
        raise ValueError(f"De vastgelegde overgangen van {sleutel} vormen een kring.")

    def huidige_onderneming(self, sleutel, vervangt):
        """De onderneming van een zojuist geïdentificeerde sleutel met de door de opvraag bevestigde
        sleutels (`vervangt`), volgens dezelfde regel als `Broncache.onderneming`.

        Een bevestigde sleutel zonder vastgelegde opvolger volgt `sleutel`. Een `ISIN:`-sleutel wijkt
        voor een bevestigde onderneming. Leiden ze naar meer dan één onderneming, dan is de koppeling
        tegenstrijdig (ValueError).
        """
        nu = {self.opvolger(sleutel)} | {self.opvolger(s) for s in vervangt if self.opvolger(s) != s}
        nu = {s for s in nu if not s.startswith("ISIN:")} or nu
        if len(nu) > 1:
            raise ValueError(f"De sleutels {', '.join(sorted({sleutel, *vervangt}))} horen volgens Opslag bij "
                             f"verschillende ondernemingen: {', '.join(sorted(nu))}.")
        return nu.pop()

    def voorgangers(self, sleutel):
        """De sleutels waarvan een vastgelegde overgang naar deze sleutel leidt."""
        rijen = self.db.execute(_KETEN + "SELECT sleutel FROM keten WHERE sleutel <> %s ORDER BY sleutel",
                                (sleutel, sleutel)).fetchall()
        return [r["sleutel"] for r in rijen]

    def leg_overgang_vast(self, sleutel, vervangt, levering):
        """Leg vast dat de sleutels in `vervangt` dezelfde onderneming aanduiden als `sleutel`, met de
        levering die dat bevestigt. Elk aandeel van een vorige sleutel volgt, zodat alle noteringen
        dezelfde gegevensbasis tonen. Een eerder vastgelegde overgang blijft ongewijzigd; wijst die naar
        een andere onderneming, dan stopt het (ValueError)."""
        self.vergrendel(sleutel)
        doel = self.opvolger(sleutel)
        for oud in sorted(set(vervangt) - {sleutel}):
            self.vergrendel(oud)
            self.db.execute("""
                UPDATE ondernemingen SET opvolger = %s, bevestiging = %s WHERE sleutel = %s AND opvolger IS NULL
            """, (sleutel, levering, oud))
            if self.opvolger(oud) != doel:
                raise ValueError(f"{oud} hoort volgens Opslag al bij {self.opvolger(oud)}, niet bij {doel}.")
            self.db.execute("UPDATE registraties SET onderneming = %s WHERE onderneming = %s", (doel, oud))

    def bevestiging(self, sleutel):
        """De levering die de overgang van deze sleutel naar haar opvolger bevestigde, of None."""
        rij = self.db.execute("""
            SELECT bevestiging FROM ondernemingen WHERE sleutel = %s AND opvolger IS NOT NULL
        """, (sleutel,)).fetchone()
        return rij["bevestiging"] if rij else None

    def bewaar_reeks(self, id, reeks):
        self.db.execute("UPDATE leveringen SET reeks = %s WHERE id = %s", (Jsonb(reeks), id))

    def reeks(self, id):
        return self.db.execute("SELECT reeks FROM leveringen WHERE id = %s", (id,)).fetchone()["reeks"]

    def reeksen(self, sleutel):
        rijen = self.db.execute(_KETEN + """
            SELECT id, reeks FROM leveringen WHERE onderneming IN (SELECT sleutel FROM keten) AND volledig ORDER BY id
        """, (sleutel,)).fetchall()
        return {r["id"]: r["reeks"] for r in rijen}

    def bewaar_uitkomst(self, levering, analyse, uitkomst):
        self.db.execute("""
            INSERT INTO uitkomsten VALUES (%s, %s, %s)
            ON CONFLICT (levering, naam) DO UPDATE SET uitkomst = excluded.uitkomst
        """, (levering, analyse, Jsonb(uitkomst)))

    def uitkomst(self, levering, analyse):
        rij = self.db.execute("""
            SELECT uitkomst FROM uitkomsten WHERE levering = %s AND naam = %s
        """, (levering, analyse)).fetchone()
        return rij["uitkomst"] if rij else None

    def kies(self, sleutel, id):
        self.db.execute("UPDATE ondernemingen SET actueel = %s WHERE sleutel = %s", (id, sleutel))
