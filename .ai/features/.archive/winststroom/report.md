# De winst als stroom

## Resultaat

De kaart *Waardoor verschilt de groepswinst van het bedrijfsresultaat?* toont per boekjaar één stroom.
Links komt binnen, rechts gaat eruit. Bedrijfsresultaat en groepswinst lopen op één lijn door, wat eraf
gaat is gearceerd. Erboven staat de groepswinst per 100 bedrijfsresultaat, eronder een knop per jaar met
dat getal. De tabel, *Bespreken* en het cijferpakket geven dezelfde bedragen met status en herkomst.

Shell 2021–2025 is gelijk aan de bronproef: alle zes bedragen per jaar en 93, 68, 64, 55 en 66 per 100.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Welke publicatie, en of plaats en teken van deelnemingen en rente bewezen zijn | [winstposten.py](../../../../backend/aimm/normalisatie/ondernemingen/winstposten.py) |
| Welke rentesoort eerst komt | [rentelast.py](../../../../backend/aimm/normalisatie/ondernemingen/rentelast.py), de regel zelf is ongewijzigd |
| Overig, het getal per 100, verlies, open en verschillen tussen jaren | [winstbrug.py](../../../../backend/aimm/analyse/winstbrug.py) |
| Beeld, tabel en tekst voor het cijferpakket | [winstbrug.tsx](../../../../frontend/app/verdienkracht/winstbrug.tsx) |

De nieuwe vorm staat in [design.md](../../../../docs/ontwerp/design.md). Normalisatie en analyse kregen een
nieuw versienummer, zodat opgeslagen uitkomsten opnieuw worden berekend uit de broncache.

## Bewijs per onderneming

Alle negentien ondernemingen uit het register van de broncache zijn volledig doorgerekend. Zeventien
hebben samen 131 bevestigde jaren, en elk van die jaren sluit exact op de groepswinst. Een post krijgt
alleen een eigen stroom als de rekenrelaties van het verslag, of de tegenproef van het afgeleide
bedrijfsresultaat, tonen dat hij buiten het bedrijfsresultaat valt en met welk teken hij meetelt.
Bedragen in miljoenen, in de valuta van het verslag, voor het nieuwste bevestigde jaar.

| Onderneming, jaar | Deelnemingen | Rente | Overig | Per 100 |
|---|---:|---:|---:|---:|
| Shell 2025 | +1.618 | −4.671 | +5.227 | 66 |
| Ahold Delhaize 2025 | +18 | −815, opgeteld met leaserente | +168 | 64 |
| Air Liquide 2024 | −1 | geen standaardpost | −418 | 70 |
| TotalEnergies 2025 | +2.553 | geen standaardpost | −1.511 | 62 |
| ASML 2025 | geen standaardpost | −118, financieringslasten | +440 | 85 |
| Iberdrola 2025 | geen standaardpost | −3.983, financieringslasten | +2.689 | 70 |
| Sligro 2024 | geen standaardpost | −18, financieringslasten | +4 | 56 |
| Disney 2026 | +328 | −1.906 | +749 | 71 |
| Ford 2025 | −3.153 | −1.254 | +1.746 | verlies |
| Micron 2022 | +4 | −189 | +58 | 90 |
| Philip Morris 2025 | +705 | −1.587 | +575 | 80 |
| Alphabet 2025 | geen standaardpost | −736 | +30.523 | 102 |
| Genuine Parts 2025 | geen standaardpost | −164 | −745 | 7 |
| Netflix 2025 | geen standaardpost | −777 | +172 | 82 |
| Nike 2026 | geen standaardpost | alleen een rentesaldo | +103 | 82 |
| UnitedHealth 2025 | geen standaardpost | −4.002 | −265 | 68 |
| Walmart 2026 | geen standaardpost | minstens −2.318 | +1.962 | 75 |
| LVMH, NextEra | open | open | open | open |

Bij *geen standaardpost* zit het bedrag in Overig en noemt de kaart de reden.

**Jaren die openblijven.** LVMH en NextEra hebben in geen enkel jaar een bevestigd bedrijfsresultaat.
Bij Micron vanaf 2023 sluit de nettowinst niet aantoonbaar aan. Bij Disney 2017 en Ford 2016–2018 is er geen
eenduidig bedrijfsresultaat, bij Genuine Parts 2017–2020 ontbreekt de winstbelasting en van Sligro
ontbreekt boekjaar 2020. De kaart toont dan *open* met de reden.

**NextEra 2025.** AIMM laat het bedrijfsresultaat open, omdat de levering in de broncache geen
rekenrelaties van het verslag bevat. Er is dus geen stroom, geen 64 per 100 en geen uitkomst van de
rentekeuze. De SEC-gegevens bevestigen de aangereikte bedragen en bevatten geen brutorente of
financieringslasten. Dat een bate erbij komt en een verlies uit deelnemingen of een negatief Overig
eraf gaat, bewaakt de test; Disney 2025, Genuine Parts 2025 en Ford 2025 laten het in echte cijfers zien.

## Airbus: vastloper hersteld

`sh scripts/opslagcontrole.sh` stopte bij Airbus (AIR.PA, `loop-65` #6) met `StopIteration`: 36 van 37 leveringen.

**Foute aanname.** De tegenproef van een afgeleid bedrijfsresultaat zou altijd bij een standaardpost voor winst
beginnen. Airbus begint bij een eigen subtotaal vóór financieel resultaat en belasting,
`airbus:ProfitLossBeforeFinancialResultAndIncomeTaxes`. De aanname besliste op twee plaatsen in `_grens` van
[winstposten.py](../../../../backend/aimm/normalisatie/ondernemingen/winstposten.py): waar de weg vanaf de winst
stopt, en welke termen buiten het bedrijfsresultaat vallen. Beide volgen nu het vertrekpunt dat de afleiding zelf
vooraan zet.

**Niet de oorzaak.** De keuze van de opgave in `_jaar` vond bij Airbus in elk jaar de juiste opgave. De
bevestigende publicaties komen in `jaarreeks.py` uit dezelfde opgaven met dezelfde periode, dus een terugval daar
zou nooit werken. Die regel is ongewijzigd.

**Uitkomst.** De jaren hoeven niet open te blijven: de rekenrelaties van Airbus bewijzen plaats en teken van
deelnemingen en brutorente. Miljoen EUR, het bedrijfsresultaat is afgeleid:

| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|
| Bedrijfsresultaat | −662 | 5.226 | 5.133 | 4.300 | 4.910 | 5.727 |
| Deelnemingen | +39 | +40 | +134 | +267 | +350 | +305 |
| Overig | −96 | +95 | +220 | +955 | +1.065 | +1.088 |
| Winstbelasting | −39 | −853 | −939 | −1.156 | −1.347 | −1.390 |
| Rentelasten | −411 | −334 | −412 | −753 | −900 | −770 |
| Groepswinst | −1.169 | 4.174 | 4.136 | 3.613 | 4.078 | 4.960 |
| Per 100 bedrijfsresultaat | verlies | 80 | 81 | 84 | 83 | 87 |

Controle voor 2025 uit de bron: Overig is beleggingsbaten 50 + rentebaten 710 + overig financieel 328 = 1.088.

**Bewijs na herstel.** De opslagcontrole is groen: 37 van 37. In alle 37 leveringen sluit elk bevestigd jaar
exact (182 jaren, met dubbele leveringen van dezelfde onderneming). Alleen bij Airbus verschilt het vertrekpunt
van de oude regel; de andere uitkomsten veranderen dus niet door dit herstel. De kaart van Airbus is niet apart op het
scherm bekeken.

## Schermproef

In de eigen testomgeving, met leveringen uit de broncache:

- Shell 5 en 10 jaar, elk jaar gekozen; 2020 toont *verlies* met de bedragen als tekst.
- Ford 2025 *verlies*, Micron 2023 *open* met de reden.
- Disney 2025: belastingbate +1.428 erbij, knop 103. De kaart noemt voor 2022 de andere winstbasis en
  voor 2026 de 53 weken.
- Genuine Parts en Walmart: stroom zonder Deelnemingen, met de reden.
- Bank of America: geen kaart. Cijferpakket van Shell: zes bedragen en het getal per 100, per jaar.
- 390 × 844: geen horizontale overloop. Tab, Enter en spatie kiezen een jaar. Ook in donker bekeken.

De testbestanden van de backend slagen, op de databasetests na, die zonder database worden overgeslagen.
De frontend bouwt met typecontrole en de architectuurcontrole vindt geen schendingen.
Eén test bewaakt dat de stroom sluit met alleen bewezen posten.

## Grenzen

- Bij Disney 2018–2020 bewijst het verslag de plaats van de rente niet. Zij zit dan in Overig.
- Staat een post met een verkeerd teken in dezelfde som als de deelnemingen, dan blijven ook de
  deelnemingen in Overig. Dat kost detail, maar geeft geen onjuiste stroom.
- Een gesprek met cijfers van vóór deze stap toont de oude kaart niet meer. De modelinvoer onder
  *Gebruikte cijfers* bewaart die cijfers als tekst.
