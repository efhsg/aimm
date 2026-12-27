"""De SEC-onderneming die bij een onderneming met jaarcijfers in ESEF kan horen, en wat zij indiende.

ESEF kent de LEI en de SEC een eigen nummer. Zonder CIK bij EODHD levert een naam alleen een kandidaat op; het bewijs geven de cijfers.
`tussentijds` zoekt hier de berichten van na het laatste jaarverslag, `voor_esef` de jaarverslagen van vóór het eerste.
"""

from . import koppeltabellen
from .lezers import identificatie as naamlezer
from .lezers.sec import indieningen, naamgenoten, oudere_lijsten, verslagfeiten
from .per_aandeel import _IFRS, _SOORTEN, _US

NAMEN, INDIENINGEN, LIJSTEN, ZOEKFOUT = "SEC-namen", "SEC-indieningen", "SEC-lijsten", "SEC-zoekfout"
JAARVERSLAG = {"20-F", "20-F/A", "40-F", "40-F/A"}
IFRS_WINST, _US_WINST = ({*tabel["winst"], *tabel["winst_voortgezet"]} for tabel in (_IFRS, _US))
WINST = IFRS_WINST | _US_WINST
# De winst waarmee een jaarverslag bij de SEC aan ESEF is te koppelen.
KOPPELING = koppeltabellen.ifrs("gedeeld")["winstkoppeling"]


def lijst(cik):
    return f"{INDIENINGEN} {cik}"


def instantie(nummer):
    return f"{nummer}_htm.xml"


def zoekbronnen(kenmerken, bestanden):
    """De volgende bron om de kandidaten en hun indieningen te kennen, of leeg."""
    if not kenmerken.cik and NAMEN not in bestanden:
        return {NAMEN: None}
    ciks = kandidaten(kenmerken, bestanden)
    return {INDIENINGEN: ciks} if any(lijst(cik) not in bestanden for cik in ciks) else {}


def vervolglijsten(cik, bestanden):
    """De vervolglijsten met oudere indieningen: wie veel indient, zoals een bank, heeft daar haar eerdere jaarverslagen."""
    return oudere_lijsten(bestanden[lijst(cik)].inhoud)


def kandidaten(kenmerken, bestanden):
    if kenmerken.cik:
        return [kenmerken.cik]
    gleif = bestanden.get("GLEIF")
    return naamgenoten(bestanden[NAMEN].inhoud, naamlezer.namen(bestanden["EODHD"].inhoud, gleif and gleif.inhoud))


def ingediend(cik, bestanden):
    """(elke bekende indiening, of een vervolglijst ontbreekt)."""
    ouder = vervolglijsten(cik, bestanden)
    aanwezig = [bestanden[naam].inhoud for naam in ouder if naam in bestanden]
    return [i for inhoud in (bestanden[lijst(cik)].inhoud, *aanwezig) for i in indieningen(inhoud)], len(aanwezig) < len(ouder)


def bedragen(nummer, bestanden, cik):
    """De bedragen van de groep in één indiening, ook per soort aandelen, zonder andere uitsplitsing."""
    uit = {}
    for f, waarde in verslagfeiten(bestanden[instantie(nummer)].inhoud, cik).items():
        if (f.begrip in WINST) != f.per_aandeel:
            continue
        if not f.uitsplitsing:
            uit[f.begrip, f.start, f.eind, f.valuta, "alle"] = waarde
        elif len(f.uitsplitsing) == 1 and f.uitsplitsing[0][0] == _IFRS["soortas"]:
            uit[f.begrip, f.start, f.eind, f.valuta, _SOORTEN.get(f.uitsplitsing[0][1], "onbekend")] = waarde
    return uit
