# AIMM

AIMM beantwoordt twee vragen van de belegger:

- Is het een goed aandeel?
- Hoe is het aandeel geprijsd?

Voor beide ligt het theoretisch kader vast. Daaruit volgt de analyse. Die heeft genormaliseerde data nodig, en die
heeft weer betrouwbare bronnen nodig. Niets meer, niets minder.

We bouwen in [kleine, controleerbare stappen](docs/roadmap.md). Elke stap is zichtbaar op het scherm en levert de belegger iets op.

## Starten

```bash
sh scripts/setup-env.sh
export DOCKER_HOST=unix:///run/pma-docker/docker.sock
docker compose up -d --build --wait
```

Daarna staat AIMM op http://127.0.0.1:8504. De sleutels staan in `.env` (niet in Git).

## Wat er staat

- `frontend`: het scherm in de [huisstijl](frontend/app/globals.css).
- `backend/aimm/ophalen`: ophalen bij EODHD, ESEF, SEC en de AI-modellen. Alleen ophalen; het antwoord blijft
  ongewijzigd.
- [Normalisatie](backend/aimm/normalisatie/__init__.py) normaliseert één levering tot jaarcijfers. [Jaarreeks](backend/aimm/normalisatie/jaarreeks.py)
  kiest de publicaties per post. De [ondernemingsregels](backend/aimm/normalisatie/ondernemingen/) toetsen onder meer
  de balans, bedrijfsresultaten, herzieningen en kasopgaven.
- [Opslag](backend/aimm/opslag.py) bewaart de levering, de genormaliseerde reeks en elke analyse afzonderlijk.
  [De applicatie](backend/aimm/app.py) coördineert het bijwerken via `werk_bij`.
- [Analyse](backend/aimm/analyse/__init__.py) berekent Verdienkracht uit de opgeslagen reeks. Per jaar bevat
  `perioden` de context per post, `batenbasis` zo nodig de afzonderlijke balans bij de baten,
  `balansconflicten` de reden per onbevestigde post en `zelfde_indeling` het bewijs voor een gedeelde
  herindeling met het voorgaande jaar. De analyse koppelt dit bewijs aan de maatstaven van het gekozen model.
- [Rapportage](frontend/app/verdienkracht/) toont de opgeslagen uitkomst. Zo geeft `kas.na_aankopen`
  de status, de bijbehorende posten en hun betekenis voor de grafiek.
- [Kwaliteitskader](docs/theorie/kwaliteitskader.md) met de rekenkaders en gegevens per financieel model.
- `.ai/loop.json` en `.promptmanager`: de aansluiting op PromptManager. `/start-loop` start een lus via MCP.
- `scripts/check.sh` controleert; `scripts/release.sh` voegt samen, pusht naar main en zet de branch live. De [back-up](#back-up-en-herstel) draait apart.

## Ontwikkelen

De eerste stap is [Mijn aandelen](.ai/features/.archive/01-mijn-aandelen/spec.md).
Daarna volgt [Verdienkracht](.ai/features/.archive/02-verdienkracht/spec.md).
Zie [CLAUDE.md](CLAUDE.md) voor de projectafspraken.

Zet lokaal `DB_WACHTWOORD` (hex) en `EODHD_API_KEY` in `.env`. Zet voor een nieuwe
installatie zonder bestaand Codex-volume ook `CODEX_EXTERN=false`.
De architectuurcontrole `sh scripts/architectuur.sh [map]` toetst de regels uit CLAUDE.md; de norm staat in
`scripts/architectuur/regels.toml` en voorbeelden staan in `scripts/architectuur/voorbeelden/`.
De controles draaien in de images van het project. De host heeft alleen Docker nodig.

De PromptManager-runner voert geen programma’s uit vanuit `/tmp`. Maak tijdelijke builds en virtuele omgevingen
in de worktree of onder `$HOME`.

## Werkmap en release

Ontbreekt bij een zelfstandige implementatie de toegewezen worktree, vraag dan
een werkmap aan bij PromptManager voor AIMM (project 36).

**Externe agents via MCP.** Gebruik voor werkmapbeheer rechtstreeks `promptmanager_execute`
met `project_id: 36` in `arguments`. Open hiervoor geen opdracht met `promptmanager_open`.
Zo ontstaat geen `ai_run`. Blijf in dezelfde clientsessie. Bij een al geopende opdracht
gelden de aangeboden acties van die opdracht.

1. Geef bij `worktree/create` ook `branch` en `purpose` mee (`feature`, `bugfix`, `refactor` of `spike`).
   Bewaar `worktree.id`.
   Werk op de host in `host_working_directory` of in de container in `required_working_directory`.
   Volg de inrichting via `worktree/list` tot `setup_status` op `complete` staat.
   Lees bij `failed` de `setup_message`. Gebruik voor een nieuwe poging `worktree/setup` met `worktree_id`.
2. Gebruik voor een gevraagde handmatige release de [testresultaten](#testen-in-de-worktree)
   van de vrij te geven versie. Ontbreken die, test dan eerst die versie in de worktree.
   Ga met `worktree/return` terug naar de hoofdmap.
   Voer daar `sh scripts/release.sh <branch>` uit. Voor `worktree/merge` vereist PM een open opdracht.
3. Ruim na de geslaagde release alleen de zelf aangemaakte worktree op met `worktree/remove`
   en het bewaarde ID als `worktree_id`. Bij `removal_queued` ruimt de PM-runner ook Docker op.
   Controleer met `worktree/list` tot het ID verdwijnt of `removal_status` op `failed` staat.
   Meld bij een fout de `removal_message` of bij weigering de reden. Forceer geen verwijdering.

## Testen in de worktree

Buiten een Loop controleer je code met `sh scripts/check.sh` (backend en TypeScript).
In implementatie- en bugfixloops verzorgt PromptManager de standaardcontroles en de acceptatieproef.
Een specloop beoordeelt de tekst in een aparte kopie en voert geen builds of tests uit.
Verzamel alleen aanvullend bewijs voor wat nog onzeker is. Bij alleen Markdown
volstaan syntax- en linkcontroles.

Test geïsoleerd met echte gegevens. Gebruik ook voor de [browserproef](#browserproef-in-de-worktree)
de eigen worktree en ontgrendel uitsluitend met de sleutel van die omgeving.

De Loop-runner heeft de juiste Docker-engine al. Op de host kies je die zoals bij
[Starten](#starten). Gebruik vanaf de worktree-root `sh scripts/compose.sh` zodat de
projectnaam van de runner de eigen omgeving niet overschrijft. Docker ziet de paden
van de runner niet. Gebruik het Compose-netwerk en geef scripts via stdin door.

In een door PromptManager ingerichte worktree draait `sh scripts/check.sh` de backendtests
in de API-container met de eigen PostgreSQL-service `db`. Voor een aanvullende SQL-proef
op de draaiende database volstaat bijvoorbeeld

```bash
sh scripts/compose.sh exec -T db psql -U aimm -d aimm -c 'SELECT current_database()'
```

### Twee codeversies vergelijken

`sh scripts/vergelijk.sh <startcommit> [<lijst> <sha256>]` vergelijkt de werkmap, inclusief
lokale wijzigingen, met de startcommit op een lijst uit de gedeelde broncache. Zonder lijstkeuze
gelden `loop-65` en haar oorspronkelijke SHA-256
`6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`. Een eerdere of nieuwe lijst
kies je met haar naam en de SHA-256 die [de beheeropdracht](#broncache-aanvullen-of-verversen)
meldde. Een verversing verandert de standaard nooit. `scripts/cachemap.sh` vindt de cache op de
ontwikkelhost in `/opt/dev/aim/aimm-cache/` en in de Loop in `/projects/aim/aimm-cache/`;
`AIMM_CACHE` kiest een andere map, zoals een tijdelijke proefcache.
Het geeft de bestanden uit `selecties/<lijst>.sha256` via stdin aan een container zonder
netwerk en database. Daar controleert de huidige Opslag de lijst tegen de afgesproken
SHA-256 en elk bestand bij het lezen. Beide versies rekenen op dezelfde leveringen.

De uitvoer noemt beide versies, de SHA-256 van de lijst, per onderneming en onderdeel
gelijk of verschil, het aantal verwerkte leveringen, de bronverzoeken, de rekentijd en de
exitstatus. Alleen **alles gelijk** geeft 0. Ontbreekt de set of een bestand, wijkt de lijst
af of faalt een levering, dan stopt de vergelijking met een fout en haalt niets op.
Hergebruik de uitvoer binnen de Loop zolang invoer, rekenwerk en vergelijkingscode gelijk blijven.
Verlangt een opdracht de vergelijking, dan controleert de reviewer selectie en codeversies in
deze uitvoer. Zonder die uitvoer blijft de vergelijking onbewezen. Een gewone bouwstap
vergelijkt niet verplicht. Herstel van de cache staat in
[de herstelinstructies](/opt/dev/aim/aimm-cache/LEESMIJ.md#herstel-op-de-ontwikkelhost).

### Broncache aanvullen of verversen

Buiten de Loop, op de ontwikkelhost, voor één rapporterende onderneming per opdracht:

```sh
sh scripts/broncache.sh aanvullen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst> [<lokale cache>]
sh scripts/broncache.sh verversen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst>
```

De opdracht draait op de host met `python3` (3.13 of nieuwer) en alleen de standaardbibliotheek;
Docker kan de cache niet koppelen. De centrale functie `lever` (`backend/aimm/bronlevering.py`)
beslist over hergebruik of ophalen, zoals voor **Verdienkracht**. Opslag leest, controleert en
schrijft de cache. De bronsleutels komen uit `.env`; een database is niet nodig en
**Verdienkracht** verandert niet.

- **Aanvullen** hergebruikt een levering van de onderneming uit de gekozen lijst, een andere lijst
  of de meegegeven lokale cache (zelfde opbouw, bijvoorbeeld een herstelde back-up) zonder
  bronverzoek. Alleen als Opslag bevestigt dat er geen levering is, haalt `lever` de onderneming op.
- **Verversen** raadpleegt eerst Opslag en haalt daarna alleen deze onderneming opnieuw op.
- Is een lijst of een bestand van de gekozen levering onleesbaar of beschadigd, dan stopt de
  opdracht vóór elke opvraag. Dat geldt ook als de lijsten bij het ISIN verschillende bevestigde
  ondernemingen noemen; een `ISIN:`-sleutel wijkt wel voor een bevestigde onderneming. Een
  bevestigde overgang, zoals van CIK naar LEI, legt de nieuwe levering vast als `vervangt`; de
  oude sleutel telt daarna bij elke notering van die onderneming niet meer als tegenstrijdig.
  Bij publicatie bepaalt Opslag alle bevestigde vorige sleutels van de uiteindelijke onderneming,
  ook als die pas na identificatie bekend is, met dezelfde regel als bij het raadplegen. Daartoe
  hoort ook een geïsoleerde `ISIN:`-sleutel die bij hetzelfde ISIN voor de onderneming wijkt.
  Koppelingen die de opvraag zelf bevestigt (een geaccepteerde overgang van de registratie, of een
  CIK die EODHD naast de LEI uit GLEIF noemt) tellen daarbij mee, zodat de hele keten, zoals
  `ISIN:` → CIK → LEI, in de nieuwe lijst staat. Zonder bevestigde CIK ontstaat geen koppeling.
  Na de identificatie toetst de opdracht de sleutel ook aan wat de cache al over de onderneming
  weet. Wijst die op een andere of een tweede onderneming (bijvoorbeeld een CIK die al naar een
  LEI is overgegaan, of een andere LEI bij dezelfde CIK), dan stopt de opdracht vóór elke verdere
  opvraag. Elke volgende lijst van die onderneming, ook na
  overname uit een lokale cache, delen na identificatie of verversen, neemt de overgang over en
  blijft zo zonder de lijst of cache waar die eerst stond bruikbaar.
  Een nieuwe lijst bevat één levering per onderneming; leveringen onder de oude sleutel vervallen.
  Staat de levering al in de gekozen lijst maar de overgang alleen in de lokale cache, dan legt
  een nieuwe lijst de overgang vast. Elke levering behoudt haar eigen verzoek (ISIN en code).
- Bevestigt de identificatie de onderneming niet (bijvoorbeeld een ander ISIN bij EODHD), dan
  stopt de opdracht na de identificatie. Dat geldt ook als de identificatie geen jaarstukken kan
  opleveren (geen rekenmodel, of geen LEI of CIK). Er wordt dan niets bewaard of gepubliceerd.
- Bij een fout noemt de melding de bronnen die al waren opgevraagd.

De uitvoer noemt de gebruikte levering, haar ophaaltijden, de bronnen die zijn opgevraagd en de
nieuwe lijst met haar SHA-256 en het aantal ongewijzigde leveringen. Opslag publiceert de nieuwe
lijst pas na controle van de levering en nooit onder een bestaande naam; de gekozen en eerdere
lijsten blijven leesbaar. Een onderbroken opdracht laat hooguit verborgen tijdelijke bestanden of
ongebruikte bronbestanden achter. Controleer een lijst vóór gebruik vanuit de cache met
`sha256sum --check --quiet selecties/<lijst>.sha256` en vergelijk daarna met
`sh scripts/vergelijk.sh <startcommit> <lijst> <sha256>`.

## Toegang

Open de webpagina op het adres van deze installatie. Ontgrendel AIMM met
`AIMM_API_KEY` uit de lokale `.env`. Deel deze sleutel niet via chat of logs.
`sh scripts/setup-env.sh` maakt alleen een ontbrekende sleutel aan. Een eigen sleutel
bevat minimaal 64 tekens. De browser ontvangt na ontgrendeling een HttpOnly-cookie.
De sessie geldt standaard 30 dagen (`AIMM_SESSION_DAYS`). Vergrendelen wist de cookie.
De sleutel vervangen en de API opnieuw starten maakt bestaande sessies ongeldig.

- Op de eigen computer is het standaardadres `http://127.0.0.1:8504`.
  `AIMM_LOCAL_TRUST=1` geeft de browser rechtstreeks op die lokale origin toegang
  zonder sleutel. Laat deze instelling uit op gedeelde computers en in testomgevingen.
- Voor een ander apparaat in het eigen tailnet wijst Tailscale Serve naar de lokale webpoort.
  Vul de exacte HTTPS-origin uit `tailscale serve status` in bij `AIMM_PRIVATE_ORIGIN`,
  inclusief een afwijkende poort en zonder pad of afsluitende slash. Via deze ingang blijft
  de sleutel nodig. Gebruik geen publieke Funnel. Herstart na aanpassing met
  `docker compose up -d --wait api` op dezelfde Docker-engine.
- Een API-client gebruikt de sleutel als bearer-token. De interne gezondheidscontrole loopt
  rechtstreeks naar de API. Alleen `/api/v1/` gaat via de webserver.

## Browserproef in de worktree

PromptManager geeft elke worktree een eigen adres, database en sleutel. Maak voor de proef alleen de
testgegevens aan die je nodig hebt, via AIMM zelf. Voeg bijvoorbeeld een aandeel toe via **Zoeken**.

Bij een draaiende acceptatieomgeving opent [metBrowser](frontend/browser.mjs) de eigen
webpagina via Playwright, ontgrendelt die en sluit de browser na de proef.

```bash
sh scripts/compose.sh run --build --rm --no-deps -T e2e <<'JS'
import { metBrowser } from "./browser.mjs";
await metBrowser(async page => {
  console.log(await page.getByRole("heading", { level: 1 }).innerText());
});
JS
```

Voor de bestaande [toegangsproef](scripts/toegang.mjs) met vergrendelen en herladen
gebruik je hetzelfde commando met `< scripts/toegang.mjs` in plaats van het JS-blok.

### Schermproef zonder ophalen

Het ophalen van één onderneming kan in een verse worktree langer dan tien minuten duren of
mislukken. Gaat de proef over het scherm, gebruik dan de [gedeelde broncache](#twee-codeversies-vergelijken).
`AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh <startcommit>` geeft in ongeveer een minuut de analyses
van alle ondernemingen in de lijst. Ze staan op de regel `Rekenuitvoer:` onder `huidig`, per
onderneming bij `analyse`. Geef zo'n analyse in de browserproef met `page.route` terug als antwoord op
`POST /api/v1/aandelen/<id>/verdienkracht`, in de vorm `{code, analyse, fout: null, status: "gereed"}`.
Vermeld in het verslag dat het ophalen zelf dan niet is bewezen.

## Back-up en herstel

Het Compose-volume `bronnen` bevat elk origineel eenmaal onder `<eerste twee tekens>/<SHA-256>`.
PostgreSQL bewaart per levering de bron, ophaaltijd en hash. Bij de eerste start
verplaatst de API bestaande bestanden binnen de databasetransactie. Bewaar de
laatste volledige dump voor een eventuele terugkeer naar de oude versie.

Op de ontwikkelhost draait `aimm-backup.timer` dagelijks om 00.30 uur lokale tijd.
Installeer op main met `systemctl --user link "$PWD/scripts/aimm-backup.service"`
en `systemctl --user enable --now "$PWD/scripts/aimm-backup.timer"`.
Gebruik `systemctl --user start aimm-backup.service` voor de eerste of een extra kopie.
De bestaande uursynchronisatie neemt `/srv/aimm-backups` mee naar Google Drive.
De release vermeldt de laatste back-up in het log. In een worktree gebruikt
`sh scripts/backup.sh` standaard het eigen volume `backups`.

Herstel met de API gestopt. Zet de gekozen dump met `pg_restore` terug in een
lege database en kopieer de inhoud van `documents/` met de submappen naar het
bijbehorende volume `bronnen`. Houd de mappen schrijfbaar voor de API (uid 1000).
Start daarna de API. Bewaar de gedeelde bestanden zolang een dump ernaar kan verwijzen.
