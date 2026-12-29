# Verslag Mijn aandelen: licht rendement met uitleg bij aanwijzen

## Resultaat

Een rendement met een opmerking staat licht en niet vet, met een stippellijn waar het apparaat kan aanwijzen. Aanwijzen toont een kaartje met de regel van Analyse,
haar uitleg en “Meer achter ⋮.” De regel onder het rendement is weg en de rijen zijn weer 44 px, met een melding onder de naam 58 px.

## Keuzes

- **Analyse levert de uitleg.** `_regel` en `vergelijk_maten` in [analyse](../../../../backend/aimm/analyse/__init__.py) geven bij de regel `uitleg`: de voorbehouden die haar bepalen, met hun jaren.
  Bij een afleiding en een andere maat is er ook `aanvulling`: wat achter ⋮ nog ontbrak. Rapportage toont beide en vergelijkt of kiest geen teksten.
- **Eén plaatsbepaling.** Kaartje en ⋮-venster gebruiken dezelfde functie `zetBij` in [aandeelmenu.tsx](../../../../frontend/app/aandeelmenu.tsx). Het kaartje staat buiten de lijst, die het anders afsnijdt.
- **Muis door het kaartje heen.** Valt het in een laag venster over het getal, dan blijft het getal aangewezen en knippert er niets.
- **Esc sluit eerst het kaartje.** Een zoekterm blijft dan staan.
- **Geen nieuwe analyseversie.** De uitkomst van Verdienkracht is ongewijzigd; het korte deel voor de lijst maakt de API bij elke start opnieuw.

## Herstel: het kaartje past niet altijd (R1-F1)

De aanname was dat het kaartje altijd in het venster past. Zij besliste in de vaste breedte en onbegrensde hoogte van `.kaartje`, in `zetBij`, dat alleen de bovenrand begrenst,
en in de muis die door het kaartje heen gaat, zodat schuiven niet kon. Nu begrenst het kaartje zijn hoogte op het venster. Past de gewone vorm niet, dan wordt het tot 640 px breed met tekst
van 12 px. Wat dan nog te lang is, schuift met het muiswiel terwijl het getal aangewezen blijft. Bij een ander vensterformaat bepaalt het vorm en plaats opnieuw. `zetBij` en ⋮ zijn ongewijzigd.

Chromium met zichtbare schuifbalken, 29 december 2026. “Heel”: binnen het venster en alle tekst zichtbaar zonder schuiven.

| Proef | Uitkomst |
|---|---|
| Shell, 320 × 200 | 289 × 158 px, heel; Esc en verlaten sluiten |
| Twee overgangen (Genuine Parts, 2023 gerapporteerd), 1000 × 250 en 427 × 230 | 640 × 130 en 396 × 195 px, beide heel |
| Walt Disney, 1000 × 500 | Gewone vorm, 320 × 192 px, heel |
| Shell, 1280 × 800 | Gewone vorm; een klik opent Verdienkracht |
| Vier overgangen en een herziening, 427 × 230 en 320 × 200 | Binnen het venster; het muiswiel bereikt het einde zonder dat de pagina schuift |
| ⋮ bij Shell op 1280 × 800, 1000 × 500 en 320 × 200 | Opent, schuift, sluit met Esc en geeft de focus terug |

## Bewijs

Op 29 december 2026 in de testomgeving, met de twaalf aandelen uit de spec en Airbus uit de gedeelde broncache.

| Proef | Uitkomst |
|---|---|
| Lijst, 1280 × 800 | De zes rendementen uit de spec en Airbus (8,5%) zijn licht, gewicht 400, met stippellijn; de andere zes vet. Rijen 44 px, Sligro en Airbus 58 px door hun melding. Geen schuifbalk opzij |
| Kaartje bij Shell, TotalEnergies, Walt Disney, Nike, Genuine Parts en Bank of America | Kop en uitleg als in de spec; alleen de kop van Bank of America is oranje. Bij Alphabet verschijnt niets |
| Verlaten, Esc, klikken | Het kaartje verdwijnt; een klik opent Verdienkracht |
| Venster van 1000 × 500 | Elk kaartje volledig binnen het venster, ook bij Walt Disney onderaan |
| Per sector, 1280 × 800 | Vlakken zonder melding 64 of 65 px, dezelfde kaartjes |
| 375 × 812 met aanraken | Zes blokken met opmerking licht, zonder stippellijn: 84,5 px, Bank of America 104 px. Tikken opent Verdienkracht zonder kaartje |
| ⋮ met het toetsenbord | Shell: tekst en tabel als voorheen. Bank of America: ook de gewone maat en de waarschuwing. Nike: ook de vollere uitleg |
| Tab en schermlezer | Twee stops per rij: het aandeel en ⋮. De toegankelijke naam van het getal is “11,3% Met deelnemingen 12,4%” |
| Sorteren op rendement | Van hoog naar laag, Bank of America onder “Andere maat” |
| Donkere weergave | Licht getal op de rij onder de muis: 6,4 : 1 |
| Shell met een ongecontroleerde herziening | Kop oranje “Met voorbehoud” met alleen die waarschuwing; achter ⋮ de tabel met 12,4% |
| Walt Disney zonder bewijs voor 2025 | “Deels zonder deelnemingen”; de uitleg begint met 2022–2024 en 2026 |
| Genuine Parts, 2023 niet afgeleid | “Deels afgeleid volgens AIMM”; de uitleg begint met 2021–2022 en 2024–2025 |
| Alleen Airbus en Bank of America, in Analyse | ROCE is de gewone maat; de bank krijgt de afwijkende met de juiste uitleg |

Voor de bewerkte gevallen rekende Analyse op een kopie van de opgeslagen uitkomst en kreeg de browser dat antwoord; de database bleef ongewijzigd.

**Snelheid.** `lees_standen` op main (c7aa568) en deze versie, 40 keer om en om op dezelfde database met dertien aandelen, bij load 11,5: mediaan 89 ms (63–216) tegenover 96 ms (58–205),
per paar 3,9 ms verschil. Dat valt ruim binnen de spreiding en is niet merkbaar.

## Grenzen

- Bij meer dan twee voorbehouden in een zeer laag venster is schuiven met het muiswiel nodig. Alle voorbehouden staan ook achter ⋮.
- Op de telefoon waren ASML en Micron hier 104 px en Ahold Delhaize 107 px, omdat industrie of naam over twee regels loopt. Zij hebben geen opmerking en hun opbouw is ongewijzigd; de spec mat live 84 of 85 px.
- De schermlezer is getoetst via de toegankelijke naam in Chromium, niet met een echt voorleesprogramma.
- Een sessiecookie van de wegwerptestomgeving kwam door een fout in een proefscript in het logboek. De API-sleutel niet. De cookie geldt alleen voor die omgeving.
