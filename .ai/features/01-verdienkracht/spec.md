# Stap 1: wat verdient dit bedrijf?

**Status:** draft

## Wat de belegger ziet

Erwin opent AIMM en ziet Ahold Delhaize:

| In miljoenen euro | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Omzet | 75.600 | 86.984 | 88.734 | 89.357 | 92.352 |
| Bedrijfsresultaat | 3.320 | 3.768 | 2.846 | 2.784 | 3.542 |
| **Marge** | **4,4%** | **4,3%** | **3,2%** | **3,1%** | **3,8%** |

Daarboven een grafiek van de marge, want het verloop is het antwoord. Daaronder de bron EODHD en de werkelijke ophaaldatum, met de knop **Opnieuw ophalen**.

**Waarom dit iets oplevert:** de marge laat zien wat het bedrijf van elke euro omzet overhoudt, en of dat verbetert.
Het is het eerste deel van de vraag: is het een goed bedrijf?

## Hoe het werkt

1. **Gegevens halen.** Haal bij de eerste vulling en bij elke verversing de fundamentals van Ahold Delhaize
   (`AD.AS`) één keer op via de bestaande EODHD-koppeling. Bewaar het bronantwoord met ophaaltijd.
2. **Normaliseren.** Neem de vijf nieuwste boekjaren uit `Financials.Income_Statement.yearly`.
   Behoud per jaar de datum, valuta, omzet (`totalRevenue`) en het bedrijfsresultaat (`operatingIncome`).
3. **Lokaal opslaan.** Bewaar deze reeks met de verwijzing naar het bronantwoord.
4. **Analyseren.** Bereken uit de lokale reeks per jaar bedrijfsresultaat gedeeld door omzet en bewaar de uitkomst.
   Bij ontbrekende invoer of een omzet van nul is er geen marge.
5. **Rapporteren.** Toon de opgeslagen uitkomst van oud naar nieuw. Rond alleen voor weergave af.
   De pagina opnieuw openen doet geen bronverzoek.

Ontbreekt een bedrag of marge, toon dan “ontbreekt” en laat een gat in de grafiek waar de marge ontbreekt.
Een bedrijfsresultaat van nul bij positieve omzet geeft 0,0%. Mislukt het ophalen, meld dat en laat de vorige
cijfers met hun oorspronkelijke ophaaldatum staan als die er zijn.

## Wat meekomt

De Docker-opzet, het ophalen bij EODHD en de huisstijl, elk alleen voor zover deze pagina ze gebruikt. AIMM is alleen
bereikbaar op deze computer en, zonder inloggen, in Erwins eigen Tailscale-netwerk.

## Wat nog niet

Een ander aandeel kiezen, andere bronnen, andere cijfers, kwartalen, inloggen, een oordeel en AI.

## Klaar

- De tien bedragen en vijf marges hierboven staan op het scherm. Eén test rekent ze na uit de [EODHD-uitsnede van 14 december 2026](../../../backend/tests/AD.AS-2026-12-14.json).
  Controleer ook een ontbrekend cijfer, een echte nul en een mislukte verversing.
- Erwin vergelijkt 2025 met het persbericht van Ahold Delhaize.
- Erwin zegt: hier heb ik iets aan. Zo niet, dan gaat het eruit of wordt het anders.
