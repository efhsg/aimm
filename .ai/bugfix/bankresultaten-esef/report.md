# Verdienkracht van banken bij verschillende opbouwen van de resultatenrekening

## Symptoom

Bij Nordea en Santander ontbreken alle kostenratio’s over 2021–2025. De belegger kan
de ontwikkeling van de bedrijfskosten per 100 aan inkomsten niet volgen. Ook de
ontleding van het rendement die inkomsten gebruikt valt weg. De [proef van 03c](../../features/.archive/03c-afgeleide-bankcijfers/implementation/report.md)
gaf voor 2025 nog 46,03% en 42,12%.

Bronproef op 23 december 2026 op main (32164dd). Via Opslag de opgeslagen leveringen
van NL0011540547, NL0011821202, FI4000297767 en ES0113900J37 genormaliseerd en
geanalyseerd. De kostenratio staat vast voor 9 van 20 bankjaren, het rendement vóór
belasting op gemiddeld eigen vermogen voor 17. ABN AMRO heeft vijf kostenratio’s,
ING vier (2022 open). Deze aantallen beschrijven de proef, geen dekkingsnorm.

## Oorzaak

[09d](../../features/.archive/09d-naamregels/implementation/report.md) schrapte terecht
de beslissingen op basis van namen van eigen begrippen. De resterende
[bankregels](../../../backend/aimm/normalisatie/banken.py) verlangen soms ook voor
posten buiten een totaal een specifieke verankering. Bij de brutobatenroute blokkeert
onzekerheid over de baten ook de afzonderlijke toets van de kosten.

- **Nordea 2025**, ESEF FI/0. Het gerapporteerde totaal van 11.743 miljoen EUR
  (`RevenueAndOperatingIncome`) omvat de nettorente. Daar gaat 5.405
  (`OperatingExpense`) af. Van 6.338 naar 6.316 vóór belasting volgen nog
  −1 op financiële activa en −21 aan kredietverliezen. De eerste post heeft in de
  optelling gewicht +1 en is verankerd aan een waarderesultaat. De huidige toets
  verlangt daar een kredietverliesanker. De [jaarresultaten](https://www.nordea.com/en/press/2026-01-29/fourth-quarter-and-full-year-results-2025)
  bevestigen 5.405 / 11.743.
- **Santander 2025**, ESEF ES/0 en GB/0. Onder de winst vóór belasting staan
  `GrossProfit` 58.670, `AdministrativeExpense` 21.533 en
  `DepreciationAndAmortisationExpense` 3.178 miljoen EUR. De beheerskosten omvatten
  13.633 personeel en 7.900 overige beheerskosten. Twee andere resultaatposten
  hebben alleen een breed winstanker. Dat bewijst geen verkoopresultaat.
  De [groepsrekening](https://www.santander.com/content/dam/santander-com/en/documentos/informacion-sobre-resultados-semestrales-y-anuales-suministrada-a-la-sec/2026/sec-2025-annual-20-f-2025-en.pdf#page=633)
  geeft 24.711 / 58.670 op gerapporteerde basis. De aangepaste ratio van de bank
  heeft een andere grondslag.

## Gewenst gedrag

Herstel de generieke normalisatie van inkomsten en bedrijfskosten voor banken
volgens [de economische definities](../../../docs/theorie/banken/doel-en-gegevens.md).
Onderzoek per presentatiewijze wat de rechtstreeks gerapporteerde standaardtotalen,
de samenstelling en de plaats in de rekenrelaties van dezelfde publicatie bewijzen.
Beoordeel inkomsten en kosten afzonderlijk. Een onbekende post buiten een totaal
hoeft alleen te blokkeren wat daardoor werkelijk onzeker wordt. Bewaak ook de
omgekeerde fout, zoals een onvolledige batenpost of kredietverliezen in kosten.
Een sluitende som op zichzelf volstaat niet.

Behoud bron, periode, valuta, herzieningen en de bestaande publicatiekeuze.
Gebruik geen namen van extensies, tekstbedragen of uitzonderingen per bank.
Behoud betrouwbaar resultaat vóór belasting, rendement en Prijs. Laat opgeslagen
leveringen zonder nieuwe opvraag profiteren. Aandelenklassen, boekwaarde en nieuwe
maatstaven vallen buiten deze reparatie.

## Acceptatie

1. Open Verdienkracht voor Nordea en Santander over vijf jaar. Controleer in
   Bekijk bedragen de bron en de optelling van 2025. Verwacht bij bewezen
   grondslag 46,03% en 42,12%. Blijft een bedrag open, toon in de Loop aan welke
   economische onzekerheid het oordeel nog verhindert. Behoud zelfstandig bewezen
   bedragen. De referentiecijfers zijn geen bewijs voor een softwarebeslissing.
2. Vergelijk op dezelfde opgeslagen invoer 2021–2025 voor alle vier banken en meld
   de gewonnen, behouden en open uitkomsten. Let bij Nordea 2022 en Santander
   2023 en 2024 op herzieningen. Santander rapporteert voor 2024 oorspronkelijk
   26.034 / 61.876 en in het verslag van 2025 25.149 / 58.380. Meng die niet.
3. ABN AMRO en ING behouden voor 2025 respectievelijk 64,36% en 54,63%.
   Controleer bij de andere beschikbare bankpublicaties, ook Amerikaanse, dat de
   bestaande vergelijkingen standhouden. Gebruik een tegenproef als die een
   aannemelijke fout in het beleggersoordeel blootlegt. Stop als verdere
   uitzonderingen dat oordeel niet wezenlijk verbeteren.
