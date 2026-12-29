# Mijn aandelen: pijltjestoetsen

## Resultaat

↓ en ↑ verplaatsen de markering, Enter opent het gemarkeerde aandeel, ook zonder zoekterm, en Esc wist
zoekterm en markering. Alleen Rapportage is gewijzigd.

## Keuzes

- `useOverzicht` in `frontend/app/overzicht.ts` beslist als enige welk aandeel gemarkeerd is. Het onthoudt het aandeel dat
  met de pijltjes is gekozen, samen met de term, keuze, weergave en sortering van dat moment. Wijzigt daar iets, opent
  de belegger een aandeel of verdwijnt de rij, dan vervalt de keuze en komt zij niet terug. Met een term geldt dan de
  bovenste treffer.
- De volgorde is die van de blokken op het scherm. Koppen zitten daar niet in.
- `frontend/app/aandelenlijst.tsx` vertaalt de toetsen en schuift de pagina zodra het gekozen aandeel of zijn plaats wijzigt,
  dus ook als een verversing het verplaatst. Het schuiven is direct, zodat het snelle toetsen bijhoudt.
- Met Shift, Ctrl, Alt of ⌘ houdt een pijltje zijn gewone werking.
- `docs/ontwerp/design.md` beschrijft het nieuwe gedrag.

## Bewijs

Browserproef met Chromium in de testomgeving van de worktree, 29 december 2026. Twaalf aandelen als in de spec. Acht
komen uit de broncache; Micron, Netflix, Sligro en Walt Disney staan niet in `loop-65` en waren tijdelijke rijen zonder
jaarcijfers. De sectoren, en de naamswijziging en het verdwijnen bij een verversing, zijn in de browser nagebootst.

| Stap | Uitkomst |
|---|---|
| 1 | Zonder markering; ↓ buiten het veld schuift de pagina; `/` en 3× ↓: Bank of America, hint “Enter”; Enter opent het |
| 2, 10 | “al”: Alphabet, TotalEnergies, Walt Disney (blijft staan), ↑ TotalEnergies; ← en → bewegen alleen de cursor. Het veld meldt “Enter opent TotalEnergies SE.” |
| 3 | “alp”: Alphabet; Esc: twaalf aandelen, geen markering. Esc zonder term wist de markering |
| 4 | Na openen en terug: “al” met Alphabet gemarkeerd; ↓ zonder focus: TotalEnergies |
| 5 | Per sector, 6× ↓: Ahold Delhaize, bovenaan de tweede kolom |
| 6 | Op rendement loopt de markering van Ahold Delhaize naar Bank of America, over de kop “Andere maat” heen |
| 7 | 1280 × 500: na elke ↓ en ↑ helemaal in beeld |
| 8 | Bij een open ⋮ blijft de markering staan; een andere keuze in de keuzelijst wist haar |
| 9 | 375 × 812: geen markering en geen hint bij openen; met toetsenbord blijft elk aandeel in beeld |
| Verversing | De markering volgt het verplaatste aandeel, dat in beeld schuift; na verdwijnen is zij weg, ook als het aandeel terugkomt |

## Grenzen

- Stap 6: Bank of America stond in de proef niet onderaan, omdat de vier tijdelijke aandelen zonder rendement eronder staan.
- Stap 5: Enter is in Per sector niet apart ingedrukt; het is dezelfde afhandeling als in stap 1 en 4.
- Stap 9: het scherm is niet beeld voor beeld met de vorige versie vergeleken. Er is geen CSS gewijzigd.
- Op 1000 px breed valt het einde van “Zoek op naam of ticker” achter de hint “Enter” zolang het veld leeg is. Op 1280 px past het.
- De acht klaargezette aandelen staan nog in de testdatabase; de vier tijdelijke zijn verwijderd.
