"""Publicatiekeuze en verslaggevingsgrondslag, gelijk voor elk model.

De grondslag volgt uit de taxonomie van de XBRL-feiten van de publicatie, nooit uit notering,
valuta of aanleverkanaal. De jaarcijfers komen uit ESEF als het register een publicatie van de LEI
noemt, anders uit SEC Companyfacts van de bevestigde CIK.
"""

from .identificatie import sec_bron
from .lezers.esef import register
from .lezers.sec import regels
from .lezers.xbrl import voorvoegsel

TAXONOMIEEN = {"ifrs-full": "IFRS", "us-gaap": "US GAAP"}
_JAARVERSLAGEN = {"10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A"}
# De SEC-jaarverslagen die AIMM verwerkt, met hun taxonomie.
_VERWERKT = {("us-gaap",): {"SEC 10-K", "SEC 10-K/A"}}


def esef(kenmerken, bestanden):
    """Of ESEF de publicatie levert: het register noemt minstens één verslag van de LEI."""
    if not kenmerken.lei or "ESEF-register" not in bestanden:
        return False
    try:
        return bool(register(bestanden["ESEF-register"].inhoud))
    except (KeyError, TypeError, ValueError):
        return True  # een onleesbaar register stopt in de ESEF-lezer, met haar reden


def sec(kenmerken, bestanden):
    """Het nieuwste SEC-jaarverslag in Companyfacts met de taxonomie van zijn feiten, of None.

    Alleen als ESEF de publicatie niet levert. Feiten van us-gaap én ifrs-full in hetzelfde
    verslag laten de grondslag open.
    """
    if esef(kenmerken, bestanden) or "SEC" not in bestanden or not kenmerken.cik:
        return None
    feiten = sec_bron(bestanden["SEC"], kenmerken.cik).get("facts", {})
    verslagen = {}
    for taxonomie in TAXONOMIEEN:
        for _, _, r in regels(feiten.get(taxonomie, {})):
            if r.get("form") in _JAARVERSLAGEN:
                verslag = verslagen.setdefault(r["accn"], {
                    "verslag": f"SEC {r['form']}", "indiening": r["accn"], "ingediend": r["filed"],
                    "boekjaar": r.get("fy"), "taxonomieen": set()})
                verslag["taxonomieen"].add(taxonomie)
    if not verslagen:
        return None
    bewijs = max(verslagen.values(), key=lambda v: (v["ingediend"], v["indiening"]))
    return {**bewijs, "taxonomieen": sorted(bewijs["taxonomieen"])}


def verwerkt(bewijs):
    """Of AIMM dit SEC-jaarverslag met deze taxonomie verwerkt."""
    return bewijs["verslag"] in _VERWERKT.get(tuple(bewijs["taxonomieen"]), ())


def niet_verwerkt(kenmerken, bestanden, bewijs):
    """De reeks voor een SEC-jaarverslag dat AIMM (nog) niet verwerkt, met de bewezen of open grondslag."""
    taxonomieen = bewijs["taxonomieen"]
    grondslag = TAXONOMIEEN[taxonomieen[0]] if len(taxonomieen) == 1 else None
    if grondslag:
        reden = f"AIMM verwerkt {grondslag}-jaarcijfers uit een {bewijs['verslag']} nog niet."
    else:
        reden = (f"Het {bewijs['verslag']} {bewijs['indiening']} bevat feiten van zowel us-gaap als ifrs-full. "
                 "De grondslag blijft open.")
    return {"model": kenmerken.model, "jaren": [], "bron": "SEC", "verslag": bewijs["verslag"],
            "opgehaald_op": bestanden["SEC"].opgehaald_op.isoformat(), "reden": reden,
            **vastgesteld([], bewijs)}


def vastgesteld(jaren, bewijs=None):
    """De grondslag uit de taxonomie van de gebruikte bronposten en, bij SEC, van het jaarverslag."""
    taxonomieen = {voorvoegsel(tag) for rij in jaren for tags in (rij.get("bronposten") or {}).values()
                   if isinstance(tags, list) for tag in tags} & TAXONOMIEEN.keys()
    taxonomieen |= set(bewijs["taxonomieen"]) if bewijs else set()
    uitkomst = {"grondslagbewijs": {**(bewijs or {}), "taxonomieen": sorted(taxonomieen)}}
    if len(taxonomieen) == 1:
        return {**uitkomst, "grondslag": TAXONOMIEEN[taxonomieen.pop()]}
    reden = ("De XBRL-feiten volgen zowel US GAAP als IFRS." if taxonomieen
             else "Geen XBRL-feiten van IFRS of US GAAP waaruit de grondslag blijkt.")
    return {**uitkomst, "grondslag": None, "grondslag_reden": reden}
