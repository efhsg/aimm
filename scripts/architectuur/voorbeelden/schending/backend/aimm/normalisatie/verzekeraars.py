from re import search as zoek  # A4: import uit re


def premies(posten):
    return posten.get("premies")


def herken(tag, patroon):
    return zoek("Premium", tag), patroon.subn("", tag)  # A4: aanroep na import en subn
