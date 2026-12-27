<!-- promptmanager-loop-run-trace run=840 -->
## Runspoor AIMM #245

Dit runspoor vat het opgeslagen bewijs van AIMM #245 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #245
- Keten: `Implementation`
- Branch: `delivery/run-840-07l-winst-voor-esef` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `b2e22549239c`, spec `1c6d9cf342a8`

### Release

- Automatisch geaccepteerd op 2026-12-27 18:18:53 na een positieve acceptatieproef (item #14456) en het oordeel van de Supervisor (item #14457).
- Releasecommit: `5a84f1beedd6`
- Mergecommit: `60c1fe7c97b3`
- Gedeployde commit: `60c1fe7c97b3`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b2e22549239c`, spec `1c6d9cf342a8`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b2e22549239c`, spec `1c6d9cf342a8`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b2e22549239c`, spec `1c6d9cf342a8`
- Eerdere controlerondes: 4

### Hoofdbranch

- Hoofdbranch `a778e3d7eac7` samengevoegd vóór de review: merge `bc9669a28661`
- Controles op het samengevoegde resultaat (item #14410): uitkomst green
- Hoofdbranch `348b483511f4` samengevoegd vóór de review: merge `55da158ffb46`
- Controles op het samengevoegde resultaat (item #14424): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `54f76fb176f1`, spec `1c6d9cf342a8`, bevindingen: 3
  - hoog: Met Shells oorspronkelijke 20-F en een gewijzigde ESEF-vergelijkingswinst van −20.534 in plaats van −21.534 miljoen USD wees de normalisatie 2020 terecht af, maar doordat ook oudere bestanden ontbraken verloor zij de afwijzing en zette sec\_bewijs de eerdere −2,78 USD terug op de kaart, zodat een co…
  - hoog: Bij een nagebouwde 20-F/A die Shells groepswinst en winst per aandeel corrigeert naar −2,65 USD, terwijl het volgende ESEF-verslag −2,77 USD per aandeel meldt, verdwijnt de correctie vóór de gezamenlijke versiecontrole en toont de kaart toch de oorspronkelijke −2,78 USD, hoewel volgens 07j geen van…
  - middel: De opvraag selecteert alle oudere XBRL-jaarverslagen zonder de beschikbare koershistorie te begrenzen, waardoor bij een recent begonnen notering ook jaren van vóór de laatst bekende winst bij aanvang worden gedownload en bewaard zonder dat ze de prijsvergelijking kunnen veranderen.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `0945f83f7c35`, spec `1c6d9cf342a8`, bevindingen: 2
  - hoog: Bij een nieuwe notering met koersen vanaf 2 januari 2023 vraagt de begrensde zoekopdracht terecht geen ouder XBRL-verslag op, maar daardoor verdwijnt ook de bekende indieningsdag uit de winststrook, zodat met Shells echte indieningenlijst van 9 tot 14 maart 2023 de winst over 2021 blijft meetellen …
  - middel: Met Shells opgeslagen 20-F en een volgende levering waarin dat bestand ontbreekt blijft −2,78 USD terecht beschikbaar, maar de opruimcode verwacht twee waarden waar sec\_bewijs er nu drie levert en stopt daardoor met ValueError voordat zij oude leveringen en bestanden kan opruimen.
  - Tegelijk met de controles (item #14424): controles green in 156 s, review in 193 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `d7f7ada8fedc`, spec `1c6d9cf342a8`, bevindingen: 1
  - hoog: Bij een korte koershistorie en een eerder bewezen SEC-koppeling markeert de normalisatie een ontbrekend of onleesbaar SEC-verslag uit een ESEF-jaar niet als ontbrekend bewijs, waardoor mijn verversingsproef met een nieuwe 20-F op 9 maart 2023 en een tijdelijk ontbrekend koppelverslag over 2021 de n…
  - Tegelijk met de controles (item #14431): controles green in 175 s, review in 152 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `e971eb411a98`, spec `1c6d9cf342a8`, bevindingen: 1
  - hoog: In mijn proef met drie leveringen herstelde de tweede levering dankzij eerder koppelbewijs terecht de indieningsdag 11 maart 2023 voor boekjaar 2022, maar bij een volgende storing van de SEC-indieningenlijst verdween die dag weer doordat hergebruik en opruiming alleen zelfstandig bewezen indieninge…
  - Tegelijk met de controles (item #14440): controles green in 150 s, review in 52 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `b2e22549239c`, spec `1c6d9cf342a8`, bevindingen: 1
  - laag: De toewijzing aan storing.bestanden vervangt alleen het attribuut terwijl reeks() de oorspronkelijke bestanden blijft lezen, waardoor de test met een zelfstandig bewezen koppeling slaagt en terugkeer van de fout bij een volledige SEC-storing ongemerkt kan blijven.
  - Tegelijk met de controles (item #14449): controles green in 134 s, review in 169 s

### Acceptatieproeven

- Versie `5a84f1beedd6`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
