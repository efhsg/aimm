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
- `frontend/app/aandelenlijst.tsx` vertaalt de toetsen en schuift de pagina zodra het gemarkeerde aandeel of zijn plaats
  wijzigt, dus ook na terugkeer en als een verversing het verplaatst. Het schuiven is direct, zodat het snelle toetsen
  bijhoudt. Wie zelf wegschuift, blijft waar hij is.
- Met een zoekterm bepaalt de markering de schuifstand na terugkeer en herladen, en zet de browser de oude niet terug.
  Zonder zoekterm doet de browser dat zoals voorheen.
- Met Shift, Ctrl, Alt of ⌘ houdt een pijltje zijn gewone werking.
- `docs/ontwerp/design.md` beschrijft het nieuwe gedrag.

## Herstel

**R1-F1.** De onjuiste aanname was dat alleen een met de pijltjes gekozen aandeel in beeld hoeft te komen. Zij besliste
op twee plaatsen: het schuiven volgde alleen die keuze, en de browser zette na terugkeer de oude schuifstand terug, ook
over de verschuiving van AIMM heen. Beide volgen nu de markering die er werkelijk staat. Dezelfde aanname gold bij
herladen en bij een andere weergave of sortering met een zoekterm.

**R1-F2.** De ruimte in het veld volgde de ingevulde term, terwijl “Enter” nu ook bij een leeg veld staat. Zij volgt nu
ook de markering. Op 1000 px past de voorbeeldtekst niet helemaal en wordt zij vóór de hint afgekapt.

Dezelfde proef vóór en na het herstel: “a”, 5× ↓, Enter en terug, met acht aandelen uit de broncache.

| Venster | Vóór: Alphabet, verschoven | Na: Alphabet, verschoven |
|---|---|---|
| 844 × 390 | −116 tot −33 px, 393 px | 277 tot 360 px, 0 px |
| 1000 × 390 | −14 tot 50 px, 202 px | 188 tot 252 px, 0 px |
| 1280 × 500 | 120 tot 164 px, 68 px | 188 tot 232 px, 0 px |

- Leeg veld met markering op 1000 px: de tekst liep 11 px onder “Enter” en houdt nu 13 px vrij. Op 1280 px is dat 33 px.
- Terug zonder zoekterm: geen markering, en dezelfde schuifstand als vóór het herstel (393, 202 en 0 px).
- Ook volledig in beeld: na herladen, na een klik op een rij met het aandeel ver omlaag geschoven, bij wisselen naar
  Per sector en na terugkeer daar. Enter is nu ook in Per sector ingedrukt.
- Verversing op 1000 × 390: een verplaatst aandeel schuift in beeld, en wie zelf wegschoof, blijft staan.

## Bewijs van de eerste bouw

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
- Stap 9: het scherm is niet beeld voor beeld met de vorige versie vergeleken. De CSS voor dat scherm is niet gewijzigd.
- Met een zoekterm keert de belegger terug bij de markering, ook na een klik op een rij verder omlaag.
- De acht klaargezette aandelen staan nog in de testdatabase; de vier tijdelijke zijn verwijderd.
