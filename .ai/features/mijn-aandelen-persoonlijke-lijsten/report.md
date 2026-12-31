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

## Herstel R1-F1: een oude indeling bij nieuwe aandelen

De aanname was dat een eerder gelezen indeling bruikbaar blijft naast later gelezen aandelen. Zij besliste op vier plekken in [page.tsx](../../../frontend/app/page.tsx):

- Een mislukte lijstlezing liet de oude indeling staan. Nu vervalt die bij elke lezing zonder indeling en geldt “Lijsten niet geladen”, ook als de aandelen zelf niet te lezen zijn. De gekozen lijst blijft onthouden
  en geldt weer na een geslaagde lezing.
- Aandelen en lijsten werden tegelijk gelezen. De lijsten volgen nu op de aandelen, zodat de indeling nooit ouder is dan de aandelen.
- Bij een wijziging tijdens het lezen verviel alleen de gelezen indeling. Nu wordt alles opnieuw gelezen.
- Een aandeel dat bij toevoegen al in een ander venster bleek toegevoegd, kwam zonder zijn lijsten in beeld. Nu wordt het samen met zijn lijsten gelezen.

## Herstel R1-F2: geen antwoord is geen weigering

De aanname was dat een wijziging zonder geslaagd antwoord niet is bewaard. Zij besliste in `bewaar` in [lijstvenster.tsx](../../../frontend/app/lijstvenster.tsx) voor maken, hernoemen, verwijderen en indelen.
Alleen een antwoord 4xx is nu een weigering. Bij een weggevallen verbinding, een serverfout of een onleesbaar antwoord meldt het venster “Nog niet bevestigd.” en beslissen de opnieuw gelezen lijsten. Staat de wijziging
erin, dan gaat het venster verder zoals na een gewoon antwoord. Zo niet, dan meldt het dat, met behoud van invoer. Weigert de server een volgende poging, zoals bij een naam die door de eerste poging al bestaat,
dan beslissen ook dan eerst de gelezen lijsten.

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
| Opslag in een leeg schema | Noteringswissel behoudt de lijsten; een verwijderde Kijklijst blijft weg na een nieuwe start; verwijderen van een aandeel laat de lijsten staan |
| Twaalf breedtes van 1280 tot 320 px, met een lijstnaam van 58 tekens | Geen schuifbalk opzij. Van 1220 tot 1280 px staat de kop op één regel |
| Zonder aandelen (nagebootst) | Lijsten beheren blijft bereikbaar |

Voor het herstel, dezelfde dag en omgeving. Bij R1-F1 zijn de antwoorden met aandelen en lijsten nagebootst. Bij R1-F2 ging de wijziging echt naar de database en viel daarna het antwoord weg, of kwam het verzoek nooit aan.

| Proef | Uitkomst |
|---|---|
| Netflix elders toegevoegd en op Kooplijst gezet; bij terugkeer mislukt de lijstlezing | “Lijsten niet geladen” met alle vier aandelen, nergens “Zonder lijst”. Na herlezen geldt Kooplijst weer, met Alphabet en Netflix |
| Bij terugkeer mislukken de aandelen | Beide meldingen, geen indeling; na herlezen Kooplijst met Alphabet en Netflix |
| Netflix toevoegen terwijl het elders al is toegevoegd en ingedeeld | Netflix staat meteen onder Kooplijst |
| Maken, hernoemen, verwijderen en indelen: bewaard, antwoord weg | Het venster gaat verder met de bewaarde uitkomst, zonder foutmelding |
| Maken met een serverfout na het bewaren, lezen mislukt, nogmaals maken | “Nog niet bevestigd.”, ook na de geweigerde tweede poging; na herlezen staat de lijst er één keer |
| Verwijderen: bewaard, antwoord weg, lezen mislukt | “Nog niet bevestigd.”; na herlezen sluit het venster en geldt Alle lijsten |
| Maken, verwijderen en indelen: verzoek nooit aangekomen | “Lijst niet gemaakt.”, “Lijst niet verwijderd.” en “Indeling niet opgeslagen.”; naam en vinkje blijven staan en opnieuw proberen lukt |
| Bestaande naam met andere hoofdletters | Direct geweigerd met de reden; de invoer blijft staan |

## Grenzen

- Een aandeel verwijderen uit Mijn aandelen gebruikt het bestaande venster. Valt daar het antwoord weg, dan meldt dat nog “Verwijderen mislukt.”; na heropenen klopt het overzicht.

- Een lijstnaam die niet op twee regels van de filterknop past, eindigt daar op “…”. In het menu en boven het blok staat zij voluit.
- Er is geen blijvende test bijgekomen. Alleen Chromium is beproefd, geen echte telefoon.
