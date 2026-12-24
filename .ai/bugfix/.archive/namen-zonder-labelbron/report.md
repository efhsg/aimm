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

- **De terugval is een code.** [kasbrug.tsx](../../../../frontend/app/verdienkracht/kasbrug.tsx)
  toont zonder label het begrip zonder voorvoegsel, als code. De
  [analyse](../../../../backend/aimm/analyse/kasbrug.py) doet hetzelfde in "Verschil met …" als
  de andere winst geen naam heeft.
- **Het labelbestand valt buiten elke bescherming.**
  [`esef.levering`](../../../../backend/aimm/ophalen/esef.py) haalt het bij elke verversing opnieuw
  op en laat het weg als dat niet lukt. De keuze van de gegevensbasis kijkt alleen naar wat de
  cijfers nodig hebben. De verslagen zelf zijn sinds
  [verversen-haalt-ongewijzigde-verslagen](../verversen-haalt-ongewijzigde-verslagen/report.md)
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
[architectuur](../../../../CLAUDE.md#architectuur), bij "Eerst Opslag raadplegen", en wijzigt daar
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

## Reparatie

**Oorzaak.** De volgorde van de labels staat in Normalisatie (`postnaam`), maar de laatste stap, geen label, was aan elke
lezer overgelaten: de kaart en de analyse vulden haar elk zelf in met de technische naam. Het labelbestand kende bij
verversen geen terugval op een eerdere levering.

**Naam in woorden.** [Normalisatie](../../../../backend/aimm/normalisatie/herkomst.py) (`_brug`) geeft nu elke post haar naam:
het label, en anders het begrip met een spatie op elke woordgrens (`in_woorden`). De terugval in de analyse is vervallen.
De kaart, "Verschil met …", de tabel, het cijferpakket en de zin onder **Herkomst** krijgen dezelfde naam; het exacte
begrip met voorvoegsel staat er onder **Herkomst** nog naast. `PUBLICATIEKEUZE` is 123, zodat opgeslagen
leveringen opnieuw worden genormaliseerd. Is een bronbestand onleesbaar, dan houdt een levering haar oude uitkomst zonder
naam. Alleen daarvoor gebruikt de kaart de bestaande woordfunctie van het herkomstscherm.

**Bewaard labelbestand.** [Ophalen](../../../../backend/aimm/ophalen/esef.py) wijst ook de labelbestanden uit eerdere
leveringen aan en de applicatie laat Opslag ze lezen, zoals bij de verslagen. De taxonomie wordt altijd gevraagd. Alleen
als zij niet levert, geldt het bewaarde bestand van dezelfde versie met zijn eigen ophaaltijd. Het besluit van Erwin staat in
één zin in de architectuur.

### Bewijs

Gedraaid op 24 december 2026 op de gedeelde broncache, zonder netwerk.

| Proef | Uitkomst |
|---|---|
| Shell, levering van 22 december, vijf jaar | 117.780, 265.259 en +147.479 miljoen USD; post 2 +128.911 en post 3 −55.948, met de namen uit de acceptatie. Herkomst van post 2 noemt `ifrs-full:…` |
| Shell verversen, taxonomie weigert | De drie labelbestanden met hun ophaaltijd van 24 december 13:13–13:18 UTC; geen verslag opgevraagd; nieuwe levering gekozen; post 2 heeft het officiële label |
| Shell verversen, taxonomie levert | De drie bestanden met de ophaaltijd van de verversing |
| Ahold Delhaize, beide varianten | Labelbestanden 2020-03-16, 2021-03-24 en 2022-03-24 op dezelfde manier overgenomen of vernieuwd |
| Alle unieke leveringen in het register en de lijsten | Elke post in de brug heeft een naam. Bij elke naam in woorden noemt de herkomst dezelfde naam. Netflix toont "Additionsto Streaming Content Assets" |
| `sh scripts/vergelijk.sh d6bbf9d` | 20 van 20 leveringen verwerkt. Alleen `naam` en `publicatiekeuze` verschillen, en elke gewijzigde naam was eerst leeg. De opdracht eindigt daarom met status 1 |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | Groen |

De blijvende test in [test_esef.py](../../../../backend/tests/test_esef.py) bewaakt dat een geweigerd labelbestand uit de
eerdere levering komt en een geleverd bestand voorgaat.

### Nagelopen routes

- **Verversen in de app en via de beheeropdracht** gaan beide door `lever` en `_bewaard`. De proef speelde het ophalen van
  de verslagen, de normalisatie en de keuze na, niet de hele route met database.
- **Amerikaanse labelbestanden** kwamen al uit een eerdere levering; daar is niets gewijzigd.

### Grenzen

- Ahold Delhaize toont na een verversing met weigerende taxonomie nog namen in woorden. Haar verslag over 2025 gebruikt
  versie 2024-03-27, en geen levering van Ahold Delhaize bevat dat labelbestand. Die van Shell wel, maar het gewenste
  gedrag beperkt de terugval tot de eigen onderneming.
- Antwoordt de site van de taxonomie met een geslaagde status maar een onbruikbare pagina, dan geldt dat antwoord. Dit is niet
  waargenomen.
- Meldingen buiten de brug, zoals bij de uitkering en de boekwaarde, noemen een begrip zonder label nog bij zijn
  technische naam.
- Het scherm is niet in een browser bekeken; de typecontrole van de frontend slaagt.

<!-- promptmanager-loop-run-trace run=768 -->
### Runspoor AIMM #173

Dit runspoor vat het opgeslagen bewijs van AIMM #173 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #173
- Keten: `Bugfix`
- Branch: `delivery/run-768-namen-zonder-labelbron` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `029925d28759`, spec `bb2de3713b32`

#### Release

- Automatisch geaccepteerd op 2026-12-24 16:22:51 na een positieve acceptatieproef (item #13188).
- Releasecommit: `67c8844425e0`
- Mergecommit: `98dd7ca64a71`
- Gedeployde commit: `98dd7ca64a71`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `029925d28759`, spec `bb2de3713b32`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `029925d28759`, spec `bb2de3713b32`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `029925d28759`, spec `bb2de3713b32`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `029925d28759`, spec `bb2de3713b32`, bevindingen: 2
  - middel: Bij Shell leest en controleert Opslag vooraf alle drie de bewaarde labelbestanden, ook wanneer de taxonomie ze vervolgens alle drie opnieuw levert, waardoor verversen onnodig geheugen en leestijd kost zonder effect op het beleggersoordeel.
  - middel: Bij een onleesbare bron kan Prijs een behouden oudere reeks opnieuw analyseren waarin een eigen winstbegrip zonder label nog naam null heeft, waardoor naam\[0\] faalt en de belegger geen bijgewerkte prijsberekening krijgt, hoewel de startversie deze situatie opving.
  - Tegelijk met de controles (item #13183): controles green in 62 s, review in 110 s

#### Acceptatieproeven

- Versie `67c8844425e0`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
