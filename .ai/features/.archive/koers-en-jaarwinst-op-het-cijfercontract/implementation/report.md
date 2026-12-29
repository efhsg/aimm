<!-- promptmanager-loop-run-trace run=905 -->
## Runspoor AIMM #310

Dit runspoor vat het opgeslagen bewijs van AIMM #310 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #310
- Keten: `Implementation`
- Branch: `delivery/run-905-koers-en-jaarwinst-op-het-cijfercontract` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `8cc543c7bc39`, spec `8f9495681992`

### Release

- Automatisch geaccepteerd op 2026-12-30 00:13:26 na een positieve acceptatieproef (item #15663) en het oordeel van de Supervisor (item #15665).
- Releasecommit: `0081cef64921`
- Mergecommit: `dfee86fe321b`
- Gedeployde commit: `dfee86fe321b`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-29 23:39:26: PromptManager accepteerde de release: Updating the branch with main gives a merge conflict in frontend/app/dialoog/onderbouwing.tsx. Merge main into the worktree and resolve it.

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8cc543c7bc39`, spec `8f9495681992`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8cc543c7bc39`, spec `8f9495681992`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8cc543c7bc39`, spec `8f9495681992`
- Eerdere controlerondes: 3

### Hoofdbranch

- Hoofdbranch `a2416b86feab` samengevoegd vóór de review: merge `350728ef52e6`
- Controles op het samengevoegde resultaat (item #15585): uitkomst green
- Hoofdbranch `e7f9149815e3` samengevoegd vóór de review: merge `8f4c050030bf`
- Controles op het samengevoegde resultaat (item #15623): uitkomst green
- Conflict met hoofdbranch `730b973d2992` vóór de review in `frontend/app/dialoog/onderbouwing.tsx`

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `0274b855ed84`, spec `8f9495681992`, bevindingen: 4
  - hoog: Bij Ahold Delhaize eind 2025 krijgt de kaart als herkenningswaarde ‘18,29 op winst 2024 · 13,83 op winst 2025’, terwijl het gesprek door splitsing op de eerste middelpunt alleen ‘18,29 op winst 2024’ vergelijkt, waardoor aanwijzen en terugzoeken mislukken en de belegger ten onrechte leest dat het v…
  - hoog: Bij de ISIN-wissel van Shell bepaalt Analyse met een eigen reguliere expressie op het oorspronkelijke citaat of elk oud aandeel een gewoon aandeel werd, terwijl de jaarverslaglezer van Normalisatie diezelfde zin al uitlegt. Dit verplaatst de broninterpretatie naar de verkeerde module volgens CLAUDE…
  - middel: De nieuwe cijfers voor beide koers-winstverhoudingen bij een jaareinde krijgen het boekjaareinde als peildatum doordat '\_strook' de werkelijke koersdatum weglaat, terwijl Ahold Delhaizes boekjaar 2025 op zondag 28 december eindigde en de gebruikte slotkoers dus van een eerdere handelsdag kwam. Bewa…
  - middel: De jaareindecijfers dragen alleen een gedeelde formule en de dagelijkse koers-winstreeks mist herkomst, terwijl bij de omrekening van Shells winst de wisselkoers uitsluitend als afgeronde tekst in de stappen staat. Daardoor kan een lezer de gebruikte koers, winst en wisselkoers niet vanuit deze cij…
  - Tegelijk met de controles (item #15585): controles green in 327 s, review in 96 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `fa842b9dcb7d`, spec `8f9495681992`, bevindingen: 3
  - hoog: De twee bedragen delen één verwijzing en de controle toetst het jaar aan het jaareinde, waardoor een nagebootst specialistantwoord met Aholds echte cijfers ‘Koers / winst eind boekjaar 2025 was 13,83 op winst 2024’ ten onrechte wordt bevestigd terwijl op die winst 18,29 geldt, wat het aandeel aanzi…
  - middel: Bij Shell verwijst de dagelijkse formule uitsluitend naar de slotkoers in EUR en de winst in USD, hoewel de berekening ook de dagwisselkoers gebruikt, zoals 1,17674 USD per EUR op 29 december 2025. De nieuwe bronvermelding identificeert de levering maar maakt de formule met haar invoer nog niet nar…
  - middel: Als bij de versieovergang Shells bronlevering onleesbaar is, behoudt de applicatie de eerder opgeslagen jaarcijfers en probeert zij Prijs opnieuw te berekenen, maar de oude omruilverklaring mist het nu verplicht uitgelezen veld 'nieuwe\_soort', waardoor de berekening met een KeyError afbreekt en de …
  - Tegelijk met de controles (item #15623): controles green in 325 s, review in 80 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `ec5a8dc99835`, spec `8f9495681992`, bevindingen: 1
  - laag: Bij een onderneming die haar verslagvaluta van EUR naar USD wijzigt terwijl de notering in EUR blijft, krijgt de hele dagelijkse reeks de formule met wisselkoers, hoewel de nagebootste eerste koers-winstverhouding van 15 rechtstreeks uit 30 EUR gedeeld door 2 EUR volgt en voor die dag geen wisselko…
  - Tegelijk met de controles (item #15631): controles green in 330 s, review in 87 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `8cc543c7bc39`, spec `8f9495681992`, bevindingen: 1
  - laag: Bij een onderneming die haar verslagvaluta van EUR naar USD wijzigt met behoud van haar EUR-notering, vermeldt Analyse voor de hele dagelijkse reeks een wisselkoers, terwijl de nagebootste eerste verhouding van 15 rechtstreeks uit 30 EUR gedeeld door 2 EUR volgt en alleen de latere verhouding van 1…
  - Tegelijk met de controles (item #15653): controles green in 405 s, review in 63 s

### Acceptatieproeven

- Versie `ea1b3f379c79`: AKKOORD
- Versie `0081cef64921`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
