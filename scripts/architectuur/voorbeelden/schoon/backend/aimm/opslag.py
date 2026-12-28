def bewaar(gegevens):
    return gegevens


def maak(db):
    db.execute("CREATE TABLE IF NOT EXISTS uitkomsten (naam text, uitkomst jsonb)")


def uitkomst(db):
    return db.execute("SELECT uitkomst FROM uitkomsten")
