"""Eén beurt met Codex via `codex app-server`, in de eigen sessie van AIMM en op Erwins abonnement.

Het programma krijgt een lege werkmap en een omgeving zonder sleutels, database of broncache. Alle gereedschappen van
Codex staan uit en opgeslagen API-sleutels tellen niet. Begint Codex toch aan iets anders dan schrijven, dan stopt de beurt.
De versie van Codex staat vast in backend/Dockerfile; toets bij een nieuwe versie opnieuw welk gereedschap het model krijgt.
"""

import json
import queue
import re
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from .verwijzing import zonder_links

LOGIN = Path("/data/codex")  # login en sessies van AIMM, op een eigen volume
_UIT = ("shell_tool", "unified_exec", "view_image", "multi_agent", "goals", "sleep_tool", "apps", "plugins", "image_generation",
        "browser_use", "computer_use", "in_app_browser", "hooks", "tool_suggest", "shell_snapshot", "code_mode_host",
        "skill_mcp_dependency_install")
_PROGRAMMA = ["codex", "app-server", "--forced-login-method", "chatgpt", *(d for f in _UIT for d in ("--disable", f)),
              "-c", 'web_search="disabled"', "-c", "skills.include_instructions=false", "-c", "project_doc_max_bytes=0"]
_SCHRIJVEN = {"userMessage", "agentMessage", "reasoning", "plan", "contextCompaction"}
_TIK, _WACHT, _MAXIMUM = 0.4, 60, 20 * 60  # seconden: teken van leven, één antwoord van het programma, de hele beurt
_BLOK = "```tegenvraag"
_LINKBEGIN = re.compile(r"\[[^\[\]\n]*(?:\](?:\([^()\s]*)?)?\Z")


@dataclass(frozen=True)
class Antwoord:
    """De uitkomst van een beurt: `klaar`, `gestopt` of `mislukt`. De tekst zelf ging al via `deel`."""
    status: str
    fout: str | None = None
    tegenvraag: dict | None = None
    sessie_verloren: bool = False


class _Gestopt(Exception):
    pass


class _Mislukt(Exception):
    def __init__(self, tekst, sessie_verloren=False):
        super().__init__(tekst)
        self.sessie_verloren = sessie_verloren


def voer_uit(tekst, sessie, begonnen, deel):
    """Stuur `tekst` in de sessie, of in een nieuwe als `sessie` None is.

    `begonnen(sessie, model)` meldt de sessie zodra Codex de beurt aanneemt. `deel(tekst)` krijgt elke fractie van een
    seconde de nieuwe tekst, ook als die leeg is, en geeft False als de beurt moet stoppen."""
    try:
        with _Server(deel) as server:
            return server.beurt(tekst, sessie, begonnen)
    except _Gestopt:
        return Antwoord("gestopt")
    except _Mislukt as fout:
        return Antwoord("mislukt", str(fout), sessie_verloren=fout.sessie_verloren)


class _Server:
    def __init__(self, deel):
        self._deel, self._nummer, self._berichten, self._eerder = deel, 0, queue.Queue(), []
        self._ruw, self._verstuurd, self._tik = "", 0, 0.0

    def __enter__(self):
        werkmap = LOGIN / "werkmap"
        try:
            werkmap.mkdir(exist_ok=True)
            self._proces = subprocess.Popen(
                _PROGRAMMA, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                cwd=werkmap, env={"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(LOGIN), "CODEX_HOME": str(LOGIN)})
        except OSError as fout:
            raise _Mislukt(f"Codex start niet ({fout.strerror}).") from None
        threading.Thread(target=self._lees, daemon=True).start()
        return self

    def __exit__(self, *_):
        self._proces.terminate()
        try:
            self._proces.wait(5)
        except subprocess.TimeoutExpired:
            self._proces.kill()
            self._proces.wait()

    def _lees(self):
        for regel in self._proces.stdout:
            try:
                self._berichten.put(json.loads(regel))
            except ValueError:
                continue
        self._berichten.put(None)

    def _schrijf(self, bericht):
        try:
            self._proces.stdin.write(json.dumps(bericht) + "\n")
            self._proces.stdin.flush()
        except OSError:
            raise _Mislukt("Codex stopte onverwacht.") from None

    def _volgende(self, einde):
        """Het volgende bericht. Ook zonder bericht gaat regelmatig een teken van leven naar de aanroeper."""
        while True:
            if (nu := time.monotonic()) >= self._tik:
                self._tik = nu + _TIK
                self._geef_door(_zichtbaar(self._ruw))
            if nu > einde:
                raise _Mislukt("Codex antwoordde niet op tijd.")
            try:
                bericht = self._berichten.get(timeout=_TIK)
            except queue.Empty:
                continue
            if bericht is None:
                raise _Mislukt("Codex stopte onverwacht.")
            if "method" in bericht and "id" in bericht:
                # Codex vraagt zelf iets, zoals toestemming. AIMM geeft die nooit.
                self._schrijf({"id": bericht["id"], "error": {"code": -32601, "message": "Niet beschikbaar in AIMM."}})
                continue
            return bericht

    def _geef_door(self, tekst):
        """Geef door wat de aanroeper nog niet heeft. De tekst groeit alleen aan."""
        nieuw = tekst[self._verstuurd:]
        self._verstuurd += len(nieuw)
        if not self._deel(nieuw):
            raise _Gestopt

    def _vraag(self, methode, gegevens):
        self._nummer += 1
        self._schrijf({"id": self._nummer, "method": methode, "params": gegevens})
        einde = time.monotonic() + _WACHT
        while (bericht := self._volgende(einde)).get("id") != self._nummer:
            self._eerder.append(bericht)
        if "error" in bericht:
            raise _Mislukt(bericht["error"].get("message") or "onbekende fout")
        return bericht["result"]

    def beurt(self, tekst, sessie, begonnen):
        self._vraag("initialize", {"clientInfo": {"name": "aimm", "title": "AIMM", "version": "1"},
                                   "capabilities": {"experimentalApi": False, "requestAttestation": False}})
        self._schrijf({"method": "initialized"})
        account = self._vraag("account/read", {"refreshToken": False})
        if account["requiresOpenaiAuth"] and (account["account"] or {}).get("type") != "chatgpt":
            raise _Mislukt("Codex is niet aangemeld met je abonnement. Meld AIMM eerst aan (README, De dialoog) en kies daarna Opnieuw proberen.")
        kader = {"approvalPolicy": "never", "sandbox": "read-only", "cwd": str(LOGIN / "werkmap")}
        if sessie is None:
            gestart = self._vraag("thread/start", kader)
        else:
            try:
                gestart = self._vraag("thread/resume", {"threadId": sessie, "excludeTurns": True, **kader})
            except _Mislukt as fout:
                verloren = "no rollout found" in str(fout)
                raise _Mislukt("De sessie bij Codex bestaat niet meer. De geschiedenis blijft leesbaar; begin een nieuw gesprek om verder te vragen."
                               if verloren else f"Codex kon de sessie niet hervatten: {fout}", verloren) from None
        sessie = gestart["thread"]["id"]
        self._eerder.clear()
        id_ = self._vraag("turn/start", {"threadId": sessie, "input": [{"type": "text", "text": tekst, "text_elements": []}]})["turn"]["id"]
        begonnen(sessie, gestart["model"])
        try:
            return self._volg(id_)
        except _Gestopt:
            self._breek_af(sessie, id_)
            raise

    def _volg(self, id_):
        tussendoor, einde = set(), time.monotonic() + _MAXIMUM
        while True:
            bericht = self._eerder.pop(0) if self._eerder else self._volgende(einde)
            methode, gegevens = bericht.get("method"), bericht.get("params") or {}
            if methode == "item/started":
                item = gegevens["item"]
                if item["type"] not in _SCHRIJVEN:
                    raise _Mislukt("Codex wilde gereedschap gebruiken. AIMM staat dat niet toe en heeft de beurt gestopt.")
                if item["type"] == "agentMessage":
                    if item.get("phase") == "commentary":  # een aankondiging, geen antwoord
                        tussendoor.add(item["id"])
                    elif self._ruw:
                        self._ruw += "\n\n"
            elif methode == "item/agentMessage/delta" and gegevens["itemId"] not in tussendoor:
                self._ruw += gegevens["delta"].replace("\0", "")
            elif methode == "turn/completed" and gegevens["turn"]["id"] == id_:
                return self._rond_af(gegevens["turn"])

    def _rond_af(self, beurt):
        if beurt["status"] != "completed":
            self._geef_door(_zichtbaar(self._ruw))
            raise _Mislukt(_oorzaak(beurt.get("error") or {}))
        tekst, tegenvraag = splits(self._ruw)
        if not tekst.strip() and not tegenvraag:
            raise _Mislukt("Codex gaf geen antwoord.")
        self._geef_door(tekst)
        return Antwoord("klaar", tegenvraag=tegenvraag)

    def _breek_af(self, sessie, id_):
        """Laat Codex de beurt afsluiten, zodat de sessie bruikbaar blijft."""
        self._deel = lambda _: True
        try:
            self._schrijf({"id": 0, "method": "turn/interrupt", "params": {"threadId": sessie, "turnId": id_}})
            einde = time.monotonic() + 5
            while self._volgende(einde).get("method") != "turn/completed":
                pass
        except _Mislukt:
            pass


def _oorzaak(fout):
    soort = fout.get("codexErrorInfo")
    details = next(iter(soort.values()), None) if isinstance(soort, dict) else None
    if soort == "unauthorized" or isinstance(details, dict) and details.get("httpStatusCode") == 401:
        return "De aanmelding bij Codex is verlopen. Meld AIMM opnieuw aan (README, De dialoog) en kies daarna Opnieuw proberen."
    if soort in ("usageLimitExceeded", "rateLimitExceeded"):
        return "De limiet van je Codex-abonnement is bereikt. Probeer het later opnieuw."
    return f"Codex gaf een fout: {fout.get('message') or 'onbekende oorzaak'}"


def _zichtbaar(ruw):
    """De tekst tot het blok met een tegenvraag, ook als het begin van dat blok nog binnenkomt. Een link wacht tot zij compleet is."""
    if (begin := ruw.find(_BLOK)) >= 0:
        return ruw[:begin]
    ruw = next((ruw[:-n] for n in range(len(_BLOK) - 1, 0, -1) if ruw.endswith(_BLOK[:n])), ruw)
    return _LINKBEGIN.sub("", ruw)


def splits(ruw):
    """Het antwoord en de tegenvraag van de specialist. Zonder leesbare tegenvraag blijft de hele tekst staan."""
    if not (blok := re.search(rf"{_BLOK}[^\n]*\n(.*?)(?:```|\Z)", ruw, flags=re.S)):
        return ruw, None
    regels = [r.strip() for r in zonder_links(blok[1]).splitlines() if r.strip()]
    vraag = " ".join(r for r in regels if not r.startswith("- "))
    if not vraag:
        return ruw, None
    return ruw[:blok.start()], {"vraag": vraag, "opties": [r[2:].strip() for r in regels if r.startswith("- ")]}
