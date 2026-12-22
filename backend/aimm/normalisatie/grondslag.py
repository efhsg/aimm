"""Publicatiekeuze en verslaggevingsgrondslag, gelijk voor elk model.

De grondslag volgt per publicatie uit de taxonomie van al haar XBRL-feiten, nooit uit notering, valuta,
aanleverkanaal of de posten die een model gebruikt. Een publicatie met strijdig of ontbrekend bewijs telt
niet mee. De jaarcijfers komen uit ESEF als het register een publicatie van de LEI noemt, anders uit
SEC Companyfacts van de bevestigde CIK.
"""

from .identificatie import sec_bron
from .lezers.esef import register
from .lezers.sec import regels

TAXONOMIEEN = {"ifrs-full": "IFRS", "us-gaap": "US GAAP"}
_JAARVERSLAGEN = {"ESEF", "SEC 10-K", "SEC 10-K/A", "SEC 20-F", "SEC 20-F/A", "SEC 40-F", "SEC 40-F/A"}
_HERZIENINGEN = {"SEC 8-K", "SEC 8-K/A"}
# De jaarverslagen die AIMM verwerkt.
_VERWERKT = {("ESEF", "IFRS"), ("SEC 10-K", "US GAAP"), ("SEC 10-K/A", "US GAAP")}


def esef(kenmerken, bestanden):
    """Of ESEF de publicatie levert: het register noemt minstens één verslag van de LEI."""
    if not kenmerken.lei or "ESEF-register" not in bestanden:
        return False
    try:
        return bool(register(bestanden["ESEF-register"].inhoud))
    except (KeyError, TypeError, ValueError):
        return True  # een onleesbaar register stopt in de ESEF-lezer, met haar reden


def publicatie(verslag, referentie, ingediend, boekjaar, taxonomieen):
    """Eén publicatie met de grondslag die haar taxonomie bewijst; None bij strijdig of ontbrekend bewijs."""
    taxonomieen = sorted(taxonomieen & TAXONOMIEEN.keys())
    return {"verslag": verslag, "referentie": referentie, "ingediend": ingediend, "boekjaar": boekjaar,
            "taxonomieen": taxonomieen, "grondslag": TAXONOMIEEN[taxonomieen[0]] if len(taxonomieen) == 1 else None}


def sec(kenmerken, bestanden):
    """Elke SEC-indiening in Companyfacts, per dossiernummer, ook zonder feiten die haar grondslag bewijzen.
    Leeg als ESEF de publicatie levert."""
    if esef(kenmerken, bestanden) or "SEC" not in bestanden or not kenmerken.cik:
        return {}
    feiten = sec_bron(bestanden["SEC"], kenmerken.cik).get("facts", {})
    indieningen = {}
    for taxonomie, begrippen in feiten.items():
        for _, _, r in regels(begrippen):
            indieningen.setdefault(r["accn"], (r, set()))[1].add(taxonomie)
    return {nummer: publicatie(f"SEC {r.get('form')}", nummer, r["filed"], r.get("fy"), taxonomieen)
            for nummer, (r, taxonomieen) in indieningen.items()}


def us_gaap(bestanden, cik, publicaties):
    """De us-gaap-feiten van Companyfacts zonder indieningen waarvan de grondslag strijdig is."""
    feiten = sec_bron(bestanden["SEC"], cik)["facts"].get("us-gaap", {})
    strijdig = {nummer for nummer, p in publicaties.items() if _strijdig(p)}
    if not strijdig:
        return feiten
    return {tag: {**feit, "units": {munt: [r for r in opgaven if r.get("accn") not in strijdig]
                                    for munt, opgaven in feit.get("units", {}).items()}}
            for tag, feit in feiten.items()}


def _strijdig(p):
    return len(p["taxonomieen"]) > 1


def _nieuwste(publicaties):
    return max(publicaties, default=None, key=lambda p: (p["ingediend"], p["referentie"]))


def _jaarverslagen(publicaties):
    return [p for p in publicaties.values() if p["verslag"] in _JAARVERSLAGEN]


def _verwerkt(p):
    return (p["verslag"], p["grondslag"]) in _VERWERKT


def niet_verwerkt(publicaties):
    """Waarom het nieuwste SEC-jaarverslag geen jaarcijfers geeft, of None als AIMM het verwerkt."""
    jaarverslagen = _jaarverslagen(publicaties)
    nieuwste = _nieuwste(p for p in jaarverslagen if p["grondslag"])
    if nieuwste:
        return None if _verwerkt(nieuwste) else (
            f"AIMM verwerkt {nieuwste['grondslag']}-jaarcijfers uit een {nieuwste['verslag']} nog niet.")
    return _uitsluiting(_nieuwste(jaarverslagen), None) if jaarverslagen else None


def _uitsluiting(p, grondslag):
    if not p["grondslag"]:
        return ("De publicatie bevat feiten van zowel us-gaap als ifrs-full. De grondslag is strijdig."
                if _strijdig(p) else "De publicatie bevat geen XBRL-feiten van IFRS of US GAAP.")
    if p["grondslag"] != grondslag:
        return f"De publicatie volgt {p['grondslag']}; de vergelijking gebruikt alleen {grondslag}."
    if p["verslag"] in _JAARVERSLAGEN and not _verwerkt(p):
        return f"AIMM verwerkt {p['grondslag']}-jaarcijfers uit een {p['verslag']} nog niet."
    return None


def vastgesteld(publicaties):
    """De grondslag van de reeks, met per publicatie het bewijs en de reden van een uitsluiting."""
    jaarverslagen = _jaarverslagen(publicaties)
    basis = _nieuwste([p for p in jaarverslagen if p["verslag"] == "ESEF" and _verwerkt(p)]
                      or [p for p in jaarverslagen if p["grondslag"]])
    grondslag = basis and basis["grondslag"]
    bewijs = [{**p, "uitgesloten": _uitsluiting(p, grondslag)} for p in publicaties.values()
              if p["verslag"] in _JAARVERSLAGEN or (p["verslag"] in _HERZIENINGEN and _strijdig(p))]
    bewijs.sort(key=lambda p: (p["ingediend"], p["referentie"]), reverse=True)
    uitkomst = {"grondslag": grondslag, "grondslagbewijs": bewijs}
    if grondslag:
        return uitkomst
    return {**uitkomst, "grondslag_reden": bewijs[0]["uitgesloten"] if bewijs
            else "Er is geen jaarverslag met XBRL-feiten waaruit de grondslag blijkt."}
