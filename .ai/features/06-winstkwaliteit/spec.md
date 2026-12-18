# Stap 06 — Winstkwaliteit

**Status:** draft

## Resultaat

**Hoeveel van de groepswinst zie ik terug in kas en waardoor verandert dat?**

Bij een reguliere onderneming zie ik in **Verdienkracht** onder de bestaande
grafieken één tabel **Van winst naar kas**. De keuze voor vijf of tien jaar
geldt ook hier. Per boekjaar volg ik de groepswinst via de operationele kasstroom
naar de historische vrije kasstroom. Ik zie het verschil vóór investeringen, de afzonderlijke
betalingen die er nog afgaan en de aandelenbeloning als toelichting.

Ik kan de totalen van groepswinst en vrije kasstroom over dezelfde jaren vergelijken.
Ik zie welke jaren meetellen, waarom een bedrag ontbreekt en welke ontwikkeling
wel te beoordelen is. Via **Bekijk bedragen** vind ik de bronposten, publicatie,
periode en valuta terug. De tabel verklaart verschillen voor zover de cijfers
dat toelaten. Een daling door hogere investeringen krijgt geen automatisch oordeel.

## Bewezen oplossing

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
verklaren 378 van het verschil. Het [restverschil van 2 miljoen](../../../docs/onderzoek/normalisatie-aandelenanalyse.md#van-kas-naar-waardering-bij-hetzelfde-bedrijf)
past bij afronding.

## Afbakening

Volg de [historische kasstroomberekening](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de [bestaande architectuur](../../../CLAUDE.md#architectuur). Gebruik de XBRL-publicaties
van de bestaande verversing. Normalisatie bepaalt de grondslag en welke betalingen
al verwerkt zijn. Analyse rekent met de opgeslagen jaarcijfers. De tabel gebruikt
de opgeslagen uitkomst. Ontbrekende kasgegevens laten de bestaande grafieken intact.

## Acceptatietest eigenaar

1. Open **Verdienkracht** voor Ahold Delhaize. Controleer de twee boekjaren
   hierboven via **Bekijk bedragen**. De winst stijgt met 500 en de vrije kasstroom
   met 268. Van de 765 extra operationele kasstroom gaan 265 naar extra investeringen,
   201 naar hogere leasebetalingen en 31 naar meer betaalde leningrente.
2. Wissel tussen vijf en tien jaar. Beide totalen gebruiken dezelfde vergelijkbare
   jaren. De bijdrage van 2024 en 2025 samen is 4.028 winst en 4.172 vrije kasstroom.
3. Reken twee varianten na. Zit de 261 rente al in een operationele kasstroom van
   6.728, dan blijft de uitkomst 2.220. De aandelenbeloning van 70 verandert die niet.
   Is de resterende rente onbekend, dan blijft de winst van 2.264 zichtbaar en
   de vrije kasstroom open met reden. Dan valt 2025 uit beide totalen.
   Bij minder dan twee vergelijkbare jaren zie ik alleen jaarbedragen.
