"""De koppeltabellen: per verslaggevingsgrondslag de standaardbegrippen bij elk AIMM-begrip.

De tabellen in `tabellen/` zijn gegevens zonder code. Elk bestand heeft een groep per model en
een groep `gedeeld`. Een lijst staat in de volgorde waarin de modelcode de begrippen probeert;
bij een verzameling zet de modelcode de lijst om met `set`.
"""

import json
from pathlib import Path

_MAP = Path(__file__).with_name("tabellen")


def _lees(bestand):
    return json.loads((_MAP / bestand).read_text(encoding="utf-8"))


_IFRS = _lees("ifrs.json")
_US_GAAP = _lees("us-gaap.json")


def ifrs(groep):
    """De koppelingen van één groep voor IFRS (ESEF)."""
    return _IFRS[groep]


def us_gaap(groep):
    """De koppelingen van één groep voor US GAAP (SEC)."""
    return _US_GAAP[groep]
