# Ontbrekend boekjaar krijgt bij rendement en omloop een verkeerde reden

## Symptoom

Sligro (SLIGR.AS), Verdienkracht over tien jaar. AIMM heeft geen jaarverslag met cijfers over
2020. Dezelfde kaart en het cijferpakket geven voor dat jaar drie verschillende redenen:

| Maat, 2020 | Reden in het cijferpakket |
|---|---|
| Operationele marge | Geen jaarverslag met cijfers over 2020. |
| Rendement op aangewend kapitaal | Bedrijfsresultaat niet vast te stellen |
| Netto-omzet per 100 aangewend kapitaal | Netto-omzet niet vast te stellen |

De belegger en de specialist in de dialoog kunnen hieruit opmaken dat er een jaarverslag is
waarin omzet of resultaat onduidelijk staat. In werkelijkheid ontbreekt het hele jaar. De
bedragen zijn juist en er staat nergens een nul.

Vastgesteld op `6e0e71c` in de opgeslagen uitkomst en in het cijferpakket dat AIMM daaruit
maakt. Het scherm zelf is niet geopend. Van de negen ondernemingen met een actuele uitkomst
heeft alleen Sligro zo'n jaar.

## Oorzaak

[`analyseer`](../../../../backend/aimm/analyse/__init__.py#L50) vult een ontbrekend jaar aan met
de reden "Boekjaar ontbreekt". [`_bereken`](../../../../backend/aimm/analyse/rendement.py#L74)
gebruikt die reden alleen voor de marge. Voor rendement en omloop maakt zij uit het ontbrekende
bedrag zelf een verwijzing naar open invoer.

Die verwijzing is bedoeld voor een jaar mét jaarverslag.
[`open_invoer`](../../../../backend/aimm/analyse/ontbrekend.py#L45) zegt dat ook: "een ontbrekend
boekjaar heeft een eigen reden".

## Gewenst gedrag

- Ontbreekt het hele boekjaar, dan noemen marge, rendement en omloop alle drie die oorzaak. Is
  een verslag uitgesloten, dan blijft de uitgebreidere reden daarvan behouden.
- Heeft een jaar wel een jaarverslag maar geen eenduidige omzet of resultaat, dan blijft de
  huidige verwijzing staan.
- Analyse beslist. Rapportage en Duiding tonen de uitkomst zonder eigen regel.
- Controleer dezelfde route voor banken en verzekeraars, die `_bereken` delen.

Opgeslagen uitkomsten worden opnieuw berekend zonder nieuwe bronvraag.

## Acceptatie

1. Open Sligro over tien jaar en kopieer het cijferpakket. Bij 2020 noemen marge, rendement en
   omloop het ontbrekende jaarverslag. Bij 2019 en 2023 blijft de reden over de niet bevestigde
   beginbalans staan.
2. `sh scripts/vergelijk.sh <startcommit>`: de jaarcijfers zijn gelijk. In de analyse verschillen
   alleen de analyseversie en redenen van jaren zonder jaarverslag.

Een nieuwe automatische test is niet nodig: de uitkomst is zichtbaar en wijzigt geen bedrag.

## Reparatie

**Oorzaak bevestigd.** `_bereken` maakte bij elk ontbrekend bedrag een verwijzing naar open invoer,
zonder te kijken of het jaar een jaarverslag heeft.

**Herstel, alleen in Analyse.**

- `ontbrekend_boekjaar` in `backend/aimm/analyse/ontbrekend.py` geeft de reden van een jaar zonder
  jaarverslag, met hetzelfde kenmerk (`verslag`) als `open_invoer`.
- `_bereken` in `backend/aimm/analyse/rendement.py` gebruikt die reden vóór de verwijzing. Rendement,
  omloop en de marge van banken volgen daaruit.
- `ANALYSEVERSIE` is 32, zodat opgeslagen uitkomsten opnieuw worden berekend.

**Routes en bewijs.** Dezelfde jaarcijfers zijn met de oude en de nieuwe analyse doorgerekend voor alle
36 leveringen uit de standaardlijst en het register.

| Route | Uitkomst |
|---|---|
| Sligro, echt ontbrekend 2020 | Marge, rendement en omloop hebben dezelfde reden, ook in de kerncijfers over vijf en tien jaar |
| Overige 35 leveringen | Geen ontbrekend tussenjaar en geen verschil. Jaren met een verslag houden hun verwijzing, zoals Ford 2016 en Nordea 2022 |
| Ondernemingen en banken, een middelste jaar uit de echte jaarcijfers weggelaten | Alle drie de maten noemen het ontbrekende boekjaar |
| Zelfde proef met een nagebootst uitgesloten verslag; bij Disney 2022 ook met de echte uitsluitingsreden uit de levering | Alle drie noemen de uitgebreide reden van de uitsluiting |
| Verzekeraars, zelfde proef | Geen verschil tussen oud en nieuw. Zij delen `_bereken` niet, anders dan hierboven staat, en gebruikten de juiste reden al |

**Acceptatie.**

1. Sligro in de eigen testomgeving over tien jaar geopend, met vooraf een opgeslagen uitkomst van versie 31.
   Openen berekende haar opnieuw zonder jaarstukken op te vragen. Scherm en cijferpakket: "Rendement op
   aangewend kapitaal, operationele marge en netto-omzet per 100 aangewend kapitaal · 2020 · Geen
   jaarverslag met cijfers over 2020." Bij 2019 en 2023 blijft de niet bevestigde beginbalans staan.
   De tekst van het pakket is in het venster gelezen; de knop **Kopiëren** is niet gebruikt.
2. `sh scripts/vergelijk.sh 679c454`: jaarcijfers gelijk, 20 verschillen, alle `analyseversie` 31 → 32.
   Die lijst bevat geen ontbrekend jaar; de proef hierboven dekt dat wel. Bij Sligro verschillen daarnaast
   alleen redenen van 2020.

`check.sh` (315 tests en de frontendtypes) en `architectuur.sh` slagen.

**Bewust gelaten.** Bij Amerikaanse verzekeraars noemt de marge op verzekeringsdiensten in elk jaar dat US GAAP
geen vergelijkbare grondslag biedt. Dat geldt ook voor een ontbrekend jaar en blijft waar.

<!-- promptmanager-loop-run-trace run=782 -->
### Runspoor AIMM #187

Dit runspoor vat het opgeslagen bewijs van AIMM #187 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #187
- Keten: `Bugfix`
- Branch: `delivery/run-782-ontbrekend-boekjaar-verkeerde-reden` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `db2bdf8ea6c7`, spec `8cd2639d522d`

#### Release

- Automatisch geaccepteerd op 2026-12-25 15:17:26 na een positieve acceptatieproef (item #13423).
- Releasecommit: `585e2e701231`
- Mergecommit: `f15a26c01f00`
- Gedeployde commit: `f15a26c01f00`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `db2bdf8ea6c7`, spec `8cd2639d522d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `db2bdf8ea6c7`, spec `8cd2639d522d`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `db2bdf8ea6c7`, spec `8cd2639d522d`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `f1d79b5cec3d` samengevoegd na de acceptatie: merge `585e2e701231`
- Controles op het samengevoegde resultaat (item #13425): overgenomen van item #13418, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `db2bdf8ea6c7`, spec `8cd2639d522d`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13418): controles green in 76 s, review in 43 s

#### Acceptatieproeven

- Versie `beb8a3d10d67`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
