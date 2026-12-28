from . import normalisatie, ophalen, opslag
from .analyse import ondernemingen  # A1: niet de publieke ingang van analyse


def stand(db):
    return db.execute("SELECT naam FROM uitkomsten")  # A1: een tabel van Opslag buiten Opslag
