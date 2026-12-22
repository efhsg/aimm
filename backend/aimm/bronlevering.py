"""De centrale opvraag van financiële bronleveringen: onderdeel van de applicatie, los van de webserver.

Zonder webframework en zonder database, zodat zowel Verdienkracht (app.py) als de beheeropdracht voor
de gedeelde broncache (scripts/broncache.py) dezelfde beslissing over hergebruik of ophalen gebruiken.
"""

from dataclasses import dataclass

from .ophalen import haal_aanvulling, haal_jaarcijfers
from . import normalisatie


@dataclass(frozen=True)
class Bronlevering:
    """Wat `lever` deed: een levering hergebruikt, na identificatie gedeeld of opgehaald.

    `vervangt` noemt de sleutels die volgens deze opvraag dezelfde onderneming aanduiden als `sleutel`:
    de door `controleer_koppeling` geaccepteerde registratie en wat Normalisatie uit de identificatie
    bevestigt. Opslag legt ze bij publicatie vast."""
    soort: str
    sleutel: str | None
    levering: object
    opgevraagd: tuple[str, ...] = ()
    vervangt: tuple[str, ...] = ()


def lever(opslag, isin, code, *, ververs=False):
    """De enige ingang voor het ophalen van financiële bronleveringen, voor één verzoek.

    Eerst vraagt zij Opslag wat beschikbaar is voor het verzoek en een bestaande registratie, ook bij
    verversen. Een lees- of koppelingsfout stopt daar, zonder opvraag. Een bruikbare levering wordt
    hergebruikt, behalve bij uitdrukkelijk verversen. Daarna volgen de identificatie en de controle
    van de koppeling. Heeft de onderneming al een bruikbare levering, dan deelt deze notering die.
    Alleen anders volgt de volledige levering. De aanroeper bepaalt met `opslag` waar zij staat:
    `beschikbaar(isin, code)`, `bevestiging(sleutel)`, `onderneming(sleutel, vervangt)`, `voorgangers(sleutel)`,
    `deel(sleutel, isin, code, bestanden, kenmerken, vervangt)`, `bewaar_bestand(naam, bestand)` en
    `bewaar(sleutel, isin, code, bestanden, bijlagen, kenmerken, vervangt)`.

    Levert een notering alleen een CIK op waarvan Opslag een bevestigde overgang naar een LEI kent, dan
    neemt de levering de identificatiebestanden van die bevestiging over (`bevestiging`); Normalisatie
    toetst ze en de publicatiekeuze volgt dezelfde LEI.
    """
    registratie, bestaand = opslag.beschikbaar(isin, code)
    if bestaand is not None and not ververs:
        return Bronlevering("hergebruikt", registratie, bestaand)
    opgevraagd = []
    try:
        opgevraagd.append("EODHD")
        bestanden = haal_jaarcijfers(code)
        kenmerken = normalisatie.identiteit(bestanden, isin, code)
        for bron, identificatie in normalisatie.identificatiebronnen(kenmerken, isin).items():
            opgevraagd.append(bron)
            bestanden.update(haal_aanvulling(bron, identificatie))
            kenmerken = normalisatie.identiteit(bestanden, isin, code)
        if (vorige := normalisatie.opvolging(kenmerken)) and (bevestiging := opslag.bevestiging(vorige)):
            bestanden.update(normalisatie.koppelbestanden(bevestiging))
            kenmerken = normalisatie.identiteit(bestanden, isin, code)
        sleutel = normalisatie.onderneming(isin, [kenmerken])
        normalisatie.controleer_koppeling(registratie, sleutel, kenmerken)
        vervangt = tuple(sorted(({registratie} | normalisatie.voorgangers(kenmerken)) - {None, sleutel}))
        # Dezelfde toets tegen wat Opslag al over deze onderneming weet, vóór elke verdere opvraag.
        normalisatie.controleer_koppeling(opslag.onderneming(sleutel, vervangt), sleutel, kenmerken)
        normalisatie.controleer_voorgangers(opslag.voorgangers(sleutel), kenmerken)
        if not ververs and (gedeeld := opslag.deel(sleutel, isin, code, bestanden, kenmerken, vervangt)) is not None:
            return Bronlevering("gedeeld", sleutel, gedeeld, tuple(opgevraagd), vervangt)
        if reden := normalisatie.zonder_jaarstukken(kenmerken):
            raise ValueError(reden)

        # Elke bron eenmaal; Normalisatie kiest de volgende op grond van wat er al is.
        while bronnen := {b: i for b, i in normalisatie.aanvullende_bronnen(kenmerken, bestanden).items()
                          if b not in opgevraagd}:
            for bron, identificatie in bronnen.items():
                opgevraagd.append(bron)
                bestanden.update(haal_aanvulling(bron, identificatie))
        # Sla elk rapport op zodra het binnenkomt en bewaar alleen de verwijzingen voor de levering.
        bijlagen = []
        for bron, identificatie in normalisatie.bijlagen(kenmerken, bestanden).items():
            opgevraagd.append(bron)
            for naam, bestand in haal_aanvulling(bron, identificatie):
                bijlagen.append(opslag.bewaar_bestand(naam, bestand))
                # Een bijlage vervangt een eerder bestand met dezelfde naam, zoals het register bij zijn pakketten.
                bestanden.pop(naam, None)
        levering = opslag.bewaar(sleutel, isin, code, bestanden, bijlagen, kenmerken, vervangt)
    except Exception as fout:
        # Ook bij een onderbreking blijft zichtbaar welke bronnen al zijn opgevraagd.
        fout.add_note(f"Opgevraagd: {', '.join(opgevraagd) or 'geen'}.")
        raise
    return Bronlevering("opgehaald", sleutel, levering, tuple(opgevraagd), vervangt)
