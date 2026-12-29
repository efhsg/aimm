"""Wat voor elke dienst geldt: haar programma draaien, het antwoord doorgeven terwijl het groeit en het afronden.

Een dienst is een `Programma` met een `naam`, `modellen()` en `beurt(…)`. Zij vertaalt de berichten van haar programma. Hier staat wat
bij elke dienst gelijk is: het teken van leven, de tijdslimiet, stoppen en de blokken die de specialist voor AIMM onder het antwoord zet.
"""

import json
import queue
import re
import subprocess
import threading
import time
from dataclasses import dataclass

from .raadpleging import Raadpleging
from .verwijzing import zonder_links

WACHT, MAXIMUM = 60, 20 * 60  # seconden: één antwoord van het programma, de hele beurt
_TIK = 0.4  # seconden tot het volgende teken van leven
_TEGENVRAAG, _HERKOMST = "```tegenvraag", "```herkomst"  # blokken voor AIMM, geen deel van het antwoord
_LINKBEGIN = re.compile(r"\[[^\[\]\n]*(?:\](?:\([^()\s]*)?)?\Z")


@dataclass(frozen=True)
class Antwoord:
    """De uitkomst van een beurt: `klaar`, `gestopt` of `mislukt`. De tekst zelf ging al via `deel`."""
    status: str
    fout: str | None = None
    tegenvraag: dict | None = None
    sessie_verloren: bool = False


class Gestopt(Exception):
    pass


class Mislukt(Exception):
    def __init__(self, tekst, sessie_verloren=False):
        super().__init__(tekst)
        self.sessie_verloren = sessie_verloren


class Programma:
    naam: str

    def __init__(self, deel=lambda _: True, geraadpleegd=lambda _: None):
        self._deel, self._geraadpleegd, self.raadpleging = deel, geraadpleegd, Raadpleging()
        self._proces, self._berichten, self._verstuurd, self._tik = None, queue.Queue(), 0, 0.0
        self.ruw = ""  # het antwoord tot nu toe, met de blokken voor AIMM; groeit alleen aan

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if not self._proces:
            return
        self._proces.terminate()
        try:
            self._proces.wait(5)
        except subprocess.TimeoutExpired:
            self._proces.kill()
            self._proces.wait()

    def start(self, opdracht, thuis, omgeving):
        """Start het programma in een lege werkmap. Het krijgt alleen deze omgeving: geen sleutels van AIMM, database of broncache."""
        werkmap = thuis / "werkmap"
        try:
            werkmap.mkdir(exist_ok=True)
            self._proces = subprocess.Popen(
                opdracht, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                cwd=werkmap, env={"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(thuis), **omgeving})
        except OSError as fout:
            raise Mislukt(f"{self.naam} start niet ({fout.strerror}).") from None
        threading.Thread(target=self._lees, daemon=True).start()

    def _lees(self):
        for regel in self._proces.stdout:
            try:
                self._berichten.put(json.loads(regel))
            except ValueError:
                continue
        self._berichten.put(None)

    def schrijf(self, bericht):
        try:
            self._proces.stdin.write(json.dumps(bericht) + "\n")
            self._proces.stdin.flush()
        except OSError:
            raise Mislukt(f"{self.naam} stopte onverwacht.") from None

    def volgende(self, einde):
        """Het volgende bericht. Ook zonder bericht gaat regelmatig een teken van leven naar de aanroeper."""
        while True:
            if (nu := time.monotonic()) >= self._tik:
                self._tik = nu + _TIK
                self.geef_door(_zichtbaar(self.ruw))
            if nu > einde:
                raise Mislukt(f"{self.naam} antwoordde niet op tijd.")
            try:
                bericht = self._berichten.get(timeout=_TIK)
            except queue.Empty:
                continue
            if bericht is None:
                raise Mislukt(f"{self.naam} stopte onverwacht.")
            if (weigering := self.weiger(bericht)) is None:
                return bericht
            self.schrijf(weigering)

    def weiger(self, bericht):
        """Het antwoord als het programma zelf iets vraagt, zoals toestemming. AIMM geeft die nooit. None bij een gewoon bericht."""

    def geef_door(self, tekst):
        """Geef door wat de aanroeper nog niet heeft. De tekst groeit alleen aan."""
        nieuw = tekst[self._verstuurd:]
        self._verstuurd += len(nieuw)
        if not self._deel(nieuw):
            raise Gestopt

    def meld_raadpleging(self):
        self._geraadpleegd(self.raadpleging.stand())

    def breek_af(self, bericht, klaar):
        """Laat het programma de beurt afsluiten, zodat de sessie bruikbaar blijft. `klaar(bericht)` herkent het einde."""
        self._deel = lambda _: True
        try:
            self.schrijf(bericht)
            einde = time.monotonic() + 5
            while not klaar(self.volgende(einde)):
                pass
        except Mislukt:
            pass

    def mislukt(self, reden):
        """De beurt eindigt zonder volledig antwoord. Wat er al staat, gaat eerst nog door."""
        self.geef_door(_zichtbaar(self.ruw))
        raise Mislukt(reden)

    def voltooi(self):
        tekst, tegenvraag, herkomst = splits(self.ruw)
        if not tekst.strip() and not tegenvraag:
            raise Mislukt(f"{self.naam} gaf geen antwoord.")
        self.raadpleging.benoem(herkomst)
        self.meld_raadpleging()
        self.geef_door(tekst)
        return Antwoord("klaar", tegenvraag=tegenvraag)


def _zichtbaar(ruw):
    """De tekst tot het eerste blok voor AIMM, ook als het begin van dat blok nog binnenkomt. Een link wacht tot zij compleet is."""
    if blok := re.search(f"{_TEGENVRAAG}|{_HERKOMST}", ruw):
        return ruw[:blok.start()]
    if (begin := re.search(r"`{1,3}[a-z]*\Z", ruw)) and any(blok.startswith(begin[0]) for blok in (_TEGENVRAAG, _HERKOMST)):
        ruw = ruw[:begin.start()]
    return _LINKBEGIN.sub("", ruw)


def splits(ruw):
    """Het antwoord, de tegenvraag en de regels over de herkomst van de geopende pagina's. Zonder leesbare tegenvraag blijft haar blok in de tekst staan."""
    herkomst = ""
    if blok := _blok(_HERKOMST, ruw):
        ruw, herkomst = (ruw[:blok.start()] + ruw[blok.end():]).rstrip(), blok[1]
    if not (blok := _blok(_TEGENVRAAG, ruw)):
        return ruw, None, herkomst
    regels = [r.strip() for r in zonder_links(blok[1]).splitlines() if r.strip()]
    vraag = " ".join(r for r in regels if not r.startswith("- "))
    if not vraag:
        return ruw, None, herkomst
    return ruw[:blok.start()], {"vraag": vraag, "opties": [r[2:].strip() for r in regels if r.startswith("- ")]}, herkomst


def _blok(naam, ruw):
    return re.search(rf"{naam}[^\n]*\n(.*?)(?:```|\Z)", ruw, flags=re.S)
