# Uitgewerkte migratie en ongebruikt geheim blijven in de app staan

## Symptoom

Er is geen zichtbare fout voor de belegger. Dit is opruimwerk volgens het principe "Wat kan weg
zonder verlies voor de belegger?" Bij elke start doorloopt AIMM een overgang van vóór de
gedeelde broncache die op `main` niets meer te doen heeft. Daarnaast krijgt de API een geheim mee
dat geen code leest.

Het rapport [regels-bij-hun-eigenaar](../.archive/regels-bij-hun-eigenaar/report.md) liet de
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
[Back-up en herstel](../../../README.md#back-up-en-herstel) dat een dump tot en met `aimm-20261222-daily` na het herstel eerst
eenmaal start met versie `a487d41`, en daarna met de actuele versie. Vervang daar de zin "Dat werkt ook met oudere
back-ups". Verwijder geen back-ups.

## Gewenst gedrag

1. **Opslag** maakt alleen de huidige tabellen aan. Weg kunnen:
   - de oude tabellen, de omzetting van oude kolommen en `_verplaats_bronnen`
     ([opslag.py](../../../backend/aimm/opslag.py#L911), ook regel 162 en 1013);
   - `oude_leveringen`, `oude_levering`, `Jaarcijfers.neem_over` en `verwijder_oude_bestanden`
     (vanaf regel 1104 en op regel 1318).

   Bestaande lege tabellen op `main` verdwijnen alleen als zij bij de start aantoonbaar leeg zijn.
2. **De applicatie** verliest [`overgang`](../../../backend/aimm/app.py#L320) met beide aanroepen
   (regel 40 en 572), en `opruimen.py` de aanroep op regel 165.
3. **Meegaande plekken:** `bronbestanden` in [backup.sh](../../../scripts/backup.sh#L13) en in de
   query van `Jaarcijfers.bronbestanden`, en de lange `start_period` in
   [compose.yaml](../../../compose.yaml#L79). De methode `bronbestanden` zelf blijft: opruimen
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
4. Een back-up en [de herstelproef](../../../scripts/herstelproef.py) slagen in de testomgeving.
5. `architectuur.sh` en `opslagcontrole.sh` slagen.
6. Een database in de vorm van `aimm-20261222-1452` of later start met de nieuwe versie. De map met back-ups is in de
   Loop niet te lezen; een kopie van de database van `main` volstaat daar. De monitor herhaalt de proef met de echte dumps.
