"""Welk gemeld bedrag per aandeel voor een soort aandelen geldt. Normalisatie vergelijkt er verslagen mee, Analyse kiest er de winst mee."""


def voor_soort(bedragen, soort):
    """Het bedrag voor deze soort, of None.

    Zonder uitsplitsing (`alle`) geldt het bedrag voor elk gewoon aandeel, niet aantoonbaar voor een preferent aandeel.
    Een bedrag zonder uitsplitsing is daarom ook te vergelijken met dat voor het gewone aandeel in een ander verslag."""
    if soort in bedragen:
        return bedragen[soort]
    if soort == "gewoon" and bedragen.keys() == {"alle"}:
        return bedragen["alle"]
    return bedragen.get("gewoon") if soort == "alle" else None
