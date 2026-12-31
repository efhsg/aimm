# Verslag Mijn aandelen: persoonlijke lijsten

## Resultaat

De belegger zet een aandeel op een of meer eigen lijsten en combineert die in elke weergave met sector of industrie en de zoekterm. **Kooplijst** met *Entertainment* toont alleen Netflix.
**Per groep** toont een aandeel in elk van zijn lijsten, met dezelfde cijfers en één telling.

## Keuzes

- **Opslag** ([opslag.py](../../../backend/aimm/opslag.py), `Lijsten`) bewaart lijsten en lidmaatschappen bij het nummer van het aandeel. Een noteringswissel houdt dat nummer, dus ook de lijsten.
  Kooplijst en Kijklijst ontstaan samen met de tabel; daarom keert een verwijderde lijst na een herstart niet terug. Alleen Opslag keurt een naam. Hoofdletters en extra spaties maken geen verschil.
- **De applicatie** leest de lijsten via een eigen route. Zijn zij onleesbaar, dan blijven de aandelen bruikbaar. Bij indelen gaat alleen mee wat is gewijzigd, zodat een keuze uit een ander venster blijft staan.
- **Rapportage** ([overzicht.ts](../../../frontend/app/overzicht.ts)) past de selectie op één plek toe, vóór de weergave. In Per groep hoort een plek bij lijst én aandeel. Markering, Enter en ⋮ gebruiken die plek.
- **Lichter slot op het aandeel.** Indelen wachtte in de eerste proef meer dan 5 seconden op de verwerking van jaarcijfers, omdat `Aandelen.lees` de rij met `FOR UPDATE` vasthield. Met `FOR NO KEY UPDATE` gaat
  indelen door. Een tweede vergrendeling, een noteringswissel en verwijderen wachten nog steeds.
- De knop “Filter en sorteer” is vervallen: filters en, in de lijst op een smal scherm, de sortering staan direct in de kop. [design.md](../../../docs/ontwerp/design.md#mijn-aandelen) is bijgewerkt.

## Bewijs

Op 31 december 2026 in de testomgeving, in Chromium, met GOOGL.US, NFLX.US, DIS.US en SHELL.AS. De aandelen zijn via de zoekroute toegevoegd; hun jaarcijfers komen uit de gedeelde broncache.

| Proef | Uitkomst |
|---|---|
| Acceptatietest 1 | Kooplijst en *Entertainment*: in elk van de drie weergaven alleen Netflix. `DIS`: nul treffers; na **Filters wissen** staat de term er nog en verschijnt Walt Disney |
| Acceptatietest 2 | Vier blokken, vijf vlakken, “4 aandelen”, alleen Shell in Zonder lijst. `NFLX` en ↓: alleen het vlak in Streaming gemarkeerd; Enter opent Verdienkracht van Netflix |
| Acceptatietest 3 | Netflix van Streaming af en erop; op 375 px hernoemd (blijft gekozen) en verwijderd: Alle lijsten, *Entertainment* en `NFLX` blijven. Na heropenen staat Netflix op Kooplijst |
| Zelfde cijfers | Beide vlakken van Netflix: 21,2% over 2021–2025 en 24,6 × winst 2025 |
| Naam leeg, “zonder  LIJST”, “ kooplijst ” | Elk geweigerd met uitleg; twee gelijktijdige gelijke namen geven één lijst |
| Lijsten onleesbaar (nagebootst) | Filter “Lijsten niet geladen”, alle vier aandelen zichtbaar, geen “Zonder lijst”; na opnieuw proberen geldt de gekozen lijst weer |
| Opslaan mislukt (nagebootst) | “Indeling niet opgeslagen.” met behoud van het vinkje; opnieuw opslaan lukt |
| Opslag in een leeg schema | Noteringswissel behoudt de lijsten; een verwijderde Kijklijst blijft weg na een nieuwe start; verwijderen van een aandeel laat de lijsten staan |
| Twaalf breedtes van 1280 tot 320 px, met een lijstnaam van 58 tekens | Geen schuifbalk opzij. Van 1220 tot 1280 px staat de kop op één regel |
| Zonder aandelen (nagebootst) | Lijsten beheren blijft bereikbaar |

## Grenzen

- Een lijstnaam die niet op twee regels van de filterknop past, eindigt daar op “…”. In het menu en boven het blok staat zij voluit.
- Er is geen blijvende test bijgekomen. Alleen Chromium is beproefd, geen echte telefoon.
