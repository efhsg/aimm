<!-- promptmanager-loop-run-trace run=786 -->
## Runspoor AIMM #191

Dit runspoor vat het opgeslagen bewijs van AIMM #191 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #191
- Keten: `Implementation`
- Branch: `delivery/run-786-10-weerbaarheid` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `93f5c1d63d67`, spec `04f6426bb4df`

### Release

- Releasecommit: `c1af2aaa43f9`
- Mergecommit: `916c4874bae4`
- Gedeployde commit: `916c4874bae4`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `93f5c1d63d67`, spec `04f6426bb4df`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `93f5c1d63d67`, spec `04f6426bb4df`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `93f5c1d63d67`, spec `04f6426bb4df`
- Eerdere controlerondes: 7

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `c7812e5769a8`, spec `06498c276e51`, bevindingen: 6
  - hoog: De kaart toont voor Sligro 2020 ‘Boekjaar ontbreekt’ doordat de balansverwerking afhankelijk is van de resultaatreeks, terwijl de vergelijkende balansen in zowel ESEF 2021 als 2022 via dezelfde berekening 13 miljoen EUR kas tegenover 37–106 miljoen kortlopende verplichtingen bewijzen, dus een zeker…
  - hoog: Bij een balans die 50 miljoen kortlopende beleggingen uitsplitst in 50 miljoen beschikbare effecten telt '\_kas' beide standaardposten op omdat alleen de onderliggende posten van geldmiddelen worden uitgesloten, waardoor de gereproduceerde vergelijking met 40 miljoen geldmiddelen en 110 miljoen verp…
  - hoog: Een extensie onder financiële verplichtingen wordt volledig zeker zodra ergens handelsschulden en daarnaast derivaten afzonderlijk staan, waardoor een gereproduceerde overige financiële post van 100 met 40 afzonderlijke handelsschulden en 10 derivaten als exact 100 geldt en bij 80 kas een tekort be…
  - hoog: De controle op negatieve betaalde rente draait pas nadat brutorente en financieringslasten zijn afgevallen, waardoor een onderneming die in een eerder jaar financieringslasten én −71 betaalde rente meldt en later alleen 200 betaalde rente plus 50 leaserente rapporteert alsnog een schijnbaar bruikba…
  - middel: Herkomst geeft bewerkte bedragen aan 'Winstbron' door als ‘zoals gerapporteerd’, terwijl Disney over 2026 daadwerkelijk −1.906 miljoen USD 'InterestExpense' meldt en Ford geen groepsfeit 'DebtCurrent' van 57.302 miljoen heeft maar twee dimensiefeiten van 5.550 en 51.752 miljoen, zodat de belegger d…
  - middel: De cache bevestigt voor Shell 2020 de juiste 44.572 miljoen USD handels- en overige schulden en bovengrens 61.471, maar Herkomst geeft alleen een algemene waarschuwing over vergelijkende cijfers en verklaart het door stuurbericht 125 gevraagde verschil met de SEC-balans van 41.677 en bovengrens 58.…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `9428d7dab8d4`, spec `5f68df3346ef`, bevindingen: 2
  - hoog: De nieuwe voorwaarde met een afzonderlijke restpost verklaart een extensie nog steeds volledig financieel en slaat zelfs haar eigen rekenrelaties over, waardoor een gereproduceerde leveranciers- en bankfinancieringspost van 100 met aantoonbaar 60 handelsschulden en 40 leningen naast 30 overige fina…
  - hoog: Elke negatief gewogen extensie naast brutorente in een rentesaldo telt automatisch als rente, waardoor een onderneming die daar bijvoorbeeld een eenmalig verlies van 30 op vervroegde schuldaflossing naast 70 rente verwerkt bij 95 bedrijfsresultaat in de gereproduceerde proef 0,95 keer dekking en ee…
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `c84013b41c66`, spec `5f68df3346ef`, bevindingen: 2
  - hoog: Een overeenkomst tussen twee oude verslagen volstaat om hun verankering zonder aansluitende vergelijkingsjaren door te trekken naar alle latere verslagen, waardoor bij Iberdrola 2025 de 11.931 miljoen als zeker en 6.861 miljoen als uitgesloten gelden op basis van de verankering van 2020 ondanks de …
  - hoog: De nieuwe bedragvergelijking accepteert ook een toevallig gelijk bedrag binnen hetzelfde verslag en negeert het rekengewicht, waardoor een onderneming met afgerond 5 miljoen rentebaten onder een eigen begrip naast 5 miljoen standaardleaserente en 70 miljoen brutorente bij 77 miljoen resultaat in de…
  - Tegelijk met de controles (item #13491): controles green in 64 s, review in 103 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `320e301560d0`, spec `04f6426bb4df`, bevindingen: 2
  - hoog: Een eigen subtotaal met CurrentFinancialLiabilities als breder anker en ShorttermBorrowings als smaller anker wordt geheel zeker verklaard, zelfs wanneer de eigen rekenrelaties 40 leningen en 60 overige financiële verplichtingen bewijzen, waardoor een onderneming die beide samen presenteert bij 80 …
  - middel: Bij een Amerikaanse onderneming die een operationele lease van 30 expliciet in 100 overige verplichtingen plaatst en daarin ook 5 opgelopen rente afzonderlijk rapporteert, beschouwt de berekening die rente al als bewijs dat de lease is meegeteld, waardoor de gereproduceerde proef met 60 leningen en…
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `11e11a244f99`, spec `04f6426bb4df`, bevindingen: 1
  - hoog: De gewijzigde classificatie laat een eigen schuldpost bij een onbekend standaardonderdeel uiteen vallen in delen waarvan 'verdeel' het rekengewicht negeert, waardoor bij een gesaldeerde bankpositie van 100 kortlopende leningen minus 40 verrekenbare financiële activa de gereproduceerde berekening 10…
  - Tegelijk met de controles (item #13511): controles green in 54 s, review in 103 s
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `93f5c1d63d67`, spec `04f6426bb4df`, bevindingen: 1
  - middel: De reparatie behandelt een onbekend subtotaal met een aftrekpost volledig als onzeker, waardoor bij dezelfde gesaldeerde bankpositie van 100 miljoen leningen minus 40 miljoen verrekenbare activa de gereproduceerde berekening met 50 miljoen kas zowel kort als totaal uitsluitend de bovengrens van 60 …
  - Tegelijk met de controles (item #13520): controles green in 54 s, review in 82 s

### Acceptatieproeven

- Versie `c1af2aaa43f9`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-25 18:05:02: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
