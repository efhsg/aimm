# Het vlak verspringt als de gegevens binnenkomen

## Symptoom en bronproef

Live app op 28 december 2026, na
[koers / winst in het vlak](../../../features/.archive/mijn-aandelen-koers-winst-in-het-vlak/spec.md)
(AIMM #279), in de Browser-pane. Ik heb Mijn aandelen opnieuw geladen en elke 100 ms de hoogte
van elk blok gemeten, tot de standen waren gelezen. Dat lezen duurde 3 tot 5,6 seconden. Al
die tijd staan de namen er en kan ik een aandeel aantikken.

**Telefoonweergave, 375 × 812, Lijst op naam.** Tijdens het laden staat op de tweede regel
“GOOGL · Koers laden…” met rechts “Beslissing laden…”.

| Aandeel | Tijdens laden | Daarna | Verschil |
|---|---|---|---|
| Alphabet | 101 px | 84 px | −17 px |
| ASML | 102 px | 104 px | +2 px |
| Bank of America | 83 px | 104 px | +21 px |
| Genuine Parts | 83 px | 85 px | +2 px |
| Ahold Delhaize | 105 px | 107 px | +2 px |
| Micron | 102 px | 104 px | +2 px |
| Netflix, Nike, Shell, TotalEnergies, Walt Disney | 83 px | 85 px | +2 px |
| Sligro | 83 px | 124 px | +41 px |

De lijst is tijdens het laden 1074 px hoog en daarna 1137 px. Elk blok onder het eerste
verschuift dus terwijl ik kijk of wil tikken.

Er zijn drie oorzaken:

1. **De wachttekst past niet.** Bij Alphabet passen “GOOGL · Koers laden…” en “Beslissing
   laden…” niet naast elkaar in 257 px. De tweede zakt naar een eigen regel en het blok is 17 px
   hoger dan straks.
2. **De wachtregel is lager.** Elk blok groeit 2 px zodra het rendement er staat. De eerste
   regel is tijdens het laden lager dan met het getal.
3. **De gegevens vragen een regel.** Bij Bank of America komen de boekjaren op een eigen
   regel, bij Sligro ook een signaal. Dat is pas bekend als de standen zijn gelezen.

**Per sector, 1280 × 800.** Elk vlak groeit van 62 of 63 px naar 64 of 65 px: oorzaak 2.
Sligro groeit door het signaal naar 84,5 px: oorzaak 3. De wachtteksten passen hier wel.

**Lijst, 1280 × 800.** Elke rij is tijdens en na het laden 44 px. Alleen Sligro groeit door
het signaal naar 58 px. Hier is niets te herstellen.

## Gewenst gedrag

Tijdens het laden is een vlak al even hoog als het straks is, zolang de gelezen gegevens geen
extra regel vragen. Dat geldt in de telefoonweergave en in Per sector, voor elke ticker en
elke naam. De wachttekst mag daarvoor korter of anders worden, zolang ik lees dat er nog
geladen wordt. Een vlak mag alleen nog van hoogte wisselen door wat pas na het lezen bekend
is: boekjaren die niet naast de tekst passen, een signaal, een beslissing of een foutmelding.

De lijst op een breed scherm blijft zoals zij is. Er komt geen regel per aandeel. De namen
blijven meteen zichtbaar en aan te tikken; het vlak wacht niet met tonen tot alles is gelezen.

## Acceptatie

1. Laad Mijn aandelen opnieuw op 375 × 812 in Lijst, op naam, en meet de hoogte van elk blok
   tijdens het laden en daarna. Alphabet, Genuine Parts, Netflix, Nike, Shell, TotalEnergies
   en Walt Disney zijn tijdens het laden even hoog als daarna. ASML, Ahold Delhaize en Micron
   ook; bij hen breekt alleen de naam of de industrie, en dat is vooraf bekend.
2. Bank of America en Sligro mogen groeien: bij de een komen de boekjaren op een eigen regel,
   bij de ander ook een signaal. Geen ander blok wisselt van hoogte.
3. Herhaal stap 1 in Per sector op 1280 × 800. Elk vlak zonder signaal is tijdens het laden even
   hoog als daarna.
4. Tijdens het laden lees ik in elk vlak dat er nog geladen wordt, en kan ik een naam aantikken
   die Verdienkracht opent.
5. De lijst op 1280 × 800 is ongewijzigd: elke rij 44 px tijdens en na het laden, Sligro 58 px
   erna.

## Reparatie

**Oorzaak.** Het vlak gaf de wachtteksten een eigen vorm in plaats van de plaats van het gegeven waarop zij wachten.
“Laden…” had de regelhoogte van 13 px-tekst, het rendement die van 16 px. “Koers laden…” miste de vaste breedte van
koers / winst, en “Beslissing laden…” vroeg een plek die later voor de boekjaren is. Ook de naam kreeg tijdens het
laden een andere breedte dan daarna, waardoor een lange naam elders kon breken.

**Herstel**, alleen in Rapportage ([aandelenstand.tsx](../../../../frontend/app/aandelenstand.tsx),
[aandelen.module.css](../../../../frontend/app/aandelen.module.css)):

- Rendement en “Laden…” staan in hetzelfde element, met één regelhoogte en minstens de ruimte van “−123,4%”.
- “Koers laden…” krijgt de vaste breedte die koers / winst al had.
- “Beslissing laden…” is vervallen. “Laden…” en “Koers laden…” zeggen dat het vlak nog niet compleet is.

De regel staat in [design.md](../../../../docs/ontwerp/design.md). Er is geen test bijgekomen: dit gedrag is op het scherm te zien.

**Bewijs.** Eigen testomgeving, Chromium, 28 december 2026. De twaalf aandelen uit het rapport met hun opgeslagen uitkomsten,
alleen-lezen overgenomen uit de live app. De antwoorden van de server zijn nagebootst, zodat het laden precies zo lang
duurt als de meting. Het signaal van Sligro is nagebootst. Dezelfde meting liep op de oude en de nieuwe versie.

| Proef | Vóór herstel, laden → daarna | Na herstel, laden → daarna |
|---|---|---|
| 375 × 812, Lijst: Alphabet | 101 → 83,5 px | 83,5 → 83,5 px |
| Idem: Genuine Parts, Netflix, Nike, Shell, TotalEnergies, Walt Disney | 82,5 → 84,5 px | 84,5 → 84,5 px |
| Idem: ASML en Micron; Ahold Delhaize | 102 → 104; 105 → 107 px | 104 → 104; 107 → 107 px |
| Idem: Bank of America (boekjaren); Sligro (boekjaren en signaal) | 82,5 → 104; 82,5 → 143 px | 84,5 → 104; 84,5 → 143 px |
| 1280 × 800, Per sector, elk vlak zonder signaal | 62 of 63 → 64 of 65 px | 64 of 65 px, gelijk |
| 1280 × 800, Lijst | 44 px, Sligro daarna 58 px | ongewijzigd |
| 42 bedachte aandelen op 17 combinaties van weergave en breedte, 320 tot en met 1920 px | alle 714 verspringen | geen enkele, afgezien van boekjaren op een eigen regel |

De bedachte aandelen combineren zeven namen, vier tickers, rendementen van “–” tot “−123,4%” en koers / winst als getal en als status.
Sligro meet na het laden 143 px en niet 124 px zoals in het symptoom: het nagebootste signaal is langer en breekt op 375 px over twee regels.

**Routes naar dezelfde laadstand**, op 375 px: openen, terugkeren vanaf een aandeel en een andere beursnotering geven dezelfde hoogten.
Een naam aantikken tijdens het laden opent Verdienkracht. Mislukt het lezen, dan groeit elk vlak met de regel
“Beslissing niet geladen.”; het gewenste gedrag staat dat toe.

**Grenzen.** Een gemiddeld rendement dat langer is dan “−123,4%” vraagt meer ruimte dan is vrijgehouden. Een naam die precies past, kan dan nog breken.
Geen van de twaalf aandelen komt daarbij in de buurt. Op de live app zelf is het herstel niet gemeten.

<!-- promptmanager-loop-run-trace run=876 -->
### Runspoor AIMM #281

Dit runspoor vat het opgeslagen bewijs van AIMM #281 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #281
- Keten: `Bugfix`
- Branch: `delivery/run-876-vlak-verspringt-bij-laden` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `63ff85922840`, spec `944c672aaf29`

#### Release

- Automatisch geaccepteerd op 2026-12-28 22:36:19 na een positieve acceptatieproef (item #14978).
- Releasecommit: `6a0e390d7a52`
- Mergecommit: `f6f22dac83f8`
- Gedeployde commit: `f6f22dac83f8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `63ff85922840`, spec `944c672aaf29`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `63ff85922840`, spec `944c672aaf29`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `63ff85922840`, spec `944c672aaf29`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `2051b359e547` samengevoegd vóór de review: merge `6a0e390d7a52`
- Controles op het samengevoegde resultaat (item #14973): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `63ff85922840`, spec `944c672aaf29`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14973): controles green in 246 s, review in 89 s

#### Acceptatieproeven

- Versie `6a0e390d7a52`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
