# Bronproef: AIMM zonder EODHD Fundamentals

Uitgevoerd op 1 januari 2027, alleen-lezen, op de live leveringen en koersen van AIMM. Hoort bij de [spec](spec.md).

## Alles samen

Elk van de 15 gevolgde aandelen is in het geheugen doorgerekend met de bestaande code. In plaats van het
Fundamentals-bestand kreeg zij naam, valuta en CIK uit Zoeken en ID Mapping, de bedrijfsgroep uit FinanceDatabase, de
aantallen uit SEC, ESEF en AFM, en de nieuwe valutaregel.

- Rekenmodel, boekjaren en koers / winst zijn bij alle 15 gelijk.
- Verdienkracht is bij 14 volledig gelijk. Bij Samsung verschilt alleen de tekst die de valutakeuze onderbouwt.
- De beurswaarde is exact gelijk bij Netflix, Disney, ASML, Bank of America, Micron, Alphabet, Nike, Genuine Parts,
  TotalEnergies en Microsoft.

| | Aantal straks | Beurswaarde nu | Straks |
|---|---:|---:|---:|
| Ahold Delhaize | 863.869.558 (AFM, 29-12-2026) | 31.786.366.884 | 31.453.490.607 |
| Sligro | 42.308.257 (AFM, 21-08-2026) | 414.198.229 | 398.120.698 |
| Shell Amsterdam | 5.729.497.530 (AFM, 30-09-2026) | 263.459.654.374 | 269.630.153.762 |
| ASR | 201.954.754 (AFM, 28-07-2026) | open | 16.750.127.297 |

Deze proef nam aan dat één soort in de AFM-melding het klassebewijs levert, zoals de spec nu vastlegt. Zonder die regel
blijft ASR open.

## Herkenning

Zoeken en ID Mapping zijn vergeleken met het Fundamentals-bestand van de 15 gevolgde aandelen. Naam, valuta, CIK en LEI
zijn bij alle 15 gelijk. Bij de andere 21 noteringen uit de eerdere proeven vonden beide bronnen precies deze notering.

- Bij Amerikaanse aandelen laten Zoeken en ID Mapping het ISIN leeg. ID Mapping gevraagd **op het ISIN** noemt de notering wel;
  dat is het bewijs voor de koppeling.
- SHEL.LSE noteert in GBX, zowel in Zoeken als nu.
- De [prijslijst](https://eodhd.com/pricing) noemt Zoeken en ID Mapping bij elk pakket. In de praktijk is dat pas te
  bevestigen als All-In-One is afgelopen.

## Sector en rekenmodel

Bestand: `compression/equities.bz2` in de repository, 19,6 MB, bijgewerkt op 1 januari 2027. Het heeft 123.308 noteringen
en bij 53.246 ISIN's een bedrijfsgroep.

Het rekenmodel klopt bij alle 36 beproefde noteringen, waaronder vijf banken en zes verzekeraars. Bij 47 ISIN's wijzen de
regels naar verschillende rekenmodellen. Van 28 andere aandelen was bij 26 een groep te vinden op ISIN, LEI of CIK. Avantium
en MFE niet; ID Mapping noemt bij MFE geen nummers.

De groepen die het rekenmodel `onderneming` krijgen: Basic Materials, Industrial Goods, Pharma, Biotech & Life Sciences,
Software & IT Services, Energy Production & Services, Hardware & Electronics, Health Care Equipment & Providers, Food, Drinks &
Tobacco, Consumer Goods & Apparel, Media, Entertainment & Internet, Leisure & Consumer Services, Transport & Logistics, Business
Services, Utilities, Retail, Automotive, Semiconductors, Telecommunications, Staples Retail en Household & Personal Care.

De indeling op **Mijn aandelen** voor de gevolgde aandelen waar zij wijzigt:

| | Nu | Straks |
|---|---|---|
| Ahold Delhaize, Sligro | Consumer Staples Distribution & Retail | Grocery & Drug Retail |
| ASML, Micron | Semiconductors & Semiconductor Equipment | Semiconductors & Chip Equipment |
| Shell, TotalEnergies | Oil, Gas & Consumable Fuels | Oil, Gas & Fuels |
| Alphabet | Interactive Media & Services | Internet Media & Services |
| Nike | Textiles, Apparel & Luxury Goods | Apparel & Luxury Goods |
| Genuine Parts | Distributors | Specialty Retail |
| Samsung | Consumer Discretionary · Household Durables | Information Technology · Electronic Components & Instruments |

## AFM-register

Bestand: [XML-export](https://www.afm.nl/export.aspx?type=f25d2ca1-b93c-4331-b025-85df328cd505&format=xml) van het register
geplaatst kapitaal, 9,7 MB, zonder aanmelding. `NieuweMeldingen` geeft per soort het ISIN, het geplaatste aantal, de
stemmen, de stemmen per aandeel en het gecertificeerde aantal. De datum staat als maand/dag/jaar.

Van 130 instellingen heeft de nieuwste melding bij 92 één soort met een positief aantal en bij 38 meer. Prosus, Stellantis,
Ferrari, Exor en Randstad staan er met meer soorten. Bij 11 van de 92 ontbreekt het ISIN, waaronder Vopak en Corbion; daar
is geen koppeling op ISIN en blijft het aantal open.

| | Geplaatst | Stemmen | Nieuwste melding |
|---|---:|---:|---|
| Airbus | 792.283.683 | 789.141.199 | 30-09-2026 |
| KPN | 3.774.762.403 | 3.772.121.708 | 15-09-2026 |
| ING | 2.873.308.933 | 2.873.308.933 | 08-07-2026 |
| BESI | 81.146.738 | 81.146.738 | 28-04-2022 |

De AFM kan achterlopen. Eind 2025 was de laatste melding van ING nog 4,1% hoger dan het nettoaantal in het jaarverslag.
Bij BESI is zij ruim vier jaar oud. Daarom toont AIMM de datum en toetst zij een melding van vóór het verslageinde.

## Verslaggevingsvaluta

Zonder de groepsbedragen van EODHD blijven bij Samsung 2020 en 2025 open en vallen de cijfers over die jaren weg. Het
verslag over 2025 bewijst voor 2024 dat KRW de verslaggevingsvaluta is: de omzet van 300.870.903 mln KRW is gelijk aan die in het verslag over
2024, terwijl de omrekening verschuift van 220.726 naar 211.600 mln USD. Met de regel uit de spec staan alle zes jaren
weer in KRW, met dezelfde bedragen als nu.

## Niet onderzocht

- De regels voor Amerikaanse controlecijfers zijn beproefd op de acht gevolgde Amerikaanse aandelen, niet op elke
  onderneming in de broncache.
- De 92 meldingen met één soort zijn niet stuk voor stuk vergeleken met het jaarverslag.
