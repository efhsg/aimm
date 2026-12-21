# ExxonMobil — welke omzet hoort bij het bedrijfsresultaat?

Bronproef van 20 december 2026 voor [09g](../../.ai/features/.archive/09g-bedrijfsresultaat/spec.md).
Bedragen in miljoenen USD. Getoetst aan drie SEC/XBRL-indieningen, met de
normalisatie van `018047c` als uitgangspunt.

**Advies.** Gebruik bij deze presentatie de bedrijfsomzet uit de toelichting
als ook de geografische opgave voor de hele groep het bedrag bevestigt.
Daarmee levert de formule
van 09g over 2025 een **afgeleid bedrijfsresultaat van 33.938**, een marge van
**10,48%** en een ROCE vóór belasting van **8,93%**. De marge daalde van
16,06% in 2022 naar 10,48% in 2025. De cijfers alleen onderscheiden het
effect van de energieprijzen niet van een verandering van concurrentiepositie.

## Waarom het bedrag open bleef

De [groepsstaat 2025](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/R3.htm)
toont onder hetzelfde XBRL-begrip `Revenues` drie verschillende posten en
hun totaal. De [SEC-lezer](../../backend/aimm/normalisatie/lezers/sec.py)
kan feiten met dimensies lezen. De [bestaande selectie](../../backend/aimm/normalisatie/ondernemingen/segmenten.py)
neemt deze omzetuitsplitsing niet mee. Bij herberekening met Companyfacts
en de bijlagen gebruikt AIMM 332.238 als omzet. Daarin zitten ook 5.064
deelnemingsresultaat en 3.269 overige baten. De omloop is daardoor **87,45**
in plaats van **85,26** per 100 aangewend kapitaal.

De eerste proef vroeg een optelling van de drie posten in de rekenrelaties
van de groepsstaat. [XBRL Calculations, §5](https://www.xbrl.org/Specification/calculation-1.1/REC-2023-02-22/calculation-1.1-REC-2023-02-22.html)
toetst berekeningen binnen dezelfde dimensies. De drie posten hebben juist
verschillende dimensiewaarden. De optelsom alleen bewijst hun betekenis niet.

## Welk bewijs de toelichting toevoegt

In de [10-K van 18 februari 2026](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231.htm)
staat in noot 3, *Disclosures about Segments and Related Information*, tabel
*Sales and other operating revenue*, een tweede uitsplitsing. De
[XBRL-feiten](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231_htm.xml),
[presentatie](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231_pre.xml)
en [rekenrelaties](https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231_cal.xml)
geven voor 2025 de volgende aansluiting.

1. In de toelichting tellen de standaardposten
   `RevenueFromContractWithCustomerExcludingAssessedTax` (f-1044, 226.909) en
   `RevenueNotFromContractWithCustomerExcludingInterestIncome` (f-1047, 96.996)
   samen tot `Revenues` (f-1050, 323.905). De tweede post betreft vooral fysiek
   afgewikkelde grondstoffencontracten. Alleen klantcontracten nemen zou bijna
   30% van de bedrijfsomzet missen.
2. Het totaal is hetzelfde feit als f-68 in de groepsstaat, met dezelfde
   onderneming, periode, valuta en hetzelfde lid op `srt:ProductOrServiceAxis`.
   De twee overige leden f-71 en f-74 sluiten samen met f-68 aan op f-77.
   De herhaling van 323.905 telt één keer.
3. Eén productgroep kan óók zo'n uitsplitsing hebben. De geografische
   groepsopgave in noot 3 (f-1053, zonder productdimensie) geeft voor externe
   omzet in de VS en alle andere landen samen **137.639 + 186.266 = 323.905**
   (f-1054, f-1057 en f-1060). De [FASB-grondslag voor geografische informatie](https://storage.fasb.org/aop_FAS131.pdf#page=10)
   vraagt deze uitsplitsing voor de onderneming als geheel. Canada is een
   deel van het buitenlandse bedrag. Het telt niet nogmaals mee.
4. De lasten f-104 bevatten de rente f-98 en de overige pensioen- en
   uitkeringskosten f-95 buiten de diensttijdkosten, zoals bij
   [Chevron](../../.ai/features/.archive/09g-bedrijfsresultaat/spec.md#onderbouwing-en-bronproef).
   Vanuit de omzet volgt **323.905 − 290.970 + 603 + 400 = 33.938**.
   Vanuit de winst vóór belasting volgt **41.268 + 603 + 400 − 5.064 − 3.269 = 33.938**.
5. Gemiddeld aangewend kapitaal is ((453.475 − 70.307) + (448.980 − 72.330)) / 2
   = 379.909 (f-175, f-176, f-183 en f-184). Gebruik dezelfde bedrijfsomzet
   voor marge en omloop. *Income and Other Taxes* (f-482) sluit belastingen
   geïnd namens de overheid uit. Andere heffingen staan zowel in de omzet
   als in de lasten. Dit beperkt de vergelijking van marges tussen
   bedrijven. Het saldo en de ROCE veranderen niet door gelijke aftrek aan beide kanten.

## Herhaling en externe vergelijking

Met de bestaande SEC-lezer en een tijdelijke selectie van omzetfeiten op de
productas en de geografische as zijn de [10-K over 2023](https://www.sec.gov/Archives/edgar/data/34088/000003408824000018/xom-20231231.htm),
[2024](https://www.sec.gov/Archives/edgar/data/34088/000003408825000010/xom-20241231.htm)
en 2025 doorgerekend. Alle negen jaarwaarnemingen sluiten via beide routes.
De geografische totalen sluiten ook aan. De overlappende jaren geven dezelfde bedragen.

| Jaar | Klantcontracten | Buiten ASC 606 | Bedrijfsomzet | Totale baten | Bedrijfsresultaat 09g | Marge |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | 228.968 | 47.724 | 276.692 | 285.640 | 24.019 | 8,68% |
| 2022 | 304.758 | 93.917 | 398.675 | 413.680 | 64.028 | 16,06% |
| 2023 | 256.455 | 78.242 | 334.697 | 344.582 | 44.461 | 13,28% |
| 2024 | 245.143 | 94.104 | 339.247 | 349.585 | 39.652 | 11,69% |
| 2025 | 226.909 | 96.996 | 323.905 | 332.238 | 33.938 | 10,48% |

[Sure Dividend, p. 3](https://www.suredividend.com/wp-content/uploads/2026/11/XOM-2026-11-04.pdf#page=3)
toont voor vier van de vijf jaren hetzelfde bedrijfsresultaat. In 2023 is
43.747 precies 714 lager, het bedrag van de overige pensioen- en
uitkeringskosten in dat jaar. [S&P Global via
Stock Analysis](https://stockanalysis.com/stocks/xom/financials/income-statement/)
gebruikt dezelfde bedrijfsomzet maar toont 35.393 bedrijfsresultaat in 2025.
Het verschil sluit rekenkundig aan als 33.938 + 1.855 afwaarderingen − 400
overige pensioen- en uitkeringskosten. S&P toont de afwaardering apart onder
het bedrijfsresultaat. De precieze verwerking van de 400 is daarmee niet
bewezen. De gepubliceerde uitkomsten zijn vergelijkingsmateriaal.

## Grens van de generieke afleiding

Laat 09g voor dit geval de omzet uit dezelfde publicatie gebruiken. Vereis
één aansluiting tussen de standaardposten voor contractsoort, het totaal van
de geografische groepsopgave voor externe klanten en dezelfde omzetpost in de
groepsstaat. De overige bedragen op de productas moeten samen het verschil
met de totale baten verklaren. Behoud de controles van 09g op de lasten
en de voorrang van een passend gerapporteerd bedrijfsresultaat.

De bedragen zijn met de lezer getoetst. De reikwijdte van de geografische
groepsopgave is ook in de gepubliceerde tabel gecontroleerd. Twee geografische
bedragen binnen één productgroep bewijzen op zichzelf geen groepsomzet.
Als de groepsdekking niet eenduidig blijkt, houd de afleiding open. Geef
dan ook de bredere baten niet zonder meer als netto-omzet weer.

De selectie op contractsoort gaf dezelfde uitkomst na hernoemen van de eigen
XBRL-leden en kostenbegrippen in een tijdelijke kopie van 2025. Bij een
ontbrekende post, een afwijkend bedrag of twee passende uitsplitsingen viel
de selectie weg. Bij [Chevron](https://www.sec.gov/Archives/edgar/data/93410/000009341026000078/R3.htm)
werd deze route niet geselecteerd. Daar volstaat de groepsstaat. Dit is bewijs
voor één terugkerende presentatie bij één uitgever. Voor deze stap volstaan
de bestaande bijlagen. Vermijd een algemene zoekfunctie over alle dimensies,
het optellen van segmenten en regels op basis van bedrijfsnamen.
