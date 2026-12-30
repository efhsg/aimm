"""Het werkproces van de dialoog: voert wachtende beurten één voor één uit, los van de webserver.

Opslag levert de beurt en bewaart de voortgang; Duiding voert haar uit. Eén tegelijk, want alle beurten bij een dienst delen dezelfde
aanmelding. Valt dit proces weg, dan markeert de volgende start of de webserver de beurt als onderbroken.
Tussen de beurten haalt het per dienst de modellenlijst op, met het verbruik als de dienst dat zonder beurt meldt, want alleen dit proces kent de aanmeldingen.
"""

import os
import signal
import sys
import time

import psycopg

from . import duiding
from .opslag import Gesprekken

_VERS, _HERKANSING = 3600, 60  # seconden tot de modellenlijst opnieuw wordt gevraagd, na een geslaagde en een mislukte keer


def werk_modellen_bij(gesprekken, dienst):
    """Bewaar de modellenlijst van de dienst, of waarom die er niet is, en het verbruik dat zij meldt. Geeft het aantal seconden tot de volgende keer."""
    try:
        modellen, fout, limieten = duiding.modellen(dienst)
    except Exception as oorzaak:  # noqa: BLE001 - de belegger ziet de fout bij de keuze
        print(f"Modellenlijst van {dienst} mislukt: {oorzaak!r}", flush=True)
        modellen, fout, limieten = None, "Interne fout bij het ophalen.", {}
    gesprekken.bewaar_modellen(dienst, modellen, fout)
    gesprekken.bewaar_verbruik(dienst, limieten)
    return _HERKANSING if fout else _VERS


def voer_uit(gesprekken, beurt):
    id_ = beurt["id"]
    try:
        antwoord = duiding.voer_uit(beurt["dienst"], beurt["modelinvoer"], beurt["sessie"], beurt["gevraagd_model"], beurt["gevraagde_denktijd"],
                                    begonnen=lambda sessie, model, denktijd: gesprekken.koppel_sessie(id_, sessie, model, denktijd),
                                    omgeleid=lambda model: gesprekken.leg_model_vast(id_, model),
                                    deel=lambda tekst: gesprekken.vul_aan(id_, tekst),
                                    geraadpleegd=lambda stand: gesprekken.leg_raadpleging_vast(id_, stand),
                                    gemeld=lambda tekst: gesprekken.leg_mededeling_vast(id_, tekst))
    except psycopg.Error:
        raise
    except Exception as fout:  # noqa: BLE001 - de belegger ziet de fout bij de beurt
        print(f"Beurt {id_} mislukt: {fout!r}", flush=True)
        antwoord = duiding.Antwoord("mislukt", "Interne fout bij het uitvoeren van deze beurt.")
    gesprekken.bewaar_verbruik(beurt["dienst"], antwoord.limieten)
    gesprekken.rond_af(id_, antwoord.status, fout=antwoord.fout, tegenvraag=antwoord.tegenvraag, sessie_verloren=antwoord.sessie_verloren,
                       vervolg=antwoord.vervolg, context=antwoord.context)
    print(f"Beurt {id_}: {antwoord.status}", flush=True)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    modellen_op = dict.fromkeys(duiding.DIENSTEN, 0.0)
    while True:
        try:
            with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3, autocommit=True) as db:
                gesprekken = Gesprekken(db)
                gesprekken.onderbreek(alles=True)  # dit proces voert nog niets uit
                while True:
                    if beurt := gesprekken.neem_volgende():
                        voer_uit(gesprekken, beurt)
                    elif time.monotonic() >= modellen_op[dienst := min(modellen_op, key=modellen_op.get)]:
                        modellen_op[dienst] = time.monotonic() + werk_modellen_bij(gesprekken, dienst)
                    else:
                        time.sleep(0.5)
        except psycopg.Error as fout:
            print(f"Database niet bereikbaar: {fout!r}", flush=True)
            time.sleep(3)


if __name__ == "__main__":
    main()
