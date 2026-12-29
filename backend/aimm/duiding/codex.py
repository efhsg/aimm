"""Eén beurt met Codex via `codex app-server`, in de eigen sessie van AIMM en op Erwins abonnement.

Het programma krijgt een lege werkmap en een omgeving zonder sleutels, database of broncache. Van de gereedschappen van
Codex staat alleen zoeken en lezen op het web aan; opgeslagen API-sleutels tellen niet. Begint Codex toch aan iets anders dan
schrijven of zoeken, dan stopt de beurt. Zoeken loopt via het hulpprogramma codex-code-mode-host, dat zelf geen bestanden,
netwerk of programma's bereikt. `multi_agent` uitzetten volstaat niet: alleen `agents.enabled=false` neemt de hulpagent weg.
De versie van Codex staat vast in backend/Dockerfile; toets bij een nieuwe versie opnieuw welk gereedschap het model krijgt.

Codex bevestigt niet met welk model en welke denktijd het een beurt uitvoert. `thread/start` noemt het standaardmodel, `thread/resume` de
instelling van de vorige beurt, en `thread/settings/updated` (alleen experimenteel) herhaalt de vraag, ook bij een model dat niet bestaat. AIMM
meldt daarom wat het zelf vroeg. Alleen `model/rerouted` zegt welk model werkelijk antwoordt.
"""

import json
import queue
import re
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from .opdracht import standaarddenktijd
from .raadpleging import Raadpleging
from .verwijzing import zonder_links

LOGIN = Path("/data/codex")  # login en sessies van AIMM, op een eigen volume
_UIT = ("shell_tool", "unified_exec", "view_image", "multi_agent", "goals", "sleep_tool", "apps", "plugins", "image_generation",
        "browser_use", "computer_use", "in_app_browser", "hooks", "tool_suggest", "shell_snapshot",
        "skill_mcp_dependency_install")
_PROGRAMMA = ["codex", "app-server", "--forced-login-method", "chatgpt", *(d for f in _UIT for d in ("--disable", f)),
              "--enable", "code_mode_host", "-c", 'web_search="live"', "-c", "agents.enabled=false", "-c", "skills.include_instructions=false", "-c", "project_doc_max_bytes=0"]
_NIET_IN_BEURT = {"ultra", "persistent"}  # denktijden waarbij Codex hulpagenten inzet of na de beurt doorwerkt: niet aangeboden en niet uitgevoerd
_TOEGESTAAN = {"userMessage", "agentMessage", "reasoning", "plan", "contextCompaction", "webSearch"}
_TIK, _WACHT, _MAXIMUM = 0.4, 60, 20 * 60  # seconden: teken van leven, één antwoord van het programma, de hele beurt
_TEGENVRAAG, _HERKOMST = "```tegenvraag", "```herkomst"  # blokken voor AIMM, geen deel van het antwoord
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


def modellen():
    """(lijst, fout): de modellen van dit abonnement met hun denktijden, of waarom die er nu niet zijn."""
    try:
        with _Server(lambda _: True, lambda _: None) as server:
            return server.modellen(), None
    except _Mislukt as fout:
        return None, str(fout)


def voer_uit(tekst, sessie, model, denktijd, begonnen, omgeleid, deel, geraadpleegd):
    """Stuur `tekst` in de sessie, of in een nieuwe als `sessie` None is, naar `model`, of naar het standaardmodel van Codex als dat None is.

    `begonnen(sessie, model, denktijd)` meldt zodra Codex de beurt aanneemt de sessie en wat AIMM vroeg. `omgeleid(model)` meldt het model dat
    volgens Codex in plaats daarvan antwoordt. `deel(tekst)` krijgt elke fractie van een
    seconde de nieuwe tekst, ook als die leeg is, en geeft False als de beurt moet stoppen. `geraadpleegd(stand)` krijgt bij het begin en na
    elke stap op het web alles wat tot dan is gezocht en geopend."""
    denktijd = denktijd or standaarddenktijd()
    if denktijd in _NIET_IN_BEURT:
        return Antwoord("mislukt", f"AIMM voert denktijd {denktijd} niet uit: Codex kan dan hulpagenten inzetten of na de beurt doorwerken. "
                                   "Er is niets verstuurd. Neem je vraag over en kies zelf een andere denktijd.")
    try:
        with _Server(deel, geraadpleegd) as server:
            return server.beurt(tekst, sessie, model, denktijd, begonnen, omgeleid)
    except _Gestopt:
        return Antwoord("gestopt")
    except _Mislukt as fout:
        return Antwoord("mislukt", str(fout), sessie_verloren=fout.sessie_verloren)


class _Server:
    def __init__(self, deel, geraadpleegd):
        self._deel, self._nummer, self._berichten, self._eerder = deel, 0, queue.Queue(), []
        self._ruw, self._verstuurd, self._tik = "", 0, 0.0
        self._geraadpleegd, self._raadpleging = geraadpleegd, Raadpleging()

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

    def _meld_aan(self):
        self._vraag("initialize", {"clientInfo": {"name": "aimm", "title": "AIMM", "version": "1"},
                                   "capabilities": {"experimentalApi": False, "requestAttestation": False}})
        self._schrijf({"method": "initialized"})
        account = self._vraag("account/read", {"refreshToken": False})
        if account["requiresOpenaiAuth"] and (account["account"] or {}).get("type") != "chatgpt":
            raise _Mislukt("Codex is niet aangemeld met je abonnement. Meld AIMM eerst aan (README, De dialoog).")

    def modellen(self):
        """Zonder aanmelding zou Codex een ingebouwde lijst geven, die niet van dit abonnement is."""
        self._meld_aan()
        lijst, verder = [], None
        while True:
            deel = self._vraag("model/list", {"cursor": verder})
            for m in deel["data"]:
                niveaus = [n["reasoningEffort"] for n in m["supportedReasoningEfforts"] if n["reasoningEffort"] not in _NIET_IN_BEURT]
                if niveaus:
                    lijst.append({"model": m["model"], "standaard": m["isDefault"], "denktijden": niveaus})
            if not (verder := deel.get("nextCursor")):
                break
        if not lijst:
            raise _Mislukt("Codex noemde geen modellen.")
        return lijst

    def beurt(self, tekst, sessie, model, denktijd, begonnen, omgeleid):
        self._meld_aan()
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
        if model is None:
            # Een hervatte sessie noemt het model van haar vorige beurt; alleen een nieuwe noemt de standaard.
            model = (gestart if sessie is None else self._vraag("thread/start", {**kader, "ephemeral": True}))["model"]
        sessie = gestart["thread"]["id"]
        self._eerder.clear()
        id_ = self._vraag("turn/start", {"threadId": sessie, "input": [{"type": "text", "text": tekst, "text_elements": []}],
                                           "model": model, "effort": denktijd})["turn"]["id"]
        begonnen(sessie, model, denktijd)
        self._geraadpleegd(self._raadpleging.stand())
        try:
            return self._volg(id_, model, omgeleid)
        except _Gestopt:
            self._breek_af(sessie, id_)
            raise

    def _volg(self, id_, model, omgeleid):
        tussendoor, einde = set(), time.monotonic() + _MAXIMUM
        while True:
            bericht = self._eerder.pop(0) if self._eerder else self._volgende(einde)
            methode, gegevens = bericht.get("method"), bericht.get("params") or {}
            if methode == "item/started":
                item = gegevens["item"]
                if not _toegestaan(item):
                    raise _Mislukt("Codex wilde ander gereedschap gebruiken dan het web. AIMM staat dat niet toe en heeft de beurt gestopt.")
                if item["type"] == "agentMessage":
                    if item.get("phase") == "commentary":  # een aankondiging, geen antwoord
                        tussendoor.add(item["id"])
                    elif self._ruw:
                        self._ruw += "\n\n"
            elif methode == "item/completed" and gegevens["item"]["type"] == "webSearch":
                self._raadpleging.neem_op(gegevens["item"])
                self._geraadpleegd(self._raadpleging.stand())
            elif methode == "item/agentMessage/delta" and gegevens["itemId"] not in tussendoor:
                self._ruw += gegevens["delta"].replace("\0", "")
            elif methode == "model/rerouted" and gegevens["turnId"] == id_:
                omgeleid(gegevens["toModel"])
            elif methode == "turn/completed" and gegevens["turn"]["id"] == id_:
                return self._rond_af(gegevens["turn"], model)

    def _rond_af(self, beurt, model):
        if beurt["status"] != "completed":
            self._geef_door(_zichtbaar(self._ruw))
            raise _Mislukt(_oorzaak(beurt.get("error") or {}, model))
        tekst, tegenvraag, herkomst = splits(self._ruw)
        if not tekst.strip() and not tegenvraag:
            raise _Mislukt("Codex gaf geen antwoord.")
        self._raadpleging.benoem(herkomst)
        self._geraadpleegd(self._raadpleging.stand())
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


def _toegestaan(item):
    """Schrijven en zoeken. Lukt zoeken niet, dan vraagt het model soms de ingebouwde lijst met MCP-bronnen van Codex op. AIMM koppelt
    er geen, dus die lijst is leeg; afbreken zou de belegger zijn antwoord kosten."""
    return item["type"] in _TOEGESTAAN or item["type"] == "mcpToolCall" and item.get("server") == "codex"


def _oorzaak(fout, model):
    soort = fout.get("codexErrorInfo")
    details = next(iter(soort.values()), None) if isinstance(soort, dict) else None
    if soort == "unauthorized" or isinstance(details, dict) and details.get("httpStatusCode") == 401:
        return "De aanmelding bij Codex is verlopen. Meld AIMM opnieuw aan (README, De dialoog) en kies daarna Opnieuw proberen."
    if soort == "modelNotFound":
        return f"Codex weigert het model {model}: het is niet beschikbaar. AIMM kiest geen vervanger. Neem je vraag over en verstuur haar met een model dat je zelf kiest."
    if soort in ("usageLimitExceeded", "rateLimitExceeded"):
        return "De limiet van je Codex-abonnement is bereikt. Probeer het later opnieuw."
    return f"Codex gaf een fout: {fout.get('message') or 'onbekende oorzaak'}"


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
