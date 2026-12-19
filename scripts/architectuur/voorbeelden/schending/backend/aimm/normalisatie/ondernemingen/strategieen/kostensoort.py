from ...lezers import PATROON as patroon


def kostensoort(tekst, tag):
    return tekst.strip(), patroon.search(tag)  # A4: twee keer tekstinspectie
