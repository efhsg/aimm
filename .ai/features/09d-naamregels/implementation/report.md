# Bouwverslag 09d · Naamregels

Startcommit `f023764` (spec SHA-256 `4a90daa8…`). Werkmap `delivery/run-652-09d-naamregels`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

- `sh scripts/architectuur.sh` op de werkmap: **A1 0, A2 0, A3 0, A4 0, A5 0**, "geen schendingen".
  Op de startcommit: 93 bevindingen (A3 17, A4 76).
- `sh scripts/check.sh`: geslaagd (53 backendtests, frontend-typecontrole).
- De diff raakt onder `backend/aimm` alleen `normalisatie`. Verder wijzigen `backend/tests` en
  `scripts/vergelijk.py`. `frontend`, `scripts/architectuur*` en `scripts/check.sh` blijven ongewijzigd.
- Alle vereiste bronproefuitkomsten gehaald (tabel hieronder).
- Veldverschillen ten opzichte van de startcommit: Shell (bedoeld), Nordea, Santander en Alphabet
  (alleen een redentekst). Geen overgang van **open** naar een bedrag.

## Vóór de bouw

**Leveringen.** In de eigen worktree-database (`pm36-wt571-bd3f45`) is per onderneming van de
proefset één levering opgehaald, ook voor GPC (`GPC.US`, US3724601055, levering 20). Alle 20
leveringen zonder fout. Sampo en Tryg leveren geen jaarcijfers (op de startcommit en nu gelijk).

**Haalbaarheid zonder naamregels.** Per proef getoetst aan de rekenrelaties en de ESEF-verankering
van de publicatie zelf:

- **Shell 2025.** `shel:InterestAndOtherIncome` staat in de rekenrelatie onder `shel:RevenueAndOtherIncome`
  en is volgens de verankering smaller dan `ifrs-full:InvestmentIncome` (buiten de bedrijfsvoering),
  `ifrs-full:GainsLossesOnDisposalsOfNoncurrentAssets` (binnen, IFRS 18 operationele categorie) en
  `ifrs-full:GainsLossesOnExchangeDifferencesOnTranslationRecognisedInProfitOrLoss`. De post overspant
  dus beide kanten van de operationele grens. Op de startcommit leidde de naamregel
  `_GEMENGDE_BATEN = ":InterestAndOtherIncome$"` het resultaat toch af (27.582, methode
  `omzet_min_lasten_exclusief_rente`). Zonder naam is het **open**: vereiste uitkomst haalbaar.
- **GPC 2025.** Groepsstaat `ConsolidatedStatementsofIncome` (kop `us-gaap:IncomeStatementAbstract`):
  winst vóór belasting = `GrossProfit` − `OperatingExpenses` + `NonoperatingIncomeExpense`;
  `OperatingExpenses` = SG&A + afschrijving + `RestructuringCharges` + `ProvisionForDoubtfulAccounts`,
  allemaal standaardbegrippen. Afleiding zonder naamregel: 8.940,698 − 7.980,047 = **960,651**.
- **Ahold Delhaize 2025.** `ifrs-full:ProfitLossFromOperatingActivities` = 3.542 rechtstreeks in de
  groepsstaat met standaardkop, aansluitend op de rekenrelaties.
- **Apple 2025.** `us-gaap:OperatingIncomeLoss` = 133.050 rechtstreeks in `CONSOLIDATEDSTATEMENTSOFOPERATIONS`.
- **ING 2025.** Kosten = `OperatingExpense` − `ing:AdditionToLoanLossProvision`; de extensie is verankerd
  aan IFRS 9-kredietverliezen en `OperatingExpense`, de overige post alleen aan `OperatingExpense`.
  Haalbaar via verankering; de naamtoetsen (`OtherOperatingExpenses?`, `CreditLoss|LoanLoss`) zijn overbodig.
- **NN Group 2025.** `ifrs-full:InsuranceRevenue` en `ifrs-full:InsuranceServiceResult` rechtstreeks.

**Balanskeuze Apple en GPC.** Beide nemen `us-gaap:Assets` en `us-gaap:LiabilitiesCurrent` uit de rol met
kop `us-gaap:StatementOfFinancialPositionAbstract` (Apple `CONSOLIDATEDBALANCESHEETS`, GPC
`ConsolidatedBalanceSheets`), geen segmentas, geen enkelvoudig lid. Apple: begin 364.980 / 176.392
(10-K 0000320193-25-000079), eind 359.241 / 165.631 (10-K 0000320193-26-000026). GPC: begin 19.282,705 / 8.525,380,
eind 20.795,540 / 9.787,705 (10-K 0000040987-26-000003). Ongewijzigd ten opzichte van de startcommit.

**Accijnsnaamtoetsen op de startcommit.** Gemeten met een sonde rond `_omzet` en `_netto_omzet`
over alle leveringen van de proefset:

| Onderneming | Boekjaren | Naamtoets op de startcommit | Effect |
|---|---|---|---|
| Heineken | 2020–2025 | `heia:RevenueLessExciseTaxExpense` via `(revenue\|sales).*(less\|excluding\|netof)excise`; `heia:ExciseTaxExpense` via `"excise" in naam` | Bepaalde de omzet (netto) |
| TotalEnergies | 2020–2025 | `tot:RevenueFromContractsWithCustomersExcludingExciseTax` via dezelfde patronen; `tot:ExciseTax`/`tot:Excisetax`; in `_netto_omzet` ook `excludingexcise` | Bepaalde de omzet (netto) en de route naar het bedrijfsresultaat |

Geen onderneming of boekjaar waar een accijnsnaamtoets de omzet open liet. Nu volgen beide bedragen
uit de rekenrelaties van de groepsstaat: Heineken `heia:RevenueLessExciseTaxExpense` = `Revenue` −
`TaxExpenseOtherThanIncomeTaxExpense`; TotalEnergies `tot:RevenueFromContractsWithCustomersExcludingExciseTax`
= `RevenueFromContractsWithCustomers` − `tot:Excisetax`, en `tot:Excisetax` is verankerd als smaller dan
`ifrs-full:TaxExpenseOtherThanIncomeTaxExpense`. De omzetten zijn gelijk aan de startcommit
(Heineken 2025 28.753, TotalEnergies 2025 182.344). Het vervallen van de naamtoets neemt de aanwijzing
niet weg: een belastingpost in of van de omzet (standaardbegrip of verankerd) blijft twijfel wekken.

**Bron Hoffman.** Vindplaats: *Mappings between Fundamental Accounting Concepts and US GAAP XBRL Taxonomy
Concepts (Human readable)*, <http://www.xbrlsite.com/2014/Reference/Mapping.pdf> (5 pagina's, opgehaald
19-12-2026), met de toelichtingspagina *Fundamental Accounting Concept Relations*,
<http://xbrl.squarespace.com/fundamental-accounting-concept/> (site en contact van Charles Hoffman).
Bevinding: de bron bestaat en is van Hoffman (xbrlsite.com). Ze koppelt elk fundamenteel begrip aan
uitsluitend standaardbegrippen uit `us-gaap`/`dei` met een **probeervolgorde**, bijvoorbeeld
`OperatingIncomeLoss` → `us-gaap:OperatingIncomeLoss` (p. 3), `NonoperatingIncomeLoss` →
`us-gaap:NonoperatingIncomeExpense` (p. 3), `Revenues` → `us-gaap:Revenues`, `SalesRevenueNet`, … (p. 4–5),
`CostsAndExpenses` → `us-gaap:CostsAndExpenses` (p. 1). Geen extensiebegrippen en geen naampatronen.
De toelichtingspagina stelt dat de relaties tussen de fundamentele posten afhangen van de
rapportagestijl ("the relations between the fundamental line items reported change based on which
reporting style an economic entity uses"), met codes als `OILY`/`OILN` voor wel/geen gerapporteerd
bedrijfsresultaat. Dat ondersteunt de opbouw van 09d: een koppeltabel met standaardbegrippen in
volgorde, en strategieën per presentatiewijze. De PDF noemt zelf geen auteur of datum; het jaar
volgt alleen uit het pad (2014). De bron bevat geen regel voor het afleiden van een ontbrekend
bedrijfsresultaat; de [generieke beslisregel](../../../../docs/onderzoek/bedrijfsresultaat-xbrl.md#generieke-beslisregel-voor-normalisatie)
blijft daarvoor leidend.

## Bronproeven

| Proef | Startcommit | Eind (werkmap) | Tabelregel, strategie of reden |
|---|---|---|---|
| Shell 2025 bedrijfsresultaat | 27.582 afgeleid | **open** | Reden: "De post shel:InterestAndOtherIncome omvat volgens de ESEF-verankering baten binnen én buiten de bedrijfsvoering. De operationele grens is daardoor onzeker." (strategie `_vermengd`, grens `ondernemingen.grens` in `ifrs.json`) |
| Shell 2025 marge, ROCE | 10,33%, 9,50% | **open**, met dezelfde reden | Analyse volgt het open bedrijfsresultaat |
| Shell 2025 omzet, omloop | 266.886; 91,95 | **266.886; 91,95** | `ifrs-full:Revenue` (`ondernemingen.omzet`); activa/kortlopend uit de groepsbalans |
| GPC 2025 bedrijfsresultaat | 960,651 afgeleid | **960,651 afgeleid** | Strategie `_gescheiden`: `GrossProfit` − `OperatingExpenses`, controle met winst vóór belasting − `NonoperatingIncomeExpense` |
| GPC 2025 marge, ROCE, omloop | 3,95%; 8,83%; 223,29 | **3,95%; 8,83%; 223,29** | Omzet `RevenueFromContractWithCustomerExcludingAssessedTax`; balans zie boven |
| Ahold Delhaize 2025 | 3.542 gerapporteerd | **3.542 gerapporteerd** | `ifrs-full:ProfitLossFromOperatingActivities` (`ondernemingen.bedrijfsresultaat`) |
| Apple 2025 | 133.050 gerapporteerd | **133.050 gerapporteerd** | `us-gaap:OperatingIncomeLoss` |
| ING 2025 kostenratio | 54,63% (12.583 / 23.035) | **54,63% (12.583 / 23.035)** | Inkomsten `ifrs-full:Revenue`; kosten via `_afleiding`: `OperatingExpense` − kredietlast volgens verankering |
| NN Group 2025 | 11.517; 1.369 | **11.517; 1.369** | `ifrs-full:InsuranceRevenue`, `ifrs-full:InsuranceServiceResult` (`verzekeraars.diensten`) |

Heineken, TotalEnergies, ASML, Airbus, ABN AMRO, Sampo, Tryg, Nike, Bank of America, Travelers,
Progressive en GPC: alle onderdelen gelijk aan de startcommit (`scripts/vergelijk.sh f023764`).

## Veldverschillen en hun reden

`scripts/vergelijk.py` toont nu GPC en per veld `onderdeel · levering · pad: oud → nieuw`, met **open**
voor een leeg bedrag en `afwezig` voor een verdwenen of nieuw veld. De analyse herhaalt geen
jaarcijferverschil. Totaal 712 regels, waarvan Shell 397, Santander 200, Alphabet 67, Nordea 48.

1. **Shell, levering 1, boekjaren 2019–2025, `resultaat`: bedrag → open** (2025: 27582000000.0 → open;
   ook marge, ROCE en kostenpercentage → afwezig met de reden hierboven). Reden: de naamregel
   `:InterestAndOtherIncome$` verviel. Bronbewijs: verankering in het ESEF-pakket
   `21380068P1DRHMJ8KU70-2025-12-31-ESEF-GB-0`, zie *Vóór de bouw*. Omzet en omloop ongewijzigd.
2. **Nordea, levering 9, boekjaren 2023–2025, `inkomsten`: bedrag → open** (2025: 11743000000.0 → open;
   kostenratio 46,03% → afwezig; kosten 5.405 ongewijzigd). Reden: naast
   `nordea:ResultatFoereKreditfoerluster` staat in de rekenrelatie van winst vóór belasting
   `nordea:NettoresultatAvUtlaningIPortfoeljerSomHallsTillFoerfallOchObligatorisktVaerderasTillVerkligtVaerde`
   (+1). Op de startcommit telde die niet als baat omdat de Zweedse naam het patroon
   `Income|Revenue|Trading|Fee|Commission` ontliep. De verankering maakt de post smaller dan
   `ifrs-full:GainsLossesOnFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue`,
   een baat, en niet dan een kredietverlies. Daarmee is `RevenueAndOperatingIncome` niet aantoonbaar de
   volledige baten. Bronbewijs: pakket `529900ODI3047E2LIV03-2025-12-31-ESEF-FI-0`, rol `Resultat`.
3. **Santander, levering 10, boekjaren 2018–2025, `inkomsten`: bedrag → open en `kosten`: bedrag → afwezig**
   (2025: 58670000000.0 → open; 24711000000.0 → afwezig; kostenratio 42,12% → afwezig; ook de
   herzieningsbreuk 2023 vervalt). Reden: de brutobatenroute eiste op naam dat de posten naast
   `ifrs-full:GrossProfit` verkoopresultaten zijn (`(GainsLosses|Ganancias).*(Disposals|HeldForSale|…)`).
   In de publicatie zijn `san:GainsLossesOnDisposalsOfNonFinancialAssetsNet` en
   `san:GainsLossesOnNoncurrentAssetsHeldForSaleNotClassifiedAsDiscontinuedOperations` alleen verankerd aan
   `ProfitLoss` resp. `ProfitLossBeforeTax`, niet aan een standaardbegrip voor verkoopresultaten
   (`banken.verkoopresultaten`). De afgeleide kosten hangen aan dezelfde brutobatentoets. Bronbewijs:
   pakket `5493006QMFDDMYWIAM13-2025-12-31-ESEF-GB-0`, rol `ConsolidatedIncomeStatements`.
4. **Alphabet, levering 15, boekjaren 2013–2025, `kas · ontbreekt · investeringen`: andere redentekst.**
   "Overnames en aankopen van immateriële activa staan samen in één post…" → "De overige
   investeringskasstromen zijn niet uitgesplitst". De investeringen bleven en blijven **open**; alleen
   de uitleg (en de afgeleide teksten in de analyse) verandert. Reden: de oude tekst volgde uit het
   naampatroon `Acquisitions?.*AndPurchases?OfIntangible` op `goog:AcquisitionsNetOfCashAcquiredAndPurchasesOfIntangibleAndOtherAssets`
   (10-K 0001652044-26-000018). SEC kent geen verankering; de nieuwe toets gebruikt alleen de verankering.

Drie verschillen (Shell, Nordea, Santander) zijn tegen de XBRL-publicatie gecontroleerd: rekenrelaties
en definitielink uit de opgeslagen ESEF-pakketten, met de bovenstaande rollen en ankers. De pdf-jaarverslagen
zijn niet geopend.

**Tussentijds gevonden en opgelost.** Een eerste doorrekening gaf ook voor Alphabet 2017 en 2018 een
balansconflict en een open ROCE. Oorzaak: `herzieningen.overige()` vergeleek begrippen na `casefold`. Daardoor
golden `goog:IncomeLossfromEquityMethodInvestmentsandOtherthanTemporaryImpairmentNet` (10-K 2019) en
`goog:IncomeLossFromEquityMethodInvestmentsAndOtherThanTemporaryImpairmentNet` (10-K 2020) als één post.
Nu blijft een standaardbegrip exact gelijk en telt een extensie alleen via haar plaats in dezelfde
rekenrelatie (gewicht en bedrag). Daarmee is de herindeling van `goog:InvestmentPerformanceFees`
weer bewezen en zijn Alphabet 2017–2018 gelijk aan de startcommit.

## Naamtoetsen en hun oplossing

| Plaats op de startcommit | Naamtoets | Oplossing |
|---|---|---|
| `gedeeld.TOELICHTING`, `toelichtingsrol`, `groepsstaten` | rolnaam (`segment`, `note`, `parenthetical`, …) | `groepsstaat()`: standaardkop uit `staatkoppen` en geen `segmentassen`/`enkelvoudige_leden` in de presentatie |
| `gedeeld.RESULTAATKOP`, `_jaarstaten` | regex op koppen | `STAATKOPPEN` per soort uit de koppeltabellen |
| `groepsstaat._groepstitel`, `balans._kortlopend` | rolnaam | `groepsstaat(pre, "balans")` |
| `bedrijfsresultaat._groepsrelaties` | rolnaam, `segment` in kop, `TOELICHTING` op begrippen | standaardkop of één wortel met sluitende keten; segmentas; posten alleen onder een andere wortel gelden als toelichting |
| `bedrijfsresultaat._bedrijfsresultaat` | `parenthetical\|summary\|supplement` | vervalt; alleen structuur |
| `bedrijfsresultaat._GEMENGDE_BATEN` | `:InterestAndOtherIncome$` | `_vermengd` op `OperatingExpense`/`InterestExpense`; een post met ankers aan beide kanten van `grens` blokkeert |
| `bedrijfsresultaat._NIET_OPERATIONEEL`, `_gemengde_posten` | `interest\|nonoperating`, `InterestExpense\|…\|IncomeTax` | `grens.buiten` per grondslag; standaardbegrip of verankering (`_raakt_buiten`) |
| `bedrijfsresultaat._jaarposten`: `"Interest" in t` | substring | `rente_buiten_bedrijfsresultaat` in `us-gaap.json` |
| `bedrijfsresultaat._jaarposten`: `ResearchAndDevelopmentInProcess[0-9]*` | regex op extensie | vervalt; alleen standaardbedrijfskosten |
| `bedrijfsresultaat._omzet`, `_netto_omzet`, `_jaar`: `excise` | regex en `in` | `_accijnsstructuur`: rekenrelaties van de groepsstaat met `accijnzen`/`TaxExpenseOtherThanIncomeTaxExpense` of verankering |
| `bedrijfsresultaat._netto_omzet`: `(InterestExpense\|FinanceIncomeCost)` | regex | alle delen verankerd aan `FinanceIncomeCost` |
| `bedrijfsresultaat._winstketen`: `rol_[0-9]+\|Alternate[0-9]+` | rolnaam | rekenrol zonder presentatie met alleen nettowinst en unieke inhoud |
| `bedrijfsresultaat`: `is_kop`, `begripsnaam` | naam eindigt op `Abstract` | `_met_bedrag`: kop = heeft kinderen en geen feit |
| `banken._volledige_baten` | `Income\|Revenue\|Trading\|Fee\|Commission` | extra post alleen verankerd aan kredietverliezen |
| `banken._brutobaten` | `(GainsLosses\|Ganancias).*(Disposals\|…)` | verankerd aan `verkoopresultaten` |
| `banken._afleiding` | `OtherOperatingExpenses?`, `CreditLoss\|LoanLoss`, `Depreciation\|…` | alleen de verankering |
| `banken._passend`: `"Depreciation" in t` en `IFRS9\|CreditLoss…`, `Interest\|FinanceCost…` | substring en regex | `afschrijvingsposten`, kredietankers en `financiering_en_belasting` via standaardbegrip of verankering (`_is`) |
| `kasposten._indeling` | `startswith`/`endswith` op lokale namen | vervalt; alleen rekenrelaties |
| `kasposten._SOFTWARE` | regex op extensie | vervalt; alleen verankering |
| `kasposten._kapitaaluitgave` | `CapitalExpenditures?\|Capex` | aankoopregel via verankering of rekenrelatie |
| `kasposten`: `Acquisitions?.*AndPurchases?OfIntangible` | regex | verankering aan `overige_aankopen` én `immaterieel` |
| `kasposten._bevestigd_in_segmentstaat`: `"capitalexpenditure" in titel and "segment" in titel` | substring op rol | `segmentstaat()`: segmentas in de presentatie |
| `kasposten._bevestig_bruto` | tekst van de iXBRL-tabel | verplaatst naar de lezer (`lezers/esef.bruto_kasinvesteringen`); leest de tekst van de publicatie, niet een begripsnaam |
| `voortgezet`: `toelichtingsrol`, `"parenthetical" in rol.lower()`, `RESULTAATKOP` | rolnaam | `groepsstaat`, `staatkoppen` |
| `voortgezet.toets_afstoting` | `ReclassificationAdjustments.*Translation.*DiscontinuedOperations$` | extensie smaller dan `afstoting.herrubricering_omrekening` |
| `segmenten`, `voortgezet`: `lokale_naam(...)` van SEC-assen en -leden | gelijkheid van lokale naam | `lezers/sec._leden` geeft `us-gaap:…`/`srt:…` alleen als de namespace van de publicatie bij die FASB-taxonomie hoort; de tabel vergelijkt volledige begrippen |
| `herzieningen.overige`: `casefold` | hoofdletterongevoelige naamgelijkheid | standaardbegrip exact; extensie via plaats in de rekenrelatie |

## Koppeltabellen

- Groepen verwijzen nu met de naam van een koppeling naar haar begrippen (eerst eigen model, dan
  `gedeeld`); een standaardbegrip heeft altijd een voorvoegsel en is dus nooit zo'n naam. Een sleutel van
  een gewogen opbouw verwijst naar één begrip. De oplossing staat in `koppeltabellen.py`.
- `us-gaap:NetIncomeLoss` staat eenmaal (`gedeeld.nettowinst`); de groepen van ondernemingen, banken,
  verzekeraars, kasstroom en herzieningen verwijzen daarnaar.
- Binnen een groep staat geen standaardbegrip twee keer (gecontroleerd na het oplossen van de
  verwijzingen). Een begrip kan wel in een tweede groep voor een afleiding of controle staan, zoals
  `SellingExpense` in `functionele_lasten` en `grens.binnen`.
- Nieuw voor structuur: `gedeeld.staatkoppen` (resultaat, balans, kasstroom), `segmentassen`,
  `enkelvoudige_leden` (`srt:ParentCompanyMember`, `ifrs-full:SeparateMember`); `ondernemingen.grens`,
  `accijnzen`, `rente_buiten_bedrijfsresultaat`, `afstoting.herrubricering_omrekening`;
  `banken.afschrijvingsposten`, `financiering_en_belasting`, `verkoopresultaten`.

**Vervallen begrippen.**

| Tabel | Begrip | Waarom vervallen |
|---|---|---|
| `us-gaap` `ondernemingen.onderzoek` | `us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost` | Alleen nodig voor de vervallen naamuitzondering op lopend onderzoek. Verdienkracht (rekenkader ondernemingen) gebruikt geen uitsplitsing van onderzoekskosten. |
| `us-gaap` `ondernemingen.lopend_onderzoek` | `us-gaap:ResearchAndDevelopmentInProcess` | Idem. |
| `ifrs` `ondernemingen.kasposten.kortlopende_leningen` | `ifrs-full:CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings` | Alleen nodig voor de vervallen tekenafleiding `_indeling`. Winstkwaliteit en vrije kasstroom gebruiken geen kortlopende leningen. |
| `ifrs` `ondernemingen.kasposten.inkoop_eigen_aandelen` | `ifrs-full:PaymentsToAcquireOrRedeemEntitysShares` | Idem; de kasstroomanalyse gebruikt geen inkoop van eigen aandelen. |

`gedeeld.balanskop` en `gedeeld.kasstroomkop` (us-gaap) zijn niet vervallen maar opgenomen in
`gedeeld.staatkoppen`. Alle overige groepen worden door de normalisatie gebruikt voor een veld dat een
analyse leest of voor een afleiding of controle.

## Tests

Aangepast waar een fixture op een rol- of begripsnaam leunde; de fixtures tonen nu de structuur
(standaardkop, segmentas, enkelvoudig lid, verankering, rekenrelatie): `test_esef`, `test_kasinvesteringen`,
`test_operationele_posten`, `test_sec_aansluiting`, `test_sec_jaarstukken`, `test_verdienkracht`.
`_esef_kas` in `test_verdienkracht` kan nu ook wider-narrower-ankers in het pakket schrijven.

## Onzeker of open

- **Dekking banken.** Nordea (2023–2025) en Santander (2018–2025) verliezen hun kostenratio. De
  publicaties verankeren de betrokken posten niet aan een passend standaardbegrip. Een bedrag terugwinnen
  vraagt een nieuwe tabelregel of strategie met bronbewijs; daarvoor is in deze stap geen onderbouwing gevonden.
- **Bruto-kasinvesteringen uit de tabeltekst.** `lezers/esef.bruto_kasinvesteringen` leest nog de omschrijving
  "gross capex (…)" in het jaarverslag als bevestiging. Dat is tekst van de publicatie in de lezer, geen
  begripsnaam; het valt binnen A4.
- **Extensies in herindelingen.** De vergelijking van overige posten koppelt extensies tussen indieningen
  op gewicht en bedrag binnen dezelfde rekenrelatie. Twee verschillende extensies met hetzelfde gewicht en
  bedrag zouden als gelijk gelden.
- **Afstoting.** Een extensie die smaller is dan een herrubricering van omrekeningsverschillen telt nu als
  signaal, ook zonder dat de naam naar beëindigde activiteiten verwijst. Het blijft een waarschuwing naast
  twee standaardfeiten en raakt geen proef.
- Shell en GPC zijn in deze stap niet in de browser geopend; de uitkomst komt uit `scripts/vergelijk.py`
  op de eigen database.

## Hoe te reproduceren

```sh
sh scripts/architectuur.sh          # A1–A5 elk 0
sh scripts/check.sh                 # 53 tests en frontend-types
sh scripts/vergelijk.sh f023764     # veldverschillen inclusief GPC
```
