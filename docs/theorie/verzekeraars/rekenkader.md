# Verdienkracht van verzekeraars

## Wat verdient een verzekeraar?

De klant betaalt om risico over te dragen. Voor de [kwaliteit van de onderneming](../kwaliteitskader.md)
zijn twee vragen belangrijk. Wat blijft er over van de verzekeringsdiensten en wat verdient
de hele groep op haar eigen vermogen? Beoordeel het verloop over vergelijkbare jaren.
Een jaar met weinig schades zegt op zichzelf weinig over de prijsstelling of de reserves.

## Combined ratio bij schadeverzekeraars

**Hoeveel van elke 100 aan verdiende premie blijft over na schades en kosten, vóór beleggingsresultaat?**

De combined ratio telt de schaderatio (inclusief schadeafhandeling) en de kostenratio op.
Bij een basis van netto verdiende premies blijft per 100 premie **100 − combined ratio** over.
Onder 100 is de verzekeringsactiviteit winstgevend. Bekijk meerdere jaren samen.
Grote schades en bijstellingen van oude schadereserves kunnen één jaar sterk kleuren.

Gebruik dezelfde verzekeringsactiviteiten, periode en verwerking van herverzekering en
vergoedingen voor teller en noemer. Een gepubliceerd percentage dient als vergelijking.
Voor berekening in AIMM moeten de bedragen en eventuele verrekeningen herleidbaar zijn tot XBRL.
Blijft de aansluiting onzeker, dan blijft de uitkomst open.

## Bronproef VS, boekjaar 2025

In [Progressive](https://data.sec.gov/api/xbrl/companyfacts/CIK0000080661.json) en
[Travelers](https://data.sec.gov/api/xbrl/companyfacts/CIK0000086312.json) vergeleken we
de US GAAP-jaarposten `PolicyholderBenefitsAndClaimsIncurredNet` en `PremiumsEarnedNet`
met de geconsolideerde 10-K. Bedragen in miljoenen USD.

| Onderneming | Schades / verdiende premies | Eenvoudige deling | Gepubliceerde schaderatio | Gepubliceerde combined ratio |
|---|---:|---:|---:|---:|
| [Progressive](https://www.sec.gov/Archives/edgar/data/80661/000008066126000086/pgr-20251231_d2.htm) | 53.959 / 81.661 | 66,1% | 65,9% | 87,4% |
| [Travelers](https://www.sec.gov/Archives/edgar/data/86312/000008631226000065/trv-20251231.htm) | 27.221 / 43.914 | 62,0% | 61,4% | 89,9% |

Bij Progressive sluit het verzekeringstechnische resultaat uit de segmenttoelichting aan.
De kosten bedragen 18.649 en vergoedingen en overige opbrengsten 1.196.
Daarmee is (53.959 + 18.649 − 1.196) / 81.661 × 100 = 87,4% afgerond.
De twee standaardposten verklaren de afzonderlijke schaderatio onvoldoende.
Travelers verrekent onder meer administratieve vergoedingen met schades en kosten.
De proef levert geen algemene berekening uit SEC Companyfacts op.

## Europese verzekeraars onder IFRS 17

**Wat blijft er per 100 aan verzekeringsopbrengsten over na de kosten van de
verzekeringsdiensten en het effect van herverzekering?**

AIMM kan dit meten met de **marge op verzekeringsdiensten**. Dit is een eigen
verhouding van twee rechtstreeks gerapporteerde IFRS-posten. Het resultaat omvat
het dienstendeel van herverzekering. De opbrengsten betreffen uitgegeven contracten.
Beleggingsresultaat en financiële effecten van verzekeringscontracten vallen erbuiten.
Verzekeringsopbrengsten zijn geen ontvangen premies. Onder [IFRS 17](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-17-insurance-contracts/)
wordt de winst uit contracten gedurende de dienstverlening verantwoord.

**Wat verdient de hele groep vóór belasting per 100 eigen vermogen?**

Het groepsrendement omvat ook beleggingen, financiering en eventuele andere activiteiten.
Een hoog rendement kan samenhangen met weinig eigen vermogen. Het zegt op zichzelf
weinig over de kwaliteit van de verzekeringstechnische prestaties of de solvabiliteit.

| Maatstaf in procenten | Berekening met geconsolideerde `ifrs-full`-posten |
|---|---|
| Marge op verzekeringsdiensten | 100 × `InsuranceServiceResult` / `InsuranceRevenue` |
| Groepsrendement vóór belasting | 100 × `ProfitLossBeforeTax` / gemiddelde van `Equity` bij begin en einde boekjaar |

Beide maten staan op zichzelf. Gebruik een positieve noemer en dezelfde reikwijdte,
valuta en grondslag. Vergelijk bij levensverzekeraars vooral de eigen ontwikkeling.
De vrijval van eerder verwachte contractwinst kan het resultaat dragen en zegt weinig
over de winstgevendheid van nieuwe contracten. Bij gemengde groepen beïnvloedt de
verhouding tussen leven en schade de marge. Rangschik deze groepen daarom niet op die marge.

## Europese bronproef

De geconsolideerde ESEF-jaarverslagen van 2025 bevatten ook de vergelijkingscijfers
voor 2024. Sampo en NN Group kwamen uit filings.xbrl.org. Voor Tryg gaf het register geen
treffers op de LEI. Daarvoor is het ESEF-pakket van de onderneming zelf gebruikt.
Voor beide jaren zijn de vier standaardbegrippen en de benodigde balansstanden
rechtstreeks beschikbaar. Het verzekeringsresultaat en de opbrengsten sluiten in alle
zes gevallen aan op de gepresenteerde jaarrekening. Bedragen in miljoenen in de
verslagvaluta. De percentages zijn voor deze proef berekend.

| Onderneming | Jaar | Opbrengsten | Verzekeringsresultaat | Marge | Winst vóór belasting | Eigen vermogen begin → eind | Groepsrendement |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tryg (DKK) | 2024 | 39.974 | 7.056 | 17,65% | 6.303 | 40.351 → 38.864 | 15,91% |
| Tryg (DKK) | 2025 | 41.515 | 7.945 | 19,14% | 7.212 | 38.864 → 39.620 | 18,38% |
| Sampo (EUR) | 2024 | 9.450 | 1.394 | 14,75% | 1.533 | 7.687 → 7.059 | 20,79% |
| Sampo (EUR) | 2025 | 10.272 | 1.590 | 15,48% | 2.436 | 7.059 → 8.092 | 32,16% |
| NN Group (EUR) | 2024 | 10.706 | 1.257 | 11,74% | 1.936 | 21.119 → 21.652 | 9,05% |
| NN Group (EUR) | 2025 | 11.517 | 1.369 | 11,89% | 1.509 | 21.652 → 21.155 | 7,05% |

### Waarom de combined ratio een andere uitkomst geeft

- **Tryg** rapporteert in de [ESEF-jaarrekening](https://tryg.com/sites/tryg.com/files/2026-01/tryg-2025-12-31-en.zip)
  41.515 aan opbrengsten. De aansluiting in de segmenttoelichting laat zien dat de
  [managementcijfers](https://tryg.com/en/investor/key-figures) 1.159 minder aan zowel
  opbrengsten als schades meenemen. Met 40.356 als noemer volgt de gepubliceerde
  combined ratio van 80,3%. De proef gebruikt voor 2024 de herziene cijfers uit 2025.
- **Sampo** rapporteert in [ESEF](https://filings.xbrl.org/743700UF3RL386WIDA22/2025-12-31/ESEF/FI/0/743700UF3RL386WIDA22-2025-12-31-1-en.json)
  10.272 aan opbrengsten en 1.590 aan resultaat. De [segmentaansluiting](https://www.sampo.com/globalassets/year2025/group/sampo2025-board-report-financial-statements.pdf#page=162)
  verklaart de overgang naar de [managementcijfers](https://www.sampo.com/globalassets/investors/presentations/2026/sampo-agm-2026-presentation-en.pdf#page=3)
  van 9.078 en 1.485. Daarbij hoort een combined ratio van 83,6%.
- **NN Group** laat in [ESEF](https://filings.xbrl.org/724500OHYNDT9OY6Q215/2025-12-31/ESEF/NL/0/724500OHYNDT9OY6Q215-2025-12-31-1-en.json)
  een licht gestegen marge en een gedaald groepsrendement zien. De [jaarrekening](https://www.nn-group.com/site/binaries/content/assets/nn-group/annual-reports/2025/nn-group-annual-report-2025.pdf#page=163)
  omvat ook leven. De combined ratio van [92,9% voor het Nederlandse schadebedrijf](https://www.nn-group.com/site/binaries/content/assets/nn-group/annual-reports/2025/nn-group-annual-report-2025.pdf#page=35)
  heeft een smallere reikwijdte.

## Vervolgproef leven en US GAAP

Geconsolideerde jaarcijfers en vergelijkende standen uit de publicaties over 2025,
in miljoenen EUR voor Mandatum en USD voor de Amerikaanse groepen.
De percentages zijn berekend met de formules hierboven.

| Groep | Jaar | Verzekeringsresultaat / opbrengsten | Marge | Winst vóór belasting | Eigen vermogen begin → eind | Groepsrendement |
|---|---:|---:|---:|---:|---:|---:|
| Mandatum | 2024 | 61,7 / 337,3 | 18,29% | 202,9 | 1.599,0 → 1.601,4 | 12,68% |
| Mandatum | 2025 | 34,6 / 295,0 | 11,73% | 182,1 | 1.601,4 → 1.429,8 | 12,02% |
| MetLife | 2024 | — | — | 5.622 | 30.253 → 27.703 | 19,40% |
| MetLife | 2025 | — | — | 4.661 | 27.703 → 28.680 | 16,53% |
| Allstate | 2024 | — | — | 5.761 | 17.630 → 21.367 | 29,55% |
| Allstate | 2025 | — | — | 13.156 | 21.367 → 30.589 | 50,64% |

Bij de Finse levensverzekeraar Mandatum omvat de groep ook vermogensbeheer.
De vier standaardbegrippen staan in [ESEF](https://filings.xbrl.org/743700OAJK6L28Y2NN56/2025-12-31/ESEF/FI/0/743700OAJK6L28Y2NN56-2025-12-31-1-fi.json).
De [geconsolideerde resultatenrekening](https://www.mandatum.fi/495255/globalassets/konserni/raportointi/vuosi-2025-raportit/mandatum-group_annual_report_2025.pdf#page=141)
bevestigt de opbrengsten en het verzekeringsresultaat voor beide jaren.

### Toepassing onder US GAAP

In de SEC-cijfers van [MetLife](https://data.sec.gov/api/xbrl/companyfacts/CIK0001099219.json)
en [Allstate](https://data.sec.gov/api/xbrl/companyfacts/CIK0000899051.json) ontbreken
gelijkwaardige standaardposten voor de IFRS 17-marge (—). Premies en schades
geven die betekenis niet. Laat de marge onder US GAAP open.

Voor het groepsrendement gebruiken we de volgende `us-gaap`-posten.

- `IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest`
  is alleen bruikbaar als de voortgezette activiteiten het hele groepsresultaat dekken.
  In de [resultatenrekening van MetLife](https://www.sec.gov/Archives/edgar/data/1099219/000109921926000013/R5.htm)
  en de [10-K van Allstate](https://www.sec.gov/Archives/edgar/data/899051/000089905126000031/all-20251231.htm)
  sluit de winst vóór belasting in beide jaren na belasting aan op de totale groepswinst.
- `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest` omvat
  ook de minderheidsbelangen, net als de teller. Alleen het eigen vermogen van
  de moeder zou bij beide groepen een andere uitkomst geven.

**Conclusie.** Toon het groepsrendement waar de groepscijfers aansluiten en de
marge afzonderlijk waar IFRS 17 die onderbouwt. De daling van de marge bij
Mandatum is in het groepsrendement nauwelijks zichtbaar. Een reconstructie
van de combined ratio is voor deze vragen overbodig.
