"""US GAAP: of de verslagen over een boekjaar financiële leases van de huurder toelichten.

De kosten van een financiële lease zijn een verplicht deel van de leasekosten (ASC 842-20-50-4). Toch is een verslag
waarvan de leasekosten zonder dat deel sluiten niet genoeg: een ander verslag over hetzelfde jaar kan de lease wel
melden, of hetzelfde verslag alleen de verplichting. Daarom mag ook geen verslag over het boekjaar een begrip voor
financiële leases bevatten. Deze vaststelling geldt voor de aflossing en voor de jaarlast op gebruiksrechten.
"""

from functools import cache

from .. import koppeltabellen
from ..xbrl import controleer_bedragen, verslagnaam
from .kasposten import UIT_TOELICHTING

_US = koppeltabellen.us_gaap("ondernemingen")
_AFLOSSING = _US["kasposten"]["leases"]
_KOSTEN = _US["leasetoelichting"]["leasekosten"]
_TOEGESTAAN = frozenset(_US["leasetoelichting"]["zonder_financiele_leases"])
_FINANCIEEL = frozenset({*_US["leasetoelichting"]["financiele_leases"], _AFLOSSING, _US["vervanging"]["leaselast"]})

ALLEEN_OPERATIONEEL = ("De verslagen over dit boekjaar lichten alleen operationele leases toe, geen financiële. "
                       "Een niet-materieel bedrag is niet uitgesloten.")
_NIET_SLUITEND = "Het verslag licht zijn leasekosten niet sluitend toe. Of er financiële leases zijn, staat daardoor niet vast"


def vul_aan(jaren, opties, begrippen):
    """Zet een open aflossing op nul in elk boekjaar zonder financiële leases, of geef de reden waarom zij open blijft.

    `begrippen(publicatie)`: elk standaardbegrip in haar bijlagen, of None als die ontbreken of onleesbaar zijn.
    Geeft de boekjaren waarvoor de verslagen geen financiële leases toelichten.
    """
    begrippen, zonder = cache(begrippen), set()
    for rij in jaren:
        kas, gemeld = rij.get("kas") or {}, opties[rij["jaar"]]
        # Een gemelde aflossing gaat altijd voor, ook als haar bedrag niet bruikbaar is.
        if "leases" not in kas.get("ontbreekt", {}) or any(_AFLOSSING in posten for posten, _, _ in gemeld.values()):
            continue
        termen = _leasekosten(kas, gemeld)
        if reden := _financiele_leases({pub for pub, _ in gemeld}, begrippen) or (None if termen else _NIET_SLUITEND):
            kas["ontbreekt"]["leases"] = reden
            continue
        del kas["ontbreekt"]["leases"]
        kas["bedragen"]["leases"] = "0"
        kas["uitleg"]["leases"] = ALLEEN_OPERATIONEEL
        # De leasekosten onderbouwen de nul; ze tellen niet mee.
        kas["herkomst"]["leases"] = {"strategie": "leasekosten_zonder_financiele_leases", "referentie": kas["referentie"],
                                     "termen": termen}
        kas.setdefault("markeringen", {})["leases"] = [UIT_TOELICHTING]
        zonder.add(rij["jaar"])
    return zonder


def _financiele_leases(publicaties, begrippen):
    """Waarom financiële leases niet zijn uitgesloten, of None als geen enkel verslag er een begrip voor gebruikt."""
    publicaties = sorted(publicaties, key=lambda p: (p.bekend_op, p.referentie), reverse=True)
    for pub in publicaties:
        if gevonden := _FINANCIEEL & (begrippen(pub) or set()):
            return (f"Geen verslag over dit boekjaar meldt de aflossing, maar {verslagnaam(pub)} gebruikt wel een begrip "
                    f"dat financiële leases omvat: {min(gevonden)}")
    for pub in publicaties:
        if begrippen(pub) is None:
            return (f"De XBRL-bijlagen van {verslagnaam(pub)} ontbreken of zijn onleesbaar. Of er financiële leases zijn, "
                    "staat daardoor niet vast")
    return None


def _leasekosten(kas, gemeld):
    """De leasekosten en hun delen uit het verslag van de kasopgave, of None als zij niet zonder financieel deel sluiten."""
    # Bij meer verslagen met dezelfde kasopgave is er geen enkel verslag dat haar levert.
    eigen = [g for (pub, sleutel), g in gemeld.items()
             if pub.referentie == kas["referentie"] and sleutel == (kas["start"], kas["datum"], kas["valuta"])]
    if len(eigen) != 1:
        return None
    (posten, staten, feiten), = eigen
    relaties = [delen for _, som in staten.values() if (delen := som.get(_KOSTEN))]
    if not relaties or any(delen.keys() - _TOEGESTAAN or controleer_bedragen({_KOSTEN: delen}, [_KOSTEN, *delen], posten, feiten)
                           for delen in relaties):
        return None
    return [[tag, 0, {"referentie": kas["referentie"], "waarde": str(feiten[tag][0])}] for tag in (_KOSTEN, *relaties[0])]
