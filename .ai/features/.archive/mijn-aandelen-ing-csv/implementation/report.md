<!-- promptmanager-loop-run-trace run=957 -->
## Runspoor AIMM #362

Dit runspoor vat het opgeslagen bewijs van AIMM #362 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #362
- Keten: `Implementation`
- Branch: `delivery/run-957-mijn-aandelen-ing-csv` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `48df93225668`, spec `06be62d628d3`

### Release

- Automatisch geaccepteerd op 2027-01-01 17:32:20 na een positieve acceptatieproef (item #16724) en het oordeel van de Supervisor (item #16725).
- Releasecommit: `7760997b34e6`
- Mergecommit: `1b45f7c61e67`
- Gedeployde commit: `1b45f7c61e67`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `48df93225668`, spec `06be62d628d3`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `48df93225668`, spec `06be62d628d3`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `48df93225668`, spec `06be62d628d3`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `09ca74dc8c0f`, spec `06be62d628d3`, bevindingen: 6
  - hoog: Bij een bevestigde koop van één Alphabet A en een open verkoop van één Alphabet op dezelfde dag gaf de proef één stuk zeker en daarmee een treffer onder In portefeuille, omdat Analyse de mogelijke verkoop vóór de koop verwerkt en het tekort op nul afkapt, terwijl een belegger die dezelfde dag weer …
  - hoog: Wie bij klasse A een handmatige koop als aparte boeking beoordeelt en daarna in hetzelfde voorstel de ING-regel naar C wijzigt, neemt het eerdere antwoord automatisch mee, waardoor mijn proef de al handmatig geboekte koop van C verdubbelde zonder nieuwe vergelijking en Analyse de antwoorden over ei…
  - hoog: Na een afzonderlijke Geld-import met keuze A en een later aangeboden overeenkomende uitvoering met keuze C accepteerde de proef de afrekening als verwerkt bij A en de koop als zeker bij C, doordat de koppeling de gekozen ISIN's negeert en de belegger daardoor geen waarschuwing krijgt over de tegens…
  - hoog: Rapportage selecteert zelf de bewezen kandidaten en hun representatieve notering, concludeert of de zoekactie volledig is en houdt aanvullende handmatige zoekresultaten lokaal, waardoor bijvoorbeeld na een mislukte naamzoekactie een vervolgens op ISIN gevonden maar opengelaten kandidaat buiten de o…
  - middel: Bij een eerder aan A toegewezen afrekening met drie euro kosten en een verder passende uitvoering met twee euro kosten meldde de proef dat het aantal vaststaat maar bleef de koop wachten en de stand onbekend, omdat de wachtregel elk controlepunt bij een afrekening als onzekere stukmutatie behandelt…
  - middel: De opgegeven perioden worden alleen binnen het huidige voorstel vergeleken en nergens bewaard, waardoor bij bijvoorbeeld afzonderlijke imports van januari tot maart en mei tot december het ontbrekende april onzichtbaar blijft en de belegger bij de eindstand niet meer ziet dat een maand handel kan o…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `2c098eb841b2`, spec `06be62d628d3`, bevindingen: 3
  - hoog: Bij een bewaarde open Alphabet-koop van 9 januari met kandidaten A en C en een later aangeleverde open verkoop van 6 januari toont het voorstel beide kandidaten en slaat het zoeken over, terwijl de verkoop geen kandidaten krijgt en mijn proef één stuk C ten onrechte zeker hield, doordat Analyse de …
  - hoog: Bij tien stukken, een omgekeerde splitsing van tien naar één en een open verkoop van één stuk op de ingangsdag rapporteerde mijn proef 0,9 stuk zeker en daarmee een positieve positie, terwijl de belegger zijn volledige resterende stuk kan hebben verkocht, doordat Analyse de verkoopruimte al vóór de…
  - middel: Bij afzonderlijke imports van januari tot maart en mei tot december blijft de ontbrekende april onzichtbaar omdat alleen de huidige bestanden meetellen voor de dekking, waardoor de belegger bij de eindstand een mogelijk ontbrekende handelsmaand mist; bewaar de bevestigde perioden per rekening en ov…
  - Tegelijk met de controles (item #16688): controles green in 223 s, review in 79 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `e4266731f405`, spec `06be62d628d3`, bevindingen: 1
  - hoog: Bij één bevestigd stuk Alphabet C, een open koop van 5 januari en een afzonderlijk aangeleverde Geld-afrekening van een verkoop op 8 januari kreeg C in mijn proef beide regels als kandidaat maar bleef één stuk zeker en zichtbaar onder In portefeuille, omdat Analyse na het eerste open punt latere mu…
  - Tegelijk met de controles (item #16695): controles green in 220 s, review in 95 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `c4fa982b6d9f`, spec `06be62d628d3`, bevindingen: 1
  - hoog: Bij één bevestigd stuk, een open koop en een latere expliciete ING-verkoop zonder aantal met € 1 netto afschrijving wegens € 2 kosten bleef in mijn proef één stuk zeker en daarmee zichtbaar onder In portefeuille, omdat Analyse een negatief afrekenbedrag als bewijs voor een koop gebruikt, terwijl bi…
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `48df93225668`, spec `06be62d628d3`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #16716): controles green in 208 s, review in 36 s

### Acceptatieproeven

- Versie `7760997b34e6`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
