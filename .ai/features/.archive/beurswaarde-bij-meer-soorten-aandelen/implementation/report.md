<!-- promptmanager-loop-run-trace run=945 -->
## Runspoor AIMM #350

Dit runspoor vat het opgeslagen bewijs van AIMM #350 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #350
- Keten: `Implementation`
- Branch: `delivery/run-945-beurswaarde-bij-meer-soorten-aandelen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c698f00c13ae`, spec `d0b033d65bab`

### Release

- Automatisch geaccepteerd op 2026-12-31 13:05:26 na een positieve acceptatieproef (item #16446) en het oordeel van de Supervisor (item #16447).
- Releasecommit: `6b615ba09c6f`
- Mergecommit: `470115d7fdcd`
- Gedeployde commit: `470115d7fdcd`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c698f00c13ae`, spec `d0b033d65bab`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c698f00c13ae`, spec `d0b033d65bab`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c698f00c13ae`, spec `d0b033d65bab`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `4d2e9a4a751c`, spec `d0b033d65bab`, bevindingen: 2
  - hoog: Bij Nike wordt hetzelfde verwaterde aantal van 1.481 miljoen uit dossier 0000320187-26-000088 tweemaal genormaliseerd, eenmaal uit de instantie en eenmaal uit Companyfacts met andere selectie- en conflictregels, waardoor de beurswaardecontrole en de gemiddelde winst uiteen kunnen lopen en de archit…
  - hoog: Normalisatie leest preferente aandelen uitsluitend uit Companyfacts, waardoor een nagebootst Nike-10-K met 20 miljoen uitstaande preferente aandelen per serie dezelfde beurswaarde van 48,2 miljard USD krijgt zonder vermelding in Herkomst of voorbehoud bij kasrendement en vereiste groei, terwijl dez…
  - Tegelijk met de controles (item #16432): controles green in 159 s, review in 121 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `c698f00c13ae`, spec `d0b033d65bab`, bevindingen: 1
  - middel: Bij twee tegenstrijdige opgaven voor dezelfde preferente serie kiest Normalisatie het hoogste aantal, waardoor een nagebootste schaalfout bij de echte Series 1 van Bank of America (3.275 tegenover 3.275.000 aandelen) in Herkomst een duizendmaal zo groot aantal kan tonen en de belegger de mogelijke …
  - Tegelijk met de controles (item #16439): controles green in 147 s, review in 111 s

### Acceptatieproeven

- Versie `6b615ba09c6f`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
