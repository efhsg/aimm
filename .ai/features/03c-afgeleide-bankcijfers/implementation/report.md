# Bouwverslag 03c

## Controle van de lokale publicaties

De proef gebruikte het register, de JSON-feiten en de bijbehorende ESEF-pakketten
van filings.xbrl.org. De normalisatie kiest per onderneming de geconsolideerde
EUR-feiten zonder extra dimensies van 1 januari tot en met 31 december 2025.
De bedragen hieronder zijn in miljoenen euro. Standaardbegrippen hebben de
prefix `ifrs-full:`. Voor eigen begrippen koppelt de normalisatie de XML-id
uit de linkbase via elementnaam en doelnamespace van het lokale XSD aan de
prefix en begripsnaam in het JSON-verslag.

### ING · 26 februari 2026

`549300NYKK9MWM7GGW15-2025-12-31-ESEF-NL-0`

Onder `ProfitLossBeforeTax` staat `Revenue` (23.035) met gewicht +1 en
`OperatingExpense` (13.887) met −1. De baten bevatten netto rente
(`InterestRevenueExpense`) en overige baten. De lasten hebben drie
kinderen met gewicht +1. Alle drie zijn als jaarfeit teruggevonden.

| Feit | Bedrag |
|---|---:|
| `EmployeeBenefitsExpense` | 7.600 |
| `ing:OtherOperatingExpenses` | 4.984 |
| `ing:AdditionToLoanLossProvision` | 1.304 |

De definitierelaties plaatsen beide eigen posten onder `OperatingExpense`.
Onder de kredietpost staan uitsluitend
`ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9`
en `ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances`.
De aftrekking gebruikt de jaarlast uit deze rekenstaat. Het gelijke
bedrag bij de kasstroomcorrectie `ing:AdjustmentsForLoanLossProvisions`
speelt geen rol.

13.887 − 1.304 = **12.583**. Gedeeld door 23.035 geeft dit **54,63%**.
De drie delen tellen op tot 13.888. Alle vier de feiten hebben
`decimals=-6`. Het verschil van 1 past binnen de gezamenlijke
afrondingsmarge van vier keer 0,5. De berekening gebruikt het gerapporteerde
totaal en de kredietlast.

### Santander · 25 februari 2026

`5493006QMFDDMYWIAM13-2025-12-31-ESEF-ES-0`

De bestaande publicatiekeuze selecteert de gedateerde Spaanse indiening
boven de Britse zonder publicatiedatum. Onder `ProfitLossBeforeTax` staat
`GrossProfit` (58.670) met gewicht +1. Dat totaal omvat netto rente,
provisiebaten en provisielasten. De IFRS 9-kredietlast staat afzonderlijk
met gewicht −1 naast `AdministrativeExpense` (21.533) en
`DepreciationAndAmortisationExpense` (3.178), beide eveneens met −1.

De beheerskosten bestaan uit `EmployeeBenefitsExpense` (13.633) en
`san:OtrosGastosDeAdministracion` (7.900), beide met gewicht +1.
De eigen post is als feit teruggevonden en via een breder-smallerrelatie
onder `AdministrativeExpense` geplaatst. De som sluit exact aan.
Afschrijvingen staan buiten dit subtotaal. De overige afzonderlijke
lasten zijn verankerd aan `Provisions` of
`ImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss`.

21.533 + 3.178 = **24.711**. Gedeeld door 58.670 geeft dit **42,12%**.

## Gerichte tegenproeven

- Een extra herstructureringsanker bij de kredietpost verhindert de
  aftrekking. De inkomsten blijven 23.035.
- Een eigen post met kredietverliesanker binnen `GrossProfit` maakt de
  inkomsten onzeker. De onafhankelijk bewezen kosten blijven 24.711.
- 8.000 + 4.583 sluit exact aan op 12.583. Met 4.683 ontstaat een
  onverklaard verschil van 100. Ook 13.633 + 8.000 wijkt 100 af van de
  beheerskosten. Beide afwijkingen blokkeren de afleiding.
- Bij ontbrekende onderbouwing van de lasten blijven inkomsten beschikbaar.
  Bij een onzeker bedrag geeft normalisatie een reden en ontbreekt de ratio.

De normalisatieproef en de bestaande analyse zijn gericht gecontroleerd.
De browserweergave is in deze stap niet afzonderlijk onderzocht.

In een kopie van de lokale ING-levering is alleen
`ing:OtherOperatingExpenses` verhoogd van 4.984 naar 5.084 met behoud van
de afrondingsprecisie. De analyse behield 23.035 inkomsten en gaf geen
kosten of ratio. Bij een onvolledige uitsplitsing kan de cijfermatige
controle geen afwijking vaststellen. De expliciete relaties en beide
rekenbedragen blijven vereist.

ABN AMRO (`BFXS5XCH7N0Y05NIXW11-2025-12-31-ESEF-NL-0`) gaf
5.610 / 8.716 = **64,36%** en Nordea
(`529900ODI3047E2LIV03-2025-12-31-ESEF-NO-0`) gaf
5.405 / 11.743 = **46,03%**. Beide gebruiken ongewijzigd
`OperatingExpense` en `RevenueAndOperatingIncome`.
