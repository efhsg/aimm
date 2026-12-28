# De release zet een samengevoegde versie live zonder de gedragstest

## Symptoom en bronproef

[CLAUDE.md](../../../../CLAUDE.md) legt bij **Eerst Opslag raadplegen** vast: "Een gedragstest bewaakt
de volgorde en de uitzonderingen." Die test staat in
[test_bronlevering.py](../../../../backend/tests/test_bronlevering.py) en heeft dertien gevallen. Zij
heeft een database nodig en slaat zichzelf over als `AIMM_TEST_DATABASE_URL` ontbreekt.

Vastgesteld op 28 december 2026 op `main` (67a83c5):

- **De release kiest de route zonder database.** [release.sh](../../../../scripts/release.sh) pakt de
  samengevoegde versie uit in `artifacts/.release.*` en draait daar
  [check.sh](../../../../scripts/check.sh). Die kopie is geen worktree met een eigen testomgeving.
  `check.sh` draait de tests dan zonder netwerk en zonder database.
- **Overslaan telt als groen.** Dezelfde opdracht op de zes testbestanden met een databasetest gaf
  151 geslaagd en 18 overgeslagen, met status 0. Overgeslagen zijn alle dertien gevallen van de
  gedragstest en één test in elk van `test_aandelen`, `test_indeling`, `test_opruimen`,
  `test_overgang` en `test_prijs`.
- **Juist de ongeteste versie mist de test.** In een lus draait de suite wel met database, op de
  kandidaat. De release controleert alleen opnieuw als `main` intussen buiten Markdown is
  veranderd. Die samengevoegde versie heeft niemand met database getest. Bij een handmatige
  release, zoals 46c3232, is er geen eerdere run met database.

**Gevolg.** Een wijziging op `main` kan samen met de branch de volgorde breken: ophalen vóór
Opslag is geraadpleegd, of doorgaan na een leesfout. Die versie gaat live zonder dat iets rood
wordt. Er is geen geval bekend waarin dit is gebeurd.

**Oorzaak.** Of de databasetests draaien, hangt af van de map waarin `check.sh` staat, niet van
wie de uitkomst gebruikt. En een overgeslagen test is voor de release niet te onderscheiden van
een geslaagde.

## Gewenst gedrag

De release zet een versie alleen live als de gedragstest op precies die versie is geslaagd. De
andere databasetests draaien in dezelfde run mee. Bewijs van dezelfde versie mag worden
hergebruikt, zoals nu.

Kan de gedragstest niet draaien, dan weigert de release met de reden en zet zij `main` terug,
zoals bij een mislukte controle. Overgeslagen is niet geslaagd.

De test draait niet in de database van de belegger en wijzigt de gedeelde broncache niet. Na
afloop blijft er niets van achter.

De release werkt op beide plekken waar zij nu draait: in de runner van PromptManager, als
`appuser` en zonder mapkoppelingen, en handmatig op de host met de engine uit
[Starten](../../../../README.md#starten). Een lus controleert haar kandidaat zoals nu. Meld in het
verslag hoeveel langer de release duurt.

**Buiten dit rapport.** De architectuurcontrole en de opslagcontrole draaien evenmin bij een
release. Dat blijft een open punt op de [roadmap](../../../../docs/roadmap.md).

## Acceptatie

1. Pak de te leveren versie uit in een map onder `artifacts/`, zoals de release doet, en draai
   daar de controle die de release gebruikt. De uitvoer toont dertien geslaagde gevallen van de
   gedragstest en geen overgeslagen databasetest. De status is 0.
2. Wijzig in die kopie één verwachte uitkomst van de gedragstest. De controle eindigt met een
   foutstatus en noemt het geval.
3. Maak de database voor de test onbereikbaar. De controle eindigt met een foutstatus en noemt
   de reden. Zij wordt niet groen met overgeslagen tests.
4. Vergelijk de database van de draaiende omgeving vóór en na stap 1. Er is geen schema
   bijgekomen en het aantal aandelen is gelijk.
5. `sh scripts/check.sh` in de werkmap van de lus draait de suite met database, zoals vóór deze
   wijziging.

## Reparatie

**Oorzaak.** `check.sh` had buiten de lus geen database, en zes testbestanden sloegen hun databasetest
dan stil over. Daarnaast sloeg `release.sh` de controle over als de versie al op GitHub stond, ook als
niemand die versie had getest.

**Herstel.**

- [check.sh](../../../../scripts/check.sh) start buiten de lus een lege PostgreSQL, met de image uit
  `compose.yaml`. Die container heeft geen netwerk en bewaart alles in het geheugen. De testcontainer
  deelt haar `localhost` en kan dus geen andere database bereiken. Er is geen mapkoppeling, netwerk of
  volume nodig. Start of antwoordt de database niet, dan stopt de controle met die reden.
- De databasetests kennen geen overslaan meer. Zonder adres falen zij.
- [release.sh](../../../../scripts/release.sh) controleert elke versie waarvan de code afwijkt van de branch,
  ook als zij al op GitHub staat. Is de code gelijk aan de branch, dan geldt het eerdere bewijs, zoals voorheen.
- De route van de lus in `check.sh` is ongewijzigd. README en roadmap zijn bijgewerkt.

**Routes en bewijs** (28 december 2026, runner als `appuser`, tenzij anders vermeld).

| Route of geval | Uitkomst |
|---|---|
| 1. Uitgepakte kopie onder `artifacts/` | Status 0; 485 geslaagd, geen overgeslagen, waaronder de dertien gevallen |
| 2. Verwachting van "bevestigd ontbrekend" gewijzigd | Status 1; het geval staat bij naam in de uitvoer |
| 3. Onbekende image; database valt direct uit | Status 1; "De testdatabase start niet" en "antwoordt niet" |
| 3. Verkeerd of ontbrekend adres | Status 1; 18 mislukt, 0 overgeslagen |
| 4. Omgeving van de belegger vóór en na proef 1 | Gelijk: geen extra schema, 12 aandelen; ook volumes, netwerken en broncache gelijk |
| 5. `check.sh` in de werkmap van de lus | Status 0; 485 geslaagd met de eigen database |
| Controle afgebroken met TERM | Status 1; geen container achtergebleven |
| `release.sh`: main breekt de volgordetest, branch wordt samengevoegd | Status 1; main teruggezet, niets gepusht of gestart |
| `release.sh`: zo'n versie staat al op GitHub | Status 1; de oude `release.sh` zette haar live zonder controle |
| `release.sh`: main en branch beide gewijzigd, tests goed | Status 0; 485 geslaagd vóór push en start |
| Host met de engine uit Starten | Status 0; 485 geslaagd. Proef van de monitor op een tussenstand; niet zelf uitgevoerd |

De proeven met `release.sh` draaiden in een losse kloon met een eigen remote; het starten van de app was daar
vervangen door een logregel. De controle zelf was echt.

**Duur.** Twee metingen om en om, met gevulde bouwcache: 45 en 40 seconden voorheen, 52 en 45 nu. De controle
duurt dus ongeveer 6 seconden langer. Een release waarvan de code al op GitHub staat en afwijkt van de
branch draait de controle nu ook, ongeveer 50 seconden.

**Grenzen.** Bij een handmatige release van een branch die gelijk is aan de samengevoegde versie, rust het
bewijs op de testuitslag die de [README](../../../../README.md#werkmap-en-release) vraagt; `release.sh` ziet die
niet. `check.sh` geeft die uitslag nu wel overal met database. Bij een harde afbreking (KILL) kan de
wegwerpcontainer blijven draaien, zonder netwerk en zonder gegevens van de belegger.

### Herstel van R1-F1: gelijke code is geen testuitslag

**Oorzaak.** `release.sh` leidde uit gelijke code af dat de branch was getest. Zij krijgt die uitslag nergens
te zien. Bij alle vijftien laatste merges op `main`, ook 46c3232, was de code van branch en release gelijk.
De controle in de release werd daar dus steeds overgeslagen.

**Herstel.** [release.sh](../../../../scripts/release.sh) draait `check.sh` nu altijd op de uitgepakte versie, vóór
push en start. De voorwaarde is vervallen. Een testuitslag vastleggen en doorgeven zou extra
toestand vragen om nog geen minuut te besparen. Dit vervangt hierboven het hergebruik van eerder bewijs
en de eerste grens over de handmatige release. De README noemt de vaste controle.

**Proef** (28 december 2026, losse kloon met eigen remote, echte controle, start vervangen door een logregel).
In de branch vraagt `bronlevering.lever` de bron op vóór Opslag. `main` is niet gewijzigd, zoals bij 46c3232.

| Geval | Uitkomst |
|---|---|
| Ongeteste branch met gebroken volgorde | Status 1; alle dertien gevallen rood; main teruggezet, niets gepusht of gestart |
| Dezelfde branch met de vorige `release.sh` | Status 0; gepusht en gestart zonder controle |
| Goede branch, `main` niet gewijzigd | Status 0; 485 geslaagd vóór push en start |
| Dezelfde versie nogmaals, al live | Status 0; opnieuw gecontroleerd, niet opnieuw gestart |

De database van de belegger had na afloop geen proefschema en 12 aandelen. Er bleef geen testdatabase achter.
`check.sh` is in deze stap niet gewijzigd; het eerdere bewijs daarvoor blijft gelden.

**Duur.** Elke release duurt met gevulde bouwcache ongeveer 50 seconden langer (51 en 47 gemeten), want bij
gelijke code draaide er voorheen geen controle. Dat geldt ook voor een release met alleen Markdown.

<!-- promptmanager-loop-run-trace run=875 -->
### Runspoor AIMM #280

Dit runspoor vat het opgeslagen bewijs van AIMM #280 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #280
- Keten: `Bugfix`
- Branch: `delivery/run-875-release-zonder-gedragstest` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c2b51920c89d`, spec `72946f789b6b`

#### Release

- Automatisch geaccepteerd op 2026-12-28 22:22:16 na een positieve acceptatieproef (item #14963).
- Releasecommit: `d791e0cca2d8`
- Mergecommit: `9ba2db02c012`
- Gedeployde commit: `9ba2db02c012`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c2b51920c89d`, spec `72946f789b6b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c2b51920c89d`, spec `72946f789b6b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c2b51920c89d`, spec `72946f789b6b`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `ef1df625b8f9` samengevoegd vóór de review: merge `ebc74d67f85a`
- Controles op het samengevoegde resultaat (item #14950): uitkomst green
- Hoofdbranch `f5190c24718f` samengevoegd na de acceptatie: merge `d791e0cca2d8`
- Controles op het samengevoegde resultaat (item #14969): overgenomen van item #14958, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `9bbb6bab8a04`, spec `72946f789b6b`, bevindingen: 2
  - hoog: De release beschouwt gelijke code als bewijs van een geslaagde gedragstest zonder de testuitslag te kennen; bij de handmatige release 46c3232 uit het rapport zijn de Git-bomen van branch en release daadwerkelijk identiek, waardoor dezelfde route zonder voorafgaande test nog steeds een schending van…
  - middel: Wanneer de samengevoegde code afwijkt van de branch, draait een herhaalde release de volledige controle van ongeveer vijftig seconden voordat zij vaststelt dat precies die versie al succesvol live staat, ook wanneer het eerdere testbewijs beschikbaar is.
  - Tegelijk met de controles (item #14950): controles green in 200 s, review in 34 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `c2b51920c89d`, spec `72946f789b6b`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14958): controles green in 217 s, review in 24 s

#### Acceptatieproeven

- Versie `48afe7418846`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-28 22:03:23: beschermde paden geaccepteerd: `scripts/check.sh`, `scripts/release.sh`
- 2026-12-28 22:13:25: beschermde paden geaccepteerd: `scripts/release.sh`

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
