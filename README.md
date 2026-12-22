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
mkdir -p /opt/dev/aim/aimm-cache && sh scripts/cacherechten.sh
sh scripts/compose.sh up -d --build --wait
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
  De bronbestanden en het register van leveringen staan in één [gedeelde broncache](docs/broncache.md), de aandelenlijst,
  de keuze, de jaarcijfers en de analyses in de database. [Opruimen](backend/aimm/opruimen.py) bepaalt welke leveringen blijven.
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
van de runner niet. Gebruik het Compose-netwerk en geef scripts via stdin door. Alleen de
[gedeelde broncache](#de-broncache-koppelen) koppelt een container rechtstreeks, alleen-lezen.

In een door PromptManager ingerichte worktree draait `sh scripts/check.sh` de backendtests
in de API-container met de eigen PostgreSQL-service `db`. Voor een aanvullende SQL-proef
op de draaiende database volstaat bijvoorbeeld

```bash
sh scripts/compose.sh exec -T db psql -U aimm -d aimm -c 'SELECT current_database()'
```

### De broncache koppelen

Elke container koppelt de [gedeelde broncache](docs/broncache.md) op `/broncache`; niemand kopieert haar.

| Omgeving | Lezen | Bewaren |
|---|---|---|
| App op `main` | Gedeelde cache | Gedeelde cache |
| Beheeropdracht op de host | Gedeelde cache | Gedeelde cache |
| Worktree en Loop | Gedeelde cache, alleen-lezen | Eigen volume `eigen`, verdwijnt met de worktree |

Alleen `scripts/cachemap.sh` bepaalt het pad en alleen `scripts/cacherechten.sh` de toegangsrechten.
Dat pad geldt op de host van de testengine: `/opt/dev/aim/aimm-cache`. De Loop-runner ziet dezelfde map
als `/projects/aim/aimm-cache`, maar dat pad kent de engine niet; geef het dus nooit mee.
`AIMM_CACHE` kiest een andere map, als absoluut pad op de host van de engine. De rootless engine
(`pma-docker`) en de appgebruiker `aimm` in haar containers lezen alleen waar de ACL's dat toestaan,
nu alleen `/opt/dev/aim/aimm-cache`. Kan de engine de gekozen map niet koppelen, dan stopt de opdracht
met de reden van Docker, zonder terug te vallen op de standaardcache. `scripts/compose.sh` weigert elke map die niet de hoofdmap is
en geen eigen testomgeving heeft, want alleen de alleen-lezen koppeling houdt een worktree tegen. Ook de standaardlijst (`loop-65`
met haar oorspronkelijke SHA-256) staat in `scripts/cachemap.sh`.

- **Bouwcontrole.** `sh scripts/opslagcontrole.sh` draait in de Loop naast `check.sh` en
  `architectuur.sh`. Ze normaliseert en analyseert elke levering van de standaardlijst, en daarnaast van elke
  onderneming in het register de levering die Normalisatie kiest, met de code
  van de werkmap, zonder netwerk en zonder database, en zet jaarcijfers en analyse streng om naar JSON
  zoals Opslag ze bewaart. Rood noemt per levering de notering, de fout en het pad naar de waarde.
  Groen zegt niets over de juistheid van bedragen. Ze duurt ongeveer tien seconden.
- **Testomgeving.** In de eigen testomgeving van een worktree voegt `sh scripts/compose.sh`
  `compose.broncache.yaml` toe: de API koppelt de cache. Een eigen projectnaam staat in `.env` op precies
  één regel `COMPOSE_PROJECT_NAME=<naam>`, letterlijk, zonder aanhalingstekens, commentaar of `export`, en is
  niet `aimm`. `compose.sh` geeft die naam met `-p` aan Compose. De hoofdmap koppelt de cache met schrijfrecht; elke
  andere map zonder zo'n eenduidige eigen naam wordt geweigerd (`scripts/testomgeving.sh`).
- **Vergelijking.** Zie hieronder.

### Ondernemingen klaarzetten

In de eigen testomgeving van een worktree, met een draaiende API:

```sh
sh scripts/klaarzetten.sh AD.AS SHEL.LSE NKE.US
```

Per noteringscode uit de standaardlijst zet de applicatie het aandeel van het oorspronkelijke
verzoek in de aandelenlijst, zonder **Zoeken**. ISIN en noteringscode komen uit het verzoek;
Normalisatie levert naam en noteringsvaluta uit het EODHD-bestand van de levering. Daarna volgen
dezelfde identificatie en koppelingscontrole als bij het ophalen. De database legt de levering vast met haar
oorspronkelijke verzoek en ophaaltijden; de bestanden blijven in de cache. `werk_bij` normaliseert, analyseert en kiest de actuele
levering, zoals na het ophalen. Daarna toont **Verdienkracht** de onderneming zonder bronvraag.

- Een fout bij het opslaan, zoals een waarde die geen JSON is, wordt hier zichtbaar.
- Bij een ontbrekend of beschadigd bestand, een onzekere koppeling of een aandeel dat al in de lijst
  staat, stopt het klaarzetten met de reden. Het haalt nooit iets op.
- In de hoofdmap of zonder eigen projectnaam stopt de opdracht zonder Compose aan te roepen. Een
  draaiende container houdt de koppeling van haar start. Koppelt de API niet alleen-lezen precies de
  gekozen cache (bijvoorbeeld na een andere `AIMM_CACHE`), dan stopt de opdracht met de koppeling die
  zij wel heeft. Start de API dan opnieuw met `sh scripts/compose.sh up -d --wait`. Zonder gekoppelde
  cache weigert de applicatie vóór de eerste schrijfactie.
- Klaarzetten toetst het bewaren van bronbestanden niet. Raakt een wijziging die stap, het ophalen of de
  identificatie, haal dan één onderneming live op via **Zoeken** en vermeld de duur in het verslag.
- Staat een aandeel al in het register of een lijst, dan toont ook **Zoeken** en **Toevoegen** het zonder jaarverslagen
  op te halen. Het log van de API noemt per opvraag wat is hergebruikt en welke bronnen zijn bevraagd.

### Een overgang naspelen

In de eigen testomgeving van een worktree, met een draaiende API, speelt deze opdracht een overgang van CIK
naar LEI na met de gewone route van **Verdienkracht**. Alleen de bronantwoorden zijn nagebootst, uit de broncache:

```sh
sh scripts/proef_overgang.sh begin
sh scripts/proef_overgang.sh ververs-b
```

| Stap | Verwacht |
|---|---|
| `begin` | Zet de proef terug: aandelen A en B tonen SEC, US GAAP, 2020–2024. C is Apple |
| `ververs-b` | B bevestigt CIK 40987 en een LEI: A en B tonen ESEF, IFRS, 2020–2025, dezelfde ophaaltijd |
| `ververs-a` | A levert alleen de CIK: beide tonen dezelfde ESEF-reeks met een nieuwe ophaaltijd |
| `strijdig` | B krijgt CIK 320193 en daarna 999: niets wijzigt bij A, B en C; de reden staat bij B |
| `onbruikbaar` | De ESEF-verslagen zijn onbereikbaar: A en B houden hun reeks; de reden staat bij B |
| `toon` | De huidige stand |

`strijdig` en `onbruikbaar` werken zowel direct na `begin` als na `ververs-b`. Open de aandelen daarna in
**Verdienkracht**, zo nodig na `sh scripts/compose.sh restart api`. **Opnieuw ophalen** in het scherm bevraagt
de echte bronnen. Die kennen de fictieve aandelen A en B niet, dus gebruik daarvoor de opdracht.

### Twee codeversies vergelijken

`sh scripts/vergelijk.sh <startcommit> [<lijst> <sha256>]` vergelijkt de werkmap, inclusief
lokale wijzigingen, met de startcommit op een lijst uit de gedeelde broncache. Zonder lijstkeuze
gelden `loop-65` en haar oorspronkelijke SHA-256
`6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`. Een eerdere of nieuwe lijst
kies je met haar naam en de SHA-256 die [de beheeropdracht](#broncache-aanvullen-of-verversen)
meldde. Een verversing verandert de standaard nooit. Beide codeversies gaan via stdin naar een
container zonder netwerk en database, die [de broncache koppelt](#de-broncache-koppelen). Daar
controleert de huidige Opslag de lijst tegen de afgesproken SHA-256 en elk bestand bij het lezen.
Beide versies rekenen op dezelfde leveringen.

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

De opdracht draait op de host met `python3` (3.13 of nieuwer) en alleen de standaardbibliotheek.
De levering komt in het register, waar de app haar vindt, en in een nieuwe vaste lijst. De centrale functie `lever` (`backend/aimm/bronlevering.py`)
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
  `sh scripts/compose.sh up -d --wait api` op dezelfde Docker-engine.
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

### Schermproef op klaargezette ondernemingen

Het ophalen van één onderneming kan in een verse worktree langer dan tien minuten duren of
mislukken. Gaat de proef over het scherm, [zet de ondernemingen dan klaar](#ondernemingen-klaarzetten)
en open ze vanuit de aandelenlijst. Zo loopt ook het opslaan mee in de proef.

## Back-up en herstel

De dagelijkse back-up bewaart de database en de gedeelde broncache. Opslag controleert de SHA-256 van elk
bestand dat in de cache staat of dat het register, een vaste lijst of de dump noemt, en overschrijft nooit een
goede kopie. Ontbreekt een bestand in de cache of is het beschadigd, dan blijft de goede kopie staan en eindigt
de opdracht met een fout. Ontbreekt een goede kopie, of is een map onleesbaar, dan verschijnt geen nieuwe dump. Opgeruimde leveringen blijven in de back-up herstelbaar.

Op de ontwikkelhost draait `aimm-backup.timer` dagelijks om 00.30 uur lokale tijd.
Installeer op main met `systemctl --user link "$PWD/scripts/aimm-backup.service"`
en `systemctl --user enable --now "$PWD/scripts/aimm-backup.timer"`.
Gebruik `systemctl --user start aimm-backup.service` voor de eerste of een extra kopie.
De bestaande uursynchronisatie neemt `/srv/aimm-backups` mee naar Google Drive.
De release vermeldt de laatste back-up in het log. In een worktree bewaart
`sh scripts/backup.sh` de eigen database, het volume `eigen` en de gedeelde bestanden die haar database noemt in
het volume `backups`.

Herstel met de API gestopt: eerst de cache volgens [de uitleg bij de cache](docs/broncache.md#herstel-op-de-ontwikkelhost),
daarna de gekozen dump met `pg_restore` in een lege database. Start dan de API. Dat werkt ook met oudere
back-ups. `sh scripts/herstelproef.sh` beproeft de laatste back-up in een lege, tijdelijke omgeving:
elk aandeel en elke levering in het register en de vaste lijsten.

## Opruimen

De app op `main` ruimt na elke geslaagde verversing de oude leveringen van die onderneming op. Wat blijft en
waarom, staat op één plek: [`beoordeel`](backend/aimm/opruimen.py). De keuze van de database en die van het
register blijven allebei. Bewaart op dat moment een andere
omgeving, dan gaat dat voor en ruimt een volgende verversing op. Mist een gekozen levering een bestand, dan
verdwijnt er niets. Het log van de API noemt het aantal verwijderde leveringen en bestanden.
`sh scripts/overgang.sh opruimen` toont op de host zonder iets te wijzigen wat over alle ondernemingen zou verdwijnen.

## Overgang

Eenmalig op de host, naar één broncache (stap 09l). Elke opdracht kan opnieuw draaien en stopt met de reden.
`voorbereiden` legt per aandeel de gekozen levering, jaarcijfers en analyse vast in de database van de app; in de
gedeelde cache komt alleen een leeg bestand `overgang`. Tot de overgang is afgerond, ruimt de
app zelf niets op. Wijkt een aandeel na de release daarvan af, dan start de opdracht zelf de vorige versie met de oude
opslag en ruimt niets op. Dat kan ook met `sh scripts/overgang.sh terug`. Ververs of wijzig daarom geen aandeel tussen
`voorbereiden` en het afronden.

Doorloop de stappen na de release op één dag. Tot `opruimen akkoord` noemt de database ook oude leveringen waarvan de
bestanden bewust niet in de cache staan. Een dagelijkse back-up meldt die dan als fout en behoudt de goede kopieën. De
back-up van `voorbereiden` (haar dump met `documents/`) houdt de oude leveringen herstelbaar en wordt
niet overschreven.

| Wanneer | Opdracht | Resultaat |
|---|---|---|
| Vóór de release, vanuit de vrij te geven werkmap | `sh scripts/overgang.sh voorbereiden` | Back-up, rechten met bewijs van toegang, de vorige versie bewaard en de uitgangssituatie per aandeel |
| | `sh scripts/overgang.sh overnemen` | De bestanden van de leveringen die blijven staan in de cache; de app merkt niets |
| | `sh scripts/overgang.sh vergelijken` | De cijfers zijn uit de cache te herleiden. Geef bij een verschil niet vrij |
| Direct na de release, op `main` | `sh scripts/overgang.sh overnemen` | Ook wat intussen is bijgekomen |
| | `sh scripts/overgang.sh registreren` | Elke actuele levering met bekend verzoek in het register; de rest met reden |
| | `sh scripts/overgang.sh vergelijken` | Per aandeel gelijk, zonder cijfers, nieuw of verschil met de uitgangssituatie. Bij een verschil: terug naar de oude opslag |
| | `sh scripts/overgang.sh opruimen` | De lijst van wat verdwijnt, zonder iets te wijzigen |
| Na akkoord op die lijst | `sh scripts/overgang.sh opruimen akkoord` | Vergeleken, opgeruimd, opnieuw vergeleken en afgerond |
| | `sh scripts/overgang.sh herstelproef` | Een nieuwe back-up van alleen wat blijft, hersteld in een lege omgeving |

Verwijder daarna de oude aanvullende kopie van de cache uit de back-up: het bestand
`~/.config/systemd/user/aimm-backup.service.d/bronproeven.conf`, gevolgd door `systemctl --user daemon-reload`.
De bestaande kopieën in `/srv/aimm-backups/bronproeven/` blijven staan. Het oude volume `aimm_bronnen` verdwijnt pas
na een geslaagde `herstelproef` en uitdrukkelijk akkoord van Erwin, met `docker volume rm aimm_bronnen`. Verwijder dan ook `aimm-api:voor-overgang` en `compose.terug.yaml`.

Bij de terugkeer krijgt de cache ook de oude leveringen, zodat de back-up blijft slagen. Draai na een verversing in de
vorige versie eerst `overnemen`: de back-up kopieert de cache, niet het oude volume. Een volgende release zet de nieuwe versie weer aan; begin dan opnieuw met `voorbereiden`.
