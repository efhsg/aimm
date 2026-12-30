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

import re
import time
from pathlib import Path

from .programma import MAXIMUM, WACHT, Gestopt, Mislukt, Programma
from .verbruik import context, limiet

LOGIN = Path("/data/codex")  # login en sessies van AIMM, op een eigen volume
# Alleen Codex geeft een mededeling herkenbaar apart; bij een andere dienst zou deze vraag tekst in het antwoord zetten.
_MEDEDELING = ("Meld tijdens je onderzoek af en toe in een aparte mededeling (commentary) in één Nederlandse zin wat je inhoudelijk nagaat voor de vraag van de "
               "belegger. Noem geen stappenplan, zoektermen, aantallen of verwachte duur, en geen uitkomst die je nog niet hebt gelezen.")
_UIT = ("shell_tool", "unified_exec", "view_image", "multi_agent", "goals", "sleep_tool", "apps", "plugins", "image_generation",
        "browser_use", "computer_use", "in_app_browser", "hooks", "tool_suggest", "shell_snapshot",
        "skill_mcp_dependency_install")
_PROGRAMMA = ["codex", "app-server", "--forced-login-method", "chatgpt", *(d for f in _UIT for d in ("--disable", f)),
              "--enable", "code_mode_host", "-c", 'web_search="live"', "-c", "agents.enabled=false", "-c", "skills.include_instructions=false", "-c", "project_doc_max_bytes=0"]
_NIET_IN_BEURT = {"ultra", "persistent"}  # denktijden waarbij Codex hulpagenten inzet of na de beurt doorwerkt: niet aangeboden en niet uitgevoerd
_TOEGESTAAN = {"userMessage", "agentMessage", "reasoning", "plan", "contextCompaction", "webSearch"}
_GEOPEND = re.compile(r"turn\d+view\d+")


class Codex(Programma):
    naam = "Codex"

    def __init__(self, *melders):
        super().__init__(*melders)
        self._nummer, self._eerder = 0, []

    def weiger(self, bericht):
        if "method" in bericht and "id" in bericht:
            return {"id": bericht["id"], "error": {"code": -32601, "message": "Niet beschikbaar in AIMM."}}

    def _vraag(self, methode, gegevens):
        self._nummer += 1
        self.schrijf({"id": self._nummer, "method": methode, "params": gegevens})
        einde = time.monotonic() + WACHT
        while (bericht := self.volgende(einde)).get("id") != self._nummer:
            self._eerder.append(bericht)
        if "error" in bericht:
            raise Mislukt(bericht["error"].get("message") or "onbekende fout")
        return bericht["result"]

    def _meld_aan(self):
        self.start(_PROGRAMMA, LOGIN, {"CODEX_HOME": str(LOGIN)})
        self._vraag("initialize", {"clientInfo": {"name": "aimm", "title": "AIMM", "version": "1"},
                                   "capabilities": {"experimentalApi": False, "requestAttestation": False}})
        self.schrijf({"method": "initialized"})
        account = self._vraag("account/read", {"refreshToken": False})
        if account["requiresOpenaiAuth"] and (account["account"] or {}).get("type") != "chatgpt":
            raise Mislukt("Codex is niet aangemeld met je abonnement. Meld AIMM eerst aan (README, De dialoog).")

    def modellen(self):
        """Zonder aanmelding zou Codex een ingebouwde lijst geven, die niet van dit abonnement is. Leest ook het verbruik: Codex meldt dat zonder beurt."""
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
            raise Mislukt("Codex noemde geen modellen.")
        try:
            melding = self._vraag("account/rateLimits/read", None)
            self.meet(lambda: self._meld_limieten(melding))
        except Mislukt:
            pass  # de keuze werkt ook zonder verbruik; de vorige meting blijft staan met haar tijdstip
        return lijst

    def _meld_limieten(self, melding):
        """Een vast en soms een tweede venster. Een melding mag onvolledig zijn en wist dan niets. Een limiet van een los model telt niet mee."""
        stand = melding["rateLimits"]
        if stand.get("limitId") in (None, "codex"):
            for venster in (stand.get("primary"), stand.get("secondary")):
                if venster and venster.get("windowDurationMins"):
                    self.limieten[str(int(venster["windowDurationMins"]))] = limiet(venster["usedPercent"], venster.get("resetsAt"))

    def beurt(self, tekst, sessie, model, denktijd, begonnen, omgeleid):
        if denktijd in _NIET_IN_BEURT:
            raise Mislukt(f"AIMM voert denktijd {denktijd} niet uit: Codex kan dan hulpagenten inzetten of na de beurt doorwerken. "
                          "Er is niets verstuurd. Neem je vraag over en kies zelf een andere denktijd.")
        self._meld_aan()
        kader = {"approvalPolicy": "never", "sandbox": "read-only", "cwd": str(LOGIN / "werkmap"), "developerInstructions": _MEDEDELING}
        if sessie is None:
            gestart = self._vraag("thread/start", kader)
        else:
            try:
                gestart = self._vraag("thread/resume", {"threadId": sessie, "excludeTurns": True, **kader})
            except Mislukt as fout:
                verloren = "no rollout found" in str(fout)
                raise Mislukt("De sessie bij Codex bestaat niet meer. De geschiedenis blijft leesbaar; begin een nieuw gesprek om verder te vragen."
                               if verloren else f"Codex kon de sessie niet hervatten: {fout}", verloren) from None
        if model is None:
            # Een hervatte sessie noemt het model van haar vorige beurt; alleen een nieuwe noemt de standaard.
            model = (gestart if sessie is None else self._vraag("thread/start", {**kader, "ephemeral": True}))["model"]
        sessie = gestart["thread"]["id"]
        self._eerder.clear()
        id_ = self._vraag("turn/start", {"threadId": sessie, "input": [{"type": "text", "text": tekst, "text_elements": []}],
                                           "model": model, "effort": denktijd})["turn"]["id"]
        begonnen(sessie, model, denktijd)
        self.meld_raadpleging()
        try:
            return self._volg(id_, model, omgeleid)
        except Gestopt:
            self.rond_uit({"id": 0, "method": "turn/interrupt", "params": {"threadId": sessie, "turnId": id_}}, lambda b: b.get("method") == "turn/completed")
            raise

    def _volg(self, id_, model, omgeleid):
        tussendoor, einde = set(), time.monotonic() + MAXIMUM
        while True:
            bericht = self._eerder.pop(0) if self._eerder else self.volgende(einde)
            methode, gegevens = bericht.get("method"), bericht.get("params") or {}
            if methode == "item/started":
                item = gegevens["item"]
                if not _toegestaan(item):
                    raise Mislukt("Codex wilde ander gereedschap gebruiken dan het web. AIMM staat dat niet toe en heeft de beurt gestopt.")
                if item["type"] == "agentMessage":
                    if item.get("phase") == "commentary":  # een mededeling, geen antwoord
                        tussendoor.add(item["id"])
                    elif self.ruw:
                        self.ruw += "\n\n"
            elif methode == "item/completed" and gegevens["item"]["type"] == "webSearch":
                self._neem_op(gegevens["item"])
            elif methode == "item/completed" and gegevens["item"]["id"] in tussendoor:
                self.deel_mee(gegevens["item"]["text"])
            elif methode == "item/agentMessage/delta" and gegevens["itemId"] not in tussendoor:
                self.ruw += gegevens["delta"].replace("\0", "")
            elif methode == "model/rerouted" and gegevens["turnId"] == id_:
                omgeleid(gegevens["toModel"])
            elif methode == "account/rateLimits/updated":
                self.meet(lambda: self._meld_limieten(gegevens))
            elif methode == "thread/tokenUsage/updated" and gegevens["turnId"] == id_:
                # `total` telt alle stappen op en kan dus groter zijn dan het geheugen.
                self.context = self.meet(lambda: context(gegevens["tokenUsage"]["last"]["totalTokens"], gegevens["tokenUsage"].get("modelContextWindow")))
            elif methode == "turn/completed" and gegevens["turn"]["id"] == id_:
                return self._rond_af(gegevens["turn"], model)

    def _rond_af(self, beurt, model):
        if beurt["status"] != "completed":
            self.mislukt(_oorzaak(beurt.get("error") or {}, model))
        return self.voltooi()

    def _neem_op(self, stap):
        """Een voltooide stap op het web. Alleen een resultaat met `view` in zijn kenmerk is een opening; al het andere kwam als zoekresultaat voorbij.
        Een mislukte opening heeft geen adres. De opdracht noemt er hooguit één, ook als de stap meer pagina's opvroeg. Welk resultaat daarbij
        hoort, staat er niet: alleen als elke opening mislukte of elke lukte, staat vast hoe het dat adres verging."""
        actie = stap.get("action") or {}
        if actie.get("type") == "search":
            self.raadpleging.zocht(actie.get("queries") or [actie.get("query")])
        openingen = [r for r in stap.get("results") or [] if isinstance(r, dict) and _GEOPEND.fullmatch(str(r.get("ref_id")))]
        for opening in openingen:
            # Alleen het openen noemt de titel van de pagina: een zoekresultaat noemt vaak het gevonden fragment.
            if _is_webadres(opening.get("url")):
                self.raadpleging.opende(opening["url"], titel=opening.get("title"))
        if openingen and _is_webadres(gevraagd := actie.get("url")):
            if not any(o.get("url") for o in openingen):
                self.raadpleging.miste(gevraagd)
            elif all(_is_webadres(o.get("url")) for o in openingen):
                self.raadpleging.bereikte(gevraagd)
        self.meld_raadpleging()


def _is_webadres(adres):
    return str(adres).startswith(("http://", "https://"))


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
