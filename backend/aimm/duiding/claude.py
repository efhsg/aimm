"""Eén beurt met Claude Code via `claude -p`, in de eigen sessie van AIMM en op Erwins abonnement.

Het programma krijgt een lege werkmap en een omgeving met alleen het token van het abonnement. Een API-sleutel zou vóór het token gaan;
meldt Claude er toch een, of gebruik buiten het abonnement, dan stopt de beurt. Het model krijgt alleen zoeken en lezen op het web en
`Read` voor de kopie die WebFetch van een pdf in deze sessie bewaart. Al het andere gereedschap stopt de beurt en elk ander bestand
weigert Claude zelf. WebFetch bereikt de andere containers niet: hij weigert een naam zonder punt en maakt van http altijd https.
De versie van Claude staat vast in backend/Dockerfile; toets bij een nieuwe versie opnieuw welk gereedschap het model krijgt.

Wat Claude Code zelf anders doet dan de belegger verwacht, staat uit: overstappen op een ander model, een hulpagent die pagina's leest,
sessies na dertig dagen wissen en bestanden openen bij een @ in de vraag. Na een weigering schrijft Claude Code uit zichzelf verder;
AIMM breekt de beurt dan af, want het antwoord mist wat is geweigerd. Een vraag die Claude niet aanneemt, zoals bij een bereikte limiet,
zou in de sessie blijven staan en later alsnog antwoord krijgen; AIMM zet de sessie dan terug.
"""

import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

from .programma import MAXIMUM, WACHT, Gestopt, Mislukt, Programma
from .verbruik import context, limiet

THUIS = Path("/data/claude")  # sessies en opgeslagen pagina's van AIMM, op een eigen volume
_GEREEDSCHAP = {"WebSearch", "WebFetch", "Read"}
_DENKTIJDEN = {"low", "medium", "high", "xhigh", "max"}  # bij een onbekende denktijd kiest Claude zelf een andere
_OMGEVING = {"CLAUDE_CONFIG_DIR": str(THUIS), **dict.fromkeys((
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "DISABLE_UPDATES", "CLAUDE_CODE_DISABLE_AUTO_MEMORY", "CLAUDE_CODE_DISABLE_CLAUDE_MDS", "CLAUDE_CODE_DISABLE_ATTACHMENTS",
    "CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK", "CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK", "CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK"), "1")}
_OPDRACHT = (
    "Je bent een specialist in AIMM. Volg de opdracht van de gebruiker. Schrijf pas tekst als je klaar bent met zoeken en lezen. "
    "Van een pdf geeft WebFetch geen leesbare tekst, maar het pad van een opgeslagen kopie. Open die kopie met Read, een lang document in delen met `pages`. "
    "Dat hoort bij je lezen op het web; andere bestanden kun je niet openen. Kon je een pagina of het gevraagde deel van een document niet lezen, "
    "zeg dat dan in je antwoord en zeg wat je daardoor niet kon nagaan.")
_VENSTERS = {"five_hour": 5 * 60, "seven_day": 7 * 24 * 60}  # de limieten van het abonnement, met hun duur in minuten
_BEWAARD = re.compile(r"\[Binary content \([^\n]*\) also saved to (/[^\n]+)\]\s*\Z")
_AANMELDEN = "Maak een token volgens de README (De dialoog, Aanmelden bij Claude). Een gesprek met een andere dienst werkt gewoon."


class Claude(Programma):
    naam = "Claude"

    def __init__(self, *melders):
        super().__init__(*melders)
        self._antwoord, self._bericht, self._open = "", "", False  # afgeronde berichten, het bericht dat nu binnenkomt en of dat nog loopt
        self._terug = None  # het bestand van de sessie en zijn lengte vóór deze vraag, tot Claude haar aanneemt
        self._stappen, self._kopieen, self._gelezen = {}, {}, []  # gereedschap per id, het adres per opgeslagen kopie, kopieën die het model nu krijgt

    def __exit__(self, *fout):
        super().__exit__(*fout)
        if self._terug:
            os.truncate(*self._terug)

    def _start(self, *extra, lezen=()):
        if not (token := os.environ.get("AIMM_CLAUDE_TOKEN")):
            raise Mislukt(f"Claude is niet aangemeld met je abonnement. {_AANMELDEN}")
        instellingen = {"cleanupPeriodDays": 36500, "permissions": {"allow": ["WebSearch", "WebFetch", *lezen], "deny": ["Agent(web-fetch)"]}}
        self.start(["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--include-partial-messages", "--verbose",
                    "--tools", ",".join(sorted(_GEREEDSCHAP)), "--permission-mode", "dontAsk", "--strict-mcp-config", "--disable-slash-commands",
                    "--setting-sources", "user", "--settings", json.dumps(instellingen), "--system-prompt", _OPDRACHT, *extra],
                   THUIS, {**_OMGEVING, "CLAUDE_CODE_OAUTH_TOKEN": token})

    def weiger(self, bericht):
        if bericht.get("type") == "control_request":
            return {"type": "control_response", "response": {"subtype": "error", "request_id": bericht["request_id"], "error": "Niet beschikbaar in AIMM."}}

    def modellen(self):
        self._start()
        self.schrijf({"type": "control_request", "request_id": "modellen", "request": {"subtype": "initialize"}})
        einde = time.monotonic() + WACHT
        while (bericht := self.volgende(einde)).get("type") != "control_response":
            pass
        aanbod = (bericht["response"].get("response") or {}).get("models") or []
        standaard = next((_model(m) for m in aanbod if m["value"] == "default"), None)
        # Dezelfde versie staat er ook onder haar korte naam. Zonder niveaus zegt Claude niet welke denktijd geldt.
        lijst = {_model(m): m["supportedEffortLevels"] for m in aanbod if m.get("supportedEffortLevels")}
        if not lijst:
            raise Mislukt("Claude noemde geen modellen.")
        return [{"model": model, "standaard": model == standaard, "denktijden": [d for d in niveaus if d in _DENKTIJDEN]} for model, niveaus in lijst.items()]

    def beurt(self, tekst, sessie, model, denktijd, begonnen, omgeleid):
        if denktijd not in _DENKTIJDEN:
            raise Mislukt(f"Claude kent denktijd {denktijd} niet. Er is niets verstuurd. Neem je vraag over en kies zelf een andere denktijd.")
        id_ = sessie or str(uuid4())
        if sessie and (bestand := next(THUIS.glob(f"projects/*/{id_}.jsonl"), None)):
            self._terug = bestand, bestand.stat().st_size
            self._kopieen = _eerdere_kopieen(bestand)
        self._start("--resume" if sessie else "--session-id", id_, "--effort", denktijd, *(["--model", model] if model else []),
                    lezen=[f"Read(/{THUIS}/projects/*/{id_}/tool-results/**)"])
        self.schrijf({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": tekst}]}})
        try:
            return self._volg(model, lambda gevraagd: begonnen(id_, gevraagd, denktijd), omgeleid)
        except Gestopt:
            self._stop()
            self._meet_context()
            raise

    def _stop(self):
        self.rond_uit({"type": "control_request", "request_id": "stop", "request": {"subtype": "interrupt"}}, lambda b: b.get("type") == "result")

    def _meet_context(self):
        """`result.usage` telt alle stappen van de beurt op en is dus geen context; alleen dit verzoek noemt haar, met het venster dat werkelijk geldt."""
        def meting():
            antwoord = self.rond_uit({"type": "control_request", "request_id": "context", "request": {"subtype": "get_context_usage"}},
                                     lambda b: b.get("type") == "control_response" and b["response"].get("request_id") == "context")
            stand = antwoord and antwoord["response"].get("response") or {}
            return context(stand.get("totalTokens"), stand.get("maxTokens"))

        self.context = self.meet(meting)

    def _meld_limieten(self, stand):
        """Alleen de vensters van het abonnement zelf. Van wat onder `usageScopes` staat, zegt Claude niet wat het begrenst."""
        for naam, duur in _VENSTERS.items():
            venster = (stand.get("unifiedWindows") or {}).get(naam) or {}
            if venster.get("utilization") is not None:
                self.limieten[str(duur)] = limiet(100 * venster["utilization"], venster.get("resetsAt"))

    def _volg(self, gevraagd, begonnen, omgeleid):
        einde, bezig, web, vrij_vanaf = time.monotonic() + MAXIMUM, False, True, None
        while True:
            bericht = self.volgende(einde)
            soort, onderdeel = bericht["type"], bericht.get("subtype")
            if soort == "system" and onderdeel == "init":
                gevraagd, web = gevraagd or bericht["model"], "WebFetch" in bericht["tools"]
                if set(bericht["tools"]) - _GEREEDSCHAP or bericht["mcp_servers"]:
                    raise Mislukt("Claude kreeg ander gereedschap dan het web. AIMM staat dat niet toe en heeft de beurt gestopt.")
                if bericht["apiKeySource"] != "none":
                    raise Mislukt("Claude wilde een betaalde API-sleutel gebruiken. AIMM staat dat niet toe en heeft de beurt gestopt.")
            elif soort == "system" and onderdeel == "api_retry" and bericht.get("error") == "authentication_failed":
                self.mislukt(_verlopen())  # Claude Code probeert het anders nog minutenlang
            elif soort == "rate_limit_event":
                stand = bericht["rate_limit_info"]
                self.meet(lambda: self._meld_limieten(stand))
                if stand.get("isUsingOverage"):
                    self._weg_met(_limiet(stand.get("resetsAt")))
                if stand.get("status") == "rejected":
                    vrij_vanaf = stand.get("resetsAt")
            elif soort == "stream_event":
                gebeurtenis = bericht["event"]
                if gebeurtenis["type"] == "message_start":
                    if not bezig:
                        if not web:
                            raise Mislukt("Claude kan nu geen webpagina's lezen. Er is geen antwoord gemaakt. Probeer het later opnieuw.")
                        bezig, self._terug = True, None
                        begonnen(gevraagd)
                        self.meld_raadpleging()
                    if _kaal(antwoordt := gebeurtenis["message"]["model"]) != _kaal(gevraagd):
                        omgeleid(antwoordt)
                self._schrijft(gebeurtenis)
            elif soort == "assistant":
                self._stappen |= {b["id"]: b for b in bericht["message"]["content"] if b["type"] == "tool_use"}
            elif soort == "user":
                self._verwerk_stap(bericht)
            elif soort == "result":
                return self._rond_af(bericht, gevraagd, vrij_vanaf)

    # ------------------------------------------------------------ de tekst

    def _schrijft(self, gebeurtenis):
        """De tekst van het bericht dat binnenkomt. Ook wat vóór een stap op het web staat, blijft: AIMM kan niet zien of het een aankondiging
        of een voorbehoud is."""
        soort, blok = gebeurtenis["type"], gebeurtenis.get("content_block") or {}
        if soort == "message_start":
            self._sluit_bericht(None)
            self._open = True
            # Het model antwoordt op wat het las; pas nu staat vast dat de dienst de kopie aannam.
            for url, deel in self._gelezen:
                self.raadpleging.opende(url, deel=deel)
            if self._gelezen:
                self._gelezen = []
                self.meld_raadpleging()
        elif soort == "content_block_start" and blok["type"] == "text" and self._bericht:
            self._bericht += "\n\n"
        elif soort == "content_block_delta" and gebeurtenis["delta"]["type"] == "text_delta":
            self._bericht += gebeurtenis["delta"]["text"].replace("\0", "")
        elif soort == "message_delta" and (reden := gebeurtenis["delta"].get("stop_reason")):
            self._sluit_bericht(reden)
        if self._bericht:
            self.ruw = self._met_bericht()

    def _met_bericht(self):
        return "\n\n".join(filter(None, (self._antwoord, self._bericht)))

    def _sluit_bericht(self, reden):
        """`reden` waarom het model stopte. Zonder reden viel de verbinding weg en begint Claude Code dit bericht opnieuw."""
        if self._open and not reden and self._bericht:
            self.mislukt("De verbinding met Claude viel weg tijdens het antwoord. Probeer het opnieuw.")
        if reden:
            self._antwoord = self.ruw = self._met_bericht()
        self._bericht, self._open = "", False
        if reden == "refusal":
            self._weg_met("Claude weigerde dit antwoord af te maken. Wat er al staat, is geen volledig antwoord. Stel je vraag anders, of kies een ander model of een andere dienst.")

    def _weg_met(self, reden):
        """Stop de beurt terwijl Claude Code nog verder wil."""
        try:
            self.mislukt(reden)
        except Mislukt:
            self._stop()
            raise

    # ------------------------------------------------------------ het web

    def _verwerk_stap(self, bericht):
        """Een afgeronde stap. Een pagina die een fout gaf, komt binnen als een geslaagde stap; alleen de code zegt dat."""
        inhoud, uitkomst = bericht["message"]["content"], bericht.get("tool_use_result")
        stappen = [(self._stappen.pop(b["tool_use_id"], None), b.get("is_error")) for b in inhoud if isinstance(b, dict) and b["type"] == "tool_result"]
        for stap, fout in stappen:
            if not stap:
                continue
            naam, invoer = stap["name"], stap["input"]
            if naam == "WebSearch":
                self.raadpleging.zocht([invoer.get("query")])
            elif naam == "WebFetch":
                self._las_pagina(str(invoer.get("url")), uitkomst if isinstance(uitkomst, dict) and not fout else {"code": 0})
            elif naam == "Read" and (url := self._kopieen.get(invoer.get("file_path"))):
                if fout:
                    self.raadpleging.miste(url, invoer.get("pages"))
                else:
                    self._gelezen.append((url, _bladzijden(uitkomst, invoer.get("pages"))))
        if stappen:
            self.meld_raadpleging()

    def _las_pagina(self, url, uitkomst):
        if not url.startswith(("http://", "https://")) or 300 <= uitkomst["code"] < 400:
            return  # na een doorverwijzing vraagt Claude het nieuwe adres apart op
        if kopie := _BEWAARD.search(uitkomst.get("result") or ""):
            self._kopieen[kopie[1]] = url
        if kopie or uitkomst["code"] != 200:
            self.raadpleging.miste(url)
        else:
            self.raadpleging.opende(url, uittreksel=True)

    # ------------------------------------------------------------ het einde

    def _rond_af(self, uitkomst, model, vrij_vanaf):
        if uitkomst.get("startup_failure_reason") == "resume_target_not_found":
            raise Mislukt("De sessie bij Claude bestaat niet meer. De geschiedenis blijft leesbaar; begin een nieuw gesprek om verder te vragen.", True)
        if uitkomst["is_error"] or uitkomst["subtype"] != "success":
            self.mislukt(_oorzaak(uitkomst, model, vrij_vanaf))
        if uitkomst["stop_reason"] != "end_turn":
            self.mislukt(f"Claude stopte voordat het antwoord af was ({uitkomst['stop_reason'] or 'geen reden'}).")
        antwoord = self.voltooi()
        self._meet_context()
        return antwoord


def _eerdere_kopieen(bestand):
    """Het adres per pdf die Claude in een eerdere beurt van deze sessie bewaarde. Zij leest zo'n kopie later zonder haar opnieuw op te halen."""
    kopieen = {}
    with bestand.open(encoding="utf-8") as regels:
        for regel in regels:
            if "also saved to" not in regel:
                continue
            uitkomst = json.loads(regel).get("toolUseResult")
            if isinstance(uitkomst, dict) and uitkomst.get("url") and (kopie := _BEWAARD.search(str(uitkomst.get("result")))):
                kopieen[kopie[1]] = uitkomst["url"]
    return kopieen


def _bladzijden(uitkomst, gevraagd):
    """De bladzijden die Claude Code werkelijk gaf; zonder keuze zijn dat bij een langer document alleen de eerste. None is het hele document."""
    uitkomst = uitkomst if isinstance(uitkomst, dict) else {}
    if not (eerste := uitkomst.get("firstPage")):
        return gevraagd
    laatste = eerste + uitkomst["file"]["count"] - 1
    if eerste == 1 and laatste == uitkomst.get("totalPages"):
        return None
    return str(eerste) if eerste == laatste else f"{eerste}-{laatste}"


def _model(aanbod):
    return aanbod.get("resolvedModel") or aanbod["value"]


def _kaal(model):
    """Zonder de datum van de versie en de maat van het geheugen: `claude-haiku-4-5-20251001` en `claude-opus-5-6[1m]` zijn hetzelfde model als zonder."""
    return re.sub(r"(-\d{8})?(\[\w+\])?\Z", "", model)


def _oorzaak(uitkomst, model, vrij_vanaf):
    status, soort = uitkomst.get("api_error_status"), uitkomst.get("api_error")
    if status == 401 or soort == "no_credential":
        return _verlopen()
    if status == 429:
        return _limiet(vrij_vanaf)
    if status == 404:
        return f"Claude weigert het model {model}: het is niet beschikbaar. AIMM kiest geen vervanger. Neem je vraag over en verstuur haar met een model dat je zelf kiest."
    if soort in ("pdf_invalid", "pdf_too_large"):
        return "Claude kon een geopende pdf niet verwerken en stopte. Probeer het opnieuw, of noem een andere bron of een deel van het document."
    return f"Claude gaf een fout: {uitkomst.get('result') or ' '.join(uitkomst.get('errors') or []) or 'onbekende oorzaak'}"


def _verlopen():
    return f"De aanmelding bij Claude is verlopen of ongeldig. {_AANMELDEN} Kies daarna Opnieuw proberen."


def _limiet(vrij_vanaf):
    wanneer = f"Vanaf {datetime.fromtimestamp(vrij_vanaf, ZoneInfo('Europe/Amsterdam')):%d-%m-%Y %H:%M} kun je het opnieuw proberen." if vrij_vanaf else "Probeer het later opnieuw."
    return f"De limiet van je Claude-abonnement is bereikt. {wanneer} Een gesprek met een andere dienst werkt gewoon."
