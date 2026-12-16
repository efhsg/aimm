"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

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
                levering bytea NOT NULL,
                reeks jsonb,
                uitkomst jsonb,
                PRIMARY KEY (aandeel, code)
            )
        """)
        # Na een nieuwe versie volgt de uitkomst opnieuw uit de bewaarde levering.
        self.db.execute("UPDATE verdienkracht SET uitkomst = NULL")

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
            SELECT code, opgehaald_op, uitkomst AS "analyse" FROM verdienkracht
            WHERE aandeel = %s AND code = %s
        """, self.sleutel).fetchone()

    def bewaar_levering(self, antwoord, ververs):
        # Een tweede opening of een trager, ouder antwoord mag niets overschrijven.
        return self.db.execute("""
            INSERT INTO verdienkracht (aandeel, code, opgehaald_op, levering)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (aandeel, code) DO UPDATE SET
                opgehaald_op = excluded.opgehaald_op, levering = excluded.levering,
                reeks = NULL, uitkomst = NULL
            WHERE %s AND verdienkracht.opgehaald_op < excluded.opgehaald_op
        """, (*self.sleutel, antwoord.opgehaald_op, antwoord.inhoud, ververs)).rowcount

    def levering(self):
        # De vergrendeling houdt een gelijktijdige verversing buiten deze berekening.
        return self.db.execute("""
            SELECT levering, opgehaald_op FROM verdienkracht WHERE aandeel = %s AND code = %s FOR UPDATE
        """, self.sleutel).fetchone()

    def bewaar_reeks(self, reeks):
        self.db.execute("""
            UPDATE verdienkracht SET reeks = %s WHERE aandeel = %s AND code = %s
        """, (Jsonb(reeks), *self.sleutel))

    def reeks(self):
        return self.db.execute("""
            SELECT reeks FROM verdienkracht WHERE aandeel = %s AND code = %s
        """, self.sleutel).fetchone()["reeks"]

    def bewaar_analyse(self, analyse):
        self.db.execute("""
            UPDATE verdienkracht SET uitkomst = %s WHERE aandeel = %s AND code = %s
        """, (Jsonb(analyse), *self.sleutel))
