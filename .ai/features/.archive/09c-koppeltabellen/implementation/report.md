# Bouwverslag 09c — Koppeltabellen

Startcommit en referentie: `d0e9bc7`. Alle proeven hieronder draaiden op die commit plus de
wijzigingen in de werkmap.

## Wat deze stap deed

- `backend/aimm/normalisatie/tabellen/ifrs.json` en `us-gaap.json`: per grondslag één bestand met de
  groepen `ondernemingen`, `banken`, `verzekeraars` en `gedeeld`. Begrippen staan voluit als
  `prefix:Begrip`, lijsten in de volgorde waarin de code ze probeerde. Gewogen opbouwen staan als
  begrip → teken, in de oude volgorde.
- `backend/aimm/normalisatie/koppeltabellen.py` leest de twee bestanden en geeft per groep de
  koppelingen (`ifrs(groep)`, `us_gaap(groep)`). Een verzameling zet de modelcode om met `set`.
- De modelcode (`gedeeld.py`, `banken.py`, `verzekeraars.py` en in `ondernemingen/` de bestanden
  `balans`, `bedrijfsresultaat`, `herzieningen`, `kasposten`, `kasstroom`, `segmenten` en `voortgezet`)
  leest elk exact vergeleken standaardbegrip uit de tabel.
  - Companyfacts-sleutels vormt de code met `samengesteld(US_GAAP, tag)` tot de volledige naam.
  - Voor assen en leden uit de SEC-lezer vergelijkt de code de lokale naam met `lokale_naam` van het
    tabelbegrip.
  - Namen die de code vroeger samenvoegde (`kas + "ContinuingOperations"`, `_IFRS + ...`) of vervangend
    vormde (`_BREDE_AANKOOP.replace(...)`), staan nu voluit in de tabel.
- Naamregels (patronen, begin- en eindtoetsen, deeltekst, gelijkheid op alleen de lokale naam) zijn
  ongewijzigd gebleven.
- Er is geen begrip toegevoegd of weggelaten. Ophalen, opslag, analyse, rapportage, lezers, de publieke
  ingang van `normalisatie` en `scripts/` zijn niet gewijzigd.

## Controle (`sh scripts/architectuur.sh`)

| Regel | Startcommit `d0e9bc7` | Werkmap |
|---|---|---|
| A1 Modulegrenzen | 0 | 0 |
| A2 Modellen en strategieën | 0 | 0 |
| A3 Taxonomiebegrippen | 293 | 17 |
| A4 Tekstinspectie | 77 | 76 |
| A5 Koppeltabellen | 0 | 0 |

A4 daalt met één omdat `.replace("PurchaseOf", "ProceedsFromDisposalsOf")` is vervangen door het
voluit geschreven begrip. De controle meldt geen onvolledige regel.

De 17 A3-meldingen vallen allemaal onder de naamregels uit de spec:

| Melding | Soort naamregel |
|---|---|
| `banken.py:104` `HeldForSale` | patroon `re.search(...)` |
| `banken.py:134` `OtherOperatingExpenses` | patroon `re.fullmatch` met elk voorvoegsel |
| `gedeeld.py:18` `ProfitOrLoss`, `ifrs-full:`, `us-gaap:` | patroon `RESULTAATKOP` |
| `ondernemingen/bedrijfsresultaat.py:278` `InterestAndOtherIncome` | patroon met eindtoets |
| `ondernemingen/bedrijfsresultaat.py:395` `ResearchAndDevelopmentInProcess` | patroon met elk voorvoegsel en volgnummer |
| `ondernemingen/bedrijfsresultaat.py:448` `RevenueFromInterest` | deeltekstpatroon |
| `ondernemingen/bedrijfsresultaat.py:503` `FinanceIncomeCost` | patroon `re.search` |
| `ondernemingen/kasposten.py:25,27` (4 meldingen) | begintoets `naam.startswith(positief/negatief)` |
| `ondernemingen/kasposten.py:39` `LeasePaymentsReceivedOnLeaseReceivables` | gelijkheid op alleen de lokale naam, treft ook extensies |
| `ondernemingen/kasposten.py:53` `CashPaidFor`, `ClassifiedAsInvestingActivities` | patroon `_SOFTWARE` |
| `ondernemingen/kasposten.py:268` `CashOutflowFor` | patroon voor kapitaaluitgaven |

## Begrippen per koppeling

Hulpmiddel: `begrippen.py` uit commit `39fbd33`, op te halen met `git show 39fbd33:.ai/features/09c-koppeltabellen/implementation/begrippen.py`, en te draaien met `d0e9bc7` als referentie.

Het hulpmiddel voert de oude code niet uit. Het werkt in vier stappen:

1. Het leest per koppeling de bron op de startcommit met `git show`.
2. Het controleert dat de genoemde uitdrukking letterlijk in dat bestand staat.
3. Het rekent die uitdrukking uit met alleen de constanten van dat bestand en van de bestanden waaruit
   het importeert. Daarmee komen ook samengevoegde, vervangen en aangevulde namen voluit in de vergelijking.
4. Het zet de uitkomst naast de tabelwaarde uit de werkmap.

Daarna volgen twee toetsen:

- Elk tabelpad hoort bij een koppeling, zodat de tabel geen begrip bevat dat de code niet gebruikte.
- Elke tekstconstante met een begripsnaam in de oude modelcode komt terug in een koppeling. Ook korte
  namen zoals `Assets` tellen mee. Een constante die niet terugkomt, staat in de lijst van naamregels.

Kolom *Volgorde*: `gelijk` bij een lijst of gewogen opbouw met dezelfde volgorde, `n.v.t.` bij één begrip
of een verzameling. Bij `lokaal` levert de SEC-lezer de lokale naam en vergelijkt het hulpmiddel die met
de lokale naam van het tabelbegrip. Het voorvoegsel volgt de taxonomie waarin het begrip is gedefinieerd:

- `srt:` voor `StatementGeographicalAxis` en `ConsolidationItemsAxis`; die assen staan sinds 2018 in SRT.
- `us-gaap:` voor `StatementBusinessSegmentsAxis`, `OperatingSegmentsMember`, `CorporateNonSegmentMember`,
  `MaterialReconcilingItemsMember` en `SegmentDiscontinuedOperationsMember`.

Deze toewijzing is gebaseerd op de taxonomie. In deze stap is ze niet per publicatie tegen de bron
gecontroleerd. De code vergelijkt alleen de lokale naam, dus de uitkomst hangt niet van het voorvoegsel af.

| Koppeling in de tabel | Startcommit | Tabel | Alleen startcommit | Alleen tabel | Volgorde |
|---|---|---|---|---|---|
| `ifrs.gedeeld.eigen_vermogen.totaal` | gedeeld.py `eigen_vermogen`: `"ifrs-full:Equity"` = ifrs-full:Equity | ifrs-full:Equity | — | — | n.v.t. |
| `ifrs.gedeeld.eigen_vermogen.aandeelhouders` | gedeeld.py `eigen_vermogen`: `"ifrs-full:EquityAttributableToOwnersOfParent"` = ifrs-full:EquityAttributableToOwnersOfParent | ifrs-full:EquityAttributableToOwnersOfParent | — | — | n.v.t. |
| `ifrs.gedeeld.eigen_vermogen.activa` | gedeeld.py `eigen_vermogen`: `"ifrs-full:Assets"` = ifrs-full:Assets | ifrs-full:Assets | — | — | n.v.t. |
| `ifrs.gedeeld.eigen_vermogen.verplichtingen` | gedeeld.py `eigen_vermogen`: `"ifrs-full:Liabilities"` = ifrs-full:Liabilities | ifrs-full:Liabilities | — | — | n.v.t. |
| `ifrs.gedeeld.eigen_vermogen.passiva` | gedeeld.py `eigen_vermogen`: `"ifrs-full:EquityAndLiabilities"` = ifrs-full:EquityAndLiabilities | ifrs-full:EquityAndLiabilities | — | — | n.v.t. |
| `ifrs.gedeeld.eigen_vermogen.minderheid` | gedeeld.py `eigen_vermogen`: `"ifrs-full:NoncontrollingInterests"` = ifrs-full:NoncontrollingInterests | ifrs-full:NoncontrollingInterests | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.totaal` | gedeeld.py `eigen_vermogen`: `"us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"` = us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest | us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.aandeelhouders` | gedeeld.py `eigen_vermogen`: `"us-gaap:StockholdersEquity"` = us-gaap:StockholdersEquity | us-gaap:StockholdersEquity | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.activa` | gedeeld.py `eigen_vermogen`: `"us-gaap:Assets"` = us-gaap:Assets | us-gaap:Assets | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.verplichtingen` | gedeeld.py `eigen_vermogen`: `"us-gaap:Liabilities"` = us-gaap:Liabilities | us-gaap:Liabilities | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.passiva` | gedeeld.py `eigen_vermogen`: `"us-gaap:LiabilitiesAndStockholdersEquity"` = us-gaap:LiabilitiesAndStockholdersEquity | us-gaap:LiabilitiesAndStockholdersEquity | — | — | n.v.t. |
| `us-gaap.gedeeld.eigen_vermogen.minderheid` | gedeeld.py `eigen_vermogen`: `"us-gaap:MinorityInterest"` = us-gaap:MinorityInterest | us-gaap:MinorityInterest | — | — | n.v.t. |
| `us-gaap.gedeeld.jaarwinst` | gedeeld.py: `_WINST` = us-gaap:NetIncomeLoss, us-gaap:ProfitLoss | us-gaap:NetIncomeLoss, us-gaap:ProfitLoss | — | — | n.v.t. |
| `us-gaap.gedeeld.operationele_kasstroom` | gedeeld.py: `_KAS` = us-gaap:NetCashProvidedByUsedInOperatingActivities, us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | us-gaap:NetCashProvidedByUsedInOperatingActivities, us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | — | — | n.v.t. |
| `us-gaap.gedeeld.balanstotaal` | gedeeld.py `_jaarstaten`: `{"Assets"}` = us-gaap:Assets | us-gaap:Assets | — | — | n.v.t. |
| `us-gaap.gedeeld.voor_belasting` | gedeeld.py: `VOOR_BELASTING` = us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest | us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest | — | — | n.v.t. |
| `us-gaap.gedeeld.voor_belasting_oud` | gedeeld.py: `VOOR_BELASTING_OUD` = us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments | us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments | — | — | n.v.t. |
| `us-gaap.gedeeld.balanskop` | gedeeld.py `_jaarstaten`: `"us-gaap:StatementOfFinancialPositionAbstract"` = us-gaap:StatementOfFinancialPositionAbstract | us-gaap:StatementOfFinancialPositionAbstract | — | — | n.v.t. |
| `us-gaap.gedeeld.kasstroomkop` | gedeeld.py `_jaarstaten`: `"us-gaap:StatementOfCashFlowsAbstract"` = us-gaap:StatementOfCashFlowsAbstract | us-gaap:StatementOfCashFlowsAbstract | — | — | n.v.t. |
| `us-gaap.banken.posten` | banken.py: `_POSTEN` = rente=us-gaap:InterestIncomeExpenseNet, overig=us-gaap:NoninterestIncome, kosten=us-gaap:NoninterestExpense, voor_belasting=us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest | rente=us-gaap:InterestIncomeExpenseNet, overig=us-gaap:NoninterestIncome, kosten=us-gaap:NoninterestExpense, voor_belasting=us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest | — | — | n.v.t. |
| `ifrs.banken.inkomsten` | banken.py: `_INKOMSTEN` = ifrs-full:Revenue, ifrs-full:RevenueAndOperatingIncome | ifrs-full:Revenue, ifrs-full:RevenueAndOperatingIncome | — | — | n.v.t. |
| `ifrs.banken.kosten` | banken.py: `_KOSTEN` = ifrs-full:OperatingExpense | ifrs-full:OperatingExpense | — | — | n.v.t. |
| `ifrs.banken.kredietverliezen` | banken.py: `_KREDIETVERLIEZEN` = ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9, ifrs-full:ImpairmentLossOnFinancialAssets | ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9, ifrs-full:ImpairmentLossOnFinancialAssets | — | — | n.v.t. |
| `ifrs.banken.kredietverlies_leningen` | banken.py: `"ifrs-full:ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances"` = ifrs-full:ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances | ifrs-full:ImpairmentLossRecognisedInProfitOrLossLoansAndAdvances | — | — | n.v.t. |
| `ifrs.banken.nettorente` | banken.py: `_NETTORENTE` = ifrs-full:InterestRevenueExpense | ifrs-full:InterestRevenueExpense | — | — | n.v.t. |
| `ifrs.banken.voor_belasting` | banken.py: `_VOOR_BELASTING` = ifrs-full:ProfitLossBeforeTax | ifrs-full:ProfitLossBeforeTax | — | — | n.v.t. |
| `ifrs.banken.nettowinst` | banken.py: `"ifrs-full:ProfitLoss"` = ifrs-full:ProfitLoss | ifrs-full:ProfitLoss | — | — | n.v.t. |
| `ifrs.banken.brutobaten` | banken.py: `_BRUTO` = ifrs-full:GrossProfit | ifrs-full:GrossProfit | — | — | n.v.t. |
| `ifrs.banken.beheerskosten` | banken.py: `_BEHEER` = ifrs-full:AdministrativeExpense | ifrs-full:AdministrativeExpense | — | — | n.v.t. |
| `ifrs.banken.afschrijvingen` | banken.py: `_AFSCHRIJVING` = ifrs-full:DepreciationAndAmortisationExpense | ifrs-full:DepreciationAndAmortisationExpense | — | — | n.v.t. |
| `ifrs.banken.personeelskosten` | banken.py: `_PERSONEEL` = ifrs-full:EmployeeBenefitsExpense | ifrs-full:EmployeeBenefitsExpense | — | — | n.v.t. |
| `ifrs.banken.provisiebaten` | banken.py `_brutobaten`: `"ifrs-full:FeeAndCommissionIncome"` = ifrs-full:FeeAndCommissionIncome | ifrs-full:FeeAndCommissionIncome | — | — | n.v.t. |
| `ifrs.banken.provisielasten` | banken.py `_brutobaten`: `"ifrs-full:FeeAndCommissionExpense"` = ifrs-full:FeeAndCommissionExpense | ifrs-full:FeeAndCommissionExpense | — | — | n.v.t. |
| `ifrs.banken.badwill` | banken.py `_brutobaten`: `"ifrs-full:GainRecognisedInBargainPurchaseTransaction"` = ifrs-full:GainRecognisedInBargainPurchaseTransaction | ifrs-full:GainRecognisedInBargainPurchaseTransaction | — | — | n.v.t. |
| `ifrs.banken.extra_lasten` | banken.py `_afleiding`: `uitzonderingen` = ifrs-full:ImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss, ifrs-full:Provisions | ifrs-full:ImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss, ifrs-full:Provisions | — | — | n.v.t. |
| `ifrs.verzekeraars.groep` | verzekeraars.py: `_IFRS_GROEP` = voor_belasting=ifrs-full:ProfitLossBeforeTax | voor_belasting=ifrs-full:ProfitLossBeforeTax | — | — | n.v.t. |
| `ifrs.verzekeraars.diensten` | verzekeraars.py: `_DIENSTEN` = verzekeringsresultaat=ifrs-full:InsuranceServiceResult, verzekeringsopbrengsten=ifrs-full:InsuranceRevenue | verzekeringsresultaat=ifrs-full:InsuranceServiceResult, verzekeringsopbrengsten=ifrs-full:InsuranceRevenue | — | — | n.v.t. |
| `us-gaap.verzekeraars.groep` | verzekeraars.py: `_US_GAAP` = voor_belasting=us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest, belasting=us-gaap:IncomeTaxExpenseBenefit, groepswinst=us-gaap:ProfitLoss | voor_belasting=us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest, belasting=us-gaap:IncomeTaxExpenseBenefit, groepswinst=us-gaap:ProfitLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.balans` | ondernemingen/balans.py: `_BALANS` = activa=us-gaap:Assets, kortlopend=us-gaap:LiabilitiesCurrent | activa=us-gaap:Assets, kortlopend=us-gaap:LiabilitiesCurrent | — | — | n.v.t. |
| `ifrs.ondernemingen.balans` | ondernemingen/balans.py: `_BALANS` = activa=ifrs-full:Assets, kortlopend=ifrs-full:CurrentLiabilities | activa=ifrs-full:Assets, kortlopend=ifrs-full:CurrentLiabilities | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.totaal` | ondernemingen/balans.py `_kortlopend`: `kort` = ifrs-full:CurrentLiabilities | ifrs-full:CurrentLiabilities | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.zonder_verkoopgroepen` | ondernemingen/balans.py `_kortlopend`: `deel` = ifrs-full:CurrentLiabilitiesOtherThanLiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale | ifrs-full:CurrentLiabilitiesOtherThanLiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.verkoopgroepen` | ondernemingen/balans.py `_kortlopend`: `verkoop` = ifrs-full:LiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale | ifrs-full:LiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.activa` | ondernemingen/balans.py `_kortlopend`: `actief` = ifrs-full:Assets | ifrs-full:Assets | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.passiva` | ondernemingen/balans.py `_kortlopend`: `passief` = ifrs-full:EquityAndLiabilities | ifrs-full:EquityAndLiabilities | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.eigen_vermogen` | ondernemingen/balans.py `_kortlopend`: `eigen` = ifrs-full:Equity | ifrs-full:Equity | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.verplichtingen` | ondernemingen/balans.py `_kortlopend`: `vreemd` = ifrs-full:Liabilities | ifrs-full:Liabilities | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.langlopend` | ondernemingen/balans.py `_kortlopend`: `lang` = ifrs-full:NoncurrentLiabilities | ifrs-full:NoncurrentLiabilities | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.balanskop` | ondernemingen/balans.py `_kortlopend`: `kop` = ifrs-full:StatementOfFinancialPositionAbstract | ifrs-full:StatementOfFinancialPositionAbstract | — | — | n.v.t. |
| `ifrs.ondernemingen.kortlopend.groepskop` | ondernemingen/balans.py `_kortlopend`: `groep` = ifrs-full:CurrentLiabilitiesAbstract | ifrs-full:CurrentLiabilitiesAbstract | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.segmentas` | ondernemingen/segmenten.py: `_SEGMENT` = StatementBusinessSegmentsAxis | us-gaap:StatementBusinessSegmentsAxis | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.gebiedsas` | ondernemingen/segmenten.py: `_GEBIED` = StatementGeographicalAxis | srt:StatementGeographicalAxis | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.consolidatieas` | ondernemingen/segmenten.py: `_CONSOLIDATIE` = ConsolidationItemsAxis | srt:ConsolidationItemsAxis | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.overige_leden` | ondernemingen/segmenten.py: `_OVERIG` = CorporateNonSegmentMember, MaterialReconcilingItemsMember, SegmentDiscontinuedOperationsMember | us-gaap:CorporateNonSegmentMember, us-gaap:MaterialReconcilingItemsMember, us-gaap:SegmentDiscontinuedOperationsMember | — | — | gelijk |
| `us-gaap.ondernemingen.segmenten.bedrijfssegmenten` | ondernemingen/segmenten.py `lid`: `"OperatingSegmentsMember"` = OperatingSegmentsMember | us-gaap:OperatingSegmentsMember | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.stroom` | ondernemingen/segmenten.py `telt`: `"us-gaap:PaymentsToAcquirePropertyPlantAndEquipment"` = us-gaap:PaymentsToAcquirePropertyPlantAndEquipment | us-gaap:PaymentsToAcquirePropertyPlantAndEquipment | — | — | n.v.t. |
| `us-gaap.ondernemingen.segmenten.standen` | ondernemingen/segmenten.py `telt`: `("us-gaap:Assets", "us-gaap:LiabilitiesCurrent")` = us-gaap:Assets, us-gaap:LiabilitiesCurrent | us-gaap:Assets, us-gaap:LiabilitiesCurrent | — | — | gelijk |
| `us-gaap.ondernemingen.herzieningen.pensioenlast` | ondernemingen/herzieningen.py: `_PENSIOEN` = us-gaap:DefinedBenefitPlanNetPeriodicBenefitCost | us-gaap:DefinedBenefitPlanNetPeriodicBenefitCost | — | — | n.v.t. |
| `us-gaap.ondernemingen.herzieningen.diensttijdkosten` | ondernemingen/herzieningen.py: `_DIENSTTIJD` = us-gaap:DefinedBenefitPlanServiceCost | us-gaap:DefinedBenefitPlanServiceCost | — | — | n.v.t. |
| `us-gaap.ondernemingen.herzieningen.nettowinst` | ondernemingen/herzieningen.py `_pensioen`: `winst` = us-gaap:NetIncomeLoss | us-gaap:NetIncomeLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.herzieningen.nettowinst` | ondernemingen/herzieningen.py `_kostenstaat`: `winst` = us-gaap:NetIncomeLoss | us-gaap:NetIncomeLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.herzieningen.bedrijfsresultaat` | ondernemingen/herzieningen.py `_kostenstaat`: `bedrijfswinst` = us-gaap:OperatingIncomeLoss | us-gaap:OperatingIncomeLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.herzieningen.belasting` | ondernemingen/herzieningen.py `_kostenstaat`: `belasting` = us-gaap:IncomeTaxExpenseBenefit | us-gaap:IncomeTaxExpenseBenefit | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.nettowinst` | ondernemingen/kasstroom.py: `_NETTO` = us-gaap:NetIncomeLoss | us-gaap:NetIncomeLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.minderheid` | ondernemingen/kasstroom.py: `_MINDERHEID` = us-gaap:NetIncomeLossAttributableToNoncontrollingInterest | us-gaap:NetIncomeLossAttributableToNoncontrollingInterest | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.operationeel` + `ifrs.ondernemingen.kasstroom.operationeel_voortgezet` + `us-gaap.ondernemingen.kasstroom.operationeel` + `us-gaap.ondernemingen.kasstroom.operationeel_voortgezet` | ondernemingen/kasstroom.py: `_KASPOSTEN` = ifrs-full:CashFlowsFromUsedInOperatingActivities, ifrs-full:CashFlowsFromUsedInOperatingActivitiesContinuingOperations, us-gaap:NetCashProvidedByUsedInOperatingActivities, us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | ifrs-full:CashFlowsFromUsedInOperatingActivities, ifrs-full:CashFlowsFromUsedInOperatingActivitiesContinuingOperations, us-gaap:NetCashProvidedByUsedInOperatingActivities, us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.groepswinst` + `ifrs.ondernemingen.kasstroom.groepswinst_voortgezet` | ondernemingen/kasstroom.py: `_WINST` = ifrs-full:ProfitLoss, ifrs-full:ProfitLossFromContinuingOperations | ifrs-full:ProfitLoss, ifrs-full:ProfitLossFromContinuingOperations | — | — | gelijk |
| `us-gaap.ondernemingen.kasstroom.groepswinst` + `us-gaap.ondernemingen.kasstroom.groepswinst_voortgezet` | ondernemingen/kasstroom.py: `_WINST` = us-gaap:ProfitLoss, us-gaap:IncomeLossFromContinuingOperationsIncludingPortionAttributableToNoncontrollingInterest | us-gaap:ProfitLoss, us-gaap:IncomeLossFromContinuingOperationsIncludingPortionAttributableToNoncontrollingInterest | — | — | gelijk |
| `us-gaap.ondernemingen.kasstroom.belasting` | ondernemingen/kasstroom.py `_bevestigt_netto`: `belasting` = us-gaap:IncomeTaxExpenseBenefit | us-gaap:IncomeTaxExpenseBenefit | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.operationeel` | ondernemingen/kasposten.py: `_KAS` = ifrs-full:CashFlowsFromUsedInOperatingActivities | ifrs-full:CashFlowsFromUsedInOperatingActivities | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.operationeel` | ondernemingen/kasposten.py: `_US_KAS` = us-gaap:NetCashProvidedByUsedInOperatingActivities | us-gaap:NetCashProvidedByUsedInOperatingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.operationeel_voortgezet` | ondernemingen/kasposten.py `_kas`: `kas + "ContinuingOperations"` = ifrs-full:CashFlowsFromUsedInOperatingActivitiesContinuingOperations | ifrs-full:CashFlowsFromUsedInOperatingActivitiesContinuingOperations | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.operationeel_voortgezet` | ondernemingen/kasposten.py `_kas`: `kas + "ContinuingOperations"` = us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.investeringen` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = ifrs-full:CashFlowsFromUsedInInvestingActivities | ifrs-full:CashFlowsFromUsedInInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.investeringen_voortgezet` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = ifrs-full:CashFlowsFromUsedInInvestingActivitiesContinuingOperations | ifrs-full:CashFlowsFromUsedInInvestingActivitiesContinuingOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.financiering` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = ifrs-full:CashFlowsFromUsedInFinancingActivities | ifrs-full:CashFlowsFromUsedInFinancingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.financiering_voortgezet` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = ifrs-full:CashFlowsFromUsedInFinancingActivitiesContinuingOperations | ifrs-full:CashFlowsFromUsedInFinancingActivitiesContinuingOperations | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.investeringen` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = us-gaap:NetCashProvidedByUsedInInvestingActivities | us-gaap:NetCashProvidedByUsedInInvestingActivities | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.investeringen_voortgezet` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = us-gaap:NetCashProvidedByUsedInInvestingActivitiesContinuingOperations | us-gaap:NetCashProvidedByUsedInInvestingActivitiesContinuingOperations | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.financiering` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = us-gaap:NetCashProvidedByUsedInFinancingActivities | us-gaap:NetCashProvidedByUsedInFinancingActivities | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasstroom.financiering_voortgezet` | ondernemingen/kasposten.py `_kas`: `(_IFRS + "CashFlowsFromUsedIn" if ifrs else _US + "NetCashProvidedByUsedIn") + activiteit` = us-gaap:NetCashProvidedByUsedInFinancingActivitiesContinuingOperations | us-gaap:NetCashProvidedByUsedInFinancingActivitiesContinuingOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.investeringen` | ondernemingen/kasposten.py `_andere_kasstroom`: `saldo` = ifrs-full:CashFlowsFromUsedInInvestingActivities | ifrs-full:CashFlowsFromUsedInInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.investeringen` | ondernemingen/kasposten.py `_kapitaaluitgave`: `saldo` = ifrs-full:CashFlowsFromUsedInInvestingActivities | ifrs-full:CashFlowsFromUsedInInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasstroom.investeringen_voortgezet` | ondernemingen/kasposten.py `_kas`: `_IFRS + "CashFlowsFromUsedInInvestingActivitiesContinuingOperations"` = ifrs-full:CashFlowsFromUsedInInvestingActivitiesContinuingOperations | ifrs-full:CashFlowsFromUsedInInvestingActivitiesContinuingOperations | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.overige_investeringen` | ondernemingen/kasposten.py: `_OVERIG_US` = us-gaap:PaymentsForProceedsFromOtherInvestingActivities | us-gaap:PaymentsForProceedsFromOtherInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.kortlopende_leningen` | ondernemingen/kasposten.py `_indeling`: `_IFRS + "CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings"` = ifrs-full:CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings | ifrs-full:CashFlowsFromUsedInIncreaseDecreaseInCurrentBorrowings | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.inkoop_eigen_aandelen` | ondernemingen/kasposten.py `_indeling`: `_IFRS + "PaymentsToAcquireOrRedeemEntitysShares"` = ifrs-full:PaymentsToAcquireOrRedeemEntitysShares | ifrs-full:PaymentsToAcquireOrRedeemEntitysShares | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.overige_aankopen` + `us-gaap.ondernemingen.kasposten.overige_aankopen` | ondernemingen/kasposten.py: `_OVERIGE_AANKOPEN` = ifrs-full:CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities, ifrs-full:CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities, ifrs-full:OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities, us-gaap:PaymentsToAcquireAvailableForSaleSecurities, us-gaap:PaymentsToAcquireAvailableForSaleSecuritiesDebt, us-gaap:PaymentsToAcquireBusinessesAndInterestInAffiliates, us-gaap:PaymentsToAcquireBusinessesNetOfCashAcquired, us-gaap:PaymentsToAcquireEquityMethodInvestments, us-gaap:PaymentsToAcquireInvestments, us-gaap:PaymentsToAcquireOtherInvestments | ifrs-full:CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities, ifrs-full:CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities, ifrs-full:OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities, us-gaap:PaymentsToAcquireAvailableForSaleSecurities, us-gaap:PaymentsToAcquireAvailableForSaleSecuritiesDebt, us-gaap:PaymentsToAcquireBusinessesAndInterestInAffiliates, us-gaap:PaymentsToAcquireBusinessesNetOfCashAcquired, us-gaap:PaymentsToAcquireEquityMethodInvestments, us-gaap:PaymentsToAcquireInvestments, us-gaap:PaymentsToAcquireOtherInvestments | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.ontvangsten` + `us-gaap.ondernemingen.kasposten.ontvangsten` | ondernemingen/kasposten.py: `_ONTVANGSTEN` = ifrs-full:CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities, ifrs-full:DividendsReceivedClassifiedAsInvestingActivities, ifrs-full:DividendsReceivedFromInvestmentsAccountedForUsingEquityMethodClassifiedAsInvestingActivities, ifrs-full:InterestReceivedClassifiedAsInvestingActivities, ifrs-full:OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities, ifrs-full:ProceedsFromDisposalOfNoncurrentAssetsOrDisposalGroupsClassifiedAsHeldForSaleAndDiscontinuedOperations, ifrs-full:ProceedsFromOtherLongtermAssetsClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOfInvestmentsAccountedForUsingEquityMethod, ifrs-full:ProceedsFromSalesOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod, ifrs-full:ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOrMaturityOfFinancialInstrumentsClassifiedAsInvestingActivities, us-gaap:ProceedsFromMaturitiesPrepaymentsAndCallsOfAvailableForSaleSecurities, us-gaap:ProceedsFromSaleAndMaturityOfOtherInvestments, us-gaap:ProceedsFromSaleMaturityAndCollectionsOfInvestments, us-gaap:ProceedsFromSaleOfAvailableForSaleSecurities, us-gaap:ProceedsFromSaleOfAvailableForSaleSecuritiesDebt, us-gaap:ProceedsFromSaleOfProductiveAssets, us-gaap:ProceedsFromSaleOfPropertyPlantAndEquipment | ifrs-full:CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities, ifrs-full:DividendsReceivedClassifiedAsInvestingActivities, ifrs-full:DividendsReceivedFromInvestmentsAccountedForUsingEquityMethodClassifiedAsInvestingActivities, ifrs-full:InterestReceivedClassifiedAsInvestingActivities, ifrs-full:OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities, ifrs-full:ProceedsFromDisposalOfNoncurrentAssetsOrDisposalGroupsClassifiedAsHeldForSaleAndDiscontinuedOperations, ifrs-full:ProceedsFromOtherLongtermAssetsClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOfInvestmentsAccountedForUsingEquityMethod, ifrs-full:ProceedsFromSalesOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod, ifrs-full:ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities, ifrs-full:ProceedsFromSalesOrMaturityOfFinancialInstrumentsClassifiedAsInvestingActivities, us-gaap:ProceedsFromMaturitiesPrepaymentsAndCallsOfAvailableForSaleSecurities, us-gaap:ProceedsFromSaleAndMaturityOfOtherInvestments, us-gaap:ProceedsFromSaleMaturityAndCollectionsOfInvestments, us-gaap:ProceedsFromSaleOfAvailableForSaleSecurities, us-gaap:ProceedsFromSaleOfAvailableForSaleSecuritiesDebt, us-gaap:ProceedsFromSaleOfProductiveAssets, us-gaap:ProceedsFromSaleOfPropertyPlantAndEquipment | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.verkoop_bedrijf` | ondernemingen/kasposten.py: `_VERKOOP_BEDRIJF` = ifrs-full:CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities | ifrs-full:CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.overig_investeringssaldo` | ondernemingen/kasposten.py: `_OVERIG_SALDO` = ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities | ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.materieel` | ondernemingen/kasposten.py: `_MATERIEEL` = ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities | ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.immaterieel` | ondernemingen/kasposten.py: `_IMMATERIEEL` = ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities | ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.brede_aankoop` | ondernemingen/kasposten.py: `_BREDE_AANKOOP` = ifrs-full:PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets | ifrs-full:PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.brede_verkoop` | ondernemingen/kasposten.py `_andere_kasstroom`: `_BREDE_AANKOOP.replace("PurchaseOf", "ProceedsFromDisposalsOf")` = ifrs-full:ProceedsFromDisposalsOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets | ifrs-full:ProceedsFromDisposalsOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.financiele_aankopen` | ondernemingen/kasposten.py: `_FINANCIEEL` = ifrs-full:OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities, ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities, ifrs-full:PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod, ifrs-full:PurchaseOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod | ifrs-full:OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities, ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities, ifrs-full:PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod, ifrs-full:PurchaseOfInvestmentsOtherThanInvestmentsAccountedForUsingEquityMethod | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.afschrijving` | ondernemingen/kasposten.py `_bevestigd_in_segmentstaat`: `_US + "Depreciation"` = us-gaap:Depreciation | us-gaap:Depreciation | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.investeringsinstroom` | ondernemingen/kasposten.py `_andere_kasstroom`: `_IFRS + "InflowsOfCashFromInvestingActivities"` = ifrs-full:InflowsOfCashFromInvestingActivities | ifrs-full:InflowsOfCashFromInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.investeringsuitstroom` | ondernemingen/kasposten.py `_andere_kasstroom`: `_IFRS + "OutflowsOfCashFromInvestingActivities"` = ifrs-full:OutflowsOfCashFromInvestingActivities | ifrs-full:OutflowsOfCashFromInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.overige_vaste_activa` | ondernemingen/kasposten.py `_kapitaaluitgave`: `activa` = ifrs-full:PurchaseOfOtherLongtermAssetsClassifiedAsInvestingActivities | ifrs-full:PurchaseOfOtherLongtermAssetsClassifiedAsInvestingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.financieel_naast_kapitaaluitgaven` | ondernemingen/kasposten.py `_kapitaaluitgave`: `financieel` = ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities, ifrs-full:PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod | ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities, ifrs-full:PurchaseOfInterestsInInvestmentsAccountedForUsingEquityMethod | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.leases` | ondernemingen/kasposten.py `_kas`: `_IFRS + "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"` = ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities | ifrs-full:PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.rente_financiering` | ondernemingen/kasposten.py `_kas`: `_IFRS + "InterestPaidClassifiedAsFinancingActivities"` = ifrs-full:InterestPaidClassifiedAsFinancingActivities | ifrs-full:InterestPaidClassifiedAsFinancingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.rente_operationeel` | ondernemingen/kasposten.py `_kas`: `_IFRS + "InterestPaidClassifiedAsOperatingActivities"` = ifrs-full:InterestPaidClassifiedAsOperatingActivities | ifrs-full:InterestPaidClassifiedAsOperatingActivities | — | — | n.v.t. |
| `ifrs.ondernemingen.kasposten.beloning` | ondernemingen/kasposten.py `_kas`: `kosten ; _IFRS + "AdjustmentsForSharebasedPayments"` = ifrs-full:ExpenseFromSharebasedPaymentTransactions, ifrs-full:AdjustmentsForSharebasedPayments | ifrs-full:ExpenseFromSharebasedPaymentTransactions, ifrs-full:AdjustmentsForSharebasedPayments | — | — | gelijk |
| `us-gaap.ondernemingen.kasposten.materieel` | ondernemingen/kasposten.py `_kas`: `_US + "PaymentsToAcquirePropertyPlantAndEquipment"` = us-gaap:PaymentsToAcquirePropertyPlantAndEquipment | us-gaap:PaymentsToAcquirePropertyPlantAndEquipment | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.immaterieel` | ondernemingen/kasposten.py `_kas`: `_US + "PaymentsToAcquireIntangibleAssets"` = us-gaap:PaymentsToAcquireIntangibleAssets | us-gaap:PaymentsToAcquireIntangibleAssets | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.leases` | ondernemingen/kasposten.py `_kas`: `_US + "FinanceLeasePrincipalPayments"` = us-gaap:FinanceLeasePrincipalPayments | us-gaap:FinanceLeasePrincipalPayments | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.beloning` | ondernemingen/kasposten.py `_kas`: `_US + "ShareBasedCompensation"` = us-gaap:ShareBasedCompensation | us-gaap:ShareBasedCompensation | — | — | gelijk |
| `us-gaap.ondernemingen.kasposten.beleggingen` | ondernemingen/kasposten.py `_kas`: `_US + "PaymentsForProceedsFromInvestments"` = us-gaap:PaymentsForProceedsFromInvestments | us-gaap:PaymentsForProceedsFromInvestments | — | — | n.v.t. |
| `us-gaap.ondernemingen.kasposten.investeringen_beeindigd` | ondernemingen/kasposten.py `_kas`: `_US + "CapitalExpenditureDiscontinuedOperations"` = us-gaap:CapitalExpenditureDiscontinuedOperations | us-gaap:CapitalExpenditureDiscontinuedOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.omzet` + `us-gaap.ondernemingen.omzet` | ondernemingen/bedrijfsresultaat.py: `_OMZET` = ifrs-full:Revenue, us-gaap:Revenues, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:SalesRevenueNet | ifrs-full:Revenue, us-gaap:Revenues, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:SalesRevenueNet | — | — | gelijk |
| `ifrs.ondernemingen.bedrijfsresultaat` + `us-gaap.ondernemingen.bedrijfsresultaat` | ondernemingen/bedrijfsresultaat.py: `_RESULTAAT` = ifrs-full:ProfitLossFromOperatingActivities, us-gaap:OperatingIncomeLoss | ifrs-full:ProfitLossFromOperatingActivities, us-gaap:OperatingIncomeLoss | — | — | gelijk |
| `us-gaap.ondernemingen.kostprijs` | ondernemingen/bedrijfsresultaat.py: `_KOSTPRIJS_US` = us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue | us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue | — | — | gelijk |
| `ifrs.ondernemingen.kostprijs` + `us-gaap.ondernemingen.kostprijs` | ondernemingen/bedrijfsresultaat.py: `_KOSTPRIJS` = ifrs-full:CostOfSales, us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue | ifrs-full:CostOfSales, us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue | — | — | gelijk |
| `us-gaap.ondernemingen.goederenomzet` | ondernemingen/bedrijfsresultaat.py: `_GOEDEREN` = us-gaap:SalesRevenueGoodsNet | us-gaap:SalesRevenueGoodsNet | — | — | n.v.t. |
| `us-gaap.ondernemingen.goederenkostprijs` | ondernemingen/bedrijfsresultaat.py: `_GOEDERENKOSTEN` = us-gaap:CostOfGoodsSold | us-gaap:CostOfGoodsSold | — | — | n.v.t. |
| `us-gaap.ondernemingen.brutowinst` | ondernemingen/bedrijfsresultaat.py: `_BRUTO` = us-gaap:GrossProfit | us-gaap:GrossProfit | — | — | n.v.t. |
| `ifrs.ondernemingen.brutowinst` | ondernemingen/bedrijfsresultaat.py `_kosten`: `"ifrs-full:GrossProfit"` = ifrs-full:GrossProfit | ifrs-full:GrossProfit | — | — | n.v.t. |
| `ifrs.ondernemingen.overige_belastingen` | ondernemingen/bedrijfsresultaat.py: `_BELASTING` = ifrs-full:TaxExpenseOtherThanIncomeTaxExpense | ifrs-full:TaxExpenseOtherThanIncomeTaxExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.omzet_inclusief_belasting` | ondernemingen/bedrijfsresultaat.py: `_INCLUSIEF` = us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax | us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax | — | — | n.v.t. |
| `ifrs.ondernemingen.kostprijs` + `us-gaap.ondernemingen.kostprijs` + `us-gaap.ondernemingen.brutowinst` + `ifrs.ondernemingen.brutowinst` | ondernemingen/bedrijfsresultaat.py: `_KOSTENPOSTEN` = ifrs-full:CostOfSales, ifrs-full:GrossProfit, us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue, us-gaap:GrossProfit | ifrs-full:CostOfSales, ifrs-full:GrossProfit, us-gaap:CostOfGoodsAndServicesSold, us-gaap:CostOfRevenue, us-gaap:GrossProfit | — | — | n.v.t. |
| `ifrs.ondernemingen.omzet` + `us-gaap.ondernemingen.omzet` + `ifrs.ondernemingen.bedrijfsresultaat` + `us-gaap.ondernemingen.bedrijfsresultaat` + `us-gaap.ondernemingen.omzet_inclusief_belasting` + `us-gaap.ondernemingen.brutowinst` + `us-gaap.ondernemingen.nettowinst` + `ifrs.ondernemingen.brutowinst` | ondernemingen/bedrijfsresultaat.py: `_RESULTATENREKENING` = ifrs-full:GrossProfit, ifrs-full:ProfitLossFromOperatingActivities, ifrs-full:Revenue, us-gaap:GrossProfit, us-gaap:NetIncomeLoss, us-gaap:OperatingIncomeLoss, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax, us-gaap:Revenues, us-gaap:SalesRevenueNet | ifrs-full:GrossProfit, ifrs-full:ProfitLossFromOperatingActivities, ifrs-full:Revenue, us-gaap:GrossProfit, us-gaap:NetIncomeLoss, us-gaap:OperatingIncomeLoss, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax, us-gaap:Revenues, us-gaap:SalesRevenueNet | — | — | n.v.t. |
| `us-gaap.ondernemingen.bedrijfslasten` | ondernemingen/bedrijfsresultaat.py: `_LASTEN` = us-gaap:OperatingExpenses | us-gaap:OperatingExpenses | — | — | n.v.t. |
| `us-gaap.ondernemingen.overige_baten_en_lasten` | ondernemingen/bedrijfsresultaat.py: `_OVERIG` = us-gaap:NonoperatingIncomeExpense | us-gaap:NonoperatingIncomeExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.winsttotalen` + `ifrs.ondernemingen.winsttotalen` | ondernemingen/bedrijfsresultaat.py: `_WINST` = ifrs-full:ProfitLoss, ifrs-full:ProfitLossBeforeTax, us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest, us-gaap:NetIncomeLoss, us-gaap:ProfitLoss | ifrs-full:ProfitLoss, ifrs-full:ProfitLossBeforeTax, us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest, us-gaap:NetIncomeLoss, us-gaap:ProfitLoss | — | — | n.v.t. |
| `ifrs.ondernemingen.resultaatkop` | ondernemingen/bedrijfsresultaat.py `_volledige_staat`: `"ifrs-full:IncomeStatementAbstract"` = ifrs-full:IncomeStatementAbstract | ifrs-full:IncomeStatementAbstract | — | — | n.v.t. |
| `ifrs.ondernemingen.winstkop` | ondernemingen/bedrijfsresultaat.py `_volledige_staat`: `"ifrs-full:ProfitLossAbstract"` = ifrs-full:ProfitLossAbstract | ifrs-full:ProfitLossAbstract | — | — | n.v.t. |
| `ifrs.ondernemingen.nettowinst` + `ifrs.ondernemingen.bedrijfsresultaat` | ondernemingen/bedrijfsresultaat.py `_volledige_staat`: `winst ; bedrijf` = ifrs-full:ProfitLoss, ifrs-full:ProfitLossFromOperatingActivities | ifrs-full:ProfitLoss, ifrs-full:ProfitLossFromOperatingActivities | — | — | gelijk |
| `ifrs.ondernemingen.bedrijfslasten` | ondernemingen/bedrijfsresultaat.py `_groepsrelaties`: `"ifrs-full:OperatingExpense"` = ifrs-full:OperatingExpense | ifrs-full:OperatingExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.bedrijfsresultaat` | ondernemingen/bedrijfsresultaat.py `_groepsrelaties`: `"us-gaap:OperatingIncomeLoss"` = us-gaap:OperatingIncomeLoss | us-gaap:OperatingIncomeLoss | — | — | n.v.t. |
| `ifrs.ondernemingen.voor_belasting` | ondernemingen/bedrijfsresultaat.py `_groepsrelaties`: `"ifrs-full:ProfitLossBeforeTax"` = ifrs-full:ProfitLossBeforeTax | ifrs-full:ProfitLossBeforeTax | — | — | n.v.t. |
| `ifrs.ondernemingen.omzet` | ondernemingen/bedrijfsresultaat.py: `_OMZET_IFRS` = ifrs-full:Revenue | ifrs-full:Revenue | — | — | gelijk |
| `ifrs.ondernemingen.bedrijfslasten` | ondernemingen/bedrijfsresultaat.py: `_LASTEN_IFRS` = ifrs-full:OperatingExpense | ifrs-full:OperatingExpense | — | — | n.v.t. |
| `ifrs.ondernemingen.rentelasten` | ondernemingen/bedrijfsresultaat.py: `_RENTE` = ifrs-full:InterestExpense | ifrs-full:InterestExpense | — | — | n.v.t. |
| `ifrs.ondernemingen.voor_belasting` | ondernemingen/bedrijfsresultaat.py: `_VOOR_IFRS` = ifrs-full:ProfitLossBeforeTax | ifrs-full:ProfitLossBeforeTax | — | — | n.v.t. |
| `ifrs.ondernemingen.deelnemingen` | ondernemingen/bedrijfsresultaat.py: `_DEELNEMINGEN` = ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod | ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod | — | — | n.v.t. |
| `ifrs.ondernemingen.bedrijfskosten` | ondernemingen/bedrijfsresultaat.py: `_BEDRIJFSKOSTEN` = ifrs-full:CostOfSales, ifrs-full:DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss, ifrs-full:ExpenseArisingFromExplorationForAndEvaluationOfMineralResources, ifrs-full:OtherExpenseByNature, ifrs-full:RawMaterialsAndConsumablesUsed, ifrs-full:ResearchAndDevelopmentExpense, ifrs-full:SellingGeneralAndAdministrativeExpense | ifrs-full:CostOfSales, ifrs-full:DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss, ifrs-full:ExpenseArisingFromExplorationForAndEvaluationOfMineralResources, ifrs-full:OtherExpenseByNature, ifrs-full:RawMaterialsAndConsumablesUsed, ifrs-full:ResearchAndDevelopmentExpense, ifrs-full:SellingGeneralAndAdministrativeExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.verkoopkosten` | ondernemingen/bedrijfsresultaat.py: `_VERKOOP` = us-gaap:SellingGeneralAndAdministrativeExpense | us-gaap:SellingGeneralAndAdministrativeExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.kosten_en_lasten` | ondernemingen/bedrijfsresultaat.py: `_KOSTEN` = us-gaap:CostsAndExpenses | us-gaap:CostsAndExpenses | — | — | n.v.t. |
| `us-gaap.ondernemingen.onderzoek` | ondernemingen/bedrijfsresultaat.py: `_ONDERZOEK` = us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost | us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost | — | — | n.v.t. |
| `us-gaap.ondernemingen.bedrijfskosten` | ondernemingen/bedrijfsresultaat.py: `_BEDRIJF` = us-gaap:CostsAndExpenses, us-gaap:ResearchAndDevelopmentExpense, us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost, us-gaap:ResearchAndDevelopmentInProcess, us-gaap:RestructuringCharges, us-gaap:RestructuringSettlementAndImpairmentProvisions, us-gaap:SellingGeneralAndAdministrativeExpense | us-gaap:CostsAndExpenses, us-gaap:ResearchAndDevelopmentExpense, us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost, us-gaap:ResearchAndDevelopmentInProcess, us-gaap:RestructuringCharges, us-gaap:RestructuringSettlementAndImpairmentProvisions, us-gaap:SellingGeneralAndAdministrativeExpense | — | — | n.v.t. |
| `us-gaap.ondernemingen.buiten_bedrijfsresultaat` | ondernemingen/bedrijfsresultaat.py: `_BUITEN` = us-gaap:NonoperatingIncomeExpense (+1), us-gaap:OtherNonoperatingIncomeExpense (+1), us-gaap:InterestIncomeExpenseNonoperatingNet (+1), us-gaap:InvestmentIncomeInterest (+1), us-gaap:InterestExpense (-1), us-gaap:InterestExpenseNonoperating (-1), us-gaap:IncomeLossFromEquityMethodInvestments (+1) | us-gaap:NonoperatingIncomeExpense (+1), us-gaap:OtherNonoperatingIncomeExpense (+1), us-gaap:InterestIncomeExpenseNonoperatingNet (+1), us-gaap:InvestmentIncomeInterest (+1), us-gaap:InterestExpense (-1), us-gaap:InterestExpenseNonoperating (-1), us-gaap:IncomeLossFromEquityMethodInvestments (+1) | — | — | gelijk |
| `us-gaap.ondernemingen.omzetbasis` | ondernemingen/bedrijfsresultaat.py `_jaarposten`: `"us-gaap:Revenues"` = us-gaap:Revenues | us-gaap:Revenues | — | — | n.v.t. |
| `us-gaap.ondernemingen.lopend_onderzoek` | ondernemingen/bedrijfsresultaat.py `_jaarposten`: `"us-gaap:ResearchAndDevelopmentInProcess"` = us-gaap:ResearchAndDevelopmentInProcess | us-gaap:ResearchAndDevelopmentInProcess | — | — | n.v.t. |
| `us-gaap.ondernemingen.omzet` | ondernemingen/bedrijfsresultaat.py: `_OMZET[1:]` = us-gaap:Revenues, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:SalesRevenueNet | us-gaap:Revenues, us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax, us-gaap:SalesRevenueNet | — | — | gelijk |
| `us-gaap.ondernemingen.opbouw_kosten_en_lasten` | ondernemingen/bedrijfsresultaat.py `_jaarposten`: `{"us-gaap:CostOfGoodsAndServicesSold": 1, _VERKOOP: 1, "us-gaap:DepreciationDepletionAndAmortization": 1}` = us-gaap:CostOfGoodsAndServicesSold (+1), us-gaap:SellingGeneralAndAdministrativeExpense (+1), us-gaap:DepreciationDepletionAndAmortization (+1) | us-gaap:CostOfGoodsAndServicesSold (+1), us-gaap:SellingGeneralAndAdministrativeExpense (+1), us-gaap:DepreciationDepletionAndAmortization (+1) | — | — | gelijk |
| `us-gaap.ondernemingen.kostprijs_goederen_en_diensten` | ondernemingen/bedrijfsresultaat.py `_jaarposten`: `kostprijs` = us-gaap:CostOfGoodsAndServicesSold | us-gaap:CostOfGoodsAndServicesSold | — | — | n.v.t. |
| `ifrs.ondernemingen.contractomzet` | ondernemingen/bedrijfsresultaat.py: `_CONTRACT` = ifrs-full:RevenueFromContractsWithCustomers | ifrs-full:RevenueFromContractsWithCustomers | — | — | n.v.t. |
| `ifrs.ondernemingen.nettowinst` | ondernemingen/bedrijfsresultaat.py: `_NETTO` = ifrs-full:ProfitLoss | ifrs-full:ProfitLoss | — | — | n.v.t. |
| `ifrs.ondernemingen.financieel_resultaat` | ondernemingen/bedrijfsresultaat.py: `_FINANCIEEL` = ifrs-full:FinanceIncomeCost | ifrs-full:FinanceIncomeCost | — | — | n.v.t. |
| `ifrs.ondernemingen.winstbelasting` | ondernemingen/bedrijfsresultaat.py: `_TAKS` = ifrs-full:IncomeTaxExpenseContinuingOperations | ifrs-full:IncomeTaxExpenseContinuingOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.brutowinst` | ondernemingen/bedrijfsresultaat.py `_voor_financiering`: `bruto` = ifrs-full:GrossProfit | ifrs-full:GrossProfit | — | — | n.v.t. |
| `ifrs.ondernemingen.kostprijs` | ondernemingen/bedrijfsresultaat.py `_voor_financiering`: `"ifrs-full:CostOfSales"` = ifrs-full:CostOfSales | ifrs-full:CostOfSales | — | — | gelijk |
| `ifrs.ondernemingen.buiten_bedrijf_functioneel` | ondernemingen/bedrijfsresultaat.py `_voor_financiering`: `buiten` = ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod (+1), ifrs-full:InvestmentIncome (+1) | ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod (+1), ifrs-full:InvestmentIncome (+1) | — | — | gelijk |
| `ifrs.ondernemingen.functionele_lasten` | ondernemingen/bedrijfsresultaat.py `_voor_financiering`: `lasten` = ifrs-full:SellingExpense (-1), ifrs-full:AdministrativeExpense (-1), ifrs-full:ResearchAndDevelopmentExpense (-1), ifrs-full:OtherIncome (+1), ifrs-full:OtherExpenseByFunction (-1) | ifrs-full:SellingExpense (-1), ifrs-full:AdministrativeExpense (-1), ifrs-full:ResearchAndDevelopmentExpense (-1), ifrs-full:OtherIncome (+1), ifrs-full:OtherExpenseByFunction (-1) | — | — | gelijk |
| `ifrs.ondernemingen.buiten_bedrijf_naar_aard` | ondernemingen/bedrijfsresultaat.py `_netto_omzet`: `buiten` = ifrs-full:IncomeTaxExpenseContinuingOperations (-1), ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod (+1), ifrs-full:OtherFinanceIncome (+1), ifrs-full:OtherFinanceCost (-1) | ifrs-full:IncomeTaxExpenseContinuingOperations (-1), ifrs-full:ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod (+1), ifrs-full:OtherFinanceIncome (+1), ifrs-full:OtherFinanceCost (-1) | — | — | gelijk |
| `ifrs.ondernemingen.overige_bedrijfsposten` | ondernemingen/bedrijfsresultaat.py `_netto_omzet`: `{"ifrs-full:OtherOperatingIncomeExpense": 1, "ifrs-full:MiscellaneousOtherOperatingIncome": 1, "ifrs-full:MiscellaneousOtherOperatingExpense": -1}` = ifrs-full:OtherOperatingIncomeExpense (+1), ifrs-full:MiscellaneousOtherOperatingIncome (+1), ifrs-full:MiscellaneousOtherOperatingExpense (-1) | ifrs-full:OtherOperatingIncomeExpense (+1), ifrs-full:MiscellaneousOtherOperatingIncome (+1), ifrs-full:MiscellaneousOtherOperatingExpense (-1) | — | — | gelijk |
| `ifrs.ondernemingen.winstverdeling` | ondernemingen/bedrijfsresultaat.py `_winstketen`: `verdeling` = ifrs-full:ProfitLossAttributableToOwnersOfParent (+1), ifrs-full:ProfitLossAttributableToNoncontrollingInterests (+1) | ifrs-full:ProfitLossAttributableToOwnersOfParent (+1), ifrs-full:ProfitLossAttributableToNoncontrollingInterests (+1) | — | — | gelijk |
| `us-gaap.ondernemingen.voortgezet.afgestoten_omzet` | ondernemingen/voortgezet.py: `OMZET` = us-gaap:DisposalGroupIncludingDiscontinuedOperationRevenue | us-gaap:DisposalGroupIncludingDiscontinuedOperationRevenue | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_resultaat` | ondernemingen/voortgezet.py: `RESULTAAT` = us-gaap:IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity | us-gaap:IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.activa` | ondernemingen/voortgezet.py: `_ACTIVA` = us-gaap:Assets | us-gaap:Assets | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.vlottend` | ondernemingen/voortgezet.py: `_VLOTTEND` = us-gaap:AssetsCurrent | us-gaap:AssetsCurrent | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.kortlopend` | ondernemingen/voortgezet.py: `_KORT` = us-gaap:LiabilitiesCurrent | us-gaap:LiabilitiesCurrent | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_activa` | ondernemingen/voortgezet.py: `_AF_ACTIVA` = us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperation | us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperation | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_vlottend` | ondernemingen/voortgezet.py: `_AF_VLOTTEND` = us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperationCurrent | us-gaap:AssetsOfDisposalGroupIncludingDiscontinuedOperationCurrent | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_vast` | ondernemingen/voortgezet.py: `_AF_VAST` = us-gaap:DisposalGroupIncludingDiscontinuedOperationAssetsNoncurrent | us-gaap:DisposalGroupIncludingDiscontinuedOperationAssetsNoncurrent | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_kortlopend` | ondernemingen/voortgezet.py: `_AF_KORT` = us-gaap:LiabilitiesOfDisposalGroupIncludingDiscontinuedOperationCurrent | us-gaap:LiabilitiesOfDisposalGroupIncludingDiscontinuedOperationCurrent | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.gebruiksrecht` | ondernemingen/voortgezet.py: `_RECHT` = us-gaap:OperatingLeaseRightOfUseAsset | us-gaap:OperatingLeaseRightOfUseAsset | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.minimale_leasebetalingen` | ondernemingen/voortgezet.py: `_MINIMUM` = us-gaap:OperatingLeasesFutureMinimumPaymentsDue | us-gaap:OperatingLeasesFutureMinimumPaymentsDue | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.nettowinst` | ondernemingen/voortgezet.py `afzonderlijk`: `netto` = us-gaap:NetIncomeLoss | us-gaap:NetIncomeLoss | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.voortgezette_winst` | ondernemingen/voortgezet.py `afzonderlijk`: `door` = us-gaap:IncomeLossFromContinuingOperations | us-gaap:IncomeLossFromContinuingOperations | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.balanskop` | ondernemingen/voortgezet.py `_groepsbalans`: `kop` = us-gaap:StatementOfFinancialPositionAbstract | us-gaap:StatementOfFinancialPositionAbstract | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.afgestoten_segment` | ondernemingen/voortgezet.py `segmentbalans`: `"SegmentDiscontinuedOperationsMember"` = SegmentDiscontinuedOperationsMember | us-gaap:SegmentDiscontinuedOperationsMember | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.bedrijfssegmenten` | ondernemingen/voortgezet.py `segmentbalans`: `"OperatingSegmentsMember"` = OperatingSegmentsMember | us-gaap:OperatingSegmentsMember | — | — | n.v.t. |
| `us-gaap.ondernemingen.voortgezet.nettowinst` + `us-gaap.ondernemingen.voortgezet.activa` + `us-gaap.ondernemingen.voortgezet.kortlopend` + `us-gaap.ondernemingen.voortgezet.gebruiksrecht` + `us-gaap.ondernemingen.voortgezet.kortlopende_leaseverplichting` | ondernemingen/voortgezet.py `_kwartaal`: `("NetIncomeLoss", "Assets", "LiabilitiesCurrent", recht, schuld)` = us-gaap:NetIncomeLoss, us-gaap:Assets, us-gaap:LiabilitiesCurrent, us-gaap:OperatingLeaseRightOfUseAsset, us-gaap:OperatingLeaseLiabilityCurrent | us-gaap:NetIncomeLoss, us-gaap:Assets, us-gaap:LiabilitiesCurrent, us-gaap:OperatingLeaseRightOfUseAsset, us-gaap:OperatingLeaseLiabilityCurrent | — | — | gelijk |
| `us-gaap.ondernemingen.voortgezet.leaseposten` | ondernemingen/voortgezet.py `_leasebreuk`: `posten` = us-gaap:OperatingLeaseRightOfUseAsset, us-gaap:OperatingLeaseLiability, us-gaap:OperatingLeaseLiabilityCurrent | us-gaap:OperatingLeaseRightOfUseAsset, us-gaap:OperatingLeaseLiability, us-gaap:OperatingLeaseLiabilityCurrent | — | — | gelijk |
| `us-gaap.ondernemingen.voortgezet.leaselasten` | ondernemingen/voortgezet.py `_leasebreuk`: `("OperatingLeaseExpense", "OperatingLeasePayments")` = us-gaap:OperatingLeaseExpense, us-gaap:OperatingLeasePayments | us-gaap:OperatingLeaseExpense, us-gaap:OperatingLeasePayments | — | — | gelijk |
| `ifrs.ondernemingen.afstoting.verkoop` | ondernemingen/voortgezet.py `toets_afstoting`: `verkoop` = ifrs-full:ProceedsFromDisposalOfNoncurrentAssetsOrDisposalGroupsClassifiedAsHeldForSaleAndDiscontinuedOperations, ifrs-full:EffectOfReclassificationOfDiscontinuedOperation | ifrs-full:ProceedsFromDisposalOfNoncurrentAssetsOrDisposalGroupsClassifiedAsHeldForSaleAndDiscontinuedOperations, ifrs-full:EffectOfReclassificationOfDiscontinuedOperation | — | — | gelijk |
| `ifrs.ondernemingen.afstoting.operationeel` | ondernemingen/voortgezet.py `toets_afstoting`: `"CashFlowsFromUsedInOperatingActivitiesDiscontinuedOperations"` = ifrs-full:CashFlowsFromUsedInOperatingActivitiesDiscontinuedOperations | ifrs-full:CashFlowsFromUsedInOperatingActivitiesDiscontinuedOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.afstoting.financiering` | ondernemingen/voortgezet.py `toets_afstoting`: `"CashFlowsFromUsedInFinancingActivitiesDiscontinuedOperations"` = ifrs-full:CashFlowsFromUsedInFinancingActivitiesDiscontinuedOperations | ifrs-full:CashFlowsFromUsedInFinancingActivitiesDiscontinuedOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.afstoting.kasmutatie` | ondernemingen/voortgezet.py `toets_afstoting`: `"IncreaseDecreaseInCashAndCashEquivalentsDiscontinuedOperations"` = ifrs-full:IncreaseDecreaseInCashAndCashEquivalentsDiscontinuedOperations | ifrs-full:IncreaseDecreaseInCashAndCashEquivalentsDiscontinuedOperations | — | — | n.v.t. |
| `ifrs.ondernemingen.afstoting.resultaat` | ondernemingen/voortgezet.py `toets_afstoting`: `"ProfitLossFromDiscontinuedOperations"` = ifrs-full:ProfitLossFromDiscontinuedOperations | ifrs-full:ProfitLossFromDiscontinuedOperations | — | — | n.v.t. |

Tabelpaden zonder koppeling op de startcommit: geen

Tekstconstanten op de startcommit zonder koppeling (naamregels):
- ondernemingen/kasposten.py:27 `RepaymentsOf`
- ondernemingen/kasposten.py:27 `DividendsPaid`
- ondernemingen/kasposten.py:38 `LeasePaymentsReceivedOnLeaseReceivables`

Resultaat: alle koppelingen gelijk

De drie tekstconstanten zonder koppeling staan in `_indeling` van `kasposten.py`. `RepaymentsOf` en
`DividendsPaid` zijn begintoetsen. `LeasePaymentsReceivedOnLeaseReceivables` is een gelijkheid op alleen
de lokale naam, dus ook op extensiebegrippen. Alle drie zijn naamregels voor 09d.

## Gelijke uitkomsten (`sh scripts/vergelijk.sh d0e9bc7`)

Het hulpmiddel draaide met referentie `d0e9bc7` en de werkmap met wijzigingen. Het sloot af met exit 0
en de melding „Resultaat: alles gelijk”. Er ontbreekt geen onderneming.

| Onderneming | model | identificatie | jaarcijfers | analyse | identificatiebronnen | aanvullende_bronnen | bijlagen |
|---|---|---|---|---|---|---|---|
| Shell | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Ahold Delhaize | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Heineken | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| TotalEnergies | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ASML | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Airbus | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ING | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| ABN AMRO | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Nordea | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Santander | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| NN Group | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Sampo | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Tryg | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Apple | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Alphabet | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Nike | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Bank of America | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Travelers | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |
| Progressive | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk | gelijk |

Sampo en Tryg hebben in AIMM geen jaarcijfers en zijn dus gelijk leeg. Voor de Europese verzekeraars
bewijst alleen NN Group de tabellen.

## Overige proeven

- `sh scripts/check.sh`: exit 0, backend 53 passed, frontend-typecontrole geslaagd.
- `git diff d0e9bc7 -- backend/aimm frontend scripts` wijzigt alleen bestanden onder `backend/aimm/normalisatie`.

## Onzeker of niet gedaan

- De browserproef van Verdienkracht (acceptatietest 4) is niet apart gedraaid. De gelijke analyse-hashes
  van Shell, ING, NN Group, Apple, Bank of America en Progressive dekken de getoonde cijfers en
  bronverwijzingen, omdat rapportage alleen de opgeslagen analyse toont.
- Het begrippenhulpmiddel vindt alleen tekstconstanten die op een begripsnaam lijken. Een naam die de code
  uit kleinere delen vormt, komt via de koppelingen zelf in beeld. Elk gevormd deel is daar uitgerekend
  en vergeleken.
