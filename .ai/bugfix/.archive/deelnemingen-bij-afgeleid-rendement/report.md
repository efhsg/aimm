# Rendement mist voorbehoud bij weggelaten deelnemingsresultaat

## Symptoom

Bij TotalEnergies staat 10,8% rendement zonder het voorbehoud dat Shell bij 9,5% wel heeft.
Beide berekeningen laten deelnemingsresultaat buiten de teller. In het aangewende kapitaal
kunnen de deelnemingen wel zitten. Wie de twee rendementen vergelijkt, mist die beperking.
Dit is bevinding S4 van de specreview van Twee aandelen naast elkaar (AIMM #194).

## Bronproef

Op 25 december 2026 op een kopie van `19c3c76`, via Opslag met de gedeelde cache.
Normaliseer TTE.PA uit loop-65, analyseer en lees Verdienkracht over vijf jaar.
De winststaat van 2025 (529900S21EQ1BO4ESM68-2025-12-31-ESEF-GB-0) meldt 2.553 miljoen USD
resultaat uit deelnemingen en joint ventures. De tegenproef trekt dit af. Het afgeleide
bedrijfsresultaat is 21.407 miljoen USD, het rendement 10,8%. In alle vijf jaren blijft
het deelnemingsresultaat buiten de teller, ook bij het verlies van 1.892 miljoen in 2022.
Het rendement heeft geen voorbehoud bij de deelnemingen.

De analyse herkent alleen de uitsluiting via het veld `buiten`. De uitsplitsing bij TotalEnergies
legt de uitsluiting vast in de rekenposten en de tegenproef. De tekst bij Shell over
alle baten buiten de netto-omzet geldt daarom niet zonder meer voor deze uitsplitsing.

## Gewenst gedrag

Analyse levert de beperking waar de bestaande brononderbouwing haar bewijst.
Laat zien dat het bedrijfsresultaat het resultaat uit deelnemingen mist en het kapitaal die
deelnemingen kan bevatten. Benoem de betrokken jaren. Behoud de bestaande bedragen en andere
voorbehouden. Gebruik geen bedrijfsnamen als regel en voeg geen bronvraag toe.

## Acceptatie

- Bij TotalEnergies en Shell is de beperking op Verdienkracht bij het rendement zichtbaar.
  Over 2021–2025 blijven de gemiddelde rendementen respectievelijk 15,3% en 11,3%.
- Bij Ahold Delhaize en Walmart blijft de melding weg waar de uitsluiting niet is aangetoond.
  De laatste rendementen blijven 10,6% en 17,5%.
- Controleer ook bestaande opgeslagen uitkomsten na een gewone opening van Verdienkracht.
  De nieuwe vergelijkingspagina valt buiten deze reparatie.

## Reparatie

**Oorzaak.** `_deelnemingen_voorbehoud` in `backend/aimm/analyse/ondernemingen.py` herkende de uitsluiting alleen
aan het veld `buiten`. Dat veld vult alleen de afleiding "netto-omzet min lasten" (Shell). De uitsplitsingen voor IFRS
en US GAAP leggen dezelfde uitsluiting vast als feit in de tegenproef, met het AIMM-begrip `ondernemingen.deelnemingen`.
Analyse las dat niet.

**Herstel.** Analyse gebruikt nu ook dat feit. Normalisatie en scherm zijn ongewijzigd en er is geen bedrijfsnaam als
regel. Bij een uitsplitsing noemt de tekst alleen het weggelaten resultaat uit deelnemingen. De tekst bij Shell blijft
letterlijk gelijk. Alleen jaren met een rendement worden genoemd. `ANALYSEVERSIE` gaat van 35 naar 36, zodat opgeslagen
uitkomsten worden herrekend. Een kleine test bewaakt de naam van het begrip voor beide taxonomieën: wijkt die af, dan
zou het voorbehoud zonder fout verdwijnen.

**Bewijs.** Alle 36 leveringen uit `loop-65` en het register zijn vóór en na het herstel genormaliseerd en geanalyseerd.
Buiten het voorbehoud en het versienummer is elke analyse-uitkomst gelijk.

| Afleiding | Onderneming | Uitkomst |
|---|---|---|
| Netto-omzet min lasten | Shell (beide noteringen) | Voorbehoud 2021–2025, ongewijzigd |
| IFRS-uitsplitsing naar aard | TotalEnergies | Nieuw: 2021–2025 |
| IFRS-uitsplitsing naar functie | Airbus | Nieuw: 2021–2022; de latere rendementen zijn open |
| US-GAAP-uitsplitsing | Disney | Nieuw: 2019 en 2021–2026 |
| US-GAAP-uitsplitsing | Nike | Geen: de tegenproef bevat geen deelnemingspost |
| Brutowinst min bedrijfslasten | Genuine Parts | Geen: de rekenstaat toont geen deelnemingspost in de overige baten en lasten |
| Gerapporteerd bedrijfsresultaat | Ahold Delhaize, Walmart | Geen; laatste rendement 10,6% en 17,5% |

In de testomgeving zijn TotalEnergies, Shell en Ahold Delhaize met de oude code opgeslagen (versie 35). Ze werden
bijgewerkt bij de start van de nieuwe versie. Na terugzetten van de oude uitkomsten gebeurde dat ook bij het gewoon openen
van Verdienkracht. Op het scherm staat het voorbehoud bij TotalEnergies (gemiddeld 15,3%) en Shell (gemiddeld 11,3%), en
niet bij Ahold Delhaize. Walmart staat niet in `loop-65` en is alleen in de analyse-uitkomst getoetst, niet op het scherm.

**Grens.** Bij een rechtstreeks gerapporteerd bedrijfsresultaat legt de onderbouwing niet vast of deelnemingen erin zitten.
Daar komt geen melding. Dat geldt ook als een onderneming deelnemingen alleen onder een eigen post of in een
verzamelpost meldt.

<!-- promptmanager-loop-run-trace run=790 -->
### Runspoor AIMM #195

Dit runspoor vat het opgeslagen bewijs van AIMM #195 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #195
- Keten: `Bugfix`
- Branch: `delivery/run-790-deelnemingen-bij-afgeleid-rendement` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `dd35495b2ce0`, spec `ffacb22d26b9`

#### Release

- Automatisch geaccepteerd op 2026-12-25 21:14:00 na een positieve acceptatieproef (item #13592).
- Releasecommit: `a5ef05da0a92`
- Mergecommit: `b2d732ce8a5f`
- Gedeployde commit: `b2d732ce8a5f`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dd35495b2ce0`, spec `ffacb22d26b9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dd35495b2ce0`, spec `ffacb22d26b9`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dd35495b2ce0`, spec `ffacb22d26b9`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `e337d4beeebe` samengevoegd na de acceptatie: merge `a5ef05da0a92`
- Controles op het samengevoegde resultaat (item #13594): overgenomen van item #13587, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `dd35495b2ce0`, spec `ffacb22d26b9`, bevindingen: 1
  - middel: Bij Disney (DIS.US) noemt het nieuwe voorbehoud ook 2019 en 2021 wanneer de belegger vijf jaar kiest, doordat Analyse de melding over de volledige reeks maakt en Verdienkracht alleen de jaarregels inkort, terwijl het getoonde gemiddelde uitsluitend 2022–2026 betreft en de beperking voor al die jare…
  - Tegelijk met de controles (item #13587): controles green in 56 s, review in 88 s

#### Acceptatieproeven

- Versie `f9b9e4b0c117`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
