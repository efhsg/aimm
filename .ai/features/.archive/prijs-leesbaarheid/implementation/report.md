# Prijs — elk feit één keer, in gewone taal: verslag

## Resultaat

- **Verwaterde winst per aandeel** heet zo in de tegel, in beide tabellen en in de legenda van "Is deze prijs hoog voor dit
  bedrijf?". De koppeltabellen kiezen alleen verwaterde begrippen, of het Amerikaanse begrip dat gewoon en verwaterd samen meldt.
- **Beurswaarde** noemt rechtsboven "koers van 22 december 2026". Eén statusregel gaat over het aantal: "Aantal zonder peildatum;
  wijkt 0,9% af van het kwartaalcijfer per 30 september 2026", of bij SEC "Aantal per 30 september 2026".
  De zin over latere inkoop, intrekking of uitgifte staat onder **Herkomst** van het aantal.
- **Herkomst** toont 3,00 USD, 1 januari t/m 31 december 2025 en 18 maart 2026. Een bedrag houdt alle decimalen uit de bron.
- **Koersgrafiek** noemt de valuta één keer, boven de as.

Alleen `frontend/app` en het [ontwerp](../../../../../docs/ontwerp/design.md) zijn gewijzigd. De notatie staat in
`verdienkracht/notatie.ts` (`dagen`, `gemeld`), de tekst in `prijs.tsx`, `prijshistorie.tsx` en `koersgrafiek.tsx`.

## Bewijs

Schermtekst vóór en na, met alle **Bekijk bedragen** en **Herkomst** open, op 1280 en 375 px. Zelfde testomgeving en
opgeslagen gegevens, met koersen tot en met 22 december 2026.

| Aandeel | Getallen en datums na de wijziging | Bijzonderheid |
|---|---|---|
| Shell Amsterdam | Erbij: 0,9% en de koersdag in de tegel | Koers / winst gebruikt 21 december, Beurswaarde 22 december |
| Ahold Delhaize | Gelijk | De reden waarom de beurswaarde ontbreekt is gelijk |
| Netflix | Erbij: de koersdag in de tegel | Aantal per 30 september 2026 staat apart |
| Nike | Gelijk | Extra controle: 2.1 in de bron wordt 2,10 USD, boekjaar over twee kalenderjaren |

- De tegel koers / winst heeft bij alle vier dezelfde tekst.
- Een datum als 2025-12-31 staat alleen nog in publicatienummers en bestandsnamen; een decimale punt alleen in het citaat met "€0.07".
- De as noemt EUR bij Shell en Ahold Delhaize, USD bij Netflix en Nike.
- Op 375 px loopt geen tegel en ook de pagina niet over.
- De TypeScript-controle slaagt.

**Herhalen:** `sh scripts/klaarzetten.sh SHEL.LSE AD.AS NKE.US`, zet Shell via **Beursnotering wijzigen** op Amsterdam, voeg Netflix
toe via **Zoeken** en open **Prijs**.

## Grenzen

- Een aantal dat gelijk is aan het kwartaalcijfer ("gelijk aan") of minder dan 0,05% afwijkt ("minder dan 0,1%"), kwam in deze
  aandelen niet voor. Die twee teksten zijn niet op het scherm gezien.
- Er is geen automatische test toegevoegd: het gaat om zichtbare tekst, die de proef van de eigenaar dekt.

<!-- promptmanager-loop-run-trace run=718 -->
## Runspoor AIMM #123

Dit runspoor vat het opgeslagen bewijs van AIMM #123 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #123
- Keten: `Implementation`
- Branch: `delivery/run-718-prijs-leesbaarheid` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `a0b514f4165d`, spec `805c668aeee3`

### Release

- Releasecommit: `49dd3f691396`
- Mergecommit: `00987fabfbaa`
- Gedeployde commit: `00987fabfbaa`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a0b514f4165d`, spec `805c668aeee3`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a0b514f4165d`, spec `805c668aeee3`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a0b514f4165d`, spec `805c668aeee3`
- Eerdere controlerondes: 0

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `a0b514f4165d`, spec `805c668aeee3`, bevindingen: 1
  - laag: Een publicatie die verwaterde winst met drie decimalen als 1.230 USD rapporteert, krijgt onder Herkomst 1,23 USD doordat gemeld alleen het maximumaantal decimalen instelt, waardoor de belegger de gerapporteerde precisie niet meer kan controleren zoals de spec verlangt.
  - Tegelijk met de controles (item #12410): controles green in 64 s, review in 42 s

### Acceptatieproeven

- Versie `49dd3f691396`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-23 01:35:56: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
