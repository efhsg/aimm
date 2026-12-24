# Posten in de brug heten naar hun technische begrip, en een onbereikbare labelbron kan namen laten verdwijnen

## Symptoom

1. **Technische namen.** In de kaart "Waardoor verschilt de kas van de winst?" heet post 2 van
   Shell op 24 december 2026:
   `AdjustmentsForDepreciationAndAmortisationExpenseAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss`.
   Zo staat elke standaardpost van een Europese onderneming er zolang haar levering geen
   labelbestand van de IFRS-taxonomie bevat. Dat geldt nu voor elke Europese onderneming in de
   live app: het ESEF-register was op 24 december onbereikbaar of te traag voor een verversing.
   Een eigen post van een Amerikaanse onderneming zonder labelbestand staat er op dezelfde
   manier, bijvoorbeeld `AdditionstoStreamingContentAssets` bij Netflix.
2. **Namen kunnen weer verdwijnen.** Dit is niet waargenomen; het volgt uit de code. Slaagt een
   verversing voor de verslagen terwijl de site van de IFRS-taxonomie onbereikbaar is, dan bevat
   de nieuwe levering geen labelbestand. Voor de cijfers is zij volledig, dus zij wordt gekozen.
   De namen vallen dan terug naar het technische begrip, hoewel een eerdere levering het
   labelbestand had.

De bedragen, de tekens en de sluiting op het gemelde totaal zijn in beide gevallen juist.

## Oorzaak

- **De terugval is een code.** [kasbrug.tsx](../../../frontend/app/verdienkracht/kasbrug.tsx)
  toont zonder label het begrip zonder voorvoegsel, als code. De
  [analyse](../../../backend/aimm/analyse/kasbrug.py) doet hetzelfde in "Verschil met …" als
  de andere winst geen naam heeft.
- **Het labelbestand valt buiten elke bescherming.**
  [`esef.levering`](../../../backend/aimm/ophalen/esef.py) haalt het bij elke verversing opnieuw
  op en laat het weg als dat niet lukt. De keuze van de gegevensbasis kijkt alleen naar wat de
  cijfers nodig hebben. De verslagen zelf zijn sinds
  [verversen-haalt-ongewijzigde-verslagen](../.archive/verversen-haalt-ongewijzigde-verslagen/report.md)
  wel beschermd.

## Bronproef

Gelezen op 24 december 2026 in de gedeelde broncache.

**Het officiële label is het begrip met spaties en leestekens.** Vergeleken: de Engelse
standaardlabels van de IFRS-taxonomie 2024-03-27 met de namen van de 36 standaardposten in de
bruggen van de Europese ondernemingen uit het register en de lijst `loop-65`.

| Uitkomst | Aantal | Voorbeeld |
|---|---:|---|
| Dezelfde woorden in dezelfde volgorde | 30 | `AdjustmentsForDecreaseIncreaseInInventories` · "Adjustments for decrease (increase) in inventories" |
| Alleen spelling of koppelteken anders | 5 | `OtherAdjustmentsForNoncashItems` · "Other adjustments for non-cash items" |
| Anders geformuleerd | 1 | `ContributionsToPlanNetDefinedBenefitLiabilityAsset` · "Decrease (increase) in net defined benefit liability (asset) resulting from contributions to plan" |

Over de hele taxonomie hebben 3.435 van de 5.328 labels dezelfde woorden als hun begrip (64%).

**Eerdere leveringen hebben de labelbestanden.** De levering van Shell van 14:19 bevat de
labelbestanden 2021-03-24, 2022-03-24 en 2024-03-27. De levering van Ahold Delhaize van 14:17
bevat 2020-03-16, 2021-03-24 en 2022-03-24. Beide zijn niet gekozen, omdat verslagen ontbraken.

## Gewenst gedrag

1. **Zonder label staat het begrip er in woorden.** De naam van het begrip, zonder voorvoegsel,
   met een spatie op elke woordgrens. Verder verandert er niets aan: geen vertaling, geen
   inkorting, geen andere hoofdletters. Voorbeelden:
   - "Adjustments For Depreciation And Amortisation Expense And Impairment Loss Reversal Of
     Impairment Loss Recognised In Profit Or Loss"
   - "Income Taxes Paid Classified As Operating Activities"
   - "Additionsto Streaming Content Assets"
2. **Een label gaat altijd voor.** De volgorde uit de spec van de brug blijft: het label van de
   publicatie, dan het standaardlabel van de taxonomie, dan het begrip. Alleen de weergave van
   de laatste stap verandert.
3. **Eén plek beslist.** De kaart, de regel "Verschil met …", de tabel onder **Bekijk
   bedragen** en het cijferpakket tonen dezelfde naam. Onder **Herkomst** blijft het exacte
   begrip met voorvoegsel staan.
4. **Een onbereikbare labelbron laat het bewaarde labelbestand gelden.** Komt het labelbestand
   van een taxonomieversie bij een verversing niet binnen, dan neemt de nieuwe levering het
   bewaarde bestand van dezelfde versie uit een eerdere levering van de onderneming over, met
   zijn eigen ophaaltijd. Is de bron bereikbaar, dan geldt wat zij levert, zoals nu.
5. **Binnen de architectuur.** Dezelfde route als bij de verslagen: Ophalen wijst aan, de
   applicatie laat Opslag lezen. Geen nieuwe bron, geen labels los van een levering en geen
   wijziging in de keuze van de gegevensbasis.

**Besluit van Erwin, 24 december 2026.** Een actuele bron die niet beschikbaar is, mag de
toestand van de opgeslagen gegevens niet verstoren. Punt 4 past dat toe op het labelbestand. De bouwer legt het besluit in één zin vast in de
[architectuur](../../../CLAUDE.md#architectuur), bij "Eerst Opslag raadplegen", en wijzigt daar
verder niets.

## Acceptatie

Alle proeven draaien op de gedeelde broncache. Geen proef vraagt een geslaagde opvraag bij het
ESEF-register.

1. **Namen in woorden.** Open Shell met de levering van 22 december 2026, vijf jaar. Post 2
   heet "Adjustments For Depreciation And Amortisation Expense And Impairment Loss Reversal Of
   Impairment Loss Recognised In Profit Or Loss" en post 3 "Income Taxes Paid Classified As
   Operating Activities". Geen post staat er nog als code. De bedragen zijn ongewijzigd:
   117.780, 265.259 en +147.479 miljoen USD, post 2 +128.911, post 3 −55.948. Onder
   **Herkomst** van post 2 staat het begrip met `ifrs-full:` ervoor.
2. **Het bewaarde labelbestand blijft gelden.** Speel een verversing van Shell na op de
   broncache waarin de bron de lijsten levert en de site van de taxonomie weigert. De nieuwe
   levering bevat de drie labelbestanden uit de eerdere levering, met hun eerdere ophaaltijd,
   en wordt gekozen. Post 2 heet dan "Adjustments for depreciation and amortisation expense
   and impairment loss (reversal of impairment loss) recognised in profit or loss".
3. **De bron gaat voor.** Levert de site van de taxonomie in dezelfde proef wel, dan bevat de
   levering het nieuw opgehaalde bestand met de ophaaltijd van de verversing.
4. **Geen andere uitkomst.** `sh scripts/vergelijk.sh <startcommit>` toont op de vaste lijst
   geen verschil in bedragen, jaren of conclusies. Alleen namen van posten mogen verschillen.

De kleinste blijvende test bewaakt punt 4 van het gewenste gedrag: een geweigerd labelbestand
komt uit de eerdere levering en een geleverd labelbestand gaat voor.

## Buiten deze reparatie

- **Labels van de taxonomie los van een levering ophalen.** De bronproef laat zien dat het
  officiële label weinig toevoegt aan het begrip in woorden.
- **Nederlandse of ingekorte namen.**
- **Het ESEF-register**: geen langere wachttijd en geen extra pogingen.
- **Koersen en tussentijdse berichten** bij een onbereikbare bron. Die routes zijn op
  24 december 2026 niet nagelopen.
