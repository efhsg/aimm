# Bronnenonderzoek Verdienkracht

**Onderzoeksdatum 16 december 2026.** De [interne controles](#interne-controles) ondersteunen een eerste verkenning met EODHD. De [tegenproef](#tegenproef) toont dat een volledige reeks
een verkeerde trend kan geven. In de eerste steekproef van acht bedrijven komen alle 34 marges op één decimaal overeen. Van de 68 bedragen komen er 63 exact overeen.
In 12 boekjaren wijkt de EODHD-datum af van het werkelijke boekjaareinde.

## Betekenis voor de belegger

De vijf bedragverschillen veranderen het zichtbare margeverloop niet. De keuze van de omzetdefinitie
kan dat wel doen. Bij Heineken scheelt het meenemen van accijnzen in 2025 bijna twee procentpunten.
Een afwijkende datum kan bij aanvulling gegevens uit het verkeerde boekjaar bijeenbrengen.
Zo eindigde Aholds boekjaar 2022 op 1 januari 2023.

De eerste steekproef ondersteunt EODHD als vertrekpunt. De tegenproef begrenst de [bronkeuze](spec.md#bronkeuze) voor Verdienkracht.
Zij toetst geen waardering. Kleine verschillen kunnen bij een ander gebruik wel gevolgen hebben.
Bewaar daarom de oorspronkelijke precisie en herkomst.

## Eerste steekproef herhalen

1. Gebruik de acht noteringen en de boekjaren uit de tabellen. De selectie omvat drie Nederlandse
   en vijf Amerikaanse ondernemingen, met onder meer accijnzen, herzieningen, verliezen en afwijkende boekjaren.
   Het is een gerichte steekproef. Heineken en ASML tellen alleen voor 2024 en 2025 mee.
2. Haal de jaarcijfers op met de [EODHD-koppeling](../../../../backend/aimm/koppelingen/eodhd.py).
   Gebruik bij een rechtstreekse aanvraag op `https://eodhd.com/api/fundamentals/{notering}`
   het formaat `json` en filter `Financials::Income_Statement::yearly`.
   Lees uit dezelfde jaarregel `date`, `currency_symbol`, `totalRevenue` en `operatingIncome`.
   Bewaar geen toegangssleutel in het rapport. De volledige leveringen van deze onderzoeksronde
   zijn niet gearchiveerd. De tabellen bewaren de vergeleken waarden.
3. Zoek voor de Nederlandse ondernemingen de geconsolideerde jaarbedragen in de vermelde publicaties.
   Gebruik voor Ahold de aangegeven herziene vergelijkingscijfers. Controleer de [definities van AIMM](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#de-24-gegevens),
   de valuta en de verslagperiode. Vergelijk geen kwartaalbedragen, segmenten of aangepaste winst met het jaarresultaat.
4. Open voor de Amerikaanse ondernemingen beide SEC-links onder de tabel. De SEC publiceert per
   financieel begrip een reeks via `companyconcept`. Gebruik `OperatingIncomeLoss` voor het bedrijfsresultaat
   en `RevenueFromContractWithCustomerExcludingAssessedTax` voor omzet, behalve bij McDonald's.
   Selecteer binnen `units.USD` de jaarregels met `frame` van `CY2021` tot en met `CY2025`.
   Controleer het periode-einde (`end`) en indieningsnummer (`accn`) van beide bedragen (`val`).
   De SEC kan een later verslag aan een jaar koppelen. Zoek dan de oorspronkelijke regel op
   nummer en periode, ook als het veld `frame` inmiddels ontbreekt. Dit is de selectie voor
   deze bedrijven. Een kalenderjaar alleen bewijst geen overeenkomst van verslagperioden.
5. Herleid de bedragen tot dezelfde schaal. Deel bedragen in hele valuta-eenheden door één miljoen.
   Vergelijk per boekjaar beide bedragen afzonderlijk zonder tolerantie. Bereken voor elke bron
   100 × bedrijfsresultaat / netto-omzet. Rond alleen het getoonde percentage af op één decimaal.
   Tel afwijkende datums afzonderlijk. Houd latere bronwijzigingen apart van de uitkomsten hieronder.

## Bedragverschillen in de eerste steekproef

Verschil in miljoenen = EODHD min verslag. De overige 63 bedragen zijn gelijk.

| Onderneming | Jaar | Gegeven | Verschil |
|---|---|---|---:|
| Ahold Delhaize | 2021 | Omzet | −1 EUR |
| Ahold Delhaize | 2024 | Omzet | +1 EUR |
| McDonald's | 2022 | Omzet | −0,4 USD |
| McDonald's | 2023 | Omzet | −0,3 USD |
| McDonald's | 2023 | Bedrijfsresultaat | −0,3 USD |

## Vergelijking per boekjaar

Bedragen in miljoenen van de vermelde valuta. Omzet betekent netto-omzet zonder afgedragen accijnzen.
Resultaat betekent gerapporteerd bedrijfsresultaat. De kolommen met ‘verslag’ gebruiken de publicatie
of de SEC-indiening onder de betreffende tabel. Het SEC-nummer verwijst naar beide bedragen.

### Ahold Delhaize · AD.AS · EUR

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2021 | 2021-12-31 | 2022-01-02 | 75.600 | 75.601 | 3.320 | 3.320 | 4,4% | 4,4% |
| 2022 | 2022-12-31 | 2023-01-01 | 86.984 | 86.984 | 3.768 | 3.768 | 4,3% | 4,3% |
| 2023 | 2023-12-31 | 2023-12-31 | 88.734 | 88.734 | 2.846 | 2.846 | 3,2% | 3,2% |
| 2024 | 2024-12-31 | 2024-12-29 | 89.357 | 89.356 | 2.784 | 2.784 | 3,1% | 3,1% |
| 2025 | 2025-12-31 | 2025-12-28 | 92.352 | 92.352 | 3.542 | 3.542 | 3,8% | 3,8% |

De [vaste levering van 14 december](../../../../backend/tests/AD.AS-2026-12-14.json) bevat dezelfde bedragen als de onderzochte levering.
Vergelijk de regels *Net sales* en *Operating income* in de geconsolideerde resultatenrekeningen
van [2022](https://media.aholddelhaize.com/media/jqwgchdo/annual-report-2022.pdf#page=190) voor 2021–2022,
[2024](https://aholddelhaize.com/digitalannualreport/2024/documents/Annual-report-2024---Ahold-Delhaize---Financial-statements.pdf#page=3) voor 2023
en [2025](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=212) voor 2024–2025.

Het [verslag over 2023](https://media.aholddelhaize.com/media/bbwfuqw5/annual-report-2023.pdf#page=200) vermeldde oorspronkelijk 88.649 miljoen omzet.
Ahold verplaatste 85 miljoen aan media- en data-inkomsten naar de omzet in de
[herziene vergelijking](https://aholddelhaize.com/digitalannualreport/2024/documents/Annual-report-2024---Ahold-Delhaize---Financial-statements.pdf#page=12).
Het bedrijfsresultaat bleef gelijk. De tabel gebruikt de herziene 88.734 miljoen.
De reeks bevat de herziening van 2023. Voor 2022 volgt zij het eerdere verslag. Eén levering garandeert dus geen uniforme presentatie.
De oorzaak van de verschillen van één miljoen in 2021 en 2024 staat niet vast.

### Heineken · HEIA.AS · EUR

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2024 | 2024-12-31 | 2024-12-31 | 29.821 | 29.821 | 3.517 | 3.517 | 11,8% | 11,8% |
| 2025 | 2025-12-31 | 2025-12-31 | 28.753 | 28.753 | 3.406 | 3.406 | 11,8% | 11,8% |

Gebruik *Net revenue* en *Operating profit* uit de [geconsolideerde resultatenrekening](https://www.theheinekencompany.com/sites/heineken-corp/files/2026-02/heineken-nv-2025-full-year-results.pdf#page=19).
Heineken trekt in 2025 al 5.504 miljoen accijnzen af van 34.257 miljoen omzet.
Met de bruto-omzet daalt de berekende marge van 11,8% naar 9,9%.
EODHD levert de netto-omzet. Een tweede aftrek zou de marge vertekenen.
Het [aangepaste bedrijfsresultaat](https://www.theheinekencompany.com/sites/heineken-corp/files/2026-02/heineken-nv-2025-full-year-results.pdf#page=26) van 4.385 miljoen valt buiten de definitie van AIMM.

### ASML · ASML.AS · EUR

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2024 | 2024-12-31 | 2024-12-31 | 28.262,9 | 28.262,9 | 9.022,6 | 9.022,6 | 31,9% | 31,9% |
| 2025 | 2025-12-31 | 2025-12-31 | 32.667,3 | 32.667,3 | 11.301,4 | 11.301,4 | 34,6% | 34,6% |

Gebruik de jaarkolommen *Total net sales* en *Income from operations* uit de
[US GAAP-resultatenrekening](https://ourbrand.asml.com/m/fded19d66e819e4b/original/Financial-statements-US-GAAP-Q4-2025.pdf#page=3).
De Amsterdamse notering sluit hier aan op Amerikaanse verslaggevingsregels.
Het [Europese verslag](https://ourbrand.asml.com/m/6ea363f69344ebd4/original/asml-2025-annual-report-based-on-ifrs.pdf#page=53) beschrijft onder meer verschillen bij ontwikkelingskosten.
Leid de verslaggevingsregels daarom niet af uit de beurs.

### Apple · AAPL.US · USD

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag | SEC-nummer |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2021 | 2021-09-30 | 2021-09-25 | 365.817 | 365.817 | 108.949 | 108.949 | 29,8% | 29,8% | 0000320193-23-000106 |
| 2022 | 2022-09-30 | 2022-09-24 | 394.328 | 394.328 | 119.437 | 119.437 | 30,3% | 30,3% | 0000320193-24-000123 |
| 2023 | 2023-09-30 | 2023-09-30 | 383.285 | 383.285 | 114.301 | 114.301 | 29,8% | 29,8% | 0000320193-25-000079 |
| 2024 | 2024-09-30 | 2024-09-28 | 391.035 | 391.035 | 123.216 | 123.216 | 31,5% | 31,5% | 0000320193-26-000026 |
| 2025 | 2025-09-30 | 2025-09-27 | 416.161 | 416.161 | 133.050 | 133.050 | 32,0% | 32,0% | 0000320193-26-000026 |

SEC-gegevens voor [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json) en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/OperatingIncomeLoss.json).
In 2025 levert EODHD voor `ebit` 132.729 miljoen en voor `operatingIncome` 133.050 miljoen.
Alleen het tweede bedrag komt overeen met het gerapporteerde bedrijfsresultaat.

### Microsoft · MSFT.US · USD

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag | SEC-nummer |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2021 | 2021-06-30 | 2021-06-30 | 168.088 | 168.088 | 69.916 | 69.916 | 41,6% | 41,6% | 0000950170-23-035122 |
| 2022 | 2022-06-30 | 2022-06-30 | 198.270 | 198.270 | 83.383 | 83.383 | 42,1% | 42,1% | 0000950170-24-132722 |
| 2023 | 2023-06-30 | 2023-06-30 | 211.915 | 211.915 | 88.523 | 88.523 | 41,8% | 41,8% | 0000950170-25-100235 |
| 2024 | 2024-06-30 | 2024-06-30 | 245.122 | 245.122 | 109.433 | 109.433 | 44,6% | 44,6% | 0001193125-26-323660 |
| 2025 | 2025-06-30 | 2025-06-30 | 281.724 | 281.724 | 128.528 | 128.528 | 45,6% | 45,6% | 0001193125-26-323660 |

SEC-gegevens voor [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000789019/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json) en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000789019/us-gaap/OperatingIncomeLoss.json).
Het [jaarverslag 2025](https://www.microsoft.com/investor/reports/ar25/index.html) rekent aandelenbeloningen al tot de operationele kosten. Trek ze niet opnieuw af.

### Amazon · AMZN.US · USD

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag | SEC-nummer |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2021 | 2021-12-31 | 2021-12-31 | 469.822 | 469.822 | 24.879 | 24.879 | 5,3% | 5,3% | 0001018724-24-000008 |
| 2022 | 2022-12-31 | 2022-12-31 | 513.983 | 513.983 | 12.248 | 12.248 | 2,4% | 2,4% | 0001018724-25-000004 |
| 2023 | 2023-12-31 | 2023-12-31 | 574.785 | 574.785 | 36.852 | 36.852 | 6,4% | 6,4% | 0001018724-26-000004 |
| 2024 | 2024-12-31 | 2024-12-31 | 637.959 | 637.959 | 68.593 | 68.593 | 10,8% | 10,8% | 0001018724-26-000004 |
| 2025 | 2025-12-31 | 2025-12-31 | 716.924 | 716.924 | 79.975 | 79.975 | 11,2% | 11,2% | 0001018724-26-000004 |

SEC-gegevens voor [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0001018724/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json) en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0001018724/us-gaap/OperatingIncomeLoss.json).
Ook in 2022, toen het bedrijfsresultaat meer dan halveerde, komen beide bedragen overeen.

### Intel · INTC.US · USD

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag | SEC-nummer |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2021 | 2021-12-31 | 2021-12-25 | 79.024 | 79.024 | 19.456 | 19.456 | 24,6% | 24,6% | 0000050863-24-000010 |
| 2022 | 2022-12-31 | 2022-12-31 | 63.054 | 63.054 | 2.334 | 2.334 | 3,7% | 3,7% | 0000050863-25-000009 |
| 2023 | 2023-12-31 | 2023-12-30 | 54.228 | 54.228 | 93 | 93 | 0,2% | 0,2% | 0000050863-26-000011 |
| 2024 | 2024-12-31 | 2024-12-28 | 53.101 | 53.101 | -11.678 | -11.678 | -22,0% | -22,0% | 0000050863-26-000011 |
| 2025 | 2025-12-31 | 2025-12-27 | 52.853 | 52.853 | -2.214 | -2.214 | -4,2% | -4,2% | 0000050863-26-000011 |

SEC-gegevens voor [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000050863/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json) en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000050863/us-gaap/OperatingIncomeLoss.json).
Beide bronnen tonen de kleine winst over 2023 en de verliezen over 2024 en 2025.

### McDonald's · MCD.US · USD

| Boekjaar | EODHD-datum | Einde verslag | Omzet EODHD | Omzet verslag | Resultaat EODHD | Resultaat verslag | Marge EODHD | Marge verslag | SEC-nummer |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2021 | 2021-12-31 | 2021-12-31 | 23.222,9 | 23.222,9 | 10.356 | 10.356 | 44,6% | 44,6% | 0000063908-24-000072 |
| 2022 | 2022-12-31 | 2022-12-31 | 23.182,6 | 23.183 | 9.371 | 9.371 | 40,4% | 40,4% | 0000063908-25-000012 |
| 2023 | 2023-12-31 | 2023-12-31 | 25.493,7 | 25.494 | 11.646,7 | 11.647 | 45,7% | 45,7% | 0000063908-26-000035 |
| 2024 | 2024-12-31 | 2024-12-31 | 25.920 | 25.920 | 11.712 | 11.712 | 45,2% | 45,2% | 0000063908-26-000035 |
| 2025 | 2025-12-31 | 2025-12-31 | 26.885 | 26.885 | 12.393 | 12.393 | 46,1% | 46,1% | 0000063908-26-000035 |

SEC-gegevens voor [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000063908/us-gaap/Revenues.json) en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000063908/us-gaap/OperatingIncomeLoss.json).
Gebruik hier `Revenues`. De SEC bevat voor 2022 zowel 23.182,6 als 23.183 omzet.
Voor 2023 staan er 25.493,7 en 25.494 omzet en 11.646,7 en 11.647 bedrijfsresultaat.
EODHD volgt de preciezere bedragen. De gekozen latere SEC-indieningen ronden op hele miljoenen af.
Daarom blijven deze drie verschillen in de telling staan.

## Tegenproef

De onafhankelijke review selecteerde gericht lastige gevallen. Deze uitbreiding van 16 december 2026
gebruikt de bewaarde EODHD-waarden uit de review en openbare rapportages. De uitkomsten zeggen
niets over de frequentie van fouten. Alle bedragen hieronder staan in miljoenen.

### Altria — een omgekeerde trend

Vergelijk MO.US met de [resultatenrekening 2021–2023](https://www.sec.gov/Archives/edgar/data/764180/000076418024000009/exhibit991financialstateme.htm)
en het [jaarverslag 2025, p. 58](https://www.sec.gov/Archives/edgar/data/764180/000076418026000052/annualreportaltriagroup25a.pdf#page=58).
De laatste kolom deelt het gerapporteerde bedrijfsresultaat door de omzet na aftrek van de vermelde accijnzen.
Dit is een inhoudelijke controle voor het onderzoek. Een automatische aftrek op basis van een veldnaam is onveilig.

| Jaar | Omzet EODHD | Resultaat EODHD | Omzet verslag | Accijnzen | Netto-omzet | Resultaat verslag | Marge EODHD | Marge netto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 26.013 | 11.560 | 26.013 | 4.902 | 21.111 | 11.560 | 44,4% | 54,8% |
| 2022 | 25.096 | 11.919 | 25.096 | 4.408 | 20.688 | 11.919 | 47,5% | 57,6% |
| 2023 | 24.483 | 12.318 | 24.483 | 3.981 | 20.502 | 11.547 | 50,3% | 56,3% |
| 2024 | 20.444 | 11.241 | 24.018 | 3.574 | 20.444 | 11.241 | 55,0% | 55,0% |
| 2025 | 20.139 | 9.899 | 23.279 | 3.140 | 20.139 | 9.899 | 49,2% | 49,2% |

De [SEC-omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000764180/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json)
bevat hier accijnzen ondanks de veldnaam. De [standaardreeks voor belastingen](https://data.sec.gov/api/xbrl/companyconcept/CIK0000764180/us-gaap/ExciseAndSalesTaxes.json)
levert voor deze vijf jaren geen bruikbare bedragen. De [SEC-winst](https://data.sec.gov/api/xbrl/companyconcept/CIK0000764180/us-gaap/OperatingIncomeLoss.json)
wijkt in 2023 af. Een automatische vergelijking signaleert dus het winstverschil en vanaf 2024 het omzetverschil.
Ze kan de nettoreeks niet zelfstandig bevestigen, ook niet voor 2021–2022, toen beide bronbedragen overeenkwamen.
Dit verschil vergt uitleg voordat een belegger de trend voor een oordeel gebruikt.

### Ferguson — dezelfde bedragen bij twee einddatums

FERG.US toont voor juli en december 2024 tweemaal 29.635 omzet en 2.652 bedrijfsresultaat.
In 2025 herhaalt dit zich met 30.762 en 2.606. De [SEC-bedrijfsgegevens](https://data.sec.gov/api/xbrl/companyfacts/CIK0002011641.json)
bevatten in indiening `0002011641-26-000006` onder `Revenues` en `OperatingIncomeLoss` drie verschillende perioden.

| Begin | Einde | Omzet USD | Resultaat USD | Betekenis |
|---|---|---:|---:|---|
| 01-08-2024 | 31-07-2025 | 30.762 | 2.606 | Volledig boekjaar |
| 01-08-2024 | 31-12-2024 | 12.279 | 916 | Vergelijkende vijf maanden |
| 01-08-2025 | 31-12-2025 | 12.833 | 1.099 | Overgangsperiode |

Alle drie staan in één overgangsverslag (10-KT). Selectie op formuliertype of eindjaar alleen faalt.
De juli-regel van 2026 (8.751 en 893) bewijst geen volledig jaar. De decemberregel van 2026
(31.887 en 2.872) ligt na de onderzoeksdatum. Geen van beide hoort hier als afgesloten jaar in de grafiek.
De 898 uit de review is `ebit`, geen `operatingIncome`.

### Vergelijkbare gevallen

| Notering 2025 | Valuta | Omzet EODHD | Resultaat EODHD | Resultaat verslag | Bevinding |
|---|---|---:|---:|---:|---|
| PHIA.AS | EUR | 17.834 | 1.648 | 1.424 | Marge 9,2% tegenover 8,0% |
| ABI.BR | USD | 59.320 | 15.650 | 15.405 | Marge 26,4% tegenover 26,0% |
| TAP.US | USD | 11.140,8 | −2.340,9 | −2.336,9 | Beide marges ronden af op −21,0% bij dezelfde netto-omzet |

- Philips. De [Europese indiening](https://filings.xbrl.org/H1FJE8H61JGM1JSGM897/2025-12-31/ESEF/NL/0/phia-2025-12-31-1-en.json)
  en de Amerikaanse indiening bevestigen [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000313216/ifrs-full/Revenue.json)
  en [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000313216/ifrs-full/ProfitLossFromOperatingActivities.json).
  Het Europese omzetveld heet hier `RevenueFromContractsWithCustomers`. De veldnaam verschilt per publicatie.
- AB InBev. Het Amerikaanse jaarverslag bevat dezelfde [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0001668717/ifrs-full/Revenue.json)
  en een ander [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0001668717/ifrs-full/ProfitLossFromOperatingActivities.json).
  Bij beide Europese ondernemingen komen de onderzochte SEC-bedragen over 2023 en 2024 wel overeen met EODHD.
  De oorzaak van de verschillen in 2025 blijft open.
- Molson Coors. De [omzet](https://data.sec.gov/api/xbrl/companyconcept/CIK0000024545/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json)
  van 13.040,3 minus [accijnzen en verkoopbelastingen](https://data.sec.gov/api/xbrl/companyconcept/CIK0000024545/us-gaap/ExciseAndSalesTaxes.json)
  van 1.899,5 verklaart de EODHD-omzet. Het [bedrijfsresultaat](https://data.sec.gov/api/xbrl/companyconcept/CIK0000024545/us-gaap/OperatingIncomeLoss.json)
  verschilt met 4 miljoen. De gelijke afgeronde marge verklaart dat verschil niet.
- ING (INGA.AS) heeft als bedrijfstak `Banks - Diversified`. De verhouding springt van 18,4% in 2022
  naar 59,8% in 2023. De uitsluiting volgt uit het gegevenskader, ongeacht de oorzaak van de sprong.
- Exxon (XOM.US) levert bij EODHD 39.652 bedrijfsresultaat over 2024. De review vond bij Exxon
  en Shell geen overeenkomstig subtotaal. Een ontbrekend standaardveld bewijst op zichzelf
  niet hoe de leverancier rekent. Noem zo'n bedrag alleen een leverancierscijfer.

## Onderzochte tweede bronnen

1. Lees naast de jaarregels de codes `General.CIK` en `General.LEI` uit dezelfde EODHD-levering.
   De SEC-code CIK klopte voor MO.US, FERG.US en TAP.US. PHIA.AS en ABI.BR gaven hiervoor `NA`.
   Hun Europese ondernemingscodes (LEI) kwamen overeen met de ISIN-registratie bij GLEIF.
   De SEC-controle van deze twee Europese bedrijven gebruikte apart opgezochte codes voor het onderzoek.
2. SEC. Lees in [companyfacts](../../../../backend/aimm/koppelingen/sec.py) per valuta de feiten uit dezelfde
   indiening met dezelfde begin- en einddatum. De proef met Ferguson bevestigt dit rechtstreeks.
   De andere Amerikaanse controles gebruikten de gelinkte afzonderlijke begrippen.
   Gebruik voor US GAAP de twee onderzochte omzetbegrippen uit de eerste steekproef en
   `OperatingIncomeLoss`. Tegenstrijdige kandidaten geven geen eenduidige keuze.
3. Europa. Zoek via de [ESEF-koppeling](../../../../backend/aimm/koppelingen/esef.py) op LEI.
   Controleer bij de geconsolideerde feiten onderneming, periode, eenheid en afwezigheid van segmentuitsplitsingen.
   De velden `ifrs-full:Revenue` of `ifrs-full:RevenueFromContractsWithCustomers` en
   `ifrs-full:ProfitLossFromOperatingActivities` leverden bruikbare voorbeelden.
   De eindgrens 1 januari 2026 om 00.00 uur in de Philips-indiening sluit 2025 af.

De Europese route werkte gedeeltelijk. Het register gaf ook verbindingsfouten bij Ahold en AB InBev.
De downloadlimiet van het onderzoeksinstrument kapte Philips na 1.000.000 bytes af.
Beide benodigde feiten stonden in het ontvangen deel. Dat bewijst geen volledige verwerking van het bestand.
Ook latere wijzigingen in verslaggevingsregels kunnen de vergelijkbaarheid beïnvloeden.

De herbeoordeling liet zien waarom een tweede bron in deze stap geen automatische
beslissing rechtvaardigt. Bij ASML kunnen US GAAP en IFRS verschillende bedragen opleveren.
Bij Altria kunnen twee bronnen dezelfde bruto-omzet geven. Bij Molson Coors bestaan
verschillende omzetvelden naast elkaar. Een overeenkomst bewijst de definitie niet.
Een verschil rechtvaardigt evenmin een bronwisseling. Bewaar dit onderzoek als referentie.

## Interne controles

**Onderzoeksnotitie van 16 december 2026.** De proeven hieronder onderzochten onder meer
een waarschuwing bij een groot verschil tussen omzet, kostprijs en brutowinst.
De [spec](spec.md#bronkeuze) bepaalt wat AIMM hiervan gebruikt.
De [tegenproef](#tegenproef) blijft relevant als onafhankelijke meetlat voor het onderzoek.

### Opzet

Neem de vijf nieuwste jaarregels per notering, aflopend op brondatum, vóór uitsluiting.
De bewaarde reviewleveringen betreffen ABI.BR, AD.AS, FERG.US, MO.US, PHIA.AS, PRX.AS,
SHELL.AS, TAP.US en XOM.US. Aanvullende EODHD-opvragingen betreffen HEIA.AS, ASML.AS,
AAPL.US, MSFT.US, AMZN.US, INTC.US, MCD.US, WMT.US, SAP.XETRA, ULVR.LSE en V.US.
Dit zijn 100 regels bij 20 ondernemingen. De vijf regels van Ferguson bevatten dubbele jaren.
De overige reeksen lopen over 2021–2025 of 2022–2026. De volledige leveringen zijn niet
meegeleverd. Herhaling met een actuele levering kan andere waarden geven.

Controleer de classificatie apart. EODHD gaf voor INGA.AS en NN.AS respectievelijk
`Banks` en `Insurance`. Bij V.US was de groep `Financial Services`. Zo blijft Visa binnen het model.

### Perioden

De vijf Ferguson-regels vallen op door dubbele labels, een toekomstige datum, ontbrekende valuta
of een vroege `filing_date`. Er blijven 95 regels over voor de rekencontroles.
Dit kost ook bruikbare informatie. Het werkelijke juli-boekjaar 2025 is zonder tweede bron
onvoldoende te onderscheiden van de decemberregel. Geef een reden als geen betrouwbaar jaarpunt resteert.

Bij Ahold ligt `filing_date` twee en drie dagen vóór de brondatum. Bij Ferguson zijn de
overeenkomstige verschillen voor december 2024 en 2025 respectievelijk 97 en 96 dagen.
De grens van 14 dagen laat kleine verschuivingen toe. Iedere grens tussen deze groepen
kan op deze voorbeelden goed uitvallen. De grens is geen bewijs van de duur van een periode.
Ontbrekende valuta bewijst evenmin een deelperiode. De specificatie kiest dan voor terughoudendheid.

### Aansluiting binnen de jaarregel

Deel het absolute verschil door de positieve omzet. Tel voor beide controles een signaal
vanaf 0,1% van de omzet. Deze praktische grens negeert de kleine verschillen bij Ahold,
Prosus en SAP. Het is geen boekhoudnorm. De grens gaat over de omvang van het verschil
en zegt niets over het exacte effect op het percentage.

| Verschil in dezelfde jaarregel | Exact nul | Onder de grens, ongelijk aan nul | Signaal | Keuze |
|---|---:|---:|---:|---|
| Omzet − kostprijs − brutowinst | 88 | 5 | 2 | Alleen waarschuwen |
| Brutowinst − operationele kosten − bedrijfsresultaat | 74 | 6 | 15 | Weglaten |

De proeven gebruiken `totalRevenue`, `costOfRevenue`, `grossProfit` en voor de tweede proef
`totalOperatingExpenses` en `operatingIncome`. De tweede berekening signaleert ook Amazon 2021–2023 en Intel 2023.
De SEC bevestigde de jaarbedragen van die vier gevallen. Een afwijkende indeling van kosten
kan de aansluiting verstoren.

| Altria, miljoenen USD | Omzet | Kostprijs | Brutowinst | Verschil |
|---|---:|---:|---:|---:|
| 2021 | 26.013 | 7.119 | 13.992 | 4.902 |
| 2022 | 25.096 | 6.442 | 14.246 | 4.408 |
| 2023 | 24.483 | 10.199 | 14.284 | 0 |

De eerste twee verschillen zijn precies de accijnzen. In 2023 sluit de som ondanks de
ongeschikte omzet en het afwijkende resultaat. De controle mist ook Philips en AB InBev
in 2025. Van deze vijf bekende afwijkende jaarmarges signaleert ze er twee.
Gebruik de verschillen nooit om de invoer te corrigeren.

### Aanvullende onafhankelijke controle

De onafhankelijke review van 16 december 2026 onderzocht 24 ondernemingen en vijf extra
Europese ondernemingen. De onderstaande EODHD-waarnemingen komen uit die review.
Ze staan los van de telling van 100 jaarregels hierboven.

- **Philip Morris (PM.US), 2021.** EODHD vermeldde in miljoenen USD een omzet van 31.405,
  een kostprijs van 2.807, een brutowinst van 5.297 en een bedrijfsresultaat van 2.947.
  Het verschil is 31.405 − 2.807 − 5.297 = 23.301 miljoen, ofwel 74,2% van de omzet.
  De berekende marge is 9,4%. Volgens de reviewer combineerde de leverancier jaaromzet met kwartaalbedragen.
  De controle signaleert de afwijking. Uit de som alleen blijkt niet welk bedrag onjuist is.
  De onderzochte waarschuwing betrof daarom ook het bedrijfsresultaat en de vergelijkbaarheid van de reeks.
- **Diageo (DGE.LSE), 2022.** De regel met brondatum 1 juli 2022 miste `currency_symbol`.
  Toon **Valuta onbekend** en laat de marge voor dat jaar open. Gebruik de beursvaluta niet als vervanging.
  De overige bruikbare jaren blijven vergelijkbaar als er geen andere beperking geldt.

De reviewer vond bij alle 29 ondernemingen een ingevulde bedrijfsgroep.
De proef geeft dus geen uitsluitsel over de frequentie van ontbrekende classificaties.

### Kwartalen als alternatief

Vergelijk de jaarmarge met de som van vier bedrijfsresultaten gedeeld door de som van
vier omzetten. Neem uit `Financials.Income_Statement.quarterly` één regel voor de eindmaand
en voor drie, zes en negen maanden eerder. Vereis beide bedragen en dezelfde valuta.
De maandkeuze bewijst niet dat iedere regel precies drie maanden bestrijkt.

| Selectie | Jaarregels | Vier bruikbare regels | Verschil vanaf 0,1 procentpunt |
|---|---:|---:|---:|
| Eerste steekproef uit dit rapport | 34 | 32 | 1 |
| MO.US, PHIA.AS, ABI.BR en TAP.US, 2021–2025 | 20 | 20 | 7 |
| Vijf recentste regels voor de overige zeven noteringen hieronder | 35 | 29 | 12 |
| Totaal | 89 | 81 | 20 |

De laatste groep omvat SAP.XETRA, ULVR.LSE, WMT.US, V.US, PRX.AS, SHELL.AS en XOM.US.
De eerste groep gebruikt de oorspronkelijke jaren, inclusief 2021 voor Apple en Microsoft.
De acht onbruikbare vergelijkingen betroffen Heineken, Unilever, Prosus en Shell.

De vergelijking signaleert Altria 2021–2023 en Philips 2025. Bij Altria 2023 verschilt de
jaaromzet 3.981 miljoen en het bedrijfsresultaat 771 miljoen van de kwartaalsommen.
Bij Philips verschilt het resultaat 117 miljoen. Het verschil met het jaarverslag bedraagt
echter 224 miljoen. Bij AB InBev 2025 blijft het margeverschil met de kwartaalsom onder de grens.
Ook Intel 2021 geeft een signaal ondanks bevestigde jaarbedragen.

De kwartaalvergelijking mist dekking en vraagt extra interpretatie van perioden.
Ze blijft buiten de bouw. Niet alle meldingen zijn onafhankelijk onderzocht.
De gerichte selectie geeft geen algemeen betrouwbaarheidspercentage voor EODHD.
