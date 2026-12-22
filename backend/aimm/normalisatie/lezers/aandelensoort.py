"""Of een jaarverslag naast de gewone aandelen preferente of uitgestelde aandelen noemt die niet verklaard zijn.

De lezer bewijst niet dat zulke aandelen uitstaan. Elke vermelding laat de vraag open, behalve in drie vormen: de
aandelen zijn van een andere onderneming, er staan er nul uit, of er bestaat alleen een bevoegdheid om ze uit te geven.
Een formulering die hij niet kent, houdt de beurswaarde dus open en levert nooit bewijs op.
"""

import re

_NAAM = r"(?:preference|preferred|deferred)"
_SOORT = rf"{_NAAM}\s+(?:shares?|stock)\b"
_VERMELDING = re.compile(rf"\b{_SOORT}", re.I)
# Wat tussen het begin van een vorm en de aandelen mag staan: hoeveelheden en kenmerken, geen ander zelfstandig begrip.
_KENMERK = (rf"(?:(?:[\u20ac\u00a3$]?\d[\d.,]*%?|million|billion|up\s+to|any|new|issued|outstanding|cumulative|non-cumulative|convertible|redeemable|"
            rf"financing|debt|securities|bonds|warrants|ordinary|common|shares?|{_NAAM}|and|or),?\s+){{0,10}}?")
_STAND = r"(?:outstanding|in\s+issue|issued)"
_ANDER = r"(?:subsidiar(?:y|ies)|associates?|joint\s+ventures?)"
_EIGEN = r"(?:the\s+company|the\s+group|we)"

_VERKLAARD = [re.compile(p, re.I) for p in (
    # Van een andere onderneming: een dochter of deelneming is het onderwerp, niet samen met de onderneming zelf. In een
    # bijstelling moet zij een dochter van de onderneming zijn, want de onderneming kan zelf een dochter van een ander zijn.
    rf"(?:(?<!,\s)(?<!and\s)(?<!or\s)(?<!with\s)(?<!through\s)\b(?:the|an?|its|our)\s+(?:(?!(?:and|or)\s)[\w'\u2019-]+\s+){{0,3}}?{_ANDER}(?:\s+of\s+[\w'\u2019 ]{{1,40}}?)?|"
    rf"(?<!company),\s+(?:an?|its|our)\s+(?:[\w-]+\s+){{0,3}}?{_ANDER}(?:\s+of\s+{_EIGEN})?,)"
    rf"\s+(?:has|have|had|issued)\s+(?:(?!\b(?:{_EIGEN}|has|have|had)\b)[^;])*{_SOORT}(?!\s+(?:\w+\s+){{0,2}}?(?:of|in)\s+the\s+company\b(?!['\u2019]))",
    rf"\bownership\s+held\s+in\s+(?:[\w%().,]+\s+){{0,8}}?{_SOORT}",
    # Een letter in de legenda bij die lijst van deelnemingen.
    rf"\[\w\]\s+{_KENMERK}{_SOORT}(?=\s*[.;])",
    # Een nulstand. "Issued" telt alleen zonder vervolg: geen uitgifte in een jaar zegt niets over wat er al uitstaat.
    rf"\bno\s+{_KENMERK}{_SOORT}\s+(?:are|were|have\s+been)\s+(?:currently\s+)?(?:outstanding|in\s+issue|(?<!were\s)issued)(?=\s*(?:[.;]|at\b|as\s+(?:at|of)\b))",
    rf"\b(?:has|had|there\s+(?:are|were)|and)\s+no\s+{_KENMERK}{_SOORT}(?:\s+(?:outstanding|in\s+issue))?(?=\s*(?:[.;]|at\b|as\s+(?:at|of)\b))",
    # Alleen een bevoegdheid: niets in de rest van de zin noemt aandelen die al zijn uitgegeven, behalve het gewone kapitaal.
    rf"\b(?:may|authori[sz]ed|power|right|option|flexibility)\s+(?:to\s+)?(?:issue|allot|acquire)\s+{_KENMERK}{_SOORT}"
    rf"(?![^;]*\b{_STAND}\b(?!\s+(?:share\s+capital|capital|ordinary|common)\b))",
)]


def onverklaard(zin):
    """Of deze zin preferente of uitgestelde aandelen noemt zonder dat vaststaat dat de onderneming ze niet heeft uitstaan."""
    verklaard = [m.span() for patroon in _VERKLAARD for m in patroon.finditer(zin)]
    return any(not any(begin <= m.start() < eind for begin, eind in verklaard) for m in _VERMELDING.finditer(zin))


def vermeldingen(tekst):
    return _VERMELDING.finditer(tekst)
