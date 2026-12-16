# Bronnenonderzoek — Verdienkracht van banken

16 december 2026 · Drie banken, vijftien boekjaren · [Spec 03](spec.md)

## Wat verandert voor de belegger?

De rechtstreekse EODHD-berekening komt in **4 van 15** gevallen op twee decimalen
overeen met de [kostenratio](../../../../docs/theorie/banken/rekenkader.md) uit de verslagen.
Dit is een gerichte proef, geen schatting van de dekking voor alle banken.

- **Bank of America.** De daling van 2024 naar 2025 is 1,47 procentpunt.
  EODHD suggereert 3,92. Het jaarverslag 2025 herziet eerdere cijfers met
  terugwerkende kracht. EODHD bevat voor 2023 en 2024 de oudere inkomsten.
- **ING.** De ratio stijgt van 53,60% naar 54,63% in 2025. De EODHD-reeks
  suggereert een sprong van ruim twintig procentpunten. In 2024 klopt het
  resultaat vóór belasting wel, terwijl de bedrijfskosten sterk afwijken.
- **Deutsche Bank.** De ratio verbetert van 76,34% naar 64,36%. EODHD suggereert
  nauwelijks verandering. Ook eenvoudig rente aftrekken werkt niet algemeen.
  Bij Bank of America zijn de rentelasten al verrekend.

## Vergelijking

Gebruik de [EODHD-fundamentals](../../../../backend/aimm/koppelingen/eodhd.py) van de
vermelde noteringen. Alle drie hebben `General.GicGroup = Banks`. Neem uit
`Financials.Income_Statement.yearly` per 31 december de velden `totalRevenue` (I),
`totalOperatingExpenses` (K) en `incomeBeforeTax` (R). Er is geen afzonderlijk
eenduidig veld voor de totale kredietlast (L) in deze jaarregels.

Bedragen in miljoenen USD voor BAC en EUR voor ING en DBK. Links staan de
leveranciersvelden (E), rechts de geconsolideerde jaarcijfers (J). Beide
percentages zijn berekend als 100 × K / I. De negatieve EODHD-ratio is hier
alleen opgenomen om de uitkomst van blind delen te laten zien.

| Notering | Jaar | E I | E K | E R | E % | J I | J K | J L | J R | J % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BAC.US | 2025 | 113097 | 69727 | 37695 | 61,65 | 113097 | 69727 | 5675 | 37695 | 61,65 |
| BAC.US | 2024 | 101887 | 66812 | 29254 | 65,57 | 105856 | 66812 | 5821 | 33223 | 63,12 |
| BAC.US | 2023 | 98581 | 65845 | 28342 | 66,79 | 102769 | 65845 | 4394 | 32530 | 64,07 |
| BAC.US | 2022 | 94950 | 61438 | 30969 | 64,71 | 94950 | 61438 | 2543 | 30969 | 64,71 |
| BAC.US | 2021 | 89113 | 59731 | 33976 | 67,03 | 89113 | 59731 | -4594 | 33976 | 67,03 |
| INGA.AS | 2025 | 23035 | 12583 | 9148 | 54,63 | 23035 | 12583 | 1304 | 9148 | 54,63 |
| INGA.AS | 2024 | 22616 | 7625 | 9300 | 33,72 | 22615 | 12121 | 1194 | 9300 | 53,60 |
| INGA.AS | 2023 | 17627 | 7093,266 | 10492 | 40,24 | 22575 | 11564 | 520 | 10492 | 51,22 |
| INGA.AS | 2022 | 33606 | 11561 | 5502 | 34,40 | 18561 | 11199 | 1861 | 5502 | 60,34 |
| INGA.AS | 2021 | 25783 | 6246 | 6782 | 24,23 | 18490 | 11192 | 516 | 6782 | 60,53 |
| DBK.XETRA | 2025 | 60887 | 20688 | 9725 | 33,98 | 32096 | 20658 | 1707 | 9731 | 64,36 |
| DBK.XETRA | 2024 | 66340 | 22927 | 5291 | 34,56 | 30092 | 22971 | 1830 | 5291 | 76,34 |
| DBK.XETRA | 2023 | 59348 | 21692 | 5678 | 36,55 | 28879 | 21695 | 1505 | 5678 | 75,12 |
| DBK.XETRA | 2022 | 26585 | 15906 | 5594 | 59,83 | 27210 | 20390 | 1226 | 5594 | 74,94 |
| DBK.XETRA | 2021 | 25313 | -22058 | 3390 | -87,14 | 25410 | 21505 | 515 | 3390 | 84,63 |

Gebruik voor 2025 en 2024 de publicatie van 2025, voor 2023 de vergelijkende
cijfers daarin waar beschikbaar, en voor eerdere jaren de publicatie van 2023.
Afzonderlijk afgeronde bedragen sluiten soms op één miljoen na aan.

- Bank of America [2025](https://www.sec.gov/Archives/edgar/data/70858/000007085826000157/bac-20251231.htm)
  en [2023](https://www.sec.gov/Archives/edgar/data/70858/000007085824000135/bofaannualreport2023.pdf), geconsolideerde winst-en-verliesrekening.
  Zie ook de toelichting op de stelselwijziging bij tabel 1 van 2025.
- ING [2025](https://ing.com/binaries/content/assets/documents/annual-reports/2025-ing-groep-nv-annual-report.pdf) en [2023](https://ing.com/binaries/content/assets/documents/files/2023-ing-groep-nv-annual-report.pdf), geconsolideerde resultaten.
  Gebruik de operationele kosten inclusief toezichtskosten. Voor 2021–2023
  zijn dat de personeelskosten plus overige bedrijfskosten. De totale lasten
  in de resultatenrekening bevatten ook de kredietlast.
- Deutsche Bank [2025](https://investor-relations.db.com/files/documents/other-presentations-and-events/2025/Annual-Report-2025.pdf?language_id=1) en [2023](https://investor-relations.db.com/files/documents/annual-reports/2024/Annual-Report-2023.pdf), geconsolideerde resultaten.
  Gebruik netto-inkomsten, niet-rentekosten, kredietlast en resultaat vóór belasting.

## Welke bron kan AIMM automatisch gebruiken?

**SEC met US GAAP.** De [bestaande koppeling](../../../../backend/aimm/koppelingen/sec.py)
levert voor [Bank of America](https://data.sec.gov/api/xbrl/companyfacts/CIK0000070858.json)
alle vijf ratio’s op. De CIK staat in de EODHD-levering. Gebruik per boekjaar
de meest recente 10-K die het jaar rapporteert, ook als vergelijkend jaar.
Zo komen de cijfers over 2023–2025 uit dezelfde publicatie van 2025.

| US GAAP, miljoen USD | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Netto rentebaten | 42934 | 52462 | 56931 | 56060 | 60096 |
| Overige baten | 46179 | 42488 | 45838 | 49796 | 53001 |
| Bedrijfskosten | 59731 | 61438 | 65845 | 66812 | 69727 |

De kredietlast is niet even goed gedekt. De SEC-post
`FinancingReceivableExcludingAccruedInterestCreditLossExpenseReversal` geeft
5.595 miljoen in 2025 tegenover 5.675 miljoen voor de hele groep. Een
restbedrag tussen inkomsten, kosten en winst bewijst de oorzaak niet.

**Europese banken.** Bij beide noteringen ontbreekt de CIK in EODHD.
Ook met rechtstreeks opgezochte CIK leveren de generieke IFRS-velden van
[ING](https://data.sec.gov/api/xbrl/companyfacts/CIK0001039765.json) en
[Deutsche Bank](https://data.sec.gov/api/xbrl/companyfacts/CIK0001159508.json)
geen bruikbare gemeenschappelijke vertaling. Zo geeft `Revenue` in 2025
25.678 respectievelijk 31.434 miljoen, afwijkend van de jaarverslagen.

De [ESEF-koppeling](../../../../backend/aimm/koppelingen/esef.py) vond voor ING
(LEI `549300NYKK9MWM7GGW15`) in 2025 de juiste inkomsten. Maar `OperatingExpense`
van 13.887 miljoen bevat ook 1.304 miljoen kredietlast onder een ING-specifieke
naam. Voor Deutsche Bank (LEI `7LTWFZYICNSX8D621K86`, bevestigd via GLEIF)
gaf de registeropvraag geen verslagen terug. Dit zegt alleen iets over deze zoekroute.

Een aanvullende proef met FMP leverde voor BAC in 2025 een omzet van 191.567
miljoen USD vóór aftrek van 78.470 miljoen rente. Voor ING en DB gaf het huidige
abonnement geen toegang tot deze opvraag. Een vergelijking voor alle drie via
FMP is daarmee niet uitgevoerd.

**Advies.** Begin met de kostenratio waar de drie US GAAP-posten beschikbaar zijn.
Alleen voor Bank of America is deze route in de proef aangetoond. Laat de volledige
verdeling en Europese bronontsluiting open. Eén correcte ING-jaarregel rechtvaardigt
geen vijfjaarstrend en geen aparte vertaling per bank.
