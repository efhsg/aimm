"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

import json
import mmap
import os
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .brondata import Bronbestand, Levering
from .noteringen import Notering


BRONNEN = Path("/app/bronnen")


def _pad(digest, basis=None):
    if not isinstance(digest, str) or len(digest) != 64 or not all(c in "0123456789abcdef" for c in digest):
        raise ValueError("Ongeldige bronverwijzing.")
    return (basis or BRONNEN) / digest[:2] / digest


def _bewaar(inhoud):
    digest = sha256(inhoud).hexdigest()
    pad = _pad(digest)
    if not pad.exists():
        pad.parent.mkdir(exist_ok=True)
        # Alleen complete bestanden zijn zichtbaar, ook bij gelijktijdige leveringen.
        with NamedTemporaryFile(dir=pad.parent, prefix=".") as tmp:
            tmp.write(inhoud)
            tmp.flush()
            os.fchmod(tmp.fileno(), 0o644)
            os.fsync(tmp.fileno())
            try:
                os.link(tmp.name, pad)
            except FileExistsError:
                pass
            fd = os.open(pad.parent, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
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


class Broncache:
    """De gedeelde broncache voor alle aandelen: alleen lezen, zonder database.

    Een selectie `selecties/<naam>.json` noemt de leveringen met hun oorspronkelijke verzoek,
    ophaaltijden en bestanden. Elk bestand staat eenmaal onder `bronnen/<eerste twee tekens>/<SHA-256>`.
    """

    def __init__(self, map_):
        self.map = Path(map_)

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


class Jaarcijfers:
    """Levering, reeks, uitkomst per analyse en keuze, elk afzonderlijk bewaard.

    De actuele levering blijft onafhankelijk van de aandelenlijst bestaan.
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
        levering = self.nieuwe_levering(sleutel, isin, code, volledig)
        bronnen = [self.bewaar_bestand(naam, b) for naam, b in bestanden.items()]
        bronnen.extend(bijlagen)
        self.db.executemany("INSERT INTO bestanden VALUES (%s,%s,%s,%s)",
                            [(levering, *bron) for bron in bronnen])
        return levering

    def leveringen(self, sleutel):
        """De volledige leveringen van de onderneming. Een levering voor identificatie telt niet mee."""
        rijen = self.db.execute("""
            SELECT id FROM leveringen WHERE onderneming = %s AND volledig ORDER BY id
        """, (sleutel,)).fetchall()
        return [r["id"] for r in rijen]

    def levering(self, id):
        rij = self.db.execute("SELECT onderneming, isin, code FROM leveringen WHERE id = %s", (id,)).fetchone()
        self.db.execute("SELECT * FROM bestanden WHERE levering = %s", (id,))
        return Levering(rij["onderneming"], rij["isin"], rij["code"], {r["bron"]: _lees(r) for r in self.db})

    def bewaar_reeks(self, id, reeks):
        self.db.execute("UPDATE leveringen SET reeks = %s WHERE id = %s", (Jsonb(reeks), id))

    def reeks(self, id):
        return self.db.execute("SELECT reeks FROM leveringen WHERE id = %s", (id,)).fetchone()["reeks"]

    def reeksen(self, sleutel):
        rijen = self.db.execute("""
            SELECT id, reeks FROM leveringen WHERE onderneming = %s AND volledig ORDER BY id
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
