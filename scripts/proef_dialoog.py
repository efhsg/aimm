"""De dialoog naspelen: echte Codex-software en echte opgeslagen cijfers, met een nagebootste modeldienst.

Draait via scripts/proef_dialoog.sh in de containers van een testomgeving. `aan` laat Codex in het werkproces de dienst
op poort 18777 gebruiken in plaats van het abonnement; `uit` haalt dat weg. De dienst bewaart elke modelinvoer; `invoer`
toont de laatste, met het gevraagde model en de denktijd. Een vraag met "ondanks" krijgt alleen een eerste deel en wacht dan; een vraag met "tegenvraag" krijgt
een tegenvraag; een vraag met "weiger" krijgt een fout alsof het model niet bestaat. Elk ander antwoord verwijst naar beide groeicijfers en het geschatte aantal aandelen; met "zonder links"
staat er geen verwijzing in en met "foute links" twee goede naast vijf onjuiste. Gaat er verslagtekst mee, dan verwijst het
ook naar twee passages en naar een plaats die niet bestaat. `nieuwe-versie` vervangt de levering van
Ahold Delhaize door een herkenbaar afwijkende en verwijdert de oude met haar uitkomsten uit de proefdatabase. De
broncache blijft ongemoeid.
"""

import json
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CODEX = Path("/data/codex")
CONFIG, DIENST, INVOER = CODEX / "config.toml", CODEX / "proefdienst.py", CODEX / "proefinvoer.jsonl"
MERK = "# Proefdienst van scripts/proef_dialoog.sh\n"
OUD_NIEUW = {"2264000000.0": "2444000000.0", "2.50": "2.90"}  # groepswinst en winst per aandeel 2025


def antwoord(beurten):
    tekst = beurten[-1]
    vraag = re.search(r"===== VRAAG VAN DE BELEGGER =====\n\n(.*?)\n\n===== EINDE VRAAG", tekst, re.S)[1]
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
    kop = "**Ziet** — " if "Dit wordt je eerste antwoord" in tekst else ""
    return "\n\n".join([
        f"{kop}Proefantwoord van de {rol.lower()} op “{vraag}”. Eerdere beurten in deze sessie: {len(beurten) - 1}.",
        "**Staat vast** — uit het meegestuurde pakket:", "\n".join(regels) or "Geen groeicijfers in het pakket.",
        *([f"Van {begin} naar {eind} groeide de winst per aandeel met {winst[jaren]}, tegenover {groei[jaren]} voor de groepswinst. "
           f"In {eind} telde het bedrijf gemiddeld {stuks[eind].replace(' aandelen]', ']')} aandelen, een schatting.",
           f"| Groei {jaren} | Verandering |\n|---|---|\n| Groepswinst | {groei[jaren]} |\n| Omzet | niet besproken |"] if jaren and "zonder links" not in vraag.lower() else []),
        *([f"De winst per aandeel groeide **harder** door inkoop. Het geschatte aantal aandelen daalde van {aantal[1]} naar {aantal[2]} miljoen."] if aantal else []),
        *([f"**Uit het verslag** — Het bedrijf meldt dit zelf ({passages[0]}). [Een andere passage]{passages[-1][passages[-1].index(']') + 1:]} spreekt "
           "dat deels tegen. Een verzonnen plaats: [jaarverslag, p. 999](aimm:0000-t99)."] if passages else []),
        *([f"De bedragen staan op {' en '.join(kaarten)}."] if kaarten else []),
        "**De vergelijking die mijn lezing draagt** — groepswinst naast winst per aandeel, begin- en eindjaar.",
        "**Wat ik miste** — de betaalde prijs per ingekocht aandeel."]), "ondanks" in vraag.lower()


def links(tekst, begrip):
    """Per jaar of periode de link die de opdracht voor dit begrip meegeeft."""
    regel = re.search(rf"^- {begrip}: (.+)$", tekst.partition("===== DIT GESPREK =====")[2], re.M)
    return dict(re.findall(r"([\d–]+) (\[[^]]+\]\(aimm:[^)]+\))", regel[1])) if regel else {}


class Dienst(BaseHTTPRequestHandler):
    """Alleen wat Codex van een modeldienst nodig heeft: één antwoord als stroom van gebeurtenissen."""

    def do_POST(self):
        verzoek = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with INVOER.open("a") as bestand:
            bestand.write(json.dumps(verzoek) + "\n")
        berichten = ["".join(d.get("text", "") for d in i["content"]) for i in verzoek["input"] if i.get("role") == "user"]
        tekst, wacht = antwoord([b for b in berichten if "===== VRAAG VAN DE BELEGGER =====" in b])
        if "weiger" in re.findall(r"VRAAG VAN DE BELEGGER =====\n\n(.*?)\n\n===== EINDE VRAAG", "".join(berichten), re.S)[-1].lower():
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": {"code": "model_not_found", "message": f"The model '{verzoek['model']}' does not exist."}}).encode())
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        bericht = {"type": "message", "role": "assistant", "id": "proef", "content": []}
        self.meld("response.created", response={"id": "proef"})
        self.meld("response.output_item.added", output_index=0, item=bericht)
        delen = re.findall(r"\S+\s*", tekst)
        for i, deel in enumerate(delen):
            if wacht and i > len(delen) // 3:
                time.sleep(900)
            self.meld("response.output_text.delta", item_id="proef", output_index=0, content_index=0, delta=deel)
            time.sleep(0.08)
        bericht["content"] = [{"type": "output_text", "text": tekst, "annotations": []}]
        self.meld("response.output_item.done", output_index=0, item=bericht)
        self.meld("response.completed", response={"id": "proef", "usage": {
            "input_tokens": 1, "output_tokens": 1, "total_tokens": 2, "input_tokens_details": None, "output_tokens_details": None}})

    def meld(self, soort, **gegevens):
        self.wfile.write(f"event: {soort}\ndata: {json.dumps({'type': soort, **gegevens})}\n\n".encode())
        self.wfile.flush()

    def log_message(self, *_):
        pass


def aan():
    if CONFIG.exists() and not CONFIG.read_text().startswith(MERK):
        sys.exit(f"Geweigerd: {CONFIG} bestaat al en is niet van deze proef. Er is niets gewijzigd.")
    CONFIG.write_text(MERK + 'model = "proefmodel"\nmodel_provider = "proef"\n[model_providers.proef]\nname = "proef"\n'
                      'base_url = "http://127.0.0.1:18777/v1"\nwire_api = "responses"\n')
    print("Codex gebruikt nu de proefdienst. Geen vraag gaat naar je abonnement.")


def uit():
    if CONFIG.exists() and CONFIG.read_text().startswith(MERK):
        CONFIG.unlink()
    for pad in (DIENST, INVOER):
        pad.unlink(missing_ok=True)
    print("Codex gebruikt weer het abonnement van deze omgeving.")


def invoer():
    regels = INVOER.read_text().splitlines() if INVOER.exists() else []
    if not regels:
        sys.exit("Er is nog geen modelinvoer.")
    verzoek = json.loads(regels[-1])
    print(f"Beurt {len(regels)} · model {verzoek['model']} · denktijd {(verzoek.get('reasoning') or {}).get('effort')} · gereedschap: {[t.get('name') or t['type'] for t in verzoek.get('tools', [])]}")
    print("".join(d.get("text", "") for d in verzoek["input"][-1]["content"]))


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
