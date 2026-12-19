import re

PATROON = re.compile(r"\d+")


def lees(tekst):
    return tekst.strip()  # in de lezers: geen A4
