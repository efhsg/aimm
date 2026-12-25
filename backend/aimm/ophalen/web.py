"""Ophalen via HTTPS. Het antwoord komt ongewijzigd terug; vertalen gebeurt hier niet. Alleen de compressie onderweg gaat eraf."""

import gzip
import time
import zlib
from dataclasses import dataclass
from datetime import UTC, datetime
from http.client import HTTPException, IncompleteRead
from io import BytesIO
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MAX_BYTES = 200 * 1024 * 1024


@dataclass(frozen=True)
class Antwoord:
    opgehaald_op: datetime
    inhoud: bytes | None
    fout: str | None = None
    status: int | None = None


def haal(url: str, bron: str, user_agent: str = "AIMM", *, accept: str = "application/json",
         seconden: int = 60) -> Antwoord:
    """Eén verzoek, met één herhaling als de verbinding wegvalt. De fout noemt nooit de URL,
    want daar kan een sleutel in staan."""
    nu = datetime.now(UTC)
    verzoek = Request(url, headers={"User-Agent": user_agent, "Accept": accept, "Accept-Encoding": "gzip"})
    fout = ""
    for poging in range(2):
        try:
            with urlopen(verzoek, timeout=seconden) as antwoord:
                inhoud = antwoord.read(MAX_BYTES + 1)
                if rest := getattr(antwoord, "length", None):
                    raise IncompleteRead(inhoud, rest)
                if len(inhoud) <= MAX_BYTES and antwoord.headers.get("Content-Encoding", "").lower() == "gzip":
                    inhoud = gzip.GzipFile(fileobj=BytesIO(inhoud)).read(MAX_BYTES + 1)
            if len(inhoud) > MAX_BYTES:
                return Antwoord(nu, None, f"{bron}: antwoord te groot")
            return Antwoord(nu, inhoud)
        except HTTPError as error:
            return Antwoord(nu, None, f"{bron} gaf HTTP {error.code}", error.code)
        except (OSError, HTTPException, EOFError, zlib.error) as error:
            fout = f"{bron} niet bereikbaar ({type(error).__name__})"
            if poging == 0:
                time.sleep(2)
    return Antwoord(nu, None, fout)
