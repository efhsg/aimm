"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .brondata import Bronbestand
from .noteringen import Notering


class Aandelen:
    def __init__(self, database: Connection):
        self.db = database.cursor(row_factory=dict_row)

    def initialiseer(self):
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
            -- Bij de volgende opening gelden de huidige regels voor de bewaarde bronnen.
            UPDATE verdienkracht SET reeks = NULL, uitkomst = NULL
            WHERE reeks IS NOT NULL OR uitkomst IS NOT NULL;
        """)

    def lijst(self):
        return self.db.execute("SELECT * FROM aandelen ORDER BY id").fetchall()

    def lees(self, id: int):
        return self.db.execute("SELECT * FROM aandelen WHERE id = %s", (id,)).fetchone()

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
    """Eén levering per registratie en notering, binnen één transactie."""

    def __init__(self, database: Connection, id: int, code: str):
        self.db = database.cursor(row_factory=dict_row)
        self.sleutel = (id, code)

    def uitkomst(self):
        return self.db.execute("""
            SELECT code, uitkomst AS analyse FROM verdienkracht
            WHERE aandeel = %s AND code = %s FOR UPDATE
        """, self.sleutel).fetchone()

    def bewaar_levering(self, bestanden, ververs):
        # De start van de ophaling bepaalt welke gelijktijdige verversing wint.
        start = min(b.opgehaald_op for b in bestanden.values())
        self.db.execute("""
            INSERT INTO verdienkracht (aandeel, code, opgehaald_op) VALUES (%s, %s, %s)
            ON CONFLICT (aandeel, code) DO UPDATE SET
                opgehaald_op = excluded.opgehaald_op, reeks = NULL, uitkomst = NULL
            WHERE %s AND verdienkracht.opgehaald_op < excluded.opgehaald_op
        """, (*self.sleutel, start, ververs))
        if not self.db.rowcount:
            return False
        self.db.execute("DELETE FROM bronbestanden WHERE aandeel = %s AND code = %s", self.sleutel)
        self.db.executemany("INSERT INTO bronbestanden (aandeel, code, bron, opgehaald_op, inhoud) VALUES (%s,%s,%s,%s,%s)",
                            [(*self.sleutel, naam, b.opgehaald_op, b.inhoud) for naam, b in bestanden.items()])
        return True

    def levering(self):
        self.db.execute("""
            SELECT bron, opgehaald_op, inhoud FROM bronbestanden
            WHERE aandeel = %s AND code = %s
        """, self.sleutel)
        return {r["bron"]: Bronbestand(r["opgehaald_op"], r["inhoud"]) for r in self.db}

    def bewaar_reeks(self, reeks):
        self.db.execute("""
            UPDATE verdienkracht SET reeks = %s WHERE aandeel = %s AND code = %s
        """, (Jsonb(reeks), *self.sleutel))

    def reeks(self):
        rij = self.db.execute("""
            SELECT reeks FROM verdienkracht WHERE aandeel = %s AND code = %s FOR UPDATE
        """, self.sleutel).fetchone()
        return rij["reeks"] if rij else None

    def bewaar_analyse(self, analyse):
        self.db.execute("""
            UPDATE verdienkracht SET uitkomst = %s WHERE aandeel = %s AND code = %s
        """, (Jsonb(analyse), *self.sleutel))
