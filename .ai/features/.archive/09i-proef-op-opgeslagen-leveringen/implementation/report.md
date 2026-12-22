# 09i — Verslag van de bouw

## Resultaat

- **Bouwcontrole.** `sh scripts/opslagcontrole.sh` staat in `.ai/loop.json` naast `check.sh` en
  `architectuur.sh`. In het api-image van de werkmap, zonder netwerk en zonder database, leest Opslag
  `loop-65` uit de alleen-lezen gekoppelde cache. Daarna normaliseert en analyseert de controle elke
  levering in 7 parallelle delen en zet ze beide om met `json.dumps(..., allow_nan=False)`, zonder
  `default`. Dat is de omzetting van psycopg `Jsonb`. Daarnaast weigert de controle wat PostgreSQL in jsonb
  weigert: NaN, oneindig en het nulkarakter in tekst of sleutel.
  Rood noemt per levering notering, ISIN, onderneming, de fout en het pad.
- **Koppelen.** `scripts/cachemap.sh` bepaalt het hostpad (`/opt/dev/aim/aimm-cache`, of `AIMM_CACHE`
  als absoluut pad), het koppelpunt `/broncache` en de standaardlijst met haar SHA-256. Er is geen
  terugval: een map die de engine niet kan koppelen, geeft de fout van Docker. `scripts/compose.sh` voegt
  `compose.broncache.yaml` alleen toe als `scripts/testomgeving.sh` een worktree met een eigen projectnaam
  ziet, en dan met `-p <naam>`. De vergelijking koppelt de cache in plaats van 4,4 GB via stdin te sturen; alleen beide codeversies
  gaan nog via stdin.
- **Klaarzetten.** `sh scripts/klaarzetten.sh <code>...` weigert in de hoofdmap en bij een lege,
  ontbrekende of `aimm`-projectnaam vóór elke Compose-aanroep. Daarna controleert het dat de draaiende
  API-container precies de gekozen cache alleen-lezen koppelt, en roept het `app.zet_klaar` in die container aan. De volgorde daar: Opslag leest en controleert de levering, Normalisatie identificeert en
  `controleer_koppeling` toetst, en `normalisatie.notering` levert naam en valuta uit EODHD. Daarna volgen
  in één transactie het aandeel en de levering. `Broncache.verwijs` legt symlinks in `bronnen` naar
  `/broncache/bronnen/…`. Ten slotte doet `werk_bij` hetzelfde als na het ophalen.
- **README.** Er zijn nieuwe secties *De broncache koppelen* en *Ondernemingen klaarzetten*.
  *Schermproef zonder ophalen* is vervangen door *Schermproef op klaargezette ondernemingen*.
  De roadmap onderscheidt bij 09i de JSON-controle (20 leveringen, geen database) van het schrijven
  (alleen de gekozen ondernemingen).

## Bewijs (runner van run 679, engine `pma-docker`)

| Proef | Uitkomst |
|---|---|
| Opslagcontrole, backend van `816c4b2` (tijdelijke kopie buiten de worktree) | Rood, 14 van 20. Shell, Ahold, Apple, Alphabet, Nike en Genuine Parts falen, elk met `jaarcijfers > jaren[n] > kas > herkomst > overige_ontvangsten > feiten[0] > teken: Decimal`. 9 s. |
| Opslagcontrole, deze werkmap | Groen, 20 van 20, 9–13 s. Controle: Ahold geeft 6 jaren, Nike 19. |
| `AIMM_REKENUITVOER=1 sh scripts/vergelijk.sh main`, met koppeling | Alles gelijk, 140 van 140 onderdelen, 0 bronverzoeken, rekentijd 49 s, 52 s in totaal. |
| Klaarzetten AD.AS, SHEL.LSE en NKE.US in een verse omgeving. Alleen voor deze proef zaten `db` en `api` op een intern netwerk; de DNS-opvraag naar EODHD, SEC, GLEIF en filings.xbrl.org faalde | 9 s. In `bronnen` staan 0 gewone bestanden en 88 symlinks (660 kB); de leveringen noemen 90 bestanden met 88 verschillende SHA-256's. Verzoek en ophaaltijden zijn gelijk aan `loop-65` #2, #1 en #16; de valuta's zijn EUR, GBX en USD. |
| Opgeslagen uitkomst tegenover de rekenuitvoer van `main` | De analyse is gelijk voor alle drie. De jaarcijfers zijn gelijk op `kas.kasmaat` na (zie Risico's). |
| Browser: aandelenlijst, dan Verdienkracht | Ahold en Shell 2021–2025, Nike 2022–2026, met kerncijfers. Er startte geen ophaalactie (`opvragen` bleef 0). |
| Weigeringen in de shell (nep-`docker` die elke aanroep logt) | Hoofdmap, projectnaam `aimm`, lege projectnaam, ontbrekende projectnaam en geen `.env`: status 1 en 0 Docker-aanroepen. De Compose-configuratie van de hoofdmap koppelt alleen `/data/codex` en `/app/bronnen`. |
| Applicatie zonder koppeling | `Geweigerd: … Selectie loop-65 ontbreekt.` De database bleef 3 aandelen, 3 leveringen en 90 bestanden. |
| Beschadigd EODHD-bestand (proefcache in de container) | `Gestopt bij TRYG.CO: ValueError: Beschadigd bronbestand. Levering 13 · EODHD`. Er kwam geen aandeel bij. |
| Fout zoals in #79 (aparte Compose-database, `Decimal` in de reeks) | `Gestopt bij AD.AS: TypeError: Object of type Decimal is not JSON serializable`. De levering staat vast zonder reeks, net als na live ophalen. |
| `AIMM_CACHE=/projects/aim/aimm-cache` (pad van de runner) | Stopt met `bind source path does not exist`, zonder terugval. |
| `check.sh` en `architectuur.sh` | 66 passed; geen schendingen. |

Ik heb niet live opgehaald: de route van ophalen, bewaren en identificeren is niet gewijzigd. Nieuw zijn
alleen `Broncache.verwijs`, `normalisatie.notering` en `app.zet_klaar`.

## Herstel na de eerste review

De gedeelde oorzaak van R1-F1 en R1-F2: de scripts leidden zelf af wat Compose of Docker anders beslist.

- **R1-F1.** `testomgeving.sh` las de projectnaam met `sed`, maar Compose leest `.env` anders: aanhalingstekens,
  commentaar, `export` en dubbele regels. Nu telt alleen precies één regel `COMPOSE_PROJECT_NAME=<naam>`, in de
  vorm van een Compose-projectnaam en niet `aimm`. `compose.sh` geeft diezelfde naam met `-p` door. Proef in
  een tijdelijke repo met worktree, met een nep-`docker` voor het klaarzetten en de echte `compose config`:
  `"aimm"`, `aimm # hoofdmap`, `""`, `'aimm'`, `export …=pm36-x`, twee regels en `pm36-x # eigen` stoppen met
  0 Docker-aanroepen, en Compose koppelt dan geen cache. Alleen `COMPOSE_PROJECT_NAME=pm36-x` koppelt, als
  project `pm36-x`.
- **R1-F2.** Een draaiende container houdt de koppeling van haar start, dus `compose exec` negeerde een
  nieuwe `AIMM_CACHE`. `klaarzetten.sh` vergelijkt nu bron en `RW` van de koppeling op `/broncache`
  (`docker inspect`) met de gekozen cache en draait in precies die container. Proef in deze testomgeving:
  `AIMM_CACHE=/onbestaande-cache-679` geeft `Geweigerd: de draaiende API koppelt /opt/dev/aim/aimm-cache
  false …`, en de database bleef 3 aandelen en 3 leveringen. Zonder `AIMM_CACHE` werd INGA.AS klaargezet
  (5,7 s, 7 boekjaren). Een herstart met de onbestaande cache stopt met `bind source path does not exist`.
- **R1-F3.** Een nulkarakter in tekst of sleutel maakt de controle nu rood, bijvoorbeeld
  `jaarcijfers > jaren[0] > kas > naam: tekst met nulkarakter`. Op dezelfde waarde gaf PostgreSQL via
  `Jsonb` `UntranslatableCharacter`. Op deze bouw blijft de controle groen voor 20 van 20.

## Risico's en grenzen

- **Duur.** De controle duurt ongeveer 10 s, niet een minuut. Ze rekent één versie en speelt de
  identificatiestappen niet na.
- **Identificatie bij het klaarzetten.** Die gebruikt alle bestanden van de levering tegelijk, niet stap
  voor stap zoals `lever`. Dat is hooguit strenger: een SEC-bestand dat de CIK niet bevestigt, stopt het
  klaarzetten.
- **Symlinks zonder koppeling.** Een klaargezette levering is alleen leesbaar zolang `/broncache`
  gekoppeld is. Een API die nog draait van vóór deze stap, mist de koppeling; `sh scripts/compose.sh up -d`
  start haar opnieuw met koppeling.
- **`broncache.sh` op de runner.** Dat script gebruikt nu ook het hostpad en werkt daarom alleen op de
  ontwikkelhost, zoals de README al voorschreef.
- **Bestaand, niet hersteld.** De analyse wijzigt het `kas`-object van de reeks in het geheugen
  (`analyse/kasstroom.py:148`, `kas["kasmaat"] = maat`). De rekenuitvoer van de vergelijking toont
  `kasmaat` daardoor ook onder jaarcijfers. De opgeslagen reeks heeft het veld niet. Voor de belegger
  verandert er niets, maar wie jaarcijfers uit de rekenuitvoer vergelijkt, moet dit weten.
- **Testomgeving.** `pm36-wt589-13a886` draait weer met gewone netwerktoegang en bevat vier klaargezette
  aandelen (Ahold, Shell, Nike en ING).
- **Strengere projectnaam.** Een worktree waarvan `.env` de naam met aanhalingstekens of commentaar schrijft,
  koppelt de cache niet meer. `setup-env.sh` schrijft de naam letterlijk.

<!-- promptmanager-loop-run-trace run=679 -->
## Runspoor AIMM #84

Dit runspoor vat het opgeslagen bewijs van AIMM #84 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #84
- Keten: `Implementation`
- Branch: `delivery/run-679-09i-proef-op-opgeslagen-leveringen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `0b9cf4a18ea7`, spec `8791cbc5e67a`

### Release

- Releasecommit: `c2453fc13498`
- Mergecommit: `70f92716d3e8`
- Gedeployde commit: `70f92716d3e8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0b9cf4a18ea7`, spec `8791cbc5e67a`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0b9cf4a18ea7`, spec `8791cbc5e67a`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `d829fb51668f`, spec `8791cbc5e67a`, bevindingen: 3
  - hoog: De projectcontrole accepteert geldige .env-waarden zoals 'COMPOSE\_PROJECT\_NAME="aimm"', 'aimm # hoofdmap' en '""', terwijl Compose die aantoonbaar als project 'aimm' interpreteert en de cache koppelt, waardoor een gekopieerde configuratie proefleveringen in de beleggersdatabase kan laten belanden.
  - hoog: Bij een draaiende API negeert 'compose exec' een gewijzigde 'AIMM\_CACHE' en gebruikt het de bestaande koppeling, waardoor mijn proef met '\[pad weggelaten\]' toch de standaardlijst las en een ontbrekende of beschadigde proefcache ongemerkt een geslaagde acceptatie kan opleveren.
  - middel: De JSON-controle accepteert een nulkarakter in een tekstveld terwijl dezelfde waarde via psycopg 'Jsonb' aantoonbaar door PostgreSQL wordt geweigerd, waardoor een dergelijk teken uit een JSON-bron opnieuw pas bij het opslaan zichtbaar wordt.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `0b9cf4a18ea7`, spec `8791cbc5e67a`, bevindingen: 1
  - laag: Met 'AIMM\_CACHE=\[pad weggelaten\]' weigert klaarzetten aantoonbaar de correct alleen-lezen gekoppelde standaardcache doordat de letterlijke padvergelijking de afsluitende slash als een andere map behandelt.
  - Tegelijk met de controles (item #11813): controles green in 26 s, review in 36 s

### Acceptatieproeven

- Versie `c2453fc13498`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 01:36:45: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
