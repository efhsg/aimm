<!-- promptmanager-loop-run-trace run=637 -->
## Runspoor AIMM #42

Dit runspoor vat het opgeslagen bewijs van AIMM #42 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #42
- Keten: `Implementation`
- Branch: `delivery/run-637-06-winstkwaliteit` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `dd734e9ff1a7`, spec `13bfcdb0a91e`

### Release

- Releasecommit: `86a0c6a4ab46`
- Mergecommit: `f0bb13a38446`
- Gedeployde commit: `f0bb13a38446`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `dd734e9ff1a7`, spec `13bfcdb0a91e`
- Eerdere controlerondes: 6

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `9c0c7e32df80`, spec `13bfcdb0a91e`, bevindingen: 5
  - hoog: Bij een ontbrekende post voor immateriële investeringen geldt het materiële bedrag automatisch als volledig investeringsbedrag, waardoor in een rekenproef met 364 miljoen ontbrekende investeringen de vrije kasstroom van 2.220 naar 2.584 miljoen stijgt en het jaar ten onrechte meetelt, in strijd met…
  - hoog: De normalisatie behandelt alle onder financiering betaalde rente als afzonderlijke leningrente zonder vast te stellen of daarin ook al afgetrokken leaserente zit, waardoor de belegger bij overlappende bronposten een te lage vrije kasstroom en onjuiste totalen krijgt.
  - hoog: Bij uitsluitend voortgezette operationele kasstromen krijgen ook de algemene investerings-, lease- en renteposten automatisch de grondslag voortgezette activiteiten, waardoor betalingen van afgestoten activiteiten de vrije kasstroom kunnen verlagen en het jaar ondanks de onzekere aansluiting meetel…
  - middel: Een recentere publicatie die alleen de groepswinst herhaalt verdringt de volledige eerdere kasopgave, waardoor beschikbare kasbedragen en hun bron verdwijnen terwijl de spec ook voor uitgesloten jaren de beschikbare bedragen verlangt.
  - middel: De vergelijking na opnieuw ophalen negeert de nieuwe kasuitkomsten, waardoor een gewijzigde of weggevallen vrije kasstroom bij gelijkblijvende bestaande grafieken de misleidende melding ‘uitkomsten ongewijzigd’ oplevert.
  - Tegelijk met de controles (item #10800): controles green in 13 s, review in 86 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `3810c6bdf52b`, spec `13bfcdb0a91e`, bevindingen: 2
  - hoog: De volledigheidscontrole herkent ontbrekende immateriële investeringen alleen aan ‘intangible’ in de tagnaam, waardoor een sluitende XBRL-rekenstaat met 364 miljoen afzonderlijk gerapporteerde geactiveerde softwareontwikkeling in een rekenproef toch 2.584 miljoen vrije kasstroom oplevert in plaats …
  - middel: Als de kasopgave geen groepswinst bevat en een recentere publicatie voor dezelfde periode en valuta die wel vermeldt, verdwijnt die beschikbare winst door de nieuwe publicatiekeuze en ziet de belegger ten onrechte ‘Geen afzonderlijke XBRL-post’, zoals gereproduceerd met 2.264 miljoen winst en 6.989…
  - Tegelijk met de controles (item #10807): controles green in 11 s, review in 46 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e3ce81c569dd`, spec `13bfcdb0a91e`, bevindingen: 2
  - hoog: De volledigheidscontrole slaat een negatief subtotaal voor overige investeringskasstromen zonder verdere controle over, waardoor een sluitende rekenstaat met daaronder 364 miljoen geactiveerde softwareontwikkeling in een rekenproef opnieuw 2.584 miljoen vrije kasstroom oplevert in plaats van 2.220 …
  - middel: Een afzonderlijke publicatie met uitsluitend de groepswinst uit voortgezette activiteiten bereikt de nieuwe winstbronselectie niet, waardoor bij een kasopgave voor voortgezette activiteiten zonder eigen winstpost de beschikbare winst en haar bron nog steeds ontbreken.
  - Tegelijk met de controles (item #10814): controles green in 9 s, review in 66 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `3ed28e3978c8`, spec `13bfcdb0a91e`, bevindingen: 1
  - hoog: Een negatief saldo overige investeringskasstromen zonder onderliggende rekenrelatie wordt nog steeds genegeerd, waardoor een gereproduceerde ESEF-opgave met 364 miljoen afzonderlijk vermelde softwareontwikkeling 2.584 miljoen vrije kasstroom toont en 2025 laat meetellen terwijl de volledigheid van …
  - Tegelijk met de controles (item #10821): controles green in 9 s, review in 34 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `379556b35b72`, spec `13bfcdb0a91e`, bevindingen: 1
  - hoog: De volledigheidscontrole blijft afhankelijk van specifieke tagnamen en negeert een onverklaard negatief investeringssaldo, waardoor dezelfde ESEF-proef met de softwarebetaling onder ext:PaymentsToAcquireCapitalisedSoftwareDevelopmentCosts opnieuw 2.584 miljoen vrije kasstroom in plaats van 2.220 mi…
  - Tegelijk met de controles (item #10828): controles green in 9 s, review in 24 s
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `029dfe7d44b5`, spec `13bfcdb0a91e`, bevindingen: 1
  - hoog: De volledigheidscontrole blijft afhankelijk van de standaardtag voor overige investeringskasstromen, waardoor een gereproduceerde ESEF-opgave met een eigen saldopost van nul of positief 136 miljoen en 364 miljoen afzonderlijk vermelde softwareontwikkeling opnieuw 2.584 miljoen vrije kasstroom in pl…
  - Tegelijk met de controles (item #10835): controles green in 12 s, review in 30 s
- Reviewronde 7: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `dd734e9ff1a7`, spec `13bfcdb0a91e`, bevindingen: 1
  - middel: De nieuwe selectie van ontvangsten behandelt de afzonderlijk gerapporteerde standaardpost us-gaap:ProceedsFromSaleOfInvestments als onverklaard saldo, waardoor in een sluitende rekenproef met 250 miljoen bruto investeringen de eerder beschikbare vrije kasstroom van 330 miljoen verdwijnt en het jaar…
  - Tegelijk met de controles (item #10842): controles green in 10 s, review in 44 s

### Acceptatieproeven

- Versie `86a0c6a4ab46`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-18 17:17:44: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
