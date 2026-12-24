"""Jaarleveringen ophalen op basis van een bronidentificatie."""

import os
from collections.abc import Iterable, Sequence

from ..brondata import Bewaard, Bronbestand
from .eodhd import Eodhd
from .sec import Sec
from . import esef


def zoek_noteringen(tekst: str, beurs: str | None):
    return Eodhd(os.environ["EODHD_API_KEY"]).zoek(tekst, beurs)


def haal_jaarcijfers(code: str) -> dict[str, Bronbestand]:
    antwoord = Eodhd(os.environ["EODHD_API_KEY"]).jaarcijfers(code)
    if antwoord.inhoud is None:
        raise ValueError("EODHD kon geen jaarcijfers leveren.")
    return {"EODHD": Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}


def haal_prijsbron(soort: str, identificatie: str | tuple[str, str]) -> Bronbestand:
    """Eén klein bestand bij de notering. ValueError met de reden als de bron niets levert."""
    eodhd = Eodhd(os.environ["EODHD_API_KEY"])
    if soort == "koersen":
        antwoord = eodhd.koersen(identificatie)
    elif soort == "splitsingen":
        antwoord = eodhd.splitsingen(*identificatie)
    elif soort == "dividenden":
        antwoord = eodhd.dividenden(identificatie)
    elif soort == "effect":
        antwoord = esef.effect(identificatie, seconden=10)
    elif soort == "handel":
        antwoord = esef.handel(identificatie, seconden=20)
    else:
        raise ValueError(f"Onbekende bron: {soort}")
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "De bron kon geen gegevens leveren.")
    return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)


def haal_aanvulling(bron: str, identificatie, eerdere: Sequence[dict[str, Bewaard]] = ()) -> Iterable[tuple[str, Bronbestand]]:
    """De bestanden van deze bron. `eerdere` noemt per eerdere levering, de nieuwste eerst, haar bestanden: een verslag
    dat de bron ongewijzigd noemt, komt daaruit, met zijn eigen ophaaltijd. Elke lijst wordt opnieuw opgehaald."""
    if bron == "ESEF":
        return esef.levering(*identificatie, eerdere)
    if bron == "ESEF-register":
        return esef.register(str(identificatie)).items()
    if bron == "GLEIF":
        return esef.identificatie(str(identificatie)).items()
    if bron in ("SEC", "SEC-bijlagen", "SEC-namen", "SEC-indieningen", "SEC-berichten"):
        sec = Sec(os.getenv("SEC_CONTACT", ""))
        if bron == "SEC-namen":
            return sec.namen().items()
        if bron == "SEC-indieningen":
            return sec.lijsten(identificatie).items()
        if bron == "SEC-berichten":
            return [b for cik, dossiers in identificatie.items()
                    for b in sec.bijlagen(cik, dossiers, ("_htm.xml",), eerdere=eerdere).items()]
        if bron == "SEC-bijlagen":
            return sec.bijlagen(*identificatie, eerdere=eerdere).items()
        return sec.levering(int(identificatie)).items()
    raise ValueError(f"Onbekende bron: {bron}")
