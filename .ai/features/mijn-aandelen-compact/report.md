# Verslag Mijn aandelen compact

## Resultaat

Mijn aandelen toont per aandeel naam en ticker, industrie, laatst opgeslagen slotkoers, het rendement van het laatste boekjaar en de eigen beslissing.
ISIN, beurs, valuta, redenen, voorbehouden en beheer staan achter één knop ⋮. De sectorindeling en **Herkomst per aandeel** zijn gebleven.

## Keuzes

- **Analyse** beslist wat Kwaliteit toont (`kwaliteit`). Zij gebruikt de rendementen en voorbehouden die een besluit al toetst (`toetscijfers`), dus er is geen
  nieuwe rekenregel en elk model levert zijn eigen maat. Is het laatste jaar open, dan volgt de reden en nooit een eerder jaar.
- **Eén leesroute.** `GET /api/v1/aandelen/standen` vervangt `/api/v1/beslissingen` en geeft koers, kwaliteit en besluit met ISIN en noteringscode. Het scherm
  toont ze alleen als beide bij de rij horen. Een veld dat niet te lezen is, houdt de andere velden en aandelen niet tegen.
- **Koers** komt rechtstreeks uit de opgeslagen uitkomst van Prijs. Zij blijft staan als de jaarcijfers intussen zijn ververst, want de slotkoers hangt daar niet van af.
- **Menu.** Het vlak achter ⋮ is een `popover` van de browser: die regelt Escape, klikken ernaast en de focus.
- Het venster voor wijzigen en verwijderen verloor na Escape de focus. Dat is hersteld.

## Bewijs

Eigen testomgeving met dezelfde 13 noteringen en de leveringen uit de gedeelde broncache. De koersen zijn daar op 27 december 2026 via Prijs opgehaald.

| Proef | Uitkomst |
|---|---|
| Rendement naast de live app (alleen gelezen) | 12 van 12 gelijk, ook NFLX 30,5%, SHELL 9,5%, BAC 12,6% en ASML 37,9% over 2025 |
| Koers | NFLX 65,59 USD en SHELL 45,81 EUR van 24 december, gelijk aan live. BAC is hier nieuwer: 47,45 USD van 24 december |
| ASML en Alibaba | ASML houdt ROCE zonder koers. Alibaba toont “Het ISIN ontbreekt en EODHD bevestigt de notering niet.” |
| 1351 × 832, zonder besluiten | Negen volledige aandelen, elke rij 48 px, geen overloop |
| Openen | Koers in beeld binnen 1 seconde, alleen leesverzoeken van het scherm; de route leest alleen Opslag |
| Shell, koopreden buiten de grens | “Kopen · buiten je grens · bekijk je reden opnieuw”, 2 jaar op rij |
| Shell van Amsterdam naar Londen | Direct “Laden…”, daarna geen koers en geen beslissing; sector en ROCE blijven |
| Onleesbare jaarcijfers, daarna onleesbare prijs | Alleen dat veld valt weg. Het besluit houdt zijn laatst bekende stand met “Dit is de laatste bekende stand” |
| Route onbereikbaar | “Niet geladen” per veld en een melding; **Opnieuw proberen** herstelt |
| Laatste rij met toetsenbord en op 390 px | Menu volledig in beeld, Escape geeft de focus terug, geen horizontale overloop |
| Toevoegen, annuleren, verwijderen | Werkt; de aantallen per sector kloppen |

Het besluit buiten de grens is voor de proef met de eigen functies vastgelegd alsof het in 2023 was genomen, want een nieuw besluit heeft nog geen later jaar.
Er is geen automatische test toegevoegd: de uitkomst is zichtbaar op het scherm en de rekenregels zijn niet gewijzigd.

## Grenzen

- Een bank en een onderneming met een voorbehoud of achterstand hebben een tweede of derde regel; die rijen kunnen hoger zijn dan 48 px. Een besluit ook.
- Een verzekeraar staat niet in de lijst van 13 en is niet op het scherm bekeken.
