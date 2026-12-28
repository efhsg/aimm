from . import analyse, normalisatie, ophalen, opslag


def bezig(db):
    return db.execute("SELECT bezig FROM opvragen")
