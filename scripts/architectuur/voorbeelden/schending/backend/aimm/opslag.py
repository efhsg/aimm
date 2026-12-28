def bewaar(gegevens):
    return gegevens


def maak(db):
    db.execute("CREATE TABLE IF NOT EXISTS uitkomsten (naam text, uitkomst jsonb)")


def koers(db):
    return db.execute("SELECT uitkomst->'koers' FROM uitkomsten")  # A1: Opslag leest een veld uit een uitkomst
