<!-- promptmanager-loop-run-trace run=968 -->
## Runspoor AIMM #373

Dit runspoor vat het opgeslagen bewijs van AIMM #373 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #373
- Keten: `Implementation`
- Branch: `delivery/run-968-administratieve-isin-wissel` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `67f2f7873064`, spec `2514d982cdad`

### Release

- Automatisch geaccepteerd op 2027-01-02 00:02:40 na een positieve acceptatieproef (item #16990) en het oordeel van de Supervisor (item #16993).
- Releasecommit: `9c88b35f69d7`
- Mergecommit: `0c5270f8cb38`
- Gedeployde commit: `0c5270f8cb38`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `21894595534f`, spec `2514d982cdad`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `21894595534f`, spec `2514d982cdad`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `21894595534f`, spec `2514d982cdad`
- Eerdere controlerondes: 6

### Hoofdbranch

- Hoofdbranch `223f640093a3` samengevoegd vóór de review: merge `d9cc14a62fca`
- Controles op het samengevoegde resultaat (item #16917): uitkomst green
- Hoofdbranch `9a7bc8ddb048` samengevoegd vóór de review: merge `e5ed3ebd25de`
- Controles op het samengevoegde resultaat (item #16960): uitkomst green
- Hoofdbranch `b2c95690612c` samengevoegd vóór de review: merge `9cc528f9cb6a`
- Controles op het samengevoegde resultaat (item #16969): uitkomst green
- Hoofdbranch `cc36c32c1213` samengevoegd vóór de review: merge `9c88b35f69d7`
- Controles op het samengevoegde resultaat (item #16984): overgenomen van item #16979, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `46285e6f45b5`, spec `2514d982cdad`, bevindingen: 4
  - hoog: Bij een nagebootste ING-regel met type ‘Ruil met bijbetaling’ en waarde −50 EUR naast het echte Barrick-bericht meldde AIMM ‘Geen open vragen’ en verdween het bedrag, doordat Normalisatie ook onbekende transactietypen met een aantal als stukmutatie doorgeeft zonder hun geldcomponent en Analyse alle…
  - hoog: Wanneer een belegger vóór het toevoegen van de ontbrekende overzichten de afboeking aan het nieuwe ISIN en de bijboeking aan het oude koppelt, accepteert Analyse na toevoeging beide omgekeerde keuzes zonder waarschuwing, zoals gereproduceerd met de ING-proef, doordat zij de gekozen ISIN’s gezamenli…
  - hoog: Een nagebootste redactiefout in het opgeslagen Eurex-bericht waarbij de toegestane zin over het nieuwe aandelen-ISIN het derivaat noemt en de tabel het aandeel noemt, levert alsnog ‘Geen open vragen’ op, omdat Normalisatie de expliciete tekstrelatie verliest en Analyse alleen andere berichten op te…
  - hoog: De bewezen ING-indeling bevat geen ISIN in de transacties, maar Analyse vult voor beide wisselregels 'isin\_bron' met een afgeleid ISIN en Rapportage noemt dat ‘ISIN in de export’ en bepaalt bovendien zelf uit de notering en 'nieuw' of het bezit doorloopt, terwijl CLAUDE.md die betekenis en conclusi…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `c06cfbbdb3f9`, spec `2514d982cdad`, bevindingen: 3
  - hoog: Bij de nagebootste ING-import met ‘Ruil met bijbetaling Barrick Mining’ van −50 EUR houdt gelijktijdige aanlevering de wissel terecht open, maar na bevestiging van de transacties zonder overzichten verliest het opslagplan de geldregel en meldt toevoeging van beide overzichten ‘Geen open vragen’ met…
  - hoog: Bij nagebootste ING-regels met tegengestelde waarden van 200 EUR en een afwijkend notabedrag van 250 EUR op de bijboeking verschijnt ‘Geen open vragen’ en ontbreekt de nota in de details, doordat Normalisatie alleen het eerste gevulde bedrag doorgeeft en Analyse daardoor een afwijkende afrekening n…
  - hoog: Bij een ING-koop van 1 december 2024 die de belegger expliciet aan CA0679011084 koppelt en samen met de bewezen wissel importeert, toont het detail bij die aankoopdatum CA06849F1080 doordat Analyse de keuze naar de opvolger vertaalt voordat zij de historische koppeling vastlegt, waardoor de belegge…
  - Tegelijk met de controles (item #16929): controles green in 205 s, review in 81 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `ce0cc8142676`, spec `2514d982cdad`, bevindingen: 2
  - hoog: Bij een nagebootste ING-geldregel van −50 EUR met ‘Ruil met bijbetaling (Barrick Mining)’ of ‘Ruil met bijbetaling CA06849F1080’ meldt AIMM ook bij gespreide import ‘Geen open vragen’, doordat Analyse uitsluitend namen tussen spaties herkent en een ISIN in de vrije omschrijving mist, waardoor gangb…
  - hoog: Bij nagebootste ING-waarden van −200 en 200 EUR met notabedragen van 200 en expliciet 0 EUR meldt AIMM ‘Geen open vragen’ en ontbreekt de nulnota in het detail, doordat Normalisatie nul als ontbrekend doorgeeft en Analyse daardoor een afwijkende afrekening bij een eenzijdig op nul gestelde nota nie…
  - Tegelijk met de controles (item #16950): controles green in 225 s, review in 82 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `5c714833186a`, spec `2514d982cdad`, bevindingen: 1
  - hoog: Bij een nagebootste DEGIRO-bijbetaling van € 50 met CA06849F1080 in de omschrijving, geboekt op maandag 12 mei met valutadatum vrijdag 9 mei, meldt AIMM ‘Geen open vragen’ en sluiten beide controles aan doordat Normalisatie bij losse geldregels de beschikbare valutadatum weglaat, terwijl dezelfde b…
  - Tegelijk met de controles (item #16960): controles green in 189 s, review in 66 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `23182fe2dda8`, spec `2514d982cdad`, bevindingen: 1
  - hoog: Bij een nagebootste ING-bijbetaling van € 50 zonder transactiedatum, geboekt op 12 mei met valutadatum 9 mei, blijft alleen de geldregel open terwijl AIMM de wissel als administratief bevestigt en de eindstand laat aansluiten, doordat Normalisatie bij de ontbrekende transactiedatum stopt voordat zi…
  - Tegelijk met de controles (item #16969): controles green in 156 s, review in 66 s
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `67f2f7873064`, spec `2514d982cdad`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `9c88b35f69d7`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
