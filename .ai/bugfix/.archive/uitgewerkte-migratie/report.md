# Uitgewerkte migratie en ongebruikt geheim blijven in de app staan

## Symptoom

Er is geen zichtbare fout voor de belegger. Dit is opruimwerk volgens het principe "Wat kan weg
zonder verlies voor de belegger?" Bij elke start doorloopt AIMM een overgang van vóór de
gedeelde broncache die op `main` niets meer te doen heeft. Daarnaast krijgt de API een geheim mee
dat geen code leest.

Het rapport [regels-bij-hun-eigenaar](../regels-bij-hun-eigenaar/report.md) liet de
migratie staan "zodra vaststaat dat `main` is gemigreerd". Dat staat nu vast.

## Bewijs

Gelezen op 25 december 2026 in de database van `main`, versie `6e0e71c`:

| Controle | Uitkomst |
|---|---|
| Rijen in de oude tabellen `verdienkracht` en `bronbestanden` | 0 en 0 |
| Oude kolommen `levering`, `sec`, `inhoud` en `leveringen.uitkomst` | Bestaan niet meer |
| Code die `CLAUDE_CODE_OAUTH_TOKEN` leest | Geen; alleen `compose.yaml` en `.env.example` noemen het |

## De back-ups

Alle 22 dumps in `/srv/aimm-backups` zijn op 25 december 2026 gelezen, zonder iets te wijzigen:

| Dumps | Vorm | Nodig om te herstellen |
|---|---|---|
| 9 van 15 en 16 december (`aimm-…T…Z`) | De oude AIMM, zonder tabel `aandelen` | Niet te gebruiken met deze app, ook nu niet |
| `aimm-20261217-daily` t/m `aimm-20261219-daily` | `leveringen.uitkomst` bestaat nog | De omzetting naar `uitkomsten` |
| `aimm-20261220-daily` t/m `aimm-20261222-daily` | `opvolger`, `bevestigt` en `bevestiging` ontbreken | Alleen die kolommen |
| `aimm-20261222-1452` en later | De huidige vorm | Niets |

Geen enkele dump heeft rijen in `verdienkracht` of `bronbestanden`, of bestandsinhoud in de database. `overgang`,
`neem_over` en `_verplaats_bronnen` zijn dus voor geen enkele back-up nodig.

**Beproefd:** elke dump vanaf 17 december is hersteld in een tijdelijke database. Opslag van versie `a487d41` start erop,
met behoud van alle leveringen en van de uitkomst van elk aandeel dat er een had.

**Besluit.** Alle back-ups blijven bewaard en de hele migratie vervalt. De README noemt onder
[Back-up en herstel](../../../../README.md#back-up-en-herstel) dat een dump tot en met `aimm-20261222-daily` na het herstel eerst
eenmaal start met versie `a487d41`, en daarna met de actuele versie. Vervang daar de zin "Dat werkt ook met oudere
back-ups". Verwijder geen back-ups.

## Gewenst gedrag

1. **Opslag** maakt alleen de huidige tabellen aan. Weg kunnen:
   - de oude tabellen, de omzetting van oude kolommen en `_verplaats_bronnen`
     ([opslag.py](../../../../backend/aimm/opslag.py#L911), ook regel 162 en 1013);
   - `oude_leveringen`, `oude_levering`, `Jaarcijfers.neem_over` en `verwijder_oude_bestanden`
     (vanaf regel 1104 en op regel 1318).

   Bestaande lege tabellen op `main` verdwijnen alleen als zij bij de start aantoonbaar leeg zijn.
2. **De applicatie** verliest [`overgang`](../../../../backend/aimm/app.py#L320) met beide aanroepen
   (regel 40 en 572), en `opruimen.py` de aanroep op regel 165.
3. **Meegaande plekken:** `bronbestanden` in [backup.sh](../../../../scripts/backup.sh#L13) en in de
   query van `Jaarcijfers.bronbestanden`, en de lange `start_period` in
   [compose.yaml](../../../../compose.yaml#L79). De methode `bronbestanden` zelf blijft: opruimen
   gebruikt haar om bestanden te beschermen.
4. **Het geheim** verdwijnt uit `compose.yaml` en `.env.example`. Erwin haalt het daarna zelf uit
   zijn `.env` en trekt het zo nodig in.
5. **De test** `test_bronmigratie_behoudt_beide_leveringen` vervalt samen met haar code.

**Blijft:** de overgang van een voorlopige naar een bevestigde sleutel (`voorgangers`,
`leg_overgang_vast`, `opvolger`, `test_overgang.py`). Die lijkt in naam op de migratie, maar
beschermt nieuwe leveringen.

## Acceptatie

1. Een kopie van de database van `main` start zonder fout en zonder bronvraag. Per onderneming
   zijn de gekozen levering, reeks en uitkomst gelijk aan vóór de wijziging.
2. Een lege database start en toont na het toevoegen van een aandeel uit de broncache cijfers.
3. `opruimen.beoordeel` geeft op dezelfde databasekopie vóór en na hetzelfde oordeel, zonder iets
   te verwijderen.
4. Een back-up en [de herstelproef](../../../../scripts/herstelproef.py) slagen in de testomgeving.
5. `architectuur.sh` en `opslagcontrole.sh` slagen.
6. Een database in de vorm van `aimm-20261222-1452` of later start met de nieuwe versie. De map met back-ups is in de
   Loop niet te lezen; een kopie van de database van `main` volstaat daar. De monitor herhaalt de proef met de echte dumps.

## Reparatie

### Oorzaak

De omzetting naar de gedeelde broncache was eenmalig bedoeld, maar stond vast in de start van Opslag en de
applicatie. Daardoor maakte elke start de twee oude tabellen opnieuw aan en bleven back-up, opruimen en
gezondheidscontrole er rekening mee houden.

### Wijziging

- **Opslag** maakt de tabellen direct in hun huidige vorm. `_verplaats_bronnen`, de omzetting van oude kolommen,
  `oude_leveringen`, `oude_levering`, `Jaarcijfers.neem_over` en `verwijder_oude_bestanden` zijn weg. De twee oude
  tabellen verdwijnen bij de start als beide, onder vergrendeling, leeg zijn; anders blijven beide staan.
- **De applicatie** en **opruimen** roepen de migratie niet meer aan. `normalisatie.koppelingen` had alleen
  `overgang` als aanroeper en is mee verwijderd.
- **Meegaand:** `backup.sh`, de query van `Jaarcijfers.bronbestanden`, `start_period`, het geheim in `compose.yaml` en
  `.env.example`, de herstelzin in de README en `test_bronmigratie_behoudt_beide_leveringen`.
- `Broncache.neem_over` is een andere functie, voor de beheeropdracht, en blijft.

### Bewijs

Invoer: een `pg_dump` van de database van `main` van 25 december 2026 (12 aandelen, 14 leveringen) en de gedeelde
broncache, alleen-lezen. De proeven met een eigen database draaiden op een netwerk zonder internet.

| Route | Uitkomst |
|---|---|
| Kopie van `main`, oude en nieuwe code | Per aandeel gelijk: onderneming, gekozen levering en de controlegetallen van reeks, Verdienkracht en Prijs. Alleen de twee lege tabellen ontbreken |
| `beoordeel` op die kopie | Gelijk oordeel: 12 blijven, 2 mogen weg. Dezelfde 383 beschermde bestanden. Niets verwijderd |
| Lege database, daarna AD.AS en NKE.US toevoegen en openen via de API | Cijfers over 2020–2025 en 2017–2026; het log meldt "hergebruikt, opgevraagd: geen" |
| Oude code, nieuwe code, weer oude code, weer nieuwe code | Start steeds |
| Een rij in de oude tabel `verdienkracht` | Start; beide tabellen en de rij blijven staan |
| Kopie zonder `opvolger`, `bevestigt` en `bevestiging` (de vorm van `aimm-20261222-daily`) | De nieuwe versie weigert te starten met de ontbrekende kolom, zoals het besluit in de README veronderstelt |
| Alle reeksen gewist, dus volledige herberekening na de start | 62 gezondheidscontroles in 40 s, geen mislukt, langste 0,41 s; daarna dezelfde uitkomsten |
| `backup.sh` en `herstelproef.sh` in de testomgeving, met die kopie | 14 van 14 leveringen gecontroleerd, 11 aandelen gelijk, BABA.US zonder cijfers zoals op `main` |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | 319 tests geslaagd; geen schendingen; 36 van 36 leveringen |

De API was in de proeven binnen 4 tot 9 seconden gezond. Zonder `start_period` heeft zij ongeveer 50 seconden.

### Grenzen en wat blijft

- De echte dumps zijn hier niet te lezen. De proef met die dumps en de tussenstart met `a487d41` zijn niet herhaald.
- `ALTER TABLE beurten … verwijzingen` in Opslag blijft: die kolom bestaat pas sinds 25 december, dus dumps vanaf
  `aimm-20261222-1452` kunnen haar missen.
- `ALTER TABLE opvragen … begonnen_op` in de applicatie blijft: zij hoort niet bij deze migratie en stond niet in de
  opdracht.

<!-- promptmanager-loop-run-trace run=785 -->
### Runspoor AIMM #190

Dit runspoor vat het opgeslagen bewijs van AIMM #190 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #190
- Keten: `Bugfix`
- Branch: `delivery/run-785-uitgewerkte-migratie` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `127012bf0a38`, spec `3611cf492b70`

#### Release

- Releasecommit: `4cc1bfe7c572`
- Mergecommit: `11e8ca122949`
- Gedeployde commit: `11e8ca122949`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `127012bf0a38`, spec `3611cf492b70`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `127012bf0a38`, spec `3611cf492b70`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `127012bf0a38`, spec `3611cf492b70`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `127012bf0a38`, spec `3611cf492b70`, bevindingen: 2
  - middel: De instructie voor dumps tot en met aimm-20261222-daily omvat ook de negen dumps van 15 en 16 december die volgens het rapport onbruikbaar zijn met deze app, waardoor een beheerder vergeefs een herstelpoging kan doen.
  - laag: Na het verwijderen van koppelingen geven alle drie de resterende aanroepers precies één identificatie door, waardoor de lijstconstructie en het verzamelen van unieke sleutels kunnen vervallen zonder gevolgen voor de ondernemingskeuze of het beleggersoordeel.
  - Tegelijk met de controles (item #13460): controles green in 45 s, review in 49 s

#### Acceptatieproeven

- Versie `4cc1bfe7c572`: ONVOLLEDIG

#### Eigenaarsbesluiten

- 2026-12-25 16:23:30: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
