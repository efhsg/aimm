# Verdienkracht van verzekeraars

## Schadeverzekeraars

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

## Grenzen

Voor Europese IFRS 17-verslagen zijn verzekeringsopbrengsten, verzekeringsservicekosten
en het afzonderlijke resultaat van aangehouden herverzekeringscontracten het vertrekpunt
([IFRS Foundation](https://www.ifrs.org/content/dam/ifrs/supporting-implementation/ifrs-17/12-ifrs-17-pocket-guide-on-reinsurance-contracts-held-2020.pdf)).
De aansluiting is nog niet beproefd. Bij levensverzekeraars draait het om de winst uit
langlopende contracten. Bij gemengde groepen moet het schadebedrijf afzonderlijk herkenbaar zijn.
Een groepsbrede combined ratio is voor deze ondernemingen geen algemene maat voor verdienkracht.
