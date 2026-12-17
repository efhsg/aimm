<!-- promptmanager-loop-run-trace run=609 -->
## Runspoor AIMM #14

Dit runspoor vat het opgeslagen bewijs van AIMM #14 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #14
- Keten: `Implementation`
- Branch: `delivery/run-609-03d-verdienkracht-xbrl` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c0913220662b`, spec `d7b230e10b32`

### Release

- Releasecommit: `1ca30592dce7`
- Mergecommit: `294bcf00bbf6`
- Gedeployde commit: `294bcf00bbf6`
- Back-upverwijzing: `artifacts/backup-20261217T032537Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c0913220662b`, spec `d7b230e10b32`
- Eerdere controlerondes: 2

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `c4ab76a9ffc4`, spec `d7b230e10b32`, bevindingen: 6
  - hoog: De omzetselectie accepteert een standaardomzet ondanks expliciete aanwijzingen voor inbegrepen accijnzen zodra kostprijs en brutowinst aansluiten of de controle ontbreekt, waardoor bij bijvoorbeeld 23.279 miljoen omzet inclusief accijnzen en 9.899 miljoen bedrijfsresultaat een onterecht berekenbare…
  - hoog: De vaste verschuiving van drie dagen voegt opeenvolgende boekjaren samen wanneer een 53-wekenjaar op 4 januari 2025 eindigt en het volgende op 3 januari 2026, waardoor in de geïsoleerde proef het eerste resultaat verdween en de belegger ten onrechte een ontbrekend tussenjaar ziet.
  - hoog: Twee aandelen met dezelfde bevestigde LEI krijgen verschillende ondernemingssleutels zodra slechts één EODHD-identificatie een CIK bevat, wat in de geïsoleerde proef twee afzonderlijke sleutels voor dezelfde ESEF-bron opleverde en daarmee de gedeelde jaarreeks van 03a en de architectuureis van één …
  - hoog: Elk SEC-jaarfeit kan de nieuwste publicatie bepalen voordat de eenheid en de relevantie voor de geconsolideerde jaarrekening zijn gecontroleerd, waardoor in de geïsoleerde proef een latere toelichting met alleen aantallen aandelen de volledige eerder gerapporteerde omzet en het bedrijfsresultaat vo…
  - middel: Bij een ontbrekende ESEF-publicatiedatum bepaalt de registratiedatum zonder verdere controle de volgorde, zodat een later geïmporteerd oorspronkelijk verslag een daadwerkelijk nieuwere publicatie met herziene vergelijkingscijfers kan verdringen.
  - middel: De aanwezigheid van een algemeen IFRS-bedrag voor andere belastingen dan winstbelasting blokkeert ook een passende standaardomzet wanneer die belasting bijvoorbeeld onroerendezaakbelasting betreft, waardoor de belegger zonder aanwijzing voor accijnzen een bruikbare marge en omzet verliest.
  - Tegelijk met de controles (item #10291): controles green in 18 s, review in 93 s

### Acceptatieproeven

- Versie `3b579ed343c9`: AFKEUREN
- Versie `1ca30592dce7`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-17 04:25:31: release geaccepteerd, archiveren gekozen
