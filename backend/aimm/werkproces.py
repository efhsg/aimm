"""Het werkproces van de dialoog: voert wachtende beurten één voor één uit, los van de webserver.

Opslag levert de beurt en bewaart de voortgang; Duiding voert haar uit. Eén tegelijk, want alle beurten delen dezelfde
aanmelding bij Codex. Valt dit proces weg, dan markeert de volgende start of de webserver de beurt als onderbroken.
"""

import os
import signal
import sys
import time

import psycopg

from . import duiding
from .opslag import Gesprekken


def voer_uit(gesprekken, beurt):
    id_ = beurt["id"]
    try:
        antwoord = duiding.voer_uit(beurt["modelinvoer"], beurt["sessie"],
                                    begonnen=lambda sessie, model: gesprekken.koppel_sessie(id_, sessie, model),
                                    deel=lambda tekst: gesprekken.vul_aan(id_, tekst),
                                    geraadpleegd=lambda stand: gesprekken.leg_raadpleging_vast(id_, stand))
    except psycopg.Error:
        raise
    except Exception as fout:  # noqa: BLE001 - de belegger ziet de fout bij de beurt
        print(f"Beurt {id_} mislukt: {fout!r}", flush=True)
        antwoord = duiding.Antwoord("mislukt", "Interne fout bij het uitvoeren van deze beurt.")
    gesprekken.rond_af(id_, antwoord.status, fout=antwoord.fout, tegenvraag=antwoord.tegenvraag, sessie_verloren=antwoord.sessie_verloren)
    print(f"Beurt {id_}: {antwoord.status}", flush=True)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    while True:
        try:
            with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3, autocommit=True) as db:
                gesprekken = Gesprekken(db)
                gesprekken.onderbreek(alles=True)  # dit proces voert nog niets uit
                while True:
                    if beurt := gesprekken.neem_volgende():
                        voer_uit(gesprekken, beurt)
                    else:
                        time.sleep(0.5)
        except psycopg.Error as fout:
            print(f"Database niet bereikbaar: {fout!r}", flush=True)
            time.sleep(3)


if __name__ == "__main__":
    main()
