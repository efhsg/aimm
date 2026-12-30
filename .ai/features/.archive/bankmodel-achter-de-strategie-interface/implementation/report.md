# Bouwverslag: het bankmodel achter de strategie-interface

Startversie `d60d4a2`, 30 december 2026.

## Resultaat

Elke bank geeft dezelfde jaarcijfers, kostenratio, herkomst en redenen als de startversie. Een bank met een andere
presentatie vraagt een nieuw bestand in `backend/aimm/normalisatie/banken/strategieen/` en een plek in de volgorde.

| Onderdeel | Taak |
|---|---|
| `banken/__init__.py` (was `banken.py`) | Bepaalt de inkomsten, kiest de eerste passende kostenstrategie, rekent en legt de herkomst vast |
| `strategieen/gerapporteerd.py` | Het kostentotaal staat er rechtstreeks |
| `strategieen/lasten_met_kredietlast.py` | Het lastentotaal bevat de kredietlast: totaal min die post |
| `strategieen/beheer_en_afschrijving.py` | Geen totaal: beheerskosten plus afschrijvingen |
| `banken/rekenrelaties.py` | Begrippen en rekenrelaties die het model en de strategieën delen |

Elke strategie krijgt `(staat, ankers)` en geeft de termen van de bedrijfskosten, of niets. Het model kiest een strategie
alleen als elke rekenstaat van de publicatie dezelfde termen geeft. Is een passend totaal aangewezen maar het bedrag
niet leesbaar, dan blijven de kosten open en volgt geen afleiding, zoals in de startversie. De naam
`kosten_volgens_verankering` in de herkomst is gebleven.

De map staat bij `verplicht` in `regels.toml`. Het voorbeeld `schoon` heeft dezelfde opbouw gekregen.

## Per bank

| Bank | Inkomstentotaal | Kostenstrategie | Jaren met bedrijfskosten |
|---|---|---|---|
| ING | `Revenue` | `lasten_met_kredietlast` | 2020, 2021, 2023–2025 |
| ABN AMRO | `RevenueAndOperatingIncome` | `gerapporteerd` | 2020–2025 |
| Nordea | `RevenueAndOperatingIncome` | `gerapporteerd` | 2023–2025 |
| Santander | `GrossProfit` | `beheer_en_afschrijving` | 2018–2025 |
| Bank of America | SEC-koppeltabel | SEC-koppeltabel | 2007–2025 |

In de overige jaren van ING (2019, 2022) en Nordea (2019–2022) zijn inkomsten en kosten open, net als in de startversie.

## Bewijs

| Stap | Uitkomst |
|---|---|
| 1. Vergelijking `loop-65` met `d60d4a2` | `alles gelijk`: 20 van 20 leveringen, 140 van 140 onderdelen, met ING, ABN AMRO, Nordea, Santander en Bank of America. Twee eerdere pogingen brak de machine af door geheugengebrek, omdat er meer proeven tegelijk liepen. Deze liep alleen. |
| 2. Bank of America, zelfde prijsgegevens uit de app (koers van 28 december), elke versie eigen normalisatie | Jaarcijfers, analyse en Prijs gelijk. Het cijferpakket van Verdienkracht en Prijs is over 5 jaar (438 cijfers) en 10 jaar (503 cijfers) letterlijk gelijk. |
| 3. Eén strategie uit de volgorde | Zonder `gerapporteerd` vervallen de kosten van ABN AMRO en Nordea, zonder `lasten_met_kredietlast` die van ING, zonder `beheer_en_afschrijving` die van Santander. Inkomsten en hun bronposten, de overige jaren en de andere banken blijven gelijk. |
| 4. Omgekeerde volgorde | `alles gelijk` voor dezelfde 20 leveringen |
| 5. Architectuurcontrole | Project en `schoon`: geen schendingen. Met één strategie in de map: A2, "1 strategiemodules". |

Bij stap 3 geldt de bestaande reden: ING, ABN AMRO en Nordea melden dat de kosten onzeker zijn, met het jaarverslag erbij.
Santander meldt bij de jaarcijfers geen reden: de publicatie bevat geen standaardpost voor het kostentotaal, en
`jaarreeks` bewaart een reden alleen bij een gemelde post. Analyse noemt dan dat de bedrijfskosten ontbreken. Die code
is niet gewijzigd.

Vier banken bewijzen niet dat de voorwaarden zelf gelijk bleven. Daarom zijn op hun echte rekenstaten willekeurig
gewichten, posten, ankers en bedragen gewijzigd en is de uitkomst van oude en nieuwe code vergeleken: 7.469 gevallen,
geen verschil, ook niet met omgekeerde volgorde. In 1.440 daarvan bleef geen rekenstaat over; die tellen nauwelijks mee.

**Waarom de volgorde niet uitmaakt.** De voorwaarden sluiten elkaar uit. Het rechtstreekse totaal mag geen kredietlast
bevatten, `lasten_met_kredietlast` eist er precies één. `beheer_en_afschrijving` verwerpt elke staat waarin het
kostentotaal voorkomt.

## Grenzen

- De proeven bij stap 3 vergeleken de jaarcijfers van de vier Europese banken, in één proces met een aangepaste volgorde.
- De link naar `banken.py` in de bronproef wijst naar het oude pad. De bouwer wijzigt dat invoerbestand niet.
- Er is geen test toegevoegd. De bestaande `test_esef.py` slaagt (20 tests).

<!-- promptmanager-loop-run-trace run=917 -->
## Runspoor AIMM #322

Dit runspoor vat het opgeslagen bewijs van AIMM #322 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #322
- Keten: `Implementation`
- Branch: `delivery/run-917-bankmodel-achter-de-strategie-interface` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6c8d028b3cbb`, spec `e90f9abbde4a`

### Release

- Automatisch geaccepteerd op 2026-12-30 04:38:50 na een positieve acceptatieproef (item #15845) en het oordeel van de Supervisor (item #15875).
- Releasecommit: `fade96da08f3`
- Mergecommit: `baca30df2fc9`
- Gedeployde commit: `baca30df2fc9`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `690862006024`, spec `8cf3bdd80abb`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `690862006024`, spec `8cf3bdd80abb`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `690862006024`, spec `8cf3bdd80abb`
- Eerdere controlerondes: 1

### Hoofdbranch

- Hoofdbranch `240dfa203771` samengevoegd vóór de review: merge `877ed4460cdf`
- Controles op het samengevoegde resultaat (item #15823): uitkomst green
- Hoofdbranch `5ef7236e2a28` samengevoegd na de acceptatie: merge `fade96da08f3`
- Controles op het samengevoegde resultaat (item #15879): uitkomst green; deze controles gaven de geaccepteerde release vrij

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `690862006024`, spec `8cf3bdd80abb`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15823): controles green in 538 s, review in 500 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `6c8d028b3cbb`, spec `e90f9abbde4a`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `ac3b723d2775`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-30 03:12:22: beschermde paden geaccepteerd: `scripts/architectuur/regels.toml`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken.py`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken/__init__.py`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken/strategieen/__init__.py`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken/strategieen/functie.py`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/banken/strategieen/kostensoort.py`

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
