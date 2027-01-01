# Bouwverslag: de grootste verandering van de operationele marge

## Resultaat

De tegel **Operationele marge** noemt onder de vergelijking met het gemiddelde de twee opeenvolgende boekjaren
waartussen de marge het meest veranderde, met beide marges, de omzet en het bedrijfsresultaat. De regel volgt de
keuze voor 5 of 10 jaar en staat ook in **Vergelijk met…** en het cijferpakket, dat de dialoog meestuurt.

- Welke overgang telt: `_grootste_verandering` in [kerncijfers.py](../../../../../backend/aimm/analyse/kerncijfers.py).
- De zin: `_grootste_verandering` in [kerntegels.py](../../../../../backend/aimm/analyse/kerntegels.py), uit de omzet en het
  resultaat van de jaarrij waaruit de marge is berekend.
- De plaats: `metVerandering` in [kerncijfers.tsx](../../../../../frontend/app/verdienkracht/kerncijfers.tsx).
- `ANALYSEVERSIE` ging van 65 naar 66, zodat opgeslagen analyses zonder bronopvraag opnieuw worden berekend.
- design.md en het kwaliteitskader zijn aangevuld.

## Bewijs

**Alle leveringen.** De 42 leveringen uit `loop-65` en het register zijn eenmaal genormaliseerd en daarna met de
analyse van `cc36c32c` en met de nieuwe analyse doorgerekend, zonder netwerk. Zonder de nieuwe velden en het
versienummer zijn alle 42 analyses gelijk. Bij 28 leveringen staat de regel er, over 5 en over 10 jaar. Een aparte
berekening uit omzet en resultaat koos overal dezelfde overgang. Dit gaat over leveringen en niet over de 36
ondernemingen uit de spec: Shell heeft er bijvoorbeeld twee.

**Scherm.** In de testomgeving van de werkmap, met de leveringen uit de broncache (Adyen `9b6b01dd1ad5`):

| Punt | Uitkomst |
|---|---|
| 1 en 2 | Adyen, Apple (5 en 10 jaar) en Micron tonen alle bedragen uit de speltabel, Micron met −37,0% en −5.745 |
| 3 | LVMH toont "Marge 2024: Bedrijfsresultaat niet vast te stellen" en geen extra regel |
| 4 | Bij Adyen staat de regel eenmaal in het cijferpakket, bij de marge, en in de vergelijking met Apple |
| 5 | Adyen houdt 41,9%, gemiddeld 26,9% en "15,0 procentpunt boven het gemiddelde over 2021–2025" |
| 6 | Apple over 10 jaar op 375 pixels: de regel loopt door over meer regels, de pagina schuift niet zijwaarts |

Geen andere tegel heeft de regel. Sligro, met een ontbrekend 2020, houdt over 10 jaar 2022–2023 (1,7% naar 0,5%).

**Test.** `test_kerncijfers_rendementsbijdrage_en_vergelijkbare_kasstroom` bewaakt nu ook dat AIMM niet over een
ontbrekend jaar heen vergelijkt: zonder die grens zou 2020–2022 winnen. Deze test en de typecontrole slagen.
De volledige testsuite is hier niet gedraaid.

## Herstel R1-F1: gelijke verschillen

**Aanname die niet klopte:** twee exact gelijke margeverschillen blijven gelijk na de decimale deling. Die deling rondt
af op 28 cijfers, zodat een derde procentpunt twee verschillende waarden kreeg en niet de nieuwste overgang won.
De aanname besliste alleen in `_grootste_verandering` in `kerncijfers.py`. De tegel, de vergelijking en het
cijferpakket volgen die keuze. De functie vergelijkt nu de exacte breuken van bedrijfsresultaat en omzet.
De marge zelf, de zin en de behandeling van ontbrekende jaren zijn ongewijzigd.

| Nagebootste reeks, omzet en resultaat in miljoenen | Vóór | Na |
|---|---|---|
| 2023–2025: 300, 300, 200 en 31, 32, 22 (review) | 2023–2024 | 2024–2025 |
| 2023–2025: 300, 300, 300 en 32, 31, 30 (daling) | 2023–2024 | 2024–2025 |
| 2022, 2023, 2025: 300, 300, 200 en 31, 32, 22 (2024 ontbreekt) | 2022–2023 | 2022–2023 |

De analyse van `1b0a7d93` en de herstelde analyse zijn op alle 42 leveringen volledig gelijk, dus ook de schermproef
hierboven blijft gelden. Alle 26 tests in `test_verdienkracht.py` slagen; de test over het ontbrekende jaar kreeg
jaarbedragen, omdat de keuze daar nu op rust. Er is geen aparte test voor gelijke verschillen toegevoegd: dat geval
komt in de broncache niet voor.

## Grenzen

- Er is geen gesprek gestart. Dat de dialoog de regel toont, volgt uit de gedeelde tegel en de gedeelde
  `pakkettekst`.
- Twee jaren in verschillende valuta komen in de broncache niet als grootste overgang voor. De zin noemt dan bij elk
  bedrag de eigen valuta; dat is niet op echte gegevens bewezen.

<!-- promptmanager-loop-run-trace run=972 -->
## Runspoor AIMM #377

Dit runspoor vat het opgeslagen bewijs van AIMM #377 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #377
- Keten: `Implementation`
- Branch: `delivery/run-972-grootste-verandering-marge` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `b84fa4ab4143`, spec `9516aef996b5`

### Release

- Automatisch geaccepteerd op 2027-01-02 00:22:33 na een positieve acceptatieproef (item #17011) en het oordeel van de Supervisor (item #17012).
- Releasecommit: `fa082ab866aa`
- Mergecommit: `56664c4fb7a6`
- Gedeployde commit: `56664c4fb7a6`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b84fa4ab4143`, spec `9516aef996b5`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b84fa4ab4143`, spec `9516aef996b5`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b84fa4ab4143`, spec `9516aef996b5`
- Eerdere controlerondes: 1

### Hoofdbranch

- Hoofdbranch `4dcb6e87de15` samengevoegd vóór de review: merge `1b0a7d93e82d`
- Controles op het samengevoegde resultaat (item #16997): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `90ab96b248b8`, spec `9516aef996b5`, bevindingen: 1
  - laag: Bij een onderneming die bedragen in miljoenen rapporteert met over 2023–2025 omzet 300, 300 en 200 en bedrijfsresultaat 31, 32 en 22 kiest de nieuwe functie aantoonbaar 2023–2024 doordat de decimale deling beide exact gelijke stijgingen van een derde procentpunt verschillend afrondt, waardoor de be…
  - Tegelijk met de controles (item #16997): controles green in 167 s, review in 44 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `b84fa4ab4143`, spec `9516aef996b5`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #17004): controles green in 189 s, review in 33 s

### Acceptatieproeven

- Versie `fa082ab866aa`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
