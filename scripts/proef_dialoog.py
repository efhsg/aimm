"""De dialoog naspelen: echte software van Codex en Claude en echte opgeslagen cijfers, met een nagebootste modeldienst.

Draait via scripts/proef_dialoog.sh in de containers van een testomgeving. `aan` laat beide programma's in het werkproces de dienst
op poort 18777 gebruiken in plaats van het abonnement; `uit` haalt dat weg. De dienst bewaart elke modelinvoer; `invoer`
toont de laatste, met dienst, model en denktijd. Een vraag met "ondanks" krijgt alleen een eerste deel en wacht dan; een vraag met "tegenvraag" krijgt
een tegenvraag; een vraag met "weiger" krijgt een fout alsof het model niet bestaat. Elk ander antwoord verwijst naar beide groeicijfers en het geschatte aantal aandelen; met "zonder links"
staat er geen verwijzing in en met "foute links" twee goede naast vijf onjuiste. Met "tabel" staat de groepswinst per jaar in een tabel en met "koers"
noemt het antwoord een koersverandering. Onder elk antwoord staan drie vervolgvragen; "onbekende rol", "zonder reden", "vijf vragen", "onleesbaar", "open blok" en
"geen vragen" wijken daarvan af. Beide diensten melden hun verbruik: Codex 6% van de week en 27% context, Claude 53% van de week naast 74% van een onbekende limiet; met
"verlopen" ligt het herstartmoment in het verleden en met "zonder meting" melden zij niets. Gaat er verslagtekst mee, dan verwijst het
ook naar twee passages en naar een plaats die niet bestaat. Alleen bij Claude: met "bronnen" zoekt zij en opent zij echte webpagina's, waaronder een
die niet bestaat, een pdf waarvan zij de eerste bladzijden krijgt en een waarvan zij het gevraagde deel niet kan lezen; met "bladzijde 7" of "bladzijde 1-20" vraagt zij
daarna in hetzelfde gesprek eerst vergeefs 1-30 van de pdf, leest zij dat deel en neemt zij een andere bron; met "middenin" weigert zij na de eerste regels; met "limiet" is de
limiet bereikt en met "aanmelding" is het token ongeldig. Alleen bij Codex: met "onderzoek" meldt zij tweemaal waar zij mee bezig is
en zoekt zij vijfmaal zonder een pagina te openen. `nieuwe-versie` vervangt de levering van
Ahold Delhaize door een herkenbaar afwijkende en verwijdert de oude met haar uitkomsten uit de proefdatabase. De
broncache blijft ongemoeid.
"""

import json
import os
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CODEX, CLAUDE = Path("/data/codex"), Path("/data/claude/settings.json")
ADRES = "http://127.0.0.1:18777"
PAGINA, WEG = "https://example.com/", "https://example.com/bestaat-niet"
PDF = "https://media.aholddelhaize.com/media/voehurnq/ahold-delhaize-q3-2026-interim-report.pdf"
LANG = "https://arxiv.org/pdf/2303.18223"
CONFIG, DIENST, INVOER = CODEX / "config.toml", CODEX / "proefdienst.py", CODEX / "proefinvoer.jsonl"
MERK = "# Proefdienst van scripts/proef_dialoog.sh\n"
GOED = ["Hoeveel van de winst is ook kas geworden? | Toetst hoe hard de winst is | Forensisch accountant",
        "Houdt de marge stand als de prijzen in Amerika verder dalen? | De Amerikaanse marge draagt de winst | Fundamentele belegger",
        "Wat pleit ervoor dat de groei alleen door inkoop van aandelen komt? | Dan groeit het bedrijf zelf nauwelijks | Tegenstem"]
VERVOLG = {"onbekende rol": ["Hoe hard zijn deze cijfers? | De conclusie rust erop | Waarzegger", GOED[2]], "zonder reden": ["Hoeveel van de winst is ook kas geworden? | | Forensisch accountant", GOED[1]],
           "vijf vragen": [*GOED, "Wat is de vierde vraag? | Die valt weg | Tegenstem", "Wat is de vijfde vraag? | Die ook | Sectorkenner"],
           "onleesbaar": ["{'vragen': [", "", "]}"], "geen vragen": []}
OUD_NIEUW = {"2264000000.0": "2444000000.0", "2.50": "2.90"}  # groepswinst en winst per aandeel 2025


def vraag_in(tekst):
    return re.search(r"===== VRAAG VAN DE BELEGGER =====\n\n(.*?)\n\n===== EINDE VRAAG", tekst, re.S)[1]


def antwoord(beurten):
    tekst, wacht = _antwoord(beurten)
    vraag = vraag_in(beurten[-1]).lower()
    vragen = next((v for naam, v in VERVOLG.items() if naam in vraag), GOED)
    if not vragen or "tegenvraag" in vraag:
        return tekst, wacht
    if "open blok" in vraag:
        return "\n\n".join([tekst, "```vervolg\n" + "\n".join(vragen), "Deze laatste alinea hoort nog bij het antwoord."]), wacht
    return "\n\n".join([tekst, "```vervolg\n" + "\n".join(vragen) + "\n```"]), wacht


def _antwoord(beurten):
    tekst = beurten[-1]
    vraag = vraag_in(tekst)
    rol = re.search(r"===== JE ROL =====\n\n# (.+)", tekst)[1]
    pakket = tekst.partition("===== CIJFERPAKKET =====")[2].partition("===== EINDE CIJFERPAKKET =====")[0]
    regels = [r for r in pakket.splitlines() if re.match(r"- (Groepswinst|Winst per aandeel): ", r)][:2]
    aantal = re.search(r"aantal aandelen (≈ [\d.,]+) → (≈ [\d.,]+) miljoen", pakket)
    kaarten = re.findall(r"^- (\[.+\]\(aimm:[a-z]+\))$", tekst, re.M)
    passages = re.findall(r"^(\[[^]]+\]\(aimm:[0-9a-f]{4}-t\d+\)) · ", tekst, re.M)
    groei, winst, stuks = (links(tekst, naam) for naam in ("Groei van de groepswinst", "Groei van de winst per aandeel", "Aantal aandelen"))
    jaren, wpa = next(iter(winst), ""), links(tekst, "Winst per aandeel")
    begin, _, eind = jaren.partition("–")
    if "foute links" in vraag.lower() and jaren:
        doel = re.search(r"\(.+\)$", winst[jaren])[0]
        return "\n\n".join([
            f"**Goed** — Van {begin} naar {eind} groeide de winst per aandeel met {winst[jaren]}.",
            f"**Verkeerd percentage** — Van {begin} naar {eind} groeide de winst per aandeel met [+16,2%]{doel}.",
            f"**Verkeerd jaar** — In {begin} was de winst per aandeel {wpa[eind]}.",
            f"**Verkeerde periode** — Van {int(begin) + 1} naar {eind} steeg de winst per aandeel naar {wpa[eind]}, een groei van {winst[jaren]}.",
            "**Onbekend doel** — De groepswinst groeide met [+0,8%](aimm:0000-999).",
            "**Ontbrekend gegeven** — De inkoopprijs was [31,40 EUR](aimm:inkoopprijs) per aandeel."]), False
    if "tegenvraag" in vraag.lower():
        return "Dat hangt af van je termijn.\n\n```tegenvraag\nOver welke termijn wil je dit beoordelen?\n- Vijf jaar\n- Tien jaar\n```", False
    winsten, koers = links(tekst, "Groepswinst"), links(tekst, "Koersverandering zonder dividend")
    kop = "**Ziet** — " if "Dit wordt je eerste antwoord" in tekst else ""
    return "\n\n".join([
        f"{kop}Proefantwoord van de {rol.lower()} op “{vraag}”. Eerdere beurten in deze sessie: {len(beurten) - 1}.",
        "**Staat vast** — uit het meegestuurde pakket:", "\n".join(regels) or "Geen groeicijfers in het pakket.",
        *([f"Van {begin} naar {eind} groeide de winst per aandeel met {winst[jaren]}, tegenover {groei[jaren]} voor de groepswinst. "
           f"In {eind} telde het bedrijf gemiddeld {stuks[eind].replace(' aandelen]', ']')} aandelen, een schatting.",
           f"| Groei {jaren} | Verandering |\n|---|---|\n| Groepswinst | {groei[jaren]} |\n| Omzet | niet besproken |"] if jaren and "zonder links" not in vraag.lower() else []),
        *([f"De groepswinst was {winsten[eind]} in {eind}."] if eind in winsten and "zonder links" not in vraag.lower() else []),
        *([f"| Begrip | {' | '.join(winsten)} |\n|{'---|' * (len(winsten) + 1)}\n| Groepswinst | {' | '.join(winsten.values())} |"] if "tabel" in vraag.lower() else []),
        *([f"Van {periode} was de koersverandering {link}." for periode, link in koers.items()][:1] if "koers" in vraag.lower() else []),
        *([f"De winst per aandeel groeide **harder** door inkoop. Het geschatte aantal aandelen daalde van {aantal[1]} naar {aantal[2]} miljoen."] if aantal else []),
        *([f"**Uit het verslag** — Het bedrijf meldt dit zelf ({passages[0]}). [Een andere passage]{passages[-1][passages[-1].index(']') + 1:]} spreekt "
           "dat deels tegen. Een verzonnen plaats: [jaarverslag, p. 999](aimm:0000-t99)."] if passages else []),
        *([f"De bedragen staan op {' en '.join(kaarten)}."] if kaarten else []),
        "**De vergelijking die mijn lezing draagt** — groepswinst naast winst per aandeel, begin- en eindjaar.",
        "**Wat ik miste** — de betaalde prijs per ingekocht aandeel."]), "ondanks" in vraag.lower()


def links(tekst, begrip):
    """Per jaar of periode de link die de opdracht voor dit begrip meegeeft."""
    regel = re.search(rf"^- {begrip}: (.+)$", tekst.partition("===== DIT GESPREK =====")[2], re.M)
    return dict(re.findall(r"([\d–]+|\d+ \w+ \d{4} t/m \d+ \w+ \d{4}) (\[[^]]+\]\(aimm:[^)]+\))", regel[1])) if regel else {}


def opnieuw_vanaf(vraag):
    return str(int(time.time()) + (-60 if "verlopen" in vraag else 5 * 86400))


def teksten(berichten):
    """De opdrachten van AIMM in deze sessie."""
    alle = [b["content"] if isinstance(b["content"], str) else "".join(d.get("text", "") for d in b["content"]) for b in berichten if b.get("role") == "user"]
    return [t for t in alle if "===== VRAAG VAN DE BELEGGER =====" in t]


class Dienst(BaseHTTPRequestHandler):
    """Alleen wat de programma's van een modeldienst nodig hebben: één antwoord als stroom van gebeurtenissen."""

    def do_POST(self):
        verzoek = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.startswith("/v1/messages"):
            self.claude(verzoek)
        else:
            self.codex(verzoek)

    def bewaar(self, dienst, verzoek, denktijd, tekst):
        with INVOER.open("a") as bestand:
            bestand.write(json.dumps({"dienst": dienst, "model": verzoek["model"], "denktijd": denktijd, "tekst": tekst,
                                      "gereedschap": [t.get("name") or t["type"] for t in verzoek.get("tools", [])]}) + "\n")

    def fout(self, code, soort, tekst, **koppen):
        self.send_response(code)
        for naam, waarde in {"Content-Type": "application/json", **koppen}.items():
            self.send_header(naam, waarde)
        self.end_headers()
        self.wfile.write(json.dumps({"type": "error", "error": {"type": soort, "code": soort, "message": tekst}}).encode())

    def begin(self, **koppen):
        self.send_response(200)
        for naam, waarde in {"Content-Type": "text/event-stream", **koppen}.items():
            self.send_header(naam, waarde)
        self.end_headers()

    def claude(self, verzoek):
        berichten, gereedschap = verzoek["messages"], [t.get("name") for t in verzoek.get("tools", [])]
        if "web_search" in gereedschap:  # WebSearch laat de dienst zelf zoeken
            return self.zend(verzoek, [
                {"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search", "input": {"query": "proef"}},
                {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1", "content": [
                    {"type": "web_search_result", "title": "Voorbeeld", "url": PAGINA, "encrypted_content": "x", "page_age": None}]}])
        if not (opdrachten := teksten(berichten)):  # WebFetch laat een kleiner model de pagina samenvatten
            return self.zend(verzoek, [{"type": "text", "text": "Uittreksel van de proefdienst."}])
        begin = max(i for i, b in enumerate(berichten) if teksten([b]))
        ronde = sum(b["role"] == "assistant" for b in berichten[begin + 1:])
        vraag = vraag_in(opdrachten[-1]).lower()
        if not ronde:
            self.bewaar("Claude", verzoek, (verzoek.get("output_config") or {}).get("effort"), opdrachten[-1])
        if "weiger" in vraag:
            return self.fout(404, "not_found_error", f"model: {verzoek['model']}")
        if "aanmelding" in vraag:
            return self.fout(401, "authentication_error", "Invalid bearer token")
        if "limiet" in vraag:
            return self.fout(429, "rate_limit_error", "Limiet bereikt.", **{"anthropic-ratelimit-unified-status": "rejected",
                             "anthropic-ratelimit-unified-reset": str(int(time.time()) + 7200), "anthropic-ratelimit-unified-representative-claim": "five_hour"})
        if (bladen := re.search(r"bladzijde ([\d-]+)", vraag)) and ronde < 2:  # een pdf uit een eerdere beurt: te veel ineens mislukt, dit deel lukt; dan een andere bron
            kopie = re.findall(r"also saved to (/[\w./-]{1,300}\.pdf)", json.dumps(berichten[:begin]))[-1]
            stappen = [("Read", {"file_path": kopie, "pages": b}) for b in ("1-30", bladen[1])] if not ronde else [("WebFetch", {"url": PAGINA, "prompt": "marge"})]
            return self.zend(verzoek, [*([{"type": "text", "text": "Bladzijde 1-30 kon ik niet in één keer lezen."}] if ronde else []),
                                       *({"type": "tool_use", "id": f"toolu_{begin}_{ronde}_{i}", "name": n, "input": v} for i, (n, v) in enumerate(stappen))], "tool_use")
        if "bronnen" in vraag and ronde < 2:
            uitkomsten = sorted((d["tool_use_id"], json.dumps(d["content"])) for b in berichten[begin + 1:] if b["role"] == "user" for d in b["content"] if d["type"] == "tool_result")
            kopieen = [k[1] for _, u in uitkomsten if (k := re.search(r"also saved to (/[\w./-]{1,300}\.pdf)", u))]
            stappen = [("WebSearch", {"query": "marge Ahold Delhaize 2026"}), *(("WebFetch", {"url": u, "prompt": "marge"}) for u in (PAGINA, WEG, PDF, LANG))] if not ronde \
                else [("Read", {"file_path": pad, **bladen}) for pad, bladen in zip(kopieen, ({}, {"pages": "900-901"}))]
            return self.zend(verzoek, [{"type": "text", "text": "Ik zoek de verslagen op."},
                                       *({"type": "tool_use", "id": f"toolu_{begin}_{ronde}_{i}", "name": n, "input": v} for i, (n, v) in enumerate(stappen))], "tool_use")
        tekst, wacht = antwoord(opdrachten)
        if "bronnen" in vraag:
            tekst += (f"\n\nDe marge staat in [het tussentijdse verslag]({PDF}). [Het lange document]({LANG}) kon ik niet lezen."
                      f"\n\n```herkomst\n{PAGINA} IANA (beheerder)\n{PDF} Ahold Delhaize, tussentijds verslag (onderneming zelf)\n```")
        self.zend(verzoek, [{"type": "text", "text": tekst}], "refusal" if "middenin" in vraag else "end_turn", wacht, deel=0.4 if "middenin" in vraag else 1, vraag=vraag)

    def zend(self, verzoek, blokken, einde="end_turn", wacht=False, deel=1, vraag="zonder meting"):
        """Eén bericht van Claude. Met `deel` onder 1 valt de rest van de tekst weg."""
        opnieuw = opnieuw_vanaf(vraag)
        self.begin(**{} if "zonder meting" in vraag else {
            "anthropic-ratelimit-unified-status": "allowed", "anthropic-ratelimit-unified-representative-claim": "seven_day", "anthropic-ratelimit-unified-reset": opnieuw,
            "anthropic-ratelimit-unified-7d-utilization": "0.53", "anthropic-ratelimit-unified-7d-reset": opnieuw,
            "anthropic-ratelimit-unified-usage-scopes": json.dumps({"others": {"264d05e766ec": {"utilization": 0.74, "resets_at": int(opnieuw)}}})})
        self.meld("message_start", message={"id": f"msg_{time.time_ns()}", "type": "message", "role": "assistant", "model": verzoek["model"], "content": [],
                                            "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})
        for i, blok in enumerate(blokken):
            leeg = {"text": {"text": ""}, "tool_use": {"input": {}}, "server_tool_use": {"input": {}}}.get(blok["type"], {})
            self.meld("content_block_start", index=i, content_block={**blok, **leeg})
            if "input" in leeg:
                self.meld("content_block_delta", index=i, delta={"type": "input_json_delta", "partial_json": json.dumps(blok["input"])})
            elif leeg:
                self.schrijf(blok["text"], wacht, deel, lambda d, i=i: self.meld("content_block_delta", index=i, delta={"type": "text_delta", "text": d}))
            self.meld("content_block_stop", index=i)
        self.meld("message_delta", delta={"stop_reason": einde, "stop_sequence": None}, usage={"output_tokens": 1})
        self.meld("message_stop")

    def schrijf(self, tekst, wacht, deel, meld):
        delen = re.findall(r"\S+\s*", tekst)
        for i, stuk in enumerate(delen[:int(len(delen) * deel)]):
            if wacht and i > len(delen) // 2:
                time.sleep(900)
            meld(stuk)
            time.sleep(0.03)

    def codex(self, verzoek):
        opdrachten = teksten(verzoek["input"])
        self.bewaar("Codex", verzoek, (verzoek.get("reasoning") or {}).get("effort"), opdrachten[-1])
        tekst, wacht = antwoord(opdrachten)
        if "weiger" in vraag_in(opdrachten[-1]).lower():
            return self.fout(404, "model_not_found", f"The model '{verzoek['model']}' does not exist.")
        vraag = vraag_in(opdrachten[-1]).lower()
        self.begin(**{} if "zonder meting" in vraag else {
            "x-codex-primary-used-percent": "6", "x-codex-primary-window-minutes": "10080", "x-codex-primary-reset-at": opnieuw_vanaf(vraag)})
        bericht = {"type": "message", "role": "assistant", "id": "proef", "content": []}
        self.meld("response.created", response={"id": "proef"})
        if "onderzoek" in vraag:
            for stap, melding in enumerate(("Ik bekijk eerst wat de belastingpost op de winstbrug voorstelt.",
                                            "Ik ga na of de sectorgenoten hun belastingdruk over dezelfde winst berekenen.")):
                self.stap({"type": "message", "role": "assistant", "id": f"melding{stap}", "phase": "commentary", "content": [{"type": "output_text", "text": melding, "annotations": []}]})
                time.sleep(3)
                for i in range(2 + stap):
                    self.stap({"type": "web_search_call", "id": f"zoek{stap}{i}", "status": "completed", "action": {"type": "search", "query": f"belastingdruk sectorgenoten {stap + 1}.{i + 1}"}})
                time.sleep(2)
        self.meld("response.output_item.added", output_index=0, item=bericht)
        self.schrijf(tekst, wacht, 1, lambda d: self.meld("response.output_text.delta", item_id="proef", output_index=0, content_index=0, delta=d))
        bericht["content"] = [{"type": "output_text", "text": tekst, "annotations": []}]
        self.meld("response.output_item.done", output_index=0, item=bericht)
        self.meld("response.completed", response={"id": "proef", "usage": {
            "input_tokens": 69000, "output_tokens": 1137, "total_tokens": 70137, "input_tokens_details": None, "output_tokens_details": None}})

    def stap(self, item):
        """Een onderdeel van Codex dat in één keer binnenkomt."""
        self.meld("response.output_item.added", output_index=0, item=item)
        self.meld("response.output_item.done", output_index=0, item=item)

    def meld(self, soort, **gegevens):
        self.wfile.write(f"event: {soort}\ndata: {json.dumps({'type': soort, **gegevens})}\n\n".encode())
        self.wfile.flush()

    def log_message(self, *_):
        pass


def aan():
    if CONFIG.exists() and not CONFIG.read_text().startswith(MERK) or CLAUDE.exists() and ADRES not in CLAUDE.read_text():
        sys.exit(f"Geweigerd: {CONFIG} of {CLAUDE} bestaat al en is niet van deze proef. Er is niets gewijzigd.")
    CONFIG.write_text(MERK + 'model = "proefmodel"\nmodel_provider = "proef"\nmodel_context_window = 272000\n[model_providers.proef]\nname = "proef"\n'
                      f'base_url = "{ADRES}/v1"\nwire_api = "responses"\n')
    CLAUDE.write_text(json.dumps({"env": {"ANTHROPIC_BASE_URL": ADRES}}))
    print("Codex en Claude gebruiken nu de proefdienst. Geen vraag gaat naar je abonnement.")
    if not os.environ.get("AIMM_CLAUDE_TOKEN"):
        print("Claude heeft geen token en meldt dat. Zet AIMM_CLAUDE_TOKEN=proef in .env, start opnieuw met sh scripts/compose.sh up -d duiding en herhaal: aan")


def uit():
    if CONFIG.exists() and CONFIG.read_text().startswith(MERK):
        CONFIG.unlink()
    if CLAUDE.exists() and ADRES in CLAUDE.read_text():
        CLAUDE.unlink()
    for pad in (DIENST, INVOER):
        pad.unlink(missing_ok=True)
    print("Codex en Claude gebruiken weer het abonnement van deze omgeving.")


def invoer():
    regels = INVOER.read_text().splitlines() if INVOER.exists() else []
    if not regels:
        sys.exit("Er is nog geen modelinvoer.")
    verzoek = json.loads(regels[-1])
    print("Beurt {} · {dienst} · model {model} · denktijd {denktijd} · gereedschap: {gereedschap}\n{tekst}".format(len(regels), **verzoek))


def nieuwe_versie():
    from datetime import UTC, datetime

    from aimm import app
    from aimm.opslag import Aandelen, Jaarcijfers

    def vervang(deel):
        if isinstance(deel, dict):
            return {k: vervang(v) for k, v in deel.items()}
        return [vervang(d) for d in deel] if isinstance(deel, list) else OUD_NIEUW.get(deel, deel) if isinstance(deel, str) else deel

    with app.verbinding() as db:
        aandeel = next((a for a in Aandelen(db).lijst() if a["code"] == "AD.AS"), None)
        if not aandeel:
            sys.exit("Zet eerst Ahold Delhaize klaar met: sh scripts/klaarzetten.sh AD.AS")
        opslag, nu = Jaarcijfers(db), datetime.now(UTC)
        sleutel = opslag.onderneming(aandeel["id"])
        oud = opslag.actuele_levering(sleutel)
        nieuw = opslag.nieuwe_levering(sleutel, aandeel["isin"], aandeel["code"])
        db.execute("INSERT INTO bestanden SELECT %s, bron, %s, sha256 FROM bestanden WHERE levering = %s", (nieuw, nu, oud))
        reeks = {**vervang(opslag.reeks(oud)), "opgehaald_op": nu.isoformat()}
        opslag.bewaar_reeks(nieuw, reeks, app.normalisatie.kern(reeks))
        opslag.koppel(aandeel["id"], sleutel, nieuw)
        opslag.verwijder([oud])
        app.werk_bij(db, sleutel)
        print(f"Levering {oud} en haar uitkomsten zijn verwijderd: {not opslag.bestaat(oud) and opslag.uitkomst(oud, 'verdienkracht') is None}. "
              f"Levering {opslag.actuele_levering(sleutel)} geldt nu: groepswinst 2025 is 2.444 miljoen EUR, winst per aandeel 2,90 EUR.")


if __name__ == "__main__":
    stap = sys.argv[1]
    if stap == "dienst":
        ThreadingHTTPServer(("127.0.0.1", 18777), Dienst).serve_forever()
    else:
        {"aan": aan, "uit": uit, "invoer": invoer, "nieuwe-versie": nieuwe_versie}[stap]()
