# Stap 06 — Winstkwaliteit

**Status:** accepted

## Resultaat

**Hoeveel van de groepswinst zie ik terug in kas en waardoor verandert dat?**

Bij een reguliere onderneming zie ik in **Verdienkracht** onder de bestaande
grafieken één tabel **Van winst naar kas**. De keuze voor vijf of tien jaar
geldt ook hier. Per boekjaar volg ik de groepswinst via de operationele kasstroom
naar de historische vrije kasstroom. Ik zie het verschil vóór investeringen, de afzonderlijke
betalingen die er nog afgaan en de aandelenbeloning als toelichting.

Ik vergelijk de groepswinst afzonderlijk met **kas na gerapporteerde investeringen**
en met **historische vrije kasstroom AIMM**. Per vergelijking bepaalt het recentste
vergelijkbare paar de valuta en grondslag. Beide bedragen worden over precies
dezelfde passende jaren opgeteld. Bij minder dan twee passende jaren zie ik
voor die vergelijking alleen jaarbedragen. Een ontbrekende leaseaflossing of
rentebetaling blokkeert alleen de uitkomsten waarvoor die nodig is.
Ik zie welke jaren meetellen, waarom een jaar afvalt of een bedrag ontbreekt
en welke ontwikkeling wel te beoordelen is. Via **Bekijk bedragen** vind ik de bronposten, publicatie,
periode en valuta terug. De tabel verklaart verschillen voor zover de cijfers
dat toelaten. Een daling door hogere investeringen krijgt geen automatisch oordeel.

## Bewezen oplossing

[Morningstar](https://admainnew.morningstar.com/WebHelp/glossary_definitions/quicktakes/STKCashFlows.htm)
trekt gerapporteerde kapitaalinvesteringen af van de operationele kasstroom.
[Amazon](https://www.sec.gov/Archives/edgar/data/1018724/000101872422000005/amzn-20211231.htm)
toont daarnaast een uitkomst na aflossingen. De eerste tussenstand laat zien
hoeveel kas resteert vóór eventuele aanvullende betalingen.

Bij US GAAP heeft de gerapporteerde groepswinst voorrang. Gebruik `NetIncomeLoss`
alleen als de geconsolideerde resultatenrekening (groepswinst vóór belasting
min belasting) én de aansluiting op de operationele kasstroom dit voor dezelfde
periode en valuta bevestigen. Een afwijkend minderheidsbelang sluit dit uit.
Tel bruto kasuitgaven voor materiële en afzonderlijk gemelde immateriële
bedrijfsmiddelen eenmaal. Een algemene post overige investeringskasstromen
blokkeert de gerapporteerde aankopen niet en telt zelf niet mee.

Volg [S&P Global via Stock Analysis](https://stockanalysis.com/quote/ams/AD/financials/cash-flow-statement/)
voor de vrije kasstroom na leases. Trek van de operationele kasstroom de bruto
investeringen en leasebetalingen af. Voor de vergelijking met winst na rente
trekt AIMM ook de betaalde leningrente af. Tel bij leases en rente alleen
betalingen mee die nog buiten de operationele kasstroom vallen.

Praktijkproef met de [ESEF-cijfers van Ahold Delhaize](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
uit het jaarverslag 2025, inclusief vergelijkend boekjaar 2024. [Noot 28](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=260)
bevestigt dat de betaling op leaseverplichtingen hoofdsom én leaserente omvat.
Deze betaling en de leningrente staan beide onder financiering.

| Miljoen euro, uitgaven positief weergegeven | 2024 | 2025 |
|---|---:|---:|
| Groepswinst | 1.764 | 2.264 |
| Operationele kasstroom | 6.224 | 6.989 |
| Verschil met groepswinst vóór investeringen | 4.460 | 4.725 |
| Bruto investeringen | 2.299 | 2.564 |
| Resterende leasebetalingen | 1.743 | 1.944 |
| Resterende betaalde leningrente | 230 | 261 |
| **Historische vrije kasstroom AIMM** | **1.952** | **2.220** |
| Aandelenbeloning ter toelichting | 42 | 70 |

De bronbedragen en de kasstroom na leases (2.182 en 2.481) sluiten aan op S&P.
In 2025 resteert 6.989 − 2.564 − 1.944 − 261 = **2.220**. Ahold rapporteert
[2.600](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=56)
en telt onder meer verkoopopbrengsten en ontvangen rente mee. Die extra ontvangsten
verklaren 378 van het verschil. Het [restverschil van 2 miljoen](../../../../docs/onderzoek/normalisatie-aandelenanalyse.md#van-kas-naar-waardering-bij-hetzelfde-bedrijf)
past bij afronding.

## Afbakening

Volg de [historische kasstroomberekening](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de [bestaande architectuur](../../../../CLAUDE.md#architectuur). Gebruik de XBRL-publicaties
van de bestaande verversing. Normalisatie bepaalt de grondslag en welke betalingen
al verwerkt zijn. Analyse rekent met de opgeslagen jaarcijfers. De tabel gebruikt
de opgeslagen uitkomst. Ontbrekende kasgegevens laten de bestaande grafieken intact.

## Acceptatietest eigenaar

### Schermproef met de beschikbare publicaties

Open **Verdienkracht** na **Opnieuw ophalen** voor [Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm).
In 2026 zie ik in miljoenen USD 132.175 winst en 145.097 − 9.041 = 136.056
kas na gerapporteerde investeringen. Voor 2022–2026 zijn de totalen 534.719
en 554.657, voor 2017–2026 849.948 en 895.766. De jaarlijkse tussenstanden
voor de laatste vijf jaren sluiten aan op [Stock Analysis](https://stockanalysis.com/stocks/aapl/financials/cash-flow-statement/).
De aflossing op financiële leases is onbekend. De vrije kasstroom AIMM blijft open.

Open **Verdienkracht** voor Ahold Delhaize. Volg in **Van winst naar kas** de
stap van groepswinst naar vrije kasstroom en controleer via **Bekijk bedragen**
de bedragen en hun publicatie. Wissel tussen vijf en tien jaar. Controleer per
periode welke jaren meetellen, waarom andere afvallen en of beide totalen
aansluiten op dezelfde jaarbedragen.

### Rekenbewijs met het jaarverslag 2025

Controleer de vastgelegde analyse-uitkomsten van AIMM voor 2024 en 2025 uit de publicatie
hierboven. Neem alleen die twee jaren mee. Gebruik voor elke variant uitsluitend
de aangegeven wijziging ten opzichte van de oorspronkelijke cijfers van 2025.

1. De jaarbedragen komen overeen met de tabel. De winst stijgt met 500 en de
   vrije kasstroom met 268. Van de 765 extra operationele kasstroom gaan 265
   naar extra investeringen, 201 naar hogere leasebetalingen en 31 naar meer
   betaalde leningrente. De totalen zijn 4.028 winst en 4.172 vrije kasstroom.
2. Zit de 261 rente al in een operationele kasstroom van 6.728, dan blijft de
   vrije kasstroom 2.220. De aandelenbeloning van 70 verandert die niet.
3. Is de resterende leningrente onbekend, dan blijven de winst van 2.264 en
   de tussenstand na investeringen en leases van 2.481 zichtbaar. De vrije
   kasstroom blijft open met die reden. Met alleen 2024 over zijn er geen
   totalen voor de vrije kasstroom. De vergelijking na investeringen blijft
   over beide jaren staan met 4.028 winst en 8.350 kas.
