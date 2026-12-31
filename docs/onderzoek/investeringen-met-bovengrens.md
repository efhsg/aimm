# Sluit een bovengrens voor de investeringen open oordelen?

Bronproef van 31 december 2026 met de code op `main`, zonder netwerk. Invoer: de 18 reguliere ondernemingen in `proef-09k-28`
en de opgeslagen uitkomsten van de aandelen in de app. Bedragen in miljoenen van de verslagvaluta.

## Uitkomst

**Niet bouwen.** AIMM rekent bij een onduidelijke betaling al met een ondergrens voor de investeringen, dus met `hoogstens` voor de kas.
Een bovengrens erbij sluit Kas tegenover winst in twee oudere jaren. In het laatste jaar en over vijf jaar sluit niets.
De vooraf afgesproken grens was drie oordelen in het laatste jaar of over vijf jaar.

| Onderneming | Jaar | Kas met ondergrens | Onduidelijke betaling | Winst | Uitkomst met bovengrens |
|---|---|---:|---:|---:|---|
| Heineken | 2024 | 2.683 | 221 | 1.161 | kas hoger dan winst |
| Philip Morris | 2024 | 10.744 | 351 | 7.503 | kas hoger dan winst |
| Heineken | 2025 | 2.231 | 210 | 2.138 | blijft open: de winst ligt binnen de grenzen |
| Alphabet | 2022 | 59.424 | 6.969 | 59.972 | blijft open: de ontvangsten van 1.589 kunnen het verschil maken |

Bij ASML (2021 en 2022) en UnitedHealth ontbreken ook betalingen voor leases of rente. Bij Ford is de onduidelijke betaling 45.533 tot
59.720 per jaar. Alphabet, Airbus, Microsoft en Iberdrola hebben in het laatste jaar al een vast antwoord: de kas is lager dan de winst.
De herinvestering blijft bij deze ondernemingen open omdat de vergelijkbare afschrijvingen ontbreken; een bovengrens verandert dat niet.

## Wat wel oordelen sluit

AIMM kent deelnemingen niet op twee plaatsen waar het verslag ze met standaardbegrippen aanwijst. Beide correcties zijn beproefd met een
tijdelijke wijziging in een wegwerpcontainer. Het herstel staat in het
[bugfixrapport](../../.ai/bugfix/.archive/deelnemingen-houden-kasoordeel-open/report.md).

| | Micron | Sligro |
|---|---|---|
| Oorzaak | De nettowinst vervangt de groepswinst alleen bij `winst vóór belasting − belasting`. Micron telt ook het resultaat uit deelnemingen mee. | De koppeltabel mist koop en verkoop van deelnemingen. Twee posten die daaraan zijn verankerd, houden de investeringen open. |
| Bewijs | 2026: 99.671 − 14.761 + 59 = 84.969, gelijk aan `us-gaap:NetIncomeLoss`; de rekenrelatie staat in het verslag | Verankerd aan `ifrs-full:PurchaseOfInterestsInAssociates` en `ifrs-full:ProceedsFromSalesOfInterestsInAssociates` |
| Jaren die sluiten | 2023–2026: kas lager dan winst | 2022: 5 tegen 39, lager; 2023: 26 tegen 6, hoger; 2024: 9 tegen 24, lager |
| Samen | 2023–2026: hoogstens 54.526 tegen 88.453, lager | 2022–2024: 40 tegen 69, lager |

**Verworpen.** Een post van nul overslaan sluit bij Sligro ook jaren, maar alleen 2023 en 2024, met samen "hoger" als uitkomst. Een eigen saldo
van nul kan bovendien aankopen en verkopen tegen elkaar wegstrepen. De verankering is het juiste bewijs.

## Grenzen

- **Overheidssteun bij Micron.** Een ontvangst van 710 in 2023 telt niet mee in de kas, zoals subsidies bij IFRS ook niet meetellen. Telt zij
  wel, dan is de kas −5.516 tegen een winst van −5.833. In 2024 tot en met 2026 verandert het oordeel er niet door.
- De correcties zijn op 31 december opgeleverd. Bij 29 leveringen van 24 ondernemingen veranderen alleen Micron en Sligro.
  Banken en verzekeraars zijn niet vergeleken.
- Een netto-ontvangst die als betaling is gemeld, zoals bij Philip Morris in 2023 en 2025, is niet verder onderzocht.
