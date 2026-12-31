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

Twee regels wijzen een bedrag af dat het verslag wel bewijst. Beide zijn beproefd met een tijdelijke wijziging in een wegwerpcontainer.

| | Micron | Sligro |
|---|---|---|
| Oorzaak | De nettowinst vervangt de groepswinst alleen bij `winst vóór belasting − belasting`. Micron telt ook het resultaat uit deelnemingen mee. | Een niet ingedeelde investeringspost van nul houdt de investeringen open. |
| Bewijs | 2026: 99.671 − 14.761 + 59 = 84.969, gelijk aan `us-gaap:NetIncomeLoss`; de rekenrelatie staat in het verslag | `SLI:PurchaseOfInterestsInAndLoansToAssociates…` en `SLI:OtherReceipts…` zijn 0 in 2023 en 2024 |
| Plaats | `kas/strategieen/us_gaap.py`, `_bevestigt_netto` | `kasposten.py`, `Investeringen.deel_in` |
| Jaren die sluiten | 2023–2026: kas lager dan winst | 2023: kas 26 tegen winst 6, hoger; 2024: kas 9 tegen winst 24, lager |
| Laatste vijf jaar | 2023–2026: hoogstens 54.526 tegen 88.453, lager | 2023–2024: 35 tegen 30, hoger |

Beide regels gebruiken standaardbegrippen, rekenrelaties en bedragen uit het verslag. Er is geen uitzondering per onderneming.

## Grenzen

- **Overheidssteun bij Micron.** Een ontvangst van 710 in 2023 telt niet mee in de kas. Telt zij wel, dan is de kas −5.516 tegen een
  winst van −5.833 en draait het oordeel over 2023 om. In 2024 tot en met 2026 verandert het oordeel er niet door.
- **Afronding bij Sligro.** De nul is afgerond op miljoenen. Een verschil van 5 over twee jaar is klein.
- De twee wijzigingen zijn alleen op Micron en Sligro beproefd. Of andere ondernemingen gelijk blijven, moet een bugfix aantonen.
  UnitedHealth 2022 heeft ook posten van nul; daar blijft het oordeel open door de leases.
- Een netto-ontvangst die als betaling is gemeld, zoals bij Philip Morris in 2023 en 2025, is niet verder onderzocht.
