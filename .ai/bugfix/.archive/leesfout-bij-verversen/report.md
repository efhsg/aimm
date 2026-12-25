# Verversen verzwijgt een beschadigd bestand uit een eerdere levering

## Symptoom

Verversen hergebruikt verslagen uit eerdere leveringen als de bron ze ongewijzigd noemt. Is zo'n
bewaard bestand beschadigd of niet toegankelijk, dan meldt AIMM dat niet. Het bestand wordt
opnieuw opgevraagd. Levert de bron op dat moment niet, dan krijgt de belegger de verkeerde
oorzaak: "Wel gepubliceerd, maar niet op te halen bij het ESEF-register".

Dit wijkt af van de [Architectuur](../../../../CLAUDE.md#architectuur): "Bij een leesfout of
onzekere koppeling stopt ze de opvraag en meldt ze de oorzaak."

**Reikwijdte.** Er is geen verkeerd bedrag aangetoond. De gekozen levering wordt vóór elke
opvraag volledig gecontroleerd. Het risico geldt dus alleen voor een bestand dat uitsluitend in
een andere levering staat, bijvoorbeeld na een onvolledige verversing zoals op
[24 december](../verversen-haalt-ongewijzigde-verslagen/report.md). Bij de negen
ondernemingen met een actuele levering is er nu geen zo'n bestand.

## Reproductie

Op `6e0e71c`, met de broncache alleen-lezen en de leesfout in het geheugen. De proef riep
`_bewaard` en `esef.levering` rechtstreeks aan voor Ahold Delhaize (AD.AS), dus zonder de
voorafgaande controle van de gekozen levering. De bron leverde geen verslagen.

| Rapportpakket over 2021 | Uit de cache | Uitkomst |
|---|---|---|
| Intact | 10 van 10 | Niets opgevraagd |
| Beschadigd | 9 van 10 | Opnieuw opgevraagd; alleen gemeld als onbereikbaar rapportpakket |
| Geen toegang | 9 van 10 | Gelijk aan beschadigd |

## Oorzaak

[`Broncache.lees`](../../../../backend/aimm/opslag.py#L378) maakt van elke leesfout `None`.
[`_bewaard`](../../../../backend/aimm/bronlevering.py#L107) leest dat als "ontbreekt". Daardoor valt
het onderscheid weg tussen een bestand dat zeker ontbreekt en een bestand dat niet te lezen is.
Opslag kent dat onderscheid al: `Bronfout.ontbreekt`.

Het gedrag was gevraagd. Het rapport
[verversen-haalt-ongewijzigde-verslagen](../verversen-haalt-ongewijzigde-verslagen/report.md)
noemt onder Gewenst gedrag 3 ook "een bewaard bestand dat niet te lezen is". Dat onderdeel is
strijdig met de architectuur. Dit rapport vervangt het. De rest van dat herstel blijft gelden.

## Gewenst gedrag

- **Bevestigd ontbreken:** het bestand wordt opgehaald, zoals nu.
- **Beschadigd of niet toegankelijk:** het verversen stopt en noemt bron, bestand en oorzaak. De
  getoonde cijfers blijven staan.
- **Nog een intact exemplaar**, in de gedeelde of lokale cache: dat geldt, zoals nu.
- Opslag beslist welke van de drie geldt. De applicatie geeft de fout door.
- Let op de tussentijdse berichten: [`lever`](../../../../backend/aimm/bronlevering.py#L189) vangt
  daar elke `ValueError` op, en een `Bronfout` is er een. Een leesfout mag daar niet veranderen in
  "geen tussentijds bericht gevonden". Een fout van de SEC zelf houdt de jaarcijfers nog steeds
  niet tegen.

**Gevolg.** Een beschadigd oud bestand houdt verversen tegen tot het is hersteld. Bij een
beschadigd bestand gebeurt dat nu ook al als de bron dezelfde inhoud levert: Opslag weigert die
naast het beschadigde bestand te bewaren.

## Acceptatie

1. Doorloop `lever` voor Ahold Delhaize met een gekozen levering zonder het rapportpakket over
   2021 en een andere levering waarin het staat. Boots de fout na in het geheugen of in de eigen
   testomgeving.
   - Beschadigd en geen toegang: geen verzoek om een verslag. De melding noemt het pakket en de
     oorzaak. Cijfers en keuze blijven gelijk.
   - Bevestigd ontbreken: precies dat pakket wordt opgevraagd.
2. Herhaal de leesfout bij een bewaard tussentijds bericht van de SEC. Het verversen stopt met de
   oorzaak.
3. Zonder fout blijft het hergebruik gelijk: 10 van 10 bestanden bij Ahold Delhaize en 20 van 20
   bij Shell, zonder verzoek om een verslag.
4. Vervang in [`test_esef.py`](../../../../backend/tests/test_esef.py#L185) de variant `onleesbaar`,
   die het oude gedrag vastlegt. De kleinste test onderscheidt ontbreken van beschadigd.

## Reparatie

**Oorzaak.** `Broncache.lees` gaf voor ontbreken, schade en geweigerde toegang hetzelfde antwoord, `None`. De
applicatie kon daarna alleen nog opnieuw opvragen.

**Herstel.** De beslissing staat op één plek, in `Broncache.lees`. Zij krijgt alle verwijzingen naar een bestand en geeft:

- het eerste intacte exemplaar, eerst gedeeld en dan lokaal;
- `None` als elk exemplaar bevestigd ontbreekt; dan levert de bron het;
- anders de bestaande `Bronfout`, met bestand en oorzaak.

`_bewaard` geeft die fout door en kiest zelf niet meer tussen exemplaren. `lever` laat een `Leesfout` ook bij de
tussentijdse berichten door. Een fout van de SEC zelf houdt de jaarcijfers nog steeds niet tegen. README beschrijft het gedrag.

### Bewijs

`lever` op de echte broncache (alleen-lezen), met leesfouten en bronantwoorden in het geheugen. De bron levert de
lijsten en weigert elk verslag en labelbestand. De gekozen levering mist het bestand; een andere noemt het.

| Proef | Startversie | Na herstel |
|---|---|---|
| AD.AS, pakket 2021 beschadigd | Pakket gevraagd, levering met 9 van 10 | Gestopt, geen verslag gevraagd: "Een eerdere levering · /7245…/aholddelhaize-2022-01-02-en.zip (bestand c8022cad8187) kon niet worden gelezen: Beschadigd bronbestand." |
| AD.AS, geen toegang | Niet herhaald, zie Reproductie | Gelijk, met "Geen toegang (Permission denied)." |
| AD.AS, bevestigd ontbreken | Niet herhaald | Precies dat pakket gevraagd |
| SHELL.AS, SEC-bericht `0001628280-26-017024` beschadigd | Index bij de SEC gevraagd, levering met 1 van 2 berichten | Gestopt met bestand en oorzaak; ook bij geen toegang |
| Zonder fout | | AD.AS 10 van 10, SHELL.AS 20 van 20 en 2 berichten, geen verslag gevraagd |

**Routes.**

- **Opnieuw ophalen** (`app.verzamel`, eigen databaseschema, AD.AS): bij schade en geen toegang bleven de keuze en de
  analyse-uitkomst gelijk, kwam er geen levering bij en toonde het scherm de oorzaak. Bij ontbreken werd alleen het
  pakket gevraagd.
- **`broncache.sh verversen`:** de opslagklasse `Gedeeld` is beproefd met de proeven uit de tabel, het script zelf niet.
- **Gedeelde en lokale cache:** alle negen combinaties van intact, beschadigd en ontbrekend geven de gewenste uitkomst.
  *Gecorrigeerd:* dit geldt alleen voor het lezen, niet voor de hele verversing. Zie [Herstel van R1-F1](#herstel-van-r1-f1).
- **Andere publicaties:** Iberdrola (ESEF-pakket 2021) en Netflix (SEC-bijlage) stoppen bij schade met de oorzaak.
  Zonder fout geven de 17 andere ondernemingen in het register dezelfde aantallen en verzoeken als de startversie. Bij de SEC
  zijn dat ook indexverzoeken voor bijlagen die in geen levering staan.

**Test.** In `test_esef.py` is `onleesbaar` vervangen door ontbrekend en beschadigd, met een echte `Broncache` op schijf.
De onderdelen van `check.sh` zijn los en tegelijk gedraaid: 320 backendtests geslaagd, TypeScript zonder fout.
`architectuur.sh`: geen schendingen.

### Grenzen

- **Ontbreken in register of lijst.** Opslag controleert vooraf al of elk bestand uit het register en de vaste lijsten
  aanwezig en te openen is, en stopt anders. Opnieuw opvragen geldt dus voor een bestand dat alleen de database noemt.
  Deze bescherming bestond al en is niet gewijzigd.
- **Labelbestanden en oude registers** volgen dezelfde regel. Een beschadigd bewaard labelbestand stopt het verversen
  ook als de taxonomiesite het zou leveren.
- **Eigen map van een testomgeving.** Staat een bestand daar beschadigd en in de gedeelde cache intact, dan stopt het
  verversen. De eigen map gaat bij elk lezen voor; dat is niet gewijzigd en raakt de app op `main` niet.

### Herstel van R1-F1

**Wat er misging.** De proef met negen combinaties riep alleen `lees` aan. Het verslag trok daaruit een conclusie over de
hele verversing. Die klopt niet als het gedeelde bestand beschadigd is en het lokale exemplaar intact.

**Wat er werkelijk gebeurt.** Herhaald met `Gedeeld.lees` en daarna `Gedeeld.bewaar_bestand`:

| Gedeeld | Lokaal | Lezen | Bewaren |
|---|---|---|---|
| Intact | Intact, beschadigd of ontbrekend | Gedeeld exemplaar | Geslaagd |
| Ontbreekt | Intact | Lokaal exemplaar | Geslaagd, het bestand staat daarna in de gedeelde cache |
| **Beschadigd** | **Intact** | Lokaal exemplaar | **Geweigerd: "Beschadigd bronbestand <SHA-256> in de broncache."** |
| Beschadigd | Beschadigd of ontbrekend | `Bronfout` | Niet bereikt |
| Ontbreekt | Beschadigd | `Bronfout` | Niet bereikt |
| Ontbreekt | Ontbreekt | `None`, dus de bron levert | Niet bereikt |

Een intact lokaal exemplaar redt de verversing dus niet als het gedeelde bestand beschadigd is. Zij stopt bij het bewaren
met de oorzaak. Die melding noemt de volledige SHA-256, niet de naam van het bestand bij de bron.

**Besluit.** De code is niet gewijzigd. Dit gedrag bestond al op de startversie en volgt uit **Gevolg** hierboven: een
beschadigd bestand houdt verversen tegen tot het is hersteld. Opslag vervangt of omzeilt het niet. De app op `main`
gebruikt geen lokale cache; alleen de beheeropdracht voor de broncache kan er een meekrijgen.

<!-- promptmanager-loop-run-trace run=784 -->
### Runspoor AIMM #189

Dit runspoor vat het opgeslagen bewijs van AIMM #189 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #189
- Keten: `Bugfix`
- Branch: `delivery/run-784-leesfout-bij-verversen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `87949460bd2d`, spec `a58b02261d5b`

#### Release

- Automatisch geaccepteerd op 2026-12-25 16:04:18 na een positieve acceptatieproef (item #13455).
- Releasecommit: `1ebb76a0514d`
- Mergecommit: `9114c204c17f`
- Gedeployde commit: `9114c204c17f`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `87949460bd2d`, spec `a58b02261d5b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `87949460bd2d`, spec `a58b02261d5b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `87949460bd2d`, spec `a58b02261d5b`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `fc5c86038661` samengevoegd vóór de review: merge `1d6f396f7816`
- Controles op het samengevoegde resultaat (item #13443): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `89cc5dab8106`, spec `a58b02261d5b`, bevindingen: 2
  - hoog: Bij gesimuleerde schade aan het gedeelde Ahold-pakket over 2021 levert Gedeeld.lees het intacte lokale exemplaar, maar Gedeeld.bewaar\_bestand weigert vervolgens terecht het beschadigde gedeelde bestand, waardoor de verversing alsnog stopt en het herstelverslag de beheerder ten onrechte verzekert da…
  - middel: Door het verwijderen van de ontdubbeling op SHA-256 leest Opslag bij een fout hetzelfde bestand opnieuw voor elke eerdere levering die ernaar verwijst, aantoonbaar tweemaal bij het Ahold-pakket over 2021, zonder extra zekerheid of een andere uitkomst voor de belegger.
  - Tegelijk met de controles (item #13443): controles green in 70 s, review in 61 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `87949460bd2d`, spec `a58b02261d5b`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13450): controles green in 79 s, review in 16 s

#### Acceptatieproeven

- Versie `1ebb76a0514d`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
