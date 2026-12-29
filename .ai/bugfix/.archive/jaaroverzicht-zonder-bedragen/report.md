# De toelichting bij een open cijfer noemt "miljoenen undefined" en een lijst zonder bedragen

## Symptoom

Op **Verdienkracht** staat bij Sligro (`SLIGR.AS`) het kerncijfer *Kas na leases en rente / groepswinst* op
"Ontbreekt · Geen vergelijkbare jaren." Haalt een antwoord in de dialoog dat cijfer aan, dan staat in de
toelichting onder *Gebruikte cijfers*:

> Voorbehoud · Som van de kas gedeeld door de som van de groepswinst over de jaren die meetellen. Kas na leases en
> rente tegenover groepswinst per jaar in miljoenen undefined. 2020: niet in beeld. 2021: niet in beeld. 2022: niet
> in beeld. 2023: niet in beeld. 2024: niet in beeld.

Gemeten op 29 december 2026 op de live versie, bij alle twaalf aandelen over 5 en 10 jaar, in elke zichtbare
tekst en elk kenmerk van een cijfer:

| Aandeel | Periode | Toelichting bij dit kerncijfer |
|---|---|---|
| Sligro (`SLIGR.AS`) | 5 en 10 jaar | "miljoenen undefined", elk jaar "niet in beeld" |
| Micron (`MU.US`) | 5 jaar | "miljoenen undefined", elk jaar "niet in beeld" |
| Micron (`MU.US`) | 10 jaar | "miljoenen USD", maar ook hier elk jaar "niet in beeld" |
| De andere tien | 5 en 10 jaar | geen "undefined" |

Er is geen bedrag fout. De tekst staat niet op de kaart, niet in het cijferpakket en gaat niet naar het model.

## Oorzaak

[`kasPerWinst`](../../../../frontend/app/verdienkracht/kerncijfers.tsx) maakt één tekst per jaar, `perJaarTekst`, die
het kleine verloop in de tegel beschrijft. De tegel tekent dat verloop alleen als er punten zijn. De toelichting
neemt de tekst altijd over, ook als geen enkel jaar een bedrag heeft. Zij beschrijft dan een beeld dat er niet is.

Zonder vergelijkbare jaren levert Analyse terecht geen valuta: er is niets om in een valuta uit te drukken. De
tekst vult die toch in en wordt "undefined". Bij Micron over 10 jaar is er wel een valuta, omdat jaren met alleen
een bovengrens meetellen in de som. Dezelfde tekst is daar even leeg.

Een andere valuta of een streepje invullen herstelt dus alleen het woord, niet de oorzaak.

## Gewenst gedrag

- De toelichting noemt de bedragen per jaar alleen als minstens één jaar een bedrag heeft. Heeft geen enkel jaar
  een bedrag, dan vervalt de hele jaarzin met zijn eenheid.
- De reden dat het cijfer openblijft, "Geen vergelijkbare jaren.", blijft in de toelichting staan. Dat geldt ook
  voor de uitleg hoe het cijfer wordt berekend.
- Heeft minstens één jaar een bedrag, dan blijft de toelichting letterlijk gelijk. Jaren zonder bedrag heten daar
  nog steeds "niet in beeld".
- Rapportage beslist dit, want het gaat om de beschrijving van haar eigen beeld. De uitkomst van Analyse wijzigt
  niet, en er komt geen vervangende valuta.
- Geen bedrag, status, kaart, cijferpakket of vergelijking van twee aandelen verandert.

Erbuiten valt de toelichting die al in een eerder gesprek is vastgelegd.

## Acceptatie

Te bewijzen met de leveringen in de gedeelde broncache, op **Verdienkracht**. De toelichting is te lezen in de
dialoog, bij het cijfer onder *Gebruikte cijfers* of in de lijst met alle vastgelegde cijfers.

- [ ] Sligro over 5 en over 10 jaar: de toelichting bij *Kas na leases en rente / groepswinst* noemt "Geen
      vergelijkbare jaren." en hoe het cijfer wordt berekend. "undefined" en "niet in beeld" staan er niet.
- [ ] Micron over 5 jaar: hetzelfde.
- [ ] Het geval dat misgaat als alleen het woord is hersteld, Micron over 10 jaar: de toelichting houdt
      "15.184 tegenover 28.296 miljoen USD" en de zin over 343 miljoen USD aan ontvangsten. De lijst met tien keer
      "niet in beeld" is weg.
- [ ] Ahold Delhaize (`AD.AS`) over 5 en 10 jaar: de toelichting bij dit cijfer is letterlijk gelijk aan die van de
      startversie, met de bedragen per jaar.
- [ ] De tegels van Sligro en Micron en hun cijferpakket over 5 en 10 jaar zijn gelijk aan die van de startversie.

## Reparatie

**Oorzaak.** `kasPerWinst` maakte de jaarzin ook als geen enkel jaar een punt heeft. De tegel tekent dan geen
verloop, maar de toelichting nam de zin toch over.

**Herstel.** In [kerncijfers.tsx](../../../../frontend/app/verdienkracht/kerncijfers.tsx) blijft `perJaarTekst` leeg als
geen enkel jaar een bedrag heeft. De beslissing staat op één plek, waar de zin ontstaat. De toelichting voegt alleen
de zinnen samen die er zijn. Analyse, valuta en de inhoud van de tegel zijn niet gewijzigd.

**Routes.** De zin wordt op twee plekken gebruikt, beide in `KasPerWinst`:

- het label van het verloop in de tegel. Dat vraagt minstens twee punten en houdt dus altijd zijn zin.
- de toelichting bij het cijfer. Die gaat via `gesprekspakket` naar de lijst met cijfers en naar *Gebruikte cijfers*.

De vergelijking van twee aandelen gebruikt alleen `inhoud` van `kasPerWinst`, niet de zin.

**Bewijs.** Startversie `1b23928` en herstelde versie kregen dezelfde vastgelegde cijfers uit de gedeelde broncache,
via `/api/gesprekspakket`. Dat zijn alle 32 ondernemingen uit het register en lijst `proef-09k`, over 5 en 10 jaar.
Tryg heeft geen bruikbare cijfers, dus zijn 62 pakketten vergeleken.

| Geval | Startversie | Hersteld |
|---|---|---|
| Sligro 5 en 10 jaar, Micron 5 jaar | "miljoenen undefined", elk jaar "niet in beeld" | "Geen vergelijkbare jaren." en "Som van de kas gedeeld door de som van de groepswinst over de jaren die meetellen." |
| LVMH en NextEra, 5 en 10 jaar (niet in het symptoom) | "undefined" | zonder "undefined" en zonder jaarzin |
| Micron 10 jaar | tien keer "niet in beeld" | "15.184 tegenover 28.296 miljoen USD" en de zin over 343 miljoen USD blijven, de lijst is weg |
| Airbus, Ford, Heineken, Alphabet en Iberdrola 5 en 10 jaar, Philip Morris 5 jaar: alleen bovengrenzen | elk jaar "niet in beeld" | jaarzin weg |
| Ahold Delhaize 5 en 10 jaar | jaarzin met bedragen | letterlijk gelijk |

- In alle 62 gevallen zijn het cijferpakket en alle andere cijfers gelijk. Waarde en status van dit cijfer ook.
  Geen gewijzigde toelichting had in de startversie een jaar met een bedrag, en geen toelichting bevat nog "undefined".
- In de browser zijn tekst en grafieklabels van alle kerncijfertegels van Sligro, Micron en Ahold Delhaize over
  5 en 10 jaar gelijk aan die van de startversie.
- Typecontrole, architectuurcontrole en de 499 backendtests slagen.

**Grenzen.** De toelichting is gelezen uit het antwoord waaruit de dialoog haar toont, niet uit een echt gesprek met
een model. De proefgegevens bevatten geen prijs. Er is geen blijvende test toegevoegd: de fout raakt geen bedrag en
is op het scherm te zien.

<!-- promptmanager-loop-run-trace run=903 -->
### Runspoor AIMM #308

Dit runspoor vat het opgeslagen bewijs van AIMM #308 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #308
- Keten: `Bugfix`
- Branch: `delivery/run-903-jaaroverzicht-zonder-bedragen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `2880be9b4d25`, spec `87d76e8f65e7`

#### Release

- Automatisch geaccepteerd op 2026-12-29 21:07:51 na een positieve acceptatieproef (item #15546).
- Releasecommit: `ae1a8d2c65df`
- Mergecommit: `eb0d10d43811`
- Gedeployde commit: `eb0d10d43811`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2880be9b4d25`, spec `87d76e8f65e7`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2880be9b4d25`, spec `87d76e8f65e7`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2880be9b4d25`, spec `87d76e8f65e7`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `ef007a4cfb49` samengevoegd na de acceptatie: merge `52e43ef9877e`
- Controles op het samengevoegde resultaat (item #15563): uitkomst green; deze controles gaven de geaccepteerde release vrij
- Hoofdbranch `d3a8eba8d1e0` samengevoegd na de acceptatie: merge `ae1a8d2c65df`
- Controles op het samengevoegde resultaat (item #15565): overgenomen van item #15563, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `2880be9b4d25`, spec `87d76e8f65e7`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15537): controles green in 350 s, review in 102 s

#### Acceptatieproeven

- Versie `33115fefc4df`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
