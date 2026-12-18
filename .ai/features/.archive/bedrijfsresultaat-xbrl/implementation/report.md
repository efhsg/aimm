<!-- promptmanager-loop-run-trace run=632 -->
## Runspoor AIMM #37

Dit runspoor vat het opgeslagen bewijs van AIMM #37 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #37
- Keten: `Implementation`
- Branch: `delivery/run-632-bedrijfsresultaat-xbrl` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `3895312696b6`, spec `ca5cae00a001`

### Release

- Releasecommit: `361a38db0f0f`
- Mergecommit: `d02300634485`
- Gedeployde commit: `d02300634485`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `3895312696b6`, spec `ca5cae00a001`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `e2dd07ae613f`, spec `ca5cae00a001`, bevindingen: 4
  - hoog: De controle negeert rekenrelaties waarin het bedrijfsresultaat een onderdeel van een totaal is, waardoor in een gereproduceerde proef 90 als gerapporteerd bleef staan terwijl winst vóór belasting 30 en netto niet-operationeel resultaat −10 samen 40 onderbouwen, met een te hoge marge en ROCE als gev…
  - hoog: De afleiding accepteert een onvolledige uitsplitsing doordat sluit\_aan bij ontbrekende deelbedragen True teruggeeft en de presentatiecontrole ontbrekende rekenposten toestaat, waardoor een proef met 60 operationele lasten, 80 verkoopkosten en een ontbrekende overige kostenpost toch een bedrijfsresu…
  - hoog: Een ontbrekend of onleesbaar presentatiebestand verwijdert ook alle beschikbare rekenrelaties uit de controle van rechtstreeks gerapporteerde bedragen, waardoor een aantoonbaar tegenstrijdig standaardfeit bij een gedeeltelijk mislukte verversing alsnog als betrouwbaar kan doorwerken in het belegger…
  - middel: Elke SEC-verversing haalt nu ook voor banken en verzekeraars alle beschikbare jaarverslagindexen en XBRL-bijlagen uit het recente register op en slaat ze op, terwijl alleen reguliere ondernemingen die bijlagen gebruiken, zodat deze andere modellen onnodig langer op verversing wachten en meer opslag…
  - Tegelijk met de controles (item #10666): controles green in 14 s, review in 71 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `ca71f33db807`, spec `ca5cae00a001`, bevindingen: 1
  - hoog: De herstelcontrole stopt na één niveau van de rekenrelaties, waardoor een gereproduceerde proef met 60 operationele lasten en een onderliggend subtotaal van 60 dat volgens dezelfde rekenstaat uit 80 verkoopkosten en 10 beheerskosten bestaat, toch 40 als afgeleid bedrijfsresultaat oplevert en daarme…
  - Tegelijk met de controles (item #10673): controles green in 9 s, review in 66 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `b725b03f69f6`, spec `ca5cae00a001`, bevindingen: 1
  - hoog: De reparatie controleert elk subtotaal afzonderlijk zonder de mogelijke afrondingsintervallen door te geven, waardoor een gereproduceerde proef met lasten van 60 miljoen, subtotalen van 51 en 10 miljoen en onderliggende posten van 32 + 20 en 6 + 5 miljoen toch 40 miljoen bedrijfsresultaat oplevert,…
  - Tegelijk met de controles (item #10680): controles green in 8 s, review in 42 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `f4a2e2745532`, spec `ca5cae00a001`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10687): controles green in 8 s, review in 27 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `3895312696b6`, spec `ca5cae00a001`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10698): controles green in 10 s, review in 27 s

### Acceptatieproeven

- Versie `d8a953cbdf2b`: AFKEUREN
- Versie `361a38db0f0f`: AFKEUREN

### Eigenaarsbesluiten

- 2026-12-18 11:00:26: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
