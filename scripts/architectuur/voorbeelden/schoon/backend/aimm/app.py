from . import analyse, normalisatie, ophalen, opslag


def bezig(db):
    return opslag.uitkomst(db)
