# Prijs — elk feit één keer, in gewone taal: verslag

## Resultaat

- **Verwaterde winst per aandeel** heet zo in de tegel, in beide tabellen en in de legenda van "Is deze prijs hoog voor dit
  bedrijf?". De koppeltabellen kiezen alleen verwaterde begrippen, of het Amerikaanse begrip dat gewoon en verwaterd samen meldt.
- **Beurswaarde** noemt rechtsboven "koers van 22 december 2026". Eén statusregel gaat over het aantal: "Aantal zonder peildatum;
  wijkt 0,9% af van het kwartaalcijfer per 30 september 2026", of bij SEC "Aantal per 30 september 2026".
  De zin over latere inkoop, intrekking of uitgifte staat onder **Herkomst** van het aantal.
- **Herkomst** toont 3,00 USD, 1 januari t/m 31 december 2025 en 18 maart 2026. Een bedrag houdt alle decimalen uit de bron.
- **Koersgrafiek** noemt de valuta één keer, boven de as.

Alleen `frontend/app` en het [ontwerp](../../../../docs/ontwerp/design.md) zijn gewijzigd. De notatie staat in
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
