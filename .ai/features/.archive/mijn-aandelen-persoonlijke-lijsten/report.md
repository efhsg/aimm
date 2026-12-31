# Verslag Mijn aandelen: persoonlijke lijsten

## Resultaat

De belegger zet een aandeel op een of meer eigen lijsten en combineert die in elke weergave met sector of industrie en de zoekterm. **Kooplijst** met *Entertainment* toont alleen Netflix.
**Per groep** toont een aandeel in elk van zijn lijsten, met dezelfde cijfers en één telling.

## Keuzes

- **Opslag** ([opslag.py](../../../../backend/aimm/opslag.py), `Lijsten`) bewaart lijsten en lidmaatschappen bij het nummer van het aandeel. Een noteringswissel houdt dat nummer, dus ook de lijsten.
  Kooplijst en Kijklijst ontstaan samen met de tabel; daarom keert een verwijderde lijst na een herstart niet terug. Alleen Opslag keurt een naam. Hoofdletters en extra spaties maken geen verschil.
- **De applicatie** leest de lijsten via een eigen route. Zijn zij onleesbaar, dan blijven de aandelen bruikbaar. Bij indelen gaat alleen mee wat is gewijzigd, zodat een keuze uit een ander venster blijft staan.
- **Rapportage** ([overzicht.ts](../../../../frontend/app/overzicht.ts)) past de selectie op één plek toe, vóór de weergave. In Per groep hoort een plek bij lijst én aandeel. Markering, Enter en ⋮ gebruiken die plek.
- **Lichter slot op het aandeel.** Indelen wachtte in de eerste proef meer dan 5 seconden op de verwerking van jaarcijfers, omdat `Aandelen.lees` de rij met `FOR UPDATE` vasthield. Met `FOR NO KEY UPDATE` gaat
  indelen door. Een tweede vergrendeling, een noteringswissel en verwijderen wachten nog steeds.
- De knop “Filter en sorteer” is vervallen: filters en, in de lijst op een smal scherm, de sortering staan direct in de kop. [design.md](../../../../docs/ontwerp/design.md#mijn-aandelen) is bijgewerkt.

## Herstel: wanneer geldt een indeling (R1-F1, R2-F2, R3-F1)

De aanname was dat een indeling uit de ene lezing iets zegt over aandelen uit een andere. Het eerste herstel sloot losse gevallen uit; bij vervangen besliste nog het ISIN, terwijl lidmaatschappen aan het aandeelnummer hangen.
De aanname besliste bij een mislukte lezing, bij toevoegen en vervangen in `klaar`, en bij het antwoord op een lijstwijziging.

- **Opslag noemt waarvoor de indeling geldt.** `Lijsten.alle` leest de lijsten en alle aandeelnummers in één opdracht. Elk antwoord met lijsten bevat beide.
- **Eén regel in [page.tsx](../../../../frontend/app/page.tsx).** De lijsten gelden alleen als de indeling precies de getoonde nummers kent. Het vorige herstel keek één kant op: het liet extra nummers toe en filterde
  ze weg, waardoor een gevulde lijst leeg leek. Die filtering is weg. Een nummer te veel, te weinig of vervangen geeft “Lijsten niet geladen”, ook in het beheer, en één gezamenlijke herlezing.
  Ook na het verwijderen van een aandeel geldt deze regel; daar is geen uitzondering voor.
- **Het herlezen eindigt.** Verschillen de nummers binnen één lezing, dan geldt de indeling als niet gelezen en blijft **Opnieuw proberen** over.
- Een mislukte lezing laat de vorige indeling vervallen. De gekozen lijst blijft onthouden en geldt weer na een geslaagde lezing.

## Herstel: is een wijziging bewaard (R1-F2, R2-F1)

De aanname was dat Rapportage zelf kan afleiden wat Opslag deed: eerst dat geen antwoord mislukt betekent, daarna via een kopie van de naamregels in [lijstvenster.tsx](../../../../frontend/app/lijstvenster.tsx). Die kopie is weg.

- Een antwoord 4xx is een weigering. Zonder bruikbaar antwoord vervalt de indeling en worden de lijsten opnieuw gelezen.
- **Maken en hernoemen** blijven dan “Nog niet bevestigd.”, met de herlezen lijsten in de melding en behoud van de invoer. Die lijsten blijven ook staan als Opslag een volgende poging weigert omdat de naam al bestaat.
- **Verwijderen en indelen** beslist het scherm met nummers uit de herlezen lijsten. Daar is geen naamregel bij nodig.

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

Voor het herstel, dezelfde dag en omgeving, op de versie met beide herstelde regels en de echte database. Alleen het wegvallen van antwoorden is nagebootst: het verzoek kwam wel of niet aan. Acceptatietest 1 tot en met 3 is daarop herhaald met dezelfde uitkomst.

| Proef | Uitkomst |
|---|---|
| Netflix elders verwijderd, opnieuw toegevoegd (nummer 2 wordt 6) en op Kooplijst gezet; daarna in het achtergebleven scherm toegevoegd | Netflix staat onder Kooplijst |
| Hetzelfde, maar de lijsten zijn niet te herlezen | “Lijsten niet geladen” met alle vier aandelen, nergens “Zonder lijst”; na herstel onder Kooplijst |
| Hetzelfde met Kooplijst als filter | Na herstel geldt Kooplijst weer, met Netflix |
| Elders vervangen, waarna het achtergebleven scherm Shell indeelt | Netflix onder Kooplijst, Shell onder Kijklijst |
| Maken en hernoemen met U+FEFF, dubbele spaties of U+2003: bewaard, antwoord weg | “Nog niet bevestigd.” met de naam zoals Opslag die bewaarde; nogmaals hernoemen slaagt, nogmaals maken wordt geweigerd met de lijsten ernaast |
| Maken: verzoek nooit aangekomen | “Nog niet bevestigd.”; de naam ontbreekt in de getoonde lijsten, de invoer blijft staan en nogmaals maken lukt |
| Bestaande naam met andere hoofdletters | Direct geweigerd met de reden; de invoer blijft staan |
| Verwijderen: bewaard, antwoord weg, lezen mislukt, nogmaals verwijderen geweigerd | Na herlezen sluit het venster en geldt Alle lijsten |
| Indelen: bewaard, antwoord weg | Het venster sluit met de bewaarde indeling |
| Verwijderen en indelen: verzoek nooit aangekomen | “Lijst niet verwijderd.” en “Indeling niet opgeslagen.”; het vinkje blijft staan en opnieuw indelen lukt |

Voor R3-F1, op de versie daarna, met twee vensters op dezelfde database. Venster A toont Kooplijst als filter en maakt daarna een nieuwe lijst; “mislukt” betekent dat de lijstlezing van A wegvalt.

| Proef | Herlezing geslaagd | Herlezing mislukt |
|---|---|---|
| B voegt Netflix toe en zet het op Kooplijst | Beheer: Kooplijst 1 aandeel, na één lezing | Beheer en filter: “Lijsten niet geladen”, geen aantallen; na herstel Kooplijst 1 aandeel en weer als filter |
| B vervangt Netflix door een nieuw nummer op Kooplijst | Kooplijst 1 aandeel | Als hierboven |
| B verwijdert Netflix | Kooplijst 0 aandelen, en Netflix is uit het overzicht | Geen aantallen; na herstel 0 aandelen |
| A verwijdert Netflix zelf | Na herstel 0 aandelen en Kooplijst als filter | Geen aantallen |
| De indeling noemt blijvend een extra nummer (nagebootst) | – | Eén lezing, ook na 3 seconden; daarna herstelt **Opnieuw proberen** |

## Grenzen

- Na een weggevallen antwoord bij maken of hernoemen beoordeelt de belegger zelf aan de getoonde lijsten of de naam erbij staat.
- Een aandeel verwijderen uit Mijn aandelen gebruikt het bestaande venster. Valt daar het antwoord weg, dan meldt dat nog “Verwijderen mislukt.”; na heropenen klopt het overzicht.

- Een lijstnaam die niet op twee regels van de filterknop past, eindigt daar op “…”. In het menu en boven het blok staat zij voluit.
- Er is geen blijvende test bijgekomen. Alleen Chromium is beproefd, geen echte telefoon.
