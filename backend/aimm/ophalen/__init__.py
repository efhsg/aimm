"""Jaarleveringen ophalen op basis van een bronidentificatie."""

import os
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from pathlib import Path

from ..brondata import Bronbestand
from .eodhd import Eodhd
from .sec import Sec
from . import afm, esef, eurex, financedatabase, sec as sec_bron
from .rente import rente


def zoek_noteringen(tekst: str, beurs: str | None = None):
    return Eodhd(os.environ["EODHD_API_KEY"]).zoek(tekst, beurs)


def zoek_koppeling(isin: str):
    return Eodhd(os.environ["EODHD_API_KEY"]).koppeling(isin)


def zoek_cusips() -> Iterable[bytes]:
    """De SEC-bestanden met ticker en CUSIP per Amerikaans genoteerd effect, de nieuwste eerst. ValueError bij het lezen als de SEC niet levert."""
    return Sec(os.getenv("SEC_CONTACT", "")).mislukte_leveringen()


def zoek_kenmerken(code: str):
    return Eodhd(os.environ["EODHD_API_KEY"]).kenmerken(code)


def zoek_isins(leis: set[str]):
    return esef.isins(leis, seconden=10)


def haal_prijsbron(soort: str, identificatie: str | tuple[str, str]) -> Bronbestand:
    """Eén klein bestand bij de notering, of de rente in een valuta. ValueError met de reden als de bron niets levert."""
    eodhd = Eodhd(os.environ["EODHD_API_KEY"])
    if soort == "koersen":
        antwoord = eodhd.koersen(identificatie)
    elif soort == "splitsingen":
        antwoord = eodhd.splitsingen(*identificatie)
    elif soort == "dividenden":
        antwoord = eodhd.dividenden(identificatie)
    elif soort == "effect":
        antwoord = esef.effect(identificatie, seconden=10)
    elif soort == "rente":
        antwoord = rente(*identificatie)
    elif soort == "handel":
        antwoord = esef.handel(identificatie, seconden=20)
    else:
        raise ValueError(f"Onbekende bron: {soort}")
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout or "De bron kon geen gegevens leveren.")
    return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)


def haal_beursberichten(dag: date) -> Bronbestand:
    """De openbare beursberichten van één kalenderdag, zonder iets over de belegger in de opvraag. ValueError met de reden als de bron niets levert."""
    antwoord = eurex.berichten(dag)
    if antwoord.inhoud is None:
        raise ValueError(antwoord.fout)
    return Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)


# De bronnen waarvan één vraag één bestand onder dezelfde naam geeft.
_ENKEL = {"EODHD-zoeken": zoek_noteringen, "EODHD-koppeling": zoek_koppeling, "FinanceDatabase": financedatabase.regels, "AFM": afm.vermeldingen}

# Per bron het bestand waarmee een eerdere levering haar verslagen beschreef; `ongewijzigd` vergelijkt daarmee.
BESCHRIJVING = {"ESEF": "ESEF-register"}
_BERICHT = ("_htm.xml",)
# Van deze indieningen volstaat de XBRL-instantie.
_INSTANTIES = ("SEC-berichten", "SEC-jaarverslagen")


def ongewijzigd(bron: str, identificatie, eerdere: Sequence[dict[str, dict]], beschreven: Mapping[str, bytes]) -> dict[str, list[dict]]:
    """Welke bestanden uit eerdere leveringen deze bron nu ongewijzigd noemt, en welke labelbestanden gelden als de
    taxonomie niet levert: per bestand de verwijzingen, de nieuwste eerst. Alleen gegevens; de aanroeper laat Opslag ze
    lezen. `eerdere` noemt per levering haar verwijzingen, `beschreven` de inhoud van hun bestanden uit `BESCHRIJVING`, per SHA-256."""
    if bron == "ESEF":
        return esef.ongewijzigd(identificatie[1], eerdere, beschreven)
    if bron == "SEC-bijlagen":
        return sec_bron.ongewijzigd(identificatie[1], eerdere)
    if bron in _INSTANTIES:
        return sec_bron.ongewijzigd([d for dossiers in identificatie.values() for d in dossiers], eerdere, _BERICHT)
    return {}


def haal_aanvulling(bron: str, identificatie, bewaard: Mapping[str, Bronbestand] = {},
                    sloten: Sequence[Path] = ()) -> Iterable[tuple[str, Bronbestand]]:
    """De bestanden van deze bron. Wat zij ongewijzigd noemt, staat gelezen in `bewaard` en wordt niet opgevraagd;
    een labelbestand daaruit geldt alleen als de taxonomie niet levert. Het ESEF-register vraagt `sloten`: paden die elk
    ophaalproces deelt, zodat alle processen samen de grens van dat register aanhouden."""
    if bron in _ENKEL:
        antwoord = _ENKEL[bron](identificatie)
        if antwoord.inhoud is None:
            raise ValueError(f"{antwoord.fout}.")
        return {bron: Bronbestand(antwoord.opgehaald_op, antwoord.inhoud)}.items()
    if bron == "ESEF":
        return esef.levering(*identificatie, bewaard, sloten)
    if bron == "ESEF-register":
        return esef.register(str(identificatie), sloten).items()
    if bron == "GLEIF":
        return esef.identificatie(str(identificatie)).items()
    if bron in ("SEC", "SEC-bijlagen", "SEC-namen", "SEC-indieningen", "SEC-lijsten", *_INSTANTIES):
        sec = Sec(os.getenv("SEC_CONTACT", ""))
        if bron == "SEC-namen":
            return sec.namen().items()
        if bron == "SEC-indieningen":
            return sec.lijsten(identificatie).items()
        if bron == "SEC-lijsten":
            return sec.vervolglijsten(identificatie).items()
        if bron in _INSTANTIES:
            return [b for cik, dossiers in identificatie.items()
                    for b in sec.bijlagen(cik, dossiers, bewaard, _BERICHT).items()]
        if bron == "SEC-bijlagen":
            return sec.bijlagen(*identificatie, bewaard).items()
        return sec.levering(int(identificatie)).items()
    raise ValueError(f"Onbekende bron: {bron}")
