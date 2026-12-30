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
from dataclasses import dataclass, field

from .opdracht import rolvragen
from .raadpleging import Raadpleging
from .verwijzing import zonder_links

WACHT, MAXIMUM = 60, 20 * 60  # seconden: één antwoord van het programma, de hele beurt
_TIK = 0.4  # seconden tot het volgende teken van leven
_BLOKKEN = _TEGENVRAAG, _HERKOMST, _VERVOLG = "tegenvraag", "herkomst", "vervolg"  # voor AIMM, geen deel van het antwoord


def _opening(*namen):
    """De ene herkenning van zo'n blok, terwijl het antwoord binnenkomt en daarna: drie backticks, eventueel spaties op dezelfde regel, en de
    naam in kleine letters of hoofdletters. Hier eindigt zij: elke andere opmaak blijft gewone antwoordtekst."""
    return rf"```[ \t]*(?i:{'|'.join(namen)})"


_VOLGEND = rf"(?:{_opening(*_BLOKKEN)}|```[a-z])"  # een nieuw blok, ook een gewoon codeblok
_VRAGEN = 3  # vervolgvragen die de belegger hooguit ziet
_LINKBEGIN = re.compile(r"\[[^\[\]\n]*(?:\](?:\([^()\s]*)?)?\Z")


@dataclass(frozen=True)
class Antwoord:
    """De uitkomst van een beurt: `klaar`, `gestopt` of `mislukt`. De tekst zelf ging al via `deel`."""
    status: str
    fout: str | None = None
    tegenvraag: dict | None = None
    sessie_verloren: bool = False
    vervolg: list | None = None  # de vragen die de specialist voorstelt: `vraag`, `reden` en `rol`
    context: dict | None = None  # het gebruikte deel van het geheugen van dit gesprek
    limieten: dict = field(default_factory=dict)  # wat de dienst tijdens de beurt over het abonnement meldde, per duur


class Gestopt(Exception):
    pass


class Mislukt(Exception):
    def __init__(self, tekst, sessie_verloren=False):
        super().__init__(tekst)
        self.sessie_verloren = sessie_verloren


class Programma:
    naam: str

    def __init__(self, deel=lambda _: True, geraadpleegd=lambda _: None, gemeld=lambda _: None):
        self._deel, self._geraadpleegd, self._gemeld, self.raadpleging = deel, geraadpleegd, gemeld, Raadpleging()
        self._proces, self._berichten, self._verstuurd, self._tik = None, queue.Queue(), 0, 0.0
        self.context, self.limieten = None, {}  # wat de dienst zelf over haar verbruik meldt; blijft leeg als zij dat niet doet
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

    def deel_mee(self, tekst):
        """Een mededeling van de specialist over haar onderzoek, als gewone tekst. Zij hoort niet bij het antwoord."""
        if tekst := " ".join(re.sub(r"[*`]", "", zonder_links(tekst.replace("\0", ""))).split()):
            self._gemeld(tekst)

    def rond_uit(self, bericht, klaar):
        """Stuur na het antwoord of na stoppen nog één bericht en geef het bericht terug dat `klaar(bericht)` herkent, of None als dat uitblijft."""
        self._deel = lambda _: True
        try:
            self.schrijf(bericht)
            einde = time.monotonic() + 5
            while not klaar(antwoord := self.volgende(einde)):
                pass
            return antwoord
        except Mislukt:
            return None

    def meet(self, meting):
        """Doe een meting van het verbruik. Heeft de melding een andere vorm dan AIMM kent, dan blijft het verbruik onbekend: het antwoord
        hangt er nooit van af."""
        try:
            return meting()
        except (AttributeError, ArithmeticError, LookupError, TypeError, ValueError):
            return None

    def mislukt(self, reden):
        """De beurt eindigt zonder volledig antwoord. Wat er al staat, gaat eerst nog door."""
        self.geef_door(_zichtbaar(self.ruw))
        raise Mislukt(reden)

    def voltooi(self):
        tekst, tegenvraag, herkomst, vervolg = splits(self.ruw)
        if not tekst.strip() and not tegenvraag:
            raise Mislukt(f"{self.naam} gaf geen antwoord.")
        self.raadpleging.benoem(herkomst)
        self.meld_raadpleging()
        self.geef_door(tekst)
        return Antwoord("klaar", tegenvraag=tegenvraag, vervolg=vervolg)


def _zichtbaar(ruw):
    """De tekst tot het eerste blok voor AIMM, ook als het begin van dat blok nog binnenkomt. Een link wacht tot zij compleet is."""
    if blok := re.search(_opening(*_BLOKKEN), ruw):
        return ruw[:blok.start()]
    if (begin := re.search(r"(?:`{1,2}|```[ \t]*([a-zA-Z]*))\Z", ruw)) and any(naam.startswith((begin[1] or "").lower()) for naam in _BLOKKEN):
        ruw = ruw[:begin.start()]
    return _LINKBEGIN.sub("", ruw)


def splits(ruw):
    """Het antwoord, de tegenvraag, de regels over de herkomst van de geopende pagina's en de vervolgvragen. Zonder leesbare tegenvraag blijft
    haar blok in de tekst staan. Bij een tegenvraag is de belegger aan zet en vervallen de vervolgvragen."""
    ruw, herkomst = _neem_uit(ruw, lambda tekst: _blok(_HERKOMST, tekst))
    ruw, vragen = _neem_uit(ruw, _vervolgblok)
    herkomst, vervolg = "\n".join(herkomst), _vragen("\n".join(vragen)) if vragen else None
    if not (blok := _blok(_TEGENVRAAG, ruw)):
        return ruw, None, herkomst, vervolg
    regels = [r.strip() for r in zonder_links(blok[1]).splitlines() if r.strip()]
    vraag = " ".join(r for r in regels if not r.startswith("- "))
    if not vraag:
        return ruw, None, herkomst, vervolg
    return ruw[:blok.start()], {"vraag": vraag, "opties": [r[2:].strip() for r in regels if r.startswith("- ")]}, herkomst, None


def _neem_uit(ruw, zoek):
    """De tekst zonder dit blok, ook als de specialist het herhaalt, en de inhoud van elk ervan."""
    delen = []
    while blok := zoek(ruw):
        ruw = (ruw[:blok.start()] + ruw[blok.end():]).rstrip()
        delen.append(blok[1] or "")
    return ruw, delen


def _blok(naam, ruw):
    return re.search(rf"{_opening(naam)}[^\n]*\n(.*?)(?:(?={_VOLGEND})|```|\Z)", ruw, flags=re.S)


def _vervolgblok(ruw):
    """Het eerste blok met vervolgvragen. Sluit de specialist het niet, dan eindigt het vóór een volgend blok of vóór de eerste alinea
    die er niet op lijkt: die horen er niet bij."""
    begin = rf"{_opening(_VERVOLG)}[^\n`]*(?:\n((?:(?!```).)*?))?"
    eerste = re.search(rf"{begin}(?:(?!{_VOLGEND})```|(?={_VOLGEND})|\Z)", ruw, flags=re.S)
    if eerste and eerste[0].endswith("```"):
        return eerste
    return re.search(rf"{begin}(?:(?={_VOLGEND})|(?=\n[ \t]*\n[^|\n]+(?:\n|\Z))|\Z)", ruw, flags=re.S)


def _vragen(blok):
    """Per leesbare regel `vraag | reden | AI-rol` een vraag. Reden en rol mogen ontbreken; een onbekende rol vervalt."""
    rollen, vragen = {naam.casefold(): naam for naam in rolvragen()}, []
    for regel in zonder_links(blok).splitlines():
        vraag, *rest = [deel.strip() for deel in re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", regel).strip().strip("|").split("|")]
        if not re.search(r"\w", vraag) or not rest and not vraag.endswith("?"):
            continue
        rol = rollen.get(rest[-1].strip(".*").casefold()) if rest else None
        reden = rest[0] if len(rest) > 1 or rest and not rol else ""
        vragen.append({"vraag": vraag, "reden": reden, "rol": rol})
    return vragen[:_VRAGEN]
