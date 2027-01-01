<!-- promptmanager-loop-run-trace run=952 -->
## Runspoor AIMM #357

Dit runspoor vat het opgeslagen bewijs van AIMM #357 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #357
- Keten: `Implementation`
- Branch: `delivery/run-952-verslaggevingsvaluta` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `5d8edef14098`, spec `022e65129e8b`

### Release

- Automatisch geaccepteerd op 2027-01-01 15:13:13 na een positieve acceptatieproef (item #16637) en het oordeel van de Supervisor (item #16643).
- Releasecommit: `3c8875704bbf`
- Mergecommit: `8b334e76c067`
- Gedeployde commit: `8b334e76c067`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2027-01-01 14:59:40: eigenaar via MCP wees af de release: Eén extra herstelronde voor de uitval van Prijs bij de USD-variant. Herstel proof-7: met een eerder opgeslagen USD/KRW-wisselkoers en de laatste jaarwinst al in USD valt het tabblad uit. Controleer dezelfde browserproef met de bewaarde wisselkoers.

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5d8edef14098`, spec `022e65129e8b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5d8edef14098`, spec `022e65129e8b`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `5d8edef14098`, spec `022e65129e8b`
- Eerdere controlerondes: 7

### Hoofdbranch

- Hoofdbranch `e5749b5f0d1f` samengevoegd vóór de review: merge `6634a157d18a`
- Controles op het samengevoegde resultaat (item #16534): uitkomst green
- Hoofdbranch `1ac69cf11520` samengevoegd vóór de review: merge `e54a7ebf3e2b`
- Controles op het samengevoegde resultaat (item #16581): uitkomst green
- Hoofdbranch `e80e7f341d26` samengevoegd vóór de review: merge `64556e0df79f`
- Controles op het samengevoegde resultaat (item #16593): uitkomst green
- Hoofdbranch `9f98970e37d1` samengevoegd na de acceptatie: merge `3c8875704bbf`
- Controles op het samengevoegde resultaat (item #16645): overgenomen van item #16630, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `dbcd5c5bf516`, spec `022e65129e8b`, bevindingen: 3
  - hoog: De vorige release op main gebruikt al PUBLICATIEKEUZE 173, waardoor app.py:538 een daarmee opgeslagen Samsung-reeks bij openen overslaat en de belegger de oude open bedragen houdt, terwijl mijn nieuwe verwerking van levering 064345292539 de juiste KRW-bedragen oplevert; verhoog de versie in Normali…
  - hoog: Normalisatie voegt verschillende rapportpakketten met dezelfde einddatum samen voordat zij de valuta kiest, waardoor mijn nagebootste gecorrigeerde USD-indiening zelfstandig 234.622.273.000 USD omzet geeft maar naast een eerdere KRW-indiening door EODHD ineens 333.605.938.000.000 KRW krijgt; bepaal…
  - hoog: Bij gedeeltelijk getagde vergelijkingscijfers koos mijn proef KRW op basis van twee herhaalde KRW-posten waarvoor beide USD-tegenhangers ontbraken en meldde de bronuitleg toch dat USD anders was omgerekend, waardoor een echte herziening of valutawisseling als valutabewijs kan gelden en de groeireek…
  - Tegelijk met de controles (item #16534): controles green in 385 s, review in 131 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `4546ddf3a7d1`, spec `022e65129e8b`, bevindingen: 1
  - hoog: Normalisatie past de publicatievolgorde alleen toe op de actuele winst, waardoor bij een nagebootste latere correctie van Samsung-levering 064345292539 naar USD de actuele winst 4,64 USD bedraagt maar Verdienkracht en de prijshistorie een conflict melden, en bij een onduidelijke presentatievaluta z…
  - Tegelijk met de controles (item #16558): controles green in 249 s, review in 105 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `893ddb4f7832`, spec `022e65129e8b`, bevindingen: 1
  - hoog: Bij een nagebootste correctie van een XBRL-schaalfout met gelijkblijvende winst per aandeel van 6.603 KRW kreeg ik voor Verdienkracht en Prijs de vervangen aandeelhouderswinst van 44.260.956.000 KRW in plaats van 44.260.956.000.000 KRW, doordat Normalisatie voor de eerste bekendheidsdatum de oude i…
  - Tegelijk met de controles (item #16581): controles green in 235 s, review in 122 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `3627f87bb87e`, spec `022e65129e8b`, bevindingen: 1
  - hoog: Bij een nagebootste herindiening na een splitsing van één naar twee aandelen bleef de vergelijkende winst van 0,00 USD gelijk, waardoor Normalisatie de eerdere bekendheidsdatum ook toepaste op de inmiddels van 4,00 naar 2,00 USD aangepaste jaarwinst en Prijs die nogmaals halveerde tot 1,00 USD, wat…
  - Tegelijk met de controles (item #16593): controles green in 204 s, review in 72 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `99c936a82877`, spec `022e65129e8b`, bevindingen: 1
  - hoog: Bij een nagebootste herindiening die na een splitsing van twee voor één de jaarwinst van 4,00 naar 4,10 USD corrigeert en de vergelijkende 3,00 USD ongewijzigd laat, berekent de winstreeks terecht 2,05 USD maar toont de actuele prijskaart bij 50 USD een koers-winstverhouding van 12,2 in plaats van …
  - Tegelijk met de controles (item #16600): controles green in 196 s, review in 82 s
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `c938eb103882`, spec `022e65129e8b`, bevindingen: 1
  - hoog: Bij een nagebootste herindiening met 4,00 USD winst vóór en na een splitsing van twee voor één verdringt een handelsonderbreking van meer dan zestig dagen de splitsingsmelding door de onzekerheid ‘vervanging’, die Analyse negeert, waardoor de belegger bij hervatting op 50 USD een koers-winstverhoud…
  - Tegelijk met de controles (item #16609): controles green in 156 s, review in 82 s
- Reviewronde 7: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `9865532c219e`, spec `022e65129e8b`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16616): controles green in 152 s, review in 35 s
- Reviewronde 8: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `5d8edef14098`, spec `022e65129e8b`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16630): controles green in 187 s, review in 24 s

### Acceptatieproeven

- Versie `c991f20f4624`: ONVOLLEDIG
- Versie `7c6083c1db01`: AKKOORD

### Eigenaarsbesluiten

- 2027-01-01 14:59:40: release afgewezen via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
