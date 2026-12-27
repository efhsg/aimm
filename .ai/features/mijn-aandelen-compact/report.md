# Verslag Mijn aandelen compact

## Resultaat

Mijn aandelen toont per aandeel naam en ticker, industrie, laatst opgeslagen slotkoers, het rendement van het laatste boekjaar en de eigen beslissing.
ISIN, beurs, valuta, redenen, voorbehouden en beheer staan achter één knop ⋮. De sectorindeling en **Herkomst per aandeel** zijn gebleven.

## Keuzes

- **Analyse** beslist wat Kwaliteit toont (`kwaliteit`). Elk model levert zijn eigen maat met `jaarrendement`: het opgeslagen rendement van één boekjaar
  met zijn voorbehouden. Een besluit gebruikt dezelfde functie, dus er is geen nieuwe rekenregel. Is het laatste jaar open, dan volgt de reden en nooit een eerder jaar.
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

## Herstel na review

**Aanname: de lijst heeft toetscijfers nodig (R1-F1, R2-F1).** Zij besliste in `kwaliteit` en in de leesroute, die beide de volledige `toetscijfers`
opbouwden, inclusief omzetgroei. Nu leest `kwaliteit` alleen het laatste boekjaar. Het eerste
herstel liet de toetscijfers staan bij een actief besluit. Ook dat was onnodig: `beoordeel` gebruikte er alleen het laatste boekjaar van, om te zien of de cijfers
achterlopen. Zij krijgt nu alleen dat jaar (`laatste_boekjaar`). De toetsstand en de duur komen uit het opgeslagen verloop. Een gebrek in een ouder boekjaar raakt de
waarschuwing dus niet meer. `toetscijfers` draait nog wel op het tabblad Beslissing en bij het vastleggen, waar alle jaren nodig zijn.

**Aanname: een gegeven dat er is, is volledig (R1-F2, R1-F3, R2-F2).** Zij besliste op vijf plekken op het scherm:

| Plek | Nu |
|---|---|
| Koers in de cel en achter ⋮ | Zonder geldige waarde, valuta of koersdatum “Koers ontbreekt”, met wat er mist achter ⋮ |
| Ophaaldatum bij het rendement en bij het besluit | “ophaaldatum onbekend”; rendement en waarschuwing blijven staan |
| Een besluit dat niet te lezen is | Achter ⋮ de reden en waar het te openen is, net als bij koers en kwaliteit |

Een kalenderdag en een ophaalmoment hebben elk hun eigen toets, naast de functie die ze toont. `isDag` leest precies wat `dag` leest, dus een
tijdstempel als koersdatum komt er niet meer doorheen.

| Proef met dezelfde 13 noteringen | Uitkomst |
|---|---|
| Aanroepen van `omzetgroei` en `toetscijfers` bij openen, met het actieve Shell-besluit | 0 en 0 (`omzetgroei` was eerst 22) |
| Oudste boekjaar zonder kapitaal | Shell blijft “buiten”, 2 jaar op rij; ROCE 9,5% |
| Nieuwste boekjaar weggenomen, of zonder kapitaal | Waarschuwing blijft, met het signaal “achter”; zonder kapitaal is alleen Kwaliteit niet te lezen |
| Naam, formule, jaar, onafgeronde waarde en voorbehoud naast `toetscijfers` | 12 van 12 gelijk; Alibaba heeft geen jaarcijfers |
| Koersdatum Netflix als `2026-12-24T00:00:00Z`, bij Bank of America weg, bij TotalEnergies ongeldig; ophaaldatum van het Shell-besluit weg | Alle 13 rijen blijven, zonder fout in de browser. Alleen die drie koersen heten “Koers ontbreekt”; de waarschuwing bij Shell staat er nog |
| Eerder in het antwoord weggenomen: koersdatum Netflix, valuta Alphabet, beide ophaaldatums; koersdatum TotalEnergies ongeldig; besluit Disney onleesbaar | Alle 13 rijen blijven, zonder fout in de browser. De waarschuwing bij Shell en alle rendementen staan er nog |

`test_beslissing.py` en de architectuurcontrole zijn groen.

## Grenzen

- Een bank en een onderneming met een voorbehoud of achterstand hebben een tweede of derde regel; die rijen kunnen hoger zijn dan 48 px. Een besluit ook.
- Een verzekeraar staat niet in de lijst van 13 en is niet op het scherm bekeken.
