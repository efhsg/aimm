# Verslag: koers / winst in het vlak

## Resultaat

Elk vlak, in Per sector en in de telefoonweergave, toont op de tweede regel koers / winst met het boekjaar, zoals “GOOGL · 27,1 × winst 2025”.
De kale koers staat alleen nog achter ⋮ en op Prijs. “Filter en sorteer” biedt koers / winst in beide richtingen aan en de voetregel legt haar overal uit.
De wijziging ligt alleen in Rapportage; [design.md](../../../../../docs/ontwerp/design.md) is bijgewerkt.

## Keuzes

- **Zelfde velden als de lijst.** Het vlak leest `stand.prijs` en dezelfde statusfunctie als de lijst ([aandelenstand.tsx](../../../../../frontend/app/aandelenstand.tsx)).
  Alleen “bezig met bijwerken” is in het vlak korter: “bijwerken…”.
- **Vaste breedte voor getal en status.** Die is 8,5em, de ruimte van “27,1 × winst 2025”. Zo bepalen alleen het vlak, de ticker en de boekjaren of die
  boekjaren ernaast passen, en niet wat het bijwerken oplevert. De oude ruimte voor een eerste koers (`eersteKoers`) is vervallen.
- **Getallen vanaf 100** zijn breder dan die ruimte. Hun letters staan iets dichter op elkaar, zodat er wit voor de boekjaren blijft.
- **Leesfout.** “Koers laden…” en “Koers niet geladen” blijven. Is alleen de uitkomst van Prijs onleesbaar, dan staat er “Koers / winst niet te lezen”,
  want de koers zelf kan dan wel bekend zijn. Die foutmelding mag volgens de spec de hoogte veranderen.

## Bewijs

Eigen testomgeving op 28 december 2026, Chromium, met acht van de twaalf aandelen uit de broncache en echte koersopvragen bij EODHD.
Shell is hier de notering in Londen.

| Proef | Uitkomst |
|---|---|
| 375 × 812, op naam | Alphabet 84 px, Genuine Parts 85 px. Alleen bij Bank of America staan de boekjaren op een eigen regel. Document 375 px breed |
| Alle koersen aan de beurt | Per blok “bijwerken…” en daarna vanzelf het getal, in 36 seconden; geen blok wisselt daarbij van hoogte. Gemeten met een vaste breedte van 9em; de proeven met nagebootste antwoorden herhalen de overgang met 8,5em |
| Lijst op 1280 × 800 | Dezelfde getallen en boekjaren als op de telefoon, ook TotalEnergies 14,6 over 2025. Elke rij 44 px |
| Sorteren op 375 px | Laag naar hoog van Bank of America 12,5 tot Genuine Parts 254,3, Ahold Delhaize vóór TotalEnergies; beide richtingen staan er na herladen nog. De regel zegt “op koers / winst” |
| Per sector op 1280 × 800 | Dezelfde tweede regel, elk vlak 64 of 65 px, boekjaren overal ernaast |
| Achter ⋮ bij Alphabet | “Slotkoers 292,91 USD van 24 december 2026” |

Met nagebootste antwoorden van de server op de standen en koersen, bij GOOGL met 2021–2025:

| Proef | Uitkomst |
|---|---|
| Van “bijwerken…” naar “niet zinvol”, “staat niet vast” en “nog geen koers” op 375 px | 84 px vóór en na de overgang, boekjaren naast de status. Direct na het openen gaf Chromium soms even 83 px, ook zonder andere tekst |
| 8,5 · 27,1 · 99,9 · 100,1 · 254,3 · 1.254,3 · 12.345,6 en de vier statussen, op elke breedte van 320 tot en met 420 px | Overal dezelfde hoogte als bij 27,1; minstens 4,8 px wit voor de boekjaren |
| Geen koers, wordt aangevuld en niet zinvol naast vijf getallen | De drie statussen staan in beide richtingen onderaan; achter ⋮ staat bij elk de reden |

De productiebouw met typecontrole slaagt. Er is geen test bijgekomen: dit gedrag is op het scherm te zien.

## Grenzen

- Micron, Netflix, Sligro en Walt Disney zijn hier niet bekeken. De standaardlijst van de testomgeving bevat ze niet. De vergelijking van Netflix uit
  proef 2 en de eigen regel bij Sligro uit proef 1 zijn dus niet nagelopen.
- Bij het openen, vóór de standen zijn gelezen, kan een blok nog van hoogte wisselen: dan is niet bekend welke boekjaren er komen. Bij Alphabet past
  “Beslissing laden…” op 375 px niet naast “Koers laden…”. Die teksten zijn ongewijzigd.

<!-- promptmanager-loop-run-trace run=874 -->
## Runspoor AIMM #279

Dit runspoor vat het opgeslagen bewijs van AIMM #279 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #279
- Keten: `Implementation`
- Branch: `delivery/run-874-mijn-aandelen-koers-winst-in-het-vlak` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `121197d00cef`, spec `f691e0cc93af`

### Release

- Automatisch geaccepteerd op 2026-12-28 21:49:14 na een positieve acceptatieproef (item #14938) en het oordeel van de Supervisor (item #14939).
- Releasecommit: `d33c30e568c0`
- Mergecommit: `406e28b1a9e2`
- Gedeployde commit: `406e28b1a9e2`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `121197d00cef`, spec `f691e0cc93af`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `121197d00cef`, spec `f691e0cc93af`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `121197d00cef`, spec `f691e0cc93af`
- Eerdere controlerondes: 0

### Hoofdbranch

- Hoofdbranch `2c6b88d6fb1d` samengevoegd vóór de review: merge `e7e0344ba21c`
- Controles op het samengevoegde resultaat (item #14926): uitkomst green
- Hoofdbranch `67a83c563808` samengevoegd na de acceptatie: merge `feac138f7bbb`
- Controles op het samengevoegde resultaat (item #14941): uitkomst green; deze controles gaven de geaccepteerde release vrij
- Hoofdbranch `26517ca3255e` samengevoegd na de acceptatie: merge `d33c30e568c0`
- Controles op het samengevoegde resultaat (item #14945): overgenomen van item #14941, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `121197d00cef`, spec `f691e0cc93af`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14926): controles green in 260 s, review in 48 s

### Acceptatieproeven

- Versie `e7e0344ba21c`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
