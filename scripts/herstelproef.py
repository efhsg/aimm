"""Controleer een herstelde back-up (herstelproef.sh): elke levering in register, lijsten en database, en elk aandeel.

Per aandeel verwerken Normalisatie en Analyse de gekozen levering opnieuw uit de broncache; de uitkomst hoort gelijk
te zijn aan wat de app toont. Status 0 alleen als alles klopt.
"""

import json
import os
import sys

import psycopg

from aimm import analyse, normalisatie
from aimm.opslag import Aandelen, Jaarcijfers, Ontbreekt, broncache


def _json(waarde):
    return json.loads(json.dumps(waarde))


def _afwijkingen(opslag, sleutel, actueel):
    bewaard, uitkomst = opslag.reeks(actueel), opslag.uitkomst(actueel, "verdienkracht")
    if normalisatie.verouderd(bewaard) or analyse.verouderd(uitkomst, bewaard):
        return ["cijfers van een oudere versie; open het aandeel eerst in AIMM"]
    try:
        reeks = _json(normalisatie.normaliseer(opslag.levering(actueel)))
    except (Ontbreekt, OSError, ValueError) as fout:
        return [f"bronbestanden ({fout})"]
    gelijk = {"jaarcijfers": reeks == bewaard, "analyse": _json(analyse.analyseer(reeks)) == uitkomst,
              "keuze van Normalisatie": normalisatie.gegevensbasis(opslag.reeksen(sleutel)) == actueel}
    return [onderdeel for onderdeel, ok in gelijk.items() if not ok]


def controleer(db, cache):
    """Het aantal leveringen en aandelen dat niet klopt."""
    print(f"Register en lijsten: {cache.controleer_alles()} leveringen volledig gelezen en gecontroleerd")
    opslag, fouten = Jaarcijfers(db, cache), 0
    ids = [r["id"] for r in opslag.overzicht()]
    for id_ in ids:
        try:
            cache.levering(opslag.item(id_))
        except (Ontbreekt, OSError, ValueError) as fout:
            fouten += 1
            print(f"  onvolledig  levering #{id_}: {fout}")
    print(f"Database: {len(ids) - fouten} van {len(ids)} leveringen volledig gelezen en gecontroleerd")
    for aandeel in Aandelen(db).lijst():
        sleutel = opslag.onderneming(aandeel["id"])
        actueel = opslag.actuele_levering(sleutel) if sleutel else None
        anders = _afwijkingen(opslag, sleutel, actueel) if actueel is not None else []
        fouten += bool(anders)
        soort = "verschil" if anders else "zonder cijfers" if actueel is None else "gelijk"
        print(f"  {soort}  {aandeel['naam']} {aandeel['code']}{': ' + ', '.join(anders) if anders else ''}")
    return fouten


if __name__ == "__main__":
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as verbonden:
            sys.exit(1 if controleer(verbonden, broncache()) else 0)
    except (Ontbreekt, OSError, ValueError) as reden:
        sys.exit(f"Gestopt: {reden}")
