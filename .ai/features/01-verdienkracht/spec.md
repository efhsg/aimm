# Stap 1: wat verdient dit bedrijf?

**Status:** draft

## Resultaat

Erwin ziet hoeveel Ahold Delhaize per euro omzet overhoudt als bedrijfsresultaat
en hoe die marge verandert. Dat is een eerste aanwijzing voor de verdienkracht.

Boven de tabel staat een grafiek van de marge. De tabel toont omzet en bedrijfsresultaat
in miljoenen euro en de marge in procenten voor de vijf nieuwste geleverde boekjaren.
Daaronder staan EODHD, de werkelijke ophaaldatum en de knop **Opnieuw ophalen**.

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

Gebruik de bestaande koppeling, huisstijl en toegangsbeveiliging. Op de eigen computer kan Erwin de pagina
rechtstreeks openen met lokaal vertrouwen. Op een ander apparaat in zijn Tailscale-netwerk ontgrendelt hij
AIMM via HTTPS met de installatiesleutel.

## Wat nog niet

Een ander aandeel kiezen, andere bronnen, andere cijfers, kwartalen, gebruikersaccounts, een oordeel en AI.

## Rekenproef

Een geautomatiseerde test berekent deze tien bedragen en vijf marges uit de
[EODHD-uitsnede van 14 december 2026](../../../backend/tests/AD.AS-2026-12-14.json).
De tabel geeft de verwachte weergave voor die levering. Nieuwe leveringen kunnen afwijken.

| In miljoenen euro | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Omzet | 75.600 | 86.984 | 88.734 | 89.357 | 92.352 |
| Bedrijfsresultaat | 3.320 | 3.768 | 2.846 | 2.784 | 3.542 |
| **Marge** | **4,4%** | **4,3%** | **3,2%** | **3,1%** | **3,8%** |

Toets ook ontbrekende invoer, een nul bij omzet of bedrijfsresultaat en behoud van de
vorige reeks met datum na een mislukte verversing.

## Acceptatietest eigenaar

1. Open AIMM. Vergelijk het verloop van de marge in de grafiek met de tabel. Controleer
   voor een volledig jaar of bedrijfsresultaat gedeeld door omzet de getoonde marge geeft.
2. Open de pagina opnieuw. Dezelfde cijfers en ophaaldatum staan er zonder nieuw bronverzoek.
   Kies **Opnieuw ophalen**. Bij succes zie je de nieuwste levering met de bijbehorende datum.
   Bij een fout zie je de melding en blijven de vorige cijfers met hun datum staan.
3. Erwin vergelijkt 2025 met het persbericht van Ahold Delhaize en beoordeelt of de pagina
   hem helpt de verdienkracht te beoordelen. Als 2025 buiten de actuele reeks valt, gebruikt
   hij voor die vergelijking de rekenproef.
