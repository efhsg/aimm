"""Of een zin uit een jaarverslag zegt dat de onderneming zelf preferente of uitgestelde aandelen heeft uitstaan.

Eén regel voor elke zin. Per uitspraak vervalt een vermelding alleen als juist die vermelding zegt dat de aandelen niet
bestaan, pas uitgegeven kunnen worden, beëindigd zijn of van een andere onderneming zijn. Blijft er een vermelding over
en noemt de uitspraak uitstaande aandelen, dan telt zij. Wat over stemrecht of dividend wordt ontkend, verandert niets.
"""

import re

_NAAM = r"(?:preference|preferred|deferred)"
SOORT = re.compile(rf"\b{_NAAM}\s+(?:shares?|stock)\b", re.I)
# Alleen bijvoeglijke woorden: "no voting rights attach to preference shares" ontkent rechten, geen aandelen.
_BIJ = (r"(?:(?:(?:non-?)?(?:cumulative|convertible|redeemable|voting|participating)|irredeemable|perpetual|financing|sterling|issued|outstanding|"
        r"such|other|further|new|additional|class\s+\w|series\s+\w|ordinary|common|shares?|or|and|nor),?\s+){0,8}?")
_AANTAL = r"(?:(?:[\u20ac\u00a3$]?\d[\d,.]*|million|billion|thousand|up|to|an?|the|its|any|of|one|two|three|class|classes|series|number),?\s+){0,8}?"
_SOORT = rf"(?:{_NAAM}(?:\s+shares?)?,?\s+n?or\s+{_BIJ})?{_NAAM}\s+(?:shares?|stock)\b"
_UIT = r"(?:outstanding|in\s+issue|issued)\b"
_BIJWOORD = r"(?:(?:currently|yet|also|still|been|fully|paid|and|ever|longer)\s+){0,3}"
_ZIJN = r"(?:is|are|was|were|has|have|had|remains?|remained)\s+"
_ZELF = rf"(?!,?\s+(?:(?:that|which)\s+)?(?:{_ZIJN})?{_BIJWOORD}{_UIT})"  # niet gevolgd door: "are outstanding"
_ZONDER_UIT = rf"(?:(?!\b{_UIT}|\b(?:ordinary|common)\b)[^;])"
_ANDER = r"(?:subsidiar(?:y|ies)|associates?|associated\s+compan(?:y|ies)|joint\s+ventures?|investees?|affiliates?)"
_KAN = r"(?:may|might|can|could|would|shall|will|to)\s+"
_UITGEVEN = r"(?:issue|allot|acquire|subscribe\s+for|offer|create)"

_NIET = [re.compile(p, re.I) for p in (
    # Ontkend: ze zijn er niet. "No preference shares in issue carry votes" valt hier niet onder.
    rf"\b(?:no|nil|zero|neither|none\s+of\s+the)\s+{_BIJ}{_SOORT}\s+{_ZIJN}{_BIJWOORD}{_UIT}",
    rf"\b(?:(?:has|have|had|issued|comprises?|includes?|with|and|but|there\s+(?:is|are|was|were))\s+(?:(?:currently|issued)\s+)?(?:no|nil|zero)|without(?:\s+any)?|"
    rf"(?:has|have|had|does|do|did|is|are)\s+(?:not|never)\s+(?:(?:currently|yet|have|has|issued?|been)\s+){{0,3}}(?:any\s+)?)\s*{_BIJ}{_SOORT}"
    rf"(?!\s+(?:{_UIT}\s+)?(?:with|that|which|carry|carries|carrying|having|entitl\w+)\b)",
    rf"{_SOORT}{_ZONDER_UIT}{{0,80}}?(?:\b{_ZIJN}|\()(?:not|never|no)\s+{_BIJWOORD}{_UIT}",
    rf"{_SOORT}{_ZONDER_UIT}{{0,80}}?\b(?:none|nil)\b(?:\s+of\s+(?:which|them|these))?\s+(?:{_ZIJN})?{_BIJWOORD}{_UIT}",
    # Voorwaardelijk of een bevoegdheid.
    rf"\b(?:if|when|once|unless|should|any)\s+(?:any\s+)?{_AANTAL}{_BIJ}{_SOORT}",
    rf"\b{_KAN}(?:\w+\s+){{0,2}}?{_UITGEVEN}\s+(?:(?!{_UIT})[\w,.%-]+\s+){{0,10}}?{_SOORT}{_ZELF}",
    rf"\b(?:issue|issuance|allotment)\s+of\s+{_AANTAL}{_BIJ}{_SOORT}{_ZELF}",
    rf"{_SOORT}{_ZONDER_UIT}{{0,60}}?\b{_KAN}(?:only\s+)?be\s+(?:\w+\s+)?{_UIT}",
    rf"\bauthori[sz]ed\s+(?:\w+\s+){{0,4}}?capital\b(?:(?!\b{_UIT})[^;])*?{_SOORT}{_ZELF}",
    # Beëindigd.
    rf"{_SOORT}\s+{_ZIJN}{_BIJWOORD}(?:redeemed|cancell?ed|converted|repurchased)\b(?!.*\bremain)",
    # Van een andere onderneming: die is het onderwerp, de eigenaar of de uitgever.
    rf"(?<!\band\s)(?<!\bor\s)\b(?:the|an?|its|our|one|each)\s+(?:(?!(?:and|or)\s)[\w'\u2019-]+\s+){{0,3}}?{_ANDER}"
    rf"(?:\s+(?:of|in)\s+(?:(?!and\b)[\w'\u2019]+\s+){{0,4}}?[\w'\u2019]+|,[^,]{{1,60}},)?\s+(?:(?:that|which|also|currently|still)\s+){{0,2}}(?:has|have|had|issued)\s.*",
    rf"{_SOORT}(?:\s+(?:that|which|is|are|were|currently|{_UIT})){{0,5}}\s+(?:of|in|by|at)\s+(?:(?!(?:and|company)\s)[\w'\u2019-]+\s+){{0,4}}?{_ANDER}\b",
    rf"\b{_ANDER}['\u2019](?:s\s+)?\s*{_AANTAL}{_BIJ}{_SOORT}",
    rf"\bownership\s+held\s+in\b.*?{_SOORT}",
)]
# Een nieuwe uitspraak: na een puntkomma, of met een eigen onderwerp.
_UITSPRAAK = re.compile(rf";\s*|,?\s+(?:and|but|while|whereas|although|though)\s+(?=(?:the\s+company|we|it|(?:the|a|its|our|one)\s+(?:\w+\s+)?{_ANDER})"
                        r"\s+(?:\w+\s+)?(?:has|have|had|issued)\b)", re.I)
_GEZEGDE = re.compile(rf"\b(?:{_ZIJN}|{_KAN}|issued\b)", re.I)
_BEZIT = re.compile(rf"\bha(?:s|ve)\s+(?:(?:also|currently|still|issued)\s+)?{_AANTAL}{_BIJ}{_SOORT}|"
                    rf"\bcapital\s+(?:\w+\s+)?(?:consists|comprises|includes|is\s+divided)\b.*{_SOORT}", re.I)
_STAAT = re.compile(rf"\b{_UIT}", re.I)
# "10% of the issued share capital" zegt iets over ander kapitaal.
_ELDERS = re.compile(rf"\b(?:of|to|from|on|than)\s+(?:the|its|our|all)\s+(?:(?:{_UIT}|and|total|nominal)\s+){{1,4}}(?:share\s+capital|capital|(?:ordinary|common)\s+shares)\b", re.I)
_TOEN = re.compile(r"\b(?:had|was|were)\b.*\b(?:outstanding|in\s+issue)\b|\bhad\b", re.I)
_NU = re.compile(r"\b(?:is|are|has|have|remains?)\b", re.I)
_JAAR = re.compile(r"\b(?:19|20)\d\d\b")


def zonder_ontkende(tekst):
    """De tekst zonder de vermeldingen die niet over eigen uitstaande aandelen gaan."""
    for patroon in _NIET:
        tekst = patroon.sub(" ", tekst)
    return tekst


def staat_uit(zin, eind):
    """Of de onderneming volgens deze zin op het verslageinde zelf preferente of uitgestelde aandelen heeft uitstaan."""
    begin, delen = 0, []
    for grens in _UITSPRAAK.finditer(zin):
        # "The Company and its subsidiaries have" heeft één gezamenlijk onderwerp.
        if _GEZEGDE.search(zin, begin, grens.start()):
            delen.append(zin[begin:grens.start()])
            begin = grens.end()
    return any(_uitspraak(deel, eind) for deel in (*delen, zin[begin:]))


def _uitspraak(deel, eind):
    jaren = _JAAR.findall(deel)
    if jaren and max(jaren) < eind[:4] and _TOEN.search(deel) and not _NU.search(deel):
        return False
    rest = _ELDERS.sub(" ", zonder_ontkende(deel))
    return bool(SOORT.search(rest) and (_STAAT.search(rest) or _BEZIT.search(rest)))
