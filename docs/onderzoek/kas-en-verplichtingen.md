# Dekt de kas wat binnen een jaar vervalt?

Onderzoek van 30 december 2026, met de code op `main` en de leveringen in de gedeelde broncache. De vraag is in het
laatste jaar open bij 10 van 22 reguliere ondernemingen ([telling](../../.ai/features/.archive/dekking-per-onderneming/bronproef.md)).
De [spec](../../.ai/features/.archive/kas-tegenover-verplichtingen/spec.md) werkt de twee regels uit; het
[bouwverslag](../../.ai/features/.archive/kas-tegenover-verplichtingen/report.md) toont de uitkomst.

## Oorzaak

AIMM rekent met een onder- en bovengrens. Een post die financiering kan bevatten, telt geheel mee in de bovengrens.
Bij IFRS gaat dat vooral om *handels- en overige schulden* (`ifrs-full:TradeAndOtherCurrentPayables`). Bij Shell is dat
57.770 van de 66.898 miljoen USD, terwijl de leningen 9.128 zijn.

IFRS vraagt om die post apart te tonen van andere financiële verplichtingen. Een schuld aan een bank hoort er alleen in
als zij naar aard en functie op een handelsschuld lijkt ([besluit IFRIC, december 2020](https://www.ifrs.org/content/dam/ifrs/supporting-implementation/agenda-decisions/2020/supply-chain-financing-arrangements-reverse-factoring-december-2020.pdf)).
De post is dus geen lening, maar ook niet helemaal vrij van financiering: bij Heineken zit er in 2025 volgens de toelichting
234 miljoen EUR te betalen rente in.

## Twee regels die de verslagen dragen

1. **IFRS.** Handels- en overige schulden tellen niet als financiering. Omdat er te betalen rente in kan zitten, telt de
   bovengrens de rentelast van dat jaar extra mee. Is die rentelast onbekend, dan blijft de bovengrens zoals nu.
2. **US GAAP.** Meldt een balans alleen de kas inclusief geblokkeerde kas, dan is dat het hoogste bedrag dat de kas kan zijn.
   Is zelfs dat lager dan de zekere verplichtingen, dan staat het tekort vast.

De rentelast als marge is een voorzichtige aanname, geen bewezen grens.

## Effect

| Onderneming | Nu | Met de regels |
|---|---|---|
| Shell | open in 2020–2025 | overschot in alle zes jaren; 2025: 30.216 kas tegenover hoogstens 13.799 miljoen USD |
| Heineken | open in 2020, 2021 en 2025 | 2025 overschot: 4.773 tegenover hoogstens 3.708 miljoen EUR; 2020 en 2021 blijven open |
| Genuine Parts | open in 2021–2025 | 2024 en 2025 tekort: in 2025 hoogstens 477 kas tegenover minstens 1.692 miljoen USD |
| Ahold Delhaize | open in 2020–2025 | 2020 en 2024 overschot; de andere jaren blijven open |

Open in het laatste jaar gaat van 10 naar 7. Bij de andere zeven nagerekende IFRS-ondernemingen verandert met de
rentemarge geen oordeel en geen grens. Bij Air Liquide en LVMH is de volledige rentelast niet bekend. Regel 2 is alleen bij Genuine Parts nagerekend.

**Waarom Ahold open blijft.** Zonder rentemarge zou 2025 een overschot tonen: 3.605 kas tegenover 3.582 miljoen EUR, een
verschil van 0,6%. In de handelsschulden zit volgens het verslag bovendien 1.396 miljoen EUR onder
leveranciersfinanciering via banken. Een vast oordeel zou daar te stellig zijn.

## Wat open blijft

| Onderneming | Waarom |
|---|---|
| Apple, Philip Morris, UnitedHealth | De restpost *overige verplichtingen* kan leases en rente bevatten. US GAAP begrenst haar niet. |
| TotalEnergies, Iberdrola | Een eigen begrip is alleen aan een breed totaal verankerd. Zijn naam telt niet als bewijs. |
| Ahold Delhaize | De kas ligt te dicht bij de verplichtingen. |
| NextEra | Er is geen verslag over deze boekjaren verwerkt. De oorzaak is niet onderzocht. |

## Niet nagegaan

- IFRS 16 over leases binnen andere balansposten: de tekst was niet vrij te lezen.
- Hoeveel leveranciersfinanciering andere ondernemingen dan Ahold en Heineken in hun handelsschulden hebben. Bij Heineken is dat in 2025
  1.760 miljoen EUR, bij Ahold in 2024 1.286. Beide zijn groter dan de ruimte in het oordeel (1.065 en 797). Wie haar als lening telt,
  krijgt daar geen overschot.
