"""De lokale aandelenlijst. Elke opdracht gebruikt de transactie van de aanroeper."""

from psycopg import Connection
from psycopg.rows import dict_row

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
