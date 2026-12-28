# Verslag: koers / winst in het vlak

## Resultaat

Elk vlak, in Per sector en in de telefoonweergave, toont op de tweede regel koers / winst met het boekjaar, zoals “GOOGL · 27,1 × winst 2025”.
De kale koers staat alleen nog achter ⋮ en op Prijs. “Filter en sorteer” biedt koers / winst in beide richtingen aan en de voetregel legt haar overal uit.
De wijziging ligt alleen in Rapportage; [design.md](../../../../docs/ontwerp/design.md) is bijgewerkt.

## Keuzes

- **Zelfde velden als de lijst.** Het vlak leest `stand.prijs` en dezelfde statusfunctie als de lijst ([aandelenstand.tsx](../../../../frontend/app/aandelenstand.tsx)).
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
