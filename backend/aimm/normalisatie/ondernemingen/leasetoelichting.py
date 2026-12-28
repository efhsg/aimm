"""US GAAP: of de verslagen over een boekjaar financiële leases van de huurder toelichten.

De kosten van een financiële lease zijn een verplicht deel van de leasekosten (ASC 842-20-50-4). Toch is een verslag
waarvan de leasekosten zonder dat deel sluiten niet genoeg: een ander verslag over hetzelfde jaar kan de lease wel
melden, of hetzelfde verslag alleen de verplichting. Daarom mag ook geen verslag over het boekjaar een begrip voor
financiële leases bevatten, ook niet een verslag met alleen een balansstand of een kwartaalbericht. Deze vaststelling
geldt voor de aflossing en voor de jaarlast op gebruiksrechten.
"""

from collections import defaultdict
from functools import cache

from .. import koppeltabellen
from ..lezers.sec import gebruikte_begrippen, indieningen, opgeslagen_instanties, regels
from ..lezers.xbrl import US_GAAP, samengesteld
from ..xbrl import Publicatie, controleer_bedragen, verslagnaam
from .kasposten import UIT_TOELICHTING
from .tussentijds import INDIENINGEN

_US = koppeltabellen.us_gaap("ondernemingen")
_AFLOSSING = _US["kasposten"]["leases"]
_KOSTEN = _US["leasetoelichting"]["leasekosten"]
_TOEGESTAAN = frozenset(_US["leasetoelichting"]["zonder_financiele_leases"])
_FINANCIEEL = frozenset({*_US["leasetoelichting"]["financiele_leases"], _AFLOSSING, _US["vervanging"]["leaselast"]})

ALLEEN_OPERATIONEEL = ("De verslagen over dit boekjaar lichten alleen operationele leases toe, geen financiële. "
                       "Een niet-materieel bedrag is niet uitgesloten.")
_NIET_SLUITEND = "Het verslag licht zijn leasekosten niet sluitend toe. Of er financiële leases zijn, staat daardoor niet vast"


def vul_aan(jaren, opties, feiten, bestanden, dossiers):
    """Zet een open aflossing op nul in elk boekjaar zonder financiële leases, of geef de reden waarom zij open blijft.

    Al het bewijs in de levering telt, waarvoor het ook is opgehaald: `feiten` uit Companyfacts en elke bijlage in
    `bestanden`. `dossiers`: de indieningen waarvan alle bijlagen er horen te zijn; daar is een ontbrekende een gat.
    Geeft de boekjaren waarvoor de verslagen geen financiële leases toelichten.
    """
    verslagen, zonder = cache(lambda: _verslagen(feiten, bestanden, dossiers)), set()
    for rij in jaren:
        kas, gemeld = rij.get("kas") or {}, opties[rij["jaar"]]
        # Een gemelde aflossing gaat altijd voor, ook als haar bedrag niet bruikbaar is.
        if "leases" not in kas.get("ontbreekt", {}) or any(_AFLOSSING in posten for posten, _, _ in gemeld.values()):
            continue
        termen = _leasekosten(kas, gemeld)
        # Ook een verslag zonder jaarstromen meldt het boekjaar: elk feit dat erin eindigt telt, behalve een
        # verwachting voor na de indiening. Zijn de perioden of de indieningsdatum niet bekend, dan valt geen eerder
        # boekjaar af: een gat mag nooit een nul opleveren die er met het bewijs niet was.
        kasopgaven = {pub for pub, _ in gemeld}
        over_jaar = {}
        for pub, (begrippen, einden, gat) in verslagen().items():
            laatste = min(kas["datum"], pub.bekend_op or kas["datum"])
            if pub in kasopgaven or (kas["start"] <= laatste if einden is None else
                                     any(kas["start"] <= dag <= laatste for dag in einden)):
                over_jaar[pub] = begrippen, gat
        if reden := _financiele_leases(over_jaar) or (None if termen else _NIET_SLUITEND):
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


def _verslagen(feiten, bestanden, dossiers):
    """Per verslag in de levering elk standaardbegrip, de einddatums van zijn feiten (None: onbekend) en of zijn bijlagen een gat hebben."""
    begrippen, einden = defaultdict(set), defaultdict(set)
    for tag, _, r in regels(feiten):
        pub = Publicatie("", r["filed"], r["accn"], r["filed"])
        begrippen[pub].add(samengesteld(US_GAAP, tag))
        einden[pub].add(r["end"])
    # Companyfacts kan achterlopen op een bericht waarvan de instantie al is opgeslagen.
    if los := opgeslagen_instanties(bestanden) - {pub.referentie for pub in begrippen}:
        lijst = indieningen(bestanden[INDIENINGEN].inhoud) if INDIENINGEN in bestanden else ()
        datums = {i.nummer: i.ingediend for i in lijst}
        for nummer in los:
            begrippen[Publicatie("", datums.get(nummer, ""), nummer, datums.get(nummer))] = set()
    verslagen = {}
    for pub, gemeld in begrippen.items():
        gelezen, dagen, gat = gebruikte_begrippen(bestanden, pub.referentie, pub.referentie in dossiers)
        verslagen[pub] = gemeld | gelezen, None if dagen is None else einden[pub] | dagen, gat
    return verslagen


def _financiele_leases(verslagen):
    """Waarom financiële leases niet zijn uitgesloten, of None als geen enkel verslag er een begrip voor gebruikt."""
    publicaties = sorted(verslagen, key=lambda p: (p.bekend_op, p.referentie), reverse=True)
    for pub in publicaties:
        if gevonden := _FINANCIEEL & verslagen[pub][0]:
            return (f"Geen verslag over dit boekjaar meldt de aflossing, maar {verslagnaam(pub)} gebruikt wel een begrip "
                    f"dat financiële leases omvat: {min(gevonden)}")
    for pub in publicaties:
        if verslagen[pub][1]:
            return (f"De XBRL-bijlagen van {verslagnaam(pub)} zijn niet volledig aanwezig en leesbaar. Of er financiële leases zijn, "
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
