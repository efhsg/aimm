<!-- promptmanager-loop-run-trace run=616 -->
## Runspoor AIMM #21

Dit runspoor vat het opgeslagen bewijs van AIMM #21 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #21
- Keten: `Implementation`
- Branch: `delivery/run-616-03b-europese-banken-esef` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `78e0237315d6`, spec `3a062f68cf12`

### Release

- Releasecommit: `70016771108e`
- Mergecommit: `99b1c1fad8e7`
- Gedeployde commit: `99b1c1fad8e7`
- Back-upverwijzing: `artifacts/backup-20261217T140030Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `78e0237315d6`, spec `3a062f68cf12`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `1d2ecff87772`, spec `3a062f68cf12`, bevindingen: 4
  - hoog: Een gecontroleerde proef bevestigt dat \_passend zowel een inkomstenpost met afzonderlijk geboekte handelsbaten buiten het totaal als bedrijfskosten inclusief ifrs-full:FinanceCosts accepteert, waardoor de belegger een te hoge kostenratio kan zien ondanks de financiële definities.
  - hoog: Een gecontroleerde proef met één ongedateerde oude publicatie laat zien dat de selectie voor 2024 het jaarverslag van februari 2026 verkiest boven een expliciet gedateerde herziening van maart 2026, waardoor achterhaalde bedragen en een vervallen ratio zichtbaar kunnen blijven.
  - hoog: Ophalen en normaliseren bepalen beide zelfstandig de vijfjaarsgrens met verschillende ankers, in strijd met de ene eigenaar per inhoudelijke beslissing uit CLAUDE.md, waardoor een recent registeritem zonder bruikbare jaarperiode een nog benodigde oudere publicatie al vóór normalisatie kan uitsluite…
  - middel: De koppeling maakt elk beschikbaar rapportpakket ook voor reguliere ondernemingen verplicht terwijl hun normalisatie uitsluitend de JSON-feiten gebruikt, waardoor een onbereikbaar ZIP-bestand een voorheen werkende verversing van hun verdienkracht blokkeert.
  - Tegelijk met de controles (item #10386): controles green in 17 s, review in 53 s

### Acceptatieproeven

- Versie `70016771108e`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-17 14:50:29: release geaccepteerd, archiveren gekozen
