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

<!-- promptmanager-loop-run-trace run=618 -->
## Runspoor AIMM #23

Dit runspoor vat het opgeslagen bewijs van AIMM #23 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #23
- Keten: `Implementation`
- Branch: `delivery/run-618-03c-afgeleide-bankcijfers` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `1f234d60a76e`, spec `6b60d0bc786e`

### Release

- Releasecommit: `ab4bc4200643`
- Mergecommit: `3aa387a9179f`
- Gedeployde commit: `3aa387a9179f`
- Back-upverwijzing: `artifacts/backup-20261217T152348Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1f234d60a76e`, spec `6b60d0bc786e`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `bcd7e971aa8b`, spec `6b60d0bc786e`, bevindingen: 4
  - hoog: De aftrekking accepteert een eigen kredietpost ook wanneer een tweede expliciet anker aangeeft dat deze eveneens herstructureringskosten omvat, waardoor de proef nog steeds 54,63% oplevert en de belegger de bedrijfskosten kan onderschatten.
  - hoog: De nieuwe beoordeling van GrossProfit negeert kredietverliesankers van eigen posten binnen de baten, waardoor een gecontroleerde proef met een afzonderlijk als kredietverlies verankerde bank:Deterioro binnen GrossProfit toch 42,12% oplevert op inkomsten die al met kredietverliezen zijn verlaagd.
  - hoog: De afleiding controleert uitsluitend de twee gebruikte bedragen en accepteert ook aantoonbaar tegenstrijdige bronfeiten, zoals 8.000 personeel plus 4.583 overige kosten tegenover 12.583 afgeleide bedrijfskosten, waardoor de belegger ondanks de onverklaarde afwijking een stellige kostenratio krijgt.
  - middel: De gevraagde onderbouwing uit de lokale ING- en Santander-publicaties ontbreekt in beide opgegeven rapportlocaties, waardoor de aansluiting van de werkelijke eigen begrippen, ankers en bronbedragen op de geslaagde synthetische rekenproeven onbewezen blijft.
  - Tegelijk met de controles (item #10410): controles green in 17 s, review in 39 s

### Acceptatieproeven

- Versie `ab4bc4200643`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-17 16:23:42: release geaccepteerd, archiveren gekozen
