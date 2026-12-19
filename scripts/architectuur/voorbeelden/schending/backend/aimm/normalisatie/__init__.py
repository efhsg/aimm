from . import banken, ondernemingen, verzekeraars


def heeft_register(bestanden):
    return "ESEF-register" in bestanden  # lidmaatschap: geen A4
