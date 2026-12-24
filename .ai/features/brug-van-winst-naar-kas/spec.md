# Waarom wordt de winst wel of niet kas?

**Status:** draft

## Resultaat

**Welke posten verklaren het verschil tussen de groepswinst en de operationele kasstroom?**

Op **Verdienkracht** laat de kaart **Wordt de winst ook kas?** nu zien hoeveel kas er
tegenover de winst staat. Zij zegt niet waardoor dat verschil ontstaat. Na deze stap staat
direct daaronder een eigen kaart, **Waardoor verschilt de kas van de winst?**, met de brug:
van de groepswinst via de posten van het verslag zelf naar de operationele kasstroom,
opgeteld over de periode en per boekjaar.

De brug krijgt een eigen kaart omdat zij een andere vraag beantwoordt en bij een ander
bedrag eindigt. De bestaande kaart eindigt bij kas na leases en rente, de brug bij de
operationele kasstroom.

Zo zie ik of de kas achterblijft door uitgaven die het bedrijf over latere jaren afschrijft,
door werkkapitaal, door belasting of door iets anders. Bij Netflix over 2021–2025 gaf het
bedrijf 80.416 miljoen USD uit aan content en schreef het 72.178 af. Dat verschil verklaart
meer dan het hele gat van 7.505 tussen winst en operationele kasstroom.

In het gesprek met de forensisch accountant van [D2](../.archive/d2-rollen-en-opdracht/spec.md)
stond dit elke keer onder "Wat ik miste": de rol vraagt of het pakket het verschil tussen
winst en kas verklaart, en dat kan het nu niet.

De brug rust op de rekenrelaties van het kasstroomoverzicht in de publicatie. Die splitsen
de operationele kasstroom uit in posten met elk een teken. In de [bronproef](#bronproef) sluit
die uitsplitsing bij alle 21 onderzochte ondernemingen op het gemelde totaal.

De kaart volgt het [ontwerp](../../../docs/ontwerp/design.md) en de
[schets](../../../docs/ontwerp/brug-van-winst-naar-kas/kaart.html) met Netflix, Shell, Sligro
en Shell op een telefoon.

## Wat ik zie

- **Het verschil bovenaan.** Operationele kasstroom min groepswinst over de periode, met
  "minder kas dan winst" of "meer kas dan winst". Eronder beide bedragen met hun
  verhouding: "27.204 kas is 78,4% van 34.709 winst".
- **De brug over de periode** is een liggende waterval onder de kop **Van winst naar kas**.
  Bovenaan de groepswinst en onderaan de operationele kasstroom, beide als staaf vanaf nul.
  Daartussen de vijf posten met het grootste bedrag, positief of negatief, en één regel
  **Overige posten** met hun aantal. Elke post begint waar de vorige eindigt.
- **Het sluit zichtbaar.** De laatste post eindigt waar de staaf van de operationele
  kasstroom eindigt. De groepswinst loopt als lijn door alle regels. De ruimte tussen die
  lijn en de laatste staaf is het verschil.
- **De naam uit het verslag.** Elke post heet zoals het verslag haar noemt. Bij een eigen
  post van het bedrijf staat "eigen post". Een naam van meer dan twee regels wordt afgekapt;
  de volledige naam staat onder **Bekijk bedragen**.
- **Het teken is het effect op de kas.** Een plus betekent meer kas dan winst door deze
  post, een min minder. Een min is gearceerd, zodat het verschil ook zonder kleur opvalt.
- **Het verloop per regel.** Rechts van elke regel staat een staafje per boekjaar, het
  nieuwste jaar donker. De schaal is die van de regel zelf: ik zie of een post elk jaar
  dezelfde kant op werkt, groeit of omslaat. De grootte lees ik in de waterval, de bedragen
  onder **Bekijk bedragen**.
- **Wat trekt de kas per jaar boven of onder de winst?** Per boekjaar één kolom vanaf de
  winst van dat jaar. De posten met een plus staan omhoog en die met een min omlaag, de
  grootste het dichtst bij de nullijn, met hun som aan het eind. Een streep door de kolom
  is wat overblijft: **Kas min winst**, met het bedrag vet onder het jaar. Naast het
  nieuwste jaar staan de namen van de grootste delen. Zo zie ik in één beeld of het
  verschil groeit of krimpt en welke kant dat doet.
- **Bekijk bedragen** toont alle posten, ook de kleine en de afgeleide eerste regel, in de volgorde van het verslag:
  per boekjaar en opgeteld, met **Herkomst** per bedrag. Het begrip staat onder Herkomst.
- **Wat de brug niet zegt.** "Let op. Dit verklaart de cijfers, niet de oorzaken. Posten
  die bij elkaar horen, staan los van elkaar."
- **Een jaar zonder brug** staat er met de reden en telt niet mee in de som. De kaart noemt
  de jaren die wel meetellen.
- **Geen enkel jaar met een brug.** De kaart heet dan **Van winst naar operationele
  kasstroom**. Groepswinst en operationele kasstroom blijven staan. Het verschil is een
  gestreept vak, "niet uitgesplitst", met de reden eronder.
- **Op een telefoon** staat de naam boven haar staaf. Bij vijf jaar passen alle kolommen
  zonder schuiven; de namen naast het nieuwste jaar vervallen daar.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde brug als tekst.

## Waar de brug vandaan komt

De volgorde is vast en geldt voor publicaties in de EU en de VS.

1. **De uitsplitsing van het verslag.** De rekenrelaties van de publicatie splitsen de
   operationele kasstroom uit. Elke post telt met het teken uit die relatie, niet op naam.
   Een eigen post van het bedrijf telt mee omdat de rekenrelatie haar draagt. Dragen meer
   publicaties het boekjaar, dan gelden de posten van de nieuwste publicatie waarin
   operationele kasstroom en groepswinst van dat jaar gelijk zijn aan de bedragen die de
   kaart toont.
2. **Zij moet sluiten.** De posten tellen binnen de afronding op tot het gemelde totaal.
   Anders is er voor dat jaar geen brug.
3. **Zij moet bij een winst beginnen.**
   - **Begint zij bij de groepswinst** die de kaart al toont, dan zijn de overige posten
     de brug. De groepswinst mag in het verslag uit twee delen bestaan: het deel voor
     aandeelhouders en dat voor minderheden.
   - **Begint zij bij een andere winst**, zoals de winst vóór belasting, dan is de eerste
     regel het verschil tussen die winst en de groepswinst. Zij heet "Verschil met" en de
     naam van die winst, staat direct onder de groepswinst en heeft de status "afgeleid
     volgens AIMM", met de berekening onder **Herkomst**. Een eigen begrip geldt alleen als
     winst als de verankering van de publicatie dat aanwijst.
   - **Begint zij niet bij een winst**, dan is er geen brug. De reden staat erbij: het
     verslag meldt ontvangsten en betalingen (de directe methode), of het begint bij een
     eigen tussentotaal.
4. **Open.** Zonder rekenrelatie, als publicaties elkaar over de bedragen tegenspreken of
   als winst en kasstroom verschillende activiteiten betreffen, blijft de brug van dat jaar
   open met de reden.

AIMM deelt de posten niet zelf in. Er komt geen eigen totaal voor werkkapitaal of
niet-kasposten: dat vraagt een indeling per begrip die bij eigen posten niet te bewijzen is.

## Wat de uitkomst betrouwbaar houdt

- **Dezelfde winst en dezelfde kas.** De brug begint en eindigt bij de bedragen die de
  kaart erboven al toont. Wijkt een van beide af van de uitsplitsing, dan is er geen brug.
- **De periode.** De som telt de jaren waarin de brug bestaat en winst en kasstroom
  vergelijkbaar zijn. Dat kunnen meer jaren zijn dan bij kas na leases en rente: een
  ondergrens voor de investeringen raakt de brug niet. Heeft geen enkel jaar een brug, dan
  tellen de jaren waarin de kaart erboven groepswinst en operationele kasstroom vergelijkt.
- **Dezelfde post over de jaren.** Hetzelfde begrip is dezelfde post. Noemt een later
  verslag een post anders, dan zijn het twee regels. Meldt een later verslag een eerder
  jaar opnieuw onder zijn nieuwe begrip, dan volgt dat jaar het latere verslag volgens
  regel 1. Zo splitst een hernoemde post niet zonder reden.
- **De naam**, in deze volgorde:
  1. Het label dat de publicatie zelf aan het begrip geeft. Een Amerikaanse indiening heeft
     dat voor elke post, een Europees pakket alleen voor eigen posten. Geeft de publicatie
     meer labels, dan geldt het label dat de presentatie van het kasstroomoverzicht aanwijst.
  2. Anders het Engelse standaardlabel van de taxonomie van de verslaggevingsgrondslag.
  3. Anders de naam van het begrip, herkenbaar als zodanig.

  De naam komt uit de nieuwste publicatie van de periode. Een naam bewijst nooit dat een
  post meetelt; dat doet alleen de rekenrelatie. Een eerder opgehaalde levering toont tot
  **Opnieuw ophalen** de naam die zij al heeft.
- **Rangorde.** De vijf grootste posten volgen uit het absolute bedrag over de periode.
  Bij gelijke bedragen beslist de volgorde van het verslag. De afgeleide eerste regel staat
  altijd bovenaan en telt niet mee bij de vijf.
- **Afronding.** Elk bedrag is zelf afgerond. Een verschil of som kan daardoor in beeld 1
  afwijken van de bedragen erboven.
- **De verhouding** tussen kas en winst staat er alleen bij een positieve groepswinst.
- **Aandelenbeloning.** De bestaande regel over aandelenbeloning blijft. Meldt het verslag
  haar als post, dan staat zij ook in de brug.
- **Geen oordeel** en **geen uitzondering per onderneming.**

## Afbakening

Normalisatie levert per boekjaar de posten van de uitsplitsing met begrip, naam, teken,
bedrag en bron, en wijst het startpunt aan. Analyse berekent de afgeleide eerste regel, de
rangorde, de som over de periode en de status volgens de [architectuur](../../../CLAUDE.md#architectuur). Rapportage toont de
opgeslagen uitkomst. Bestaande cijfers blijven gelijk.

Ophalen haalt twee soorten labels erbij, elk als bronbestand van de levering:

- bij een Amerikaanse indiening het labelbestand van die indiening;
- bij een Europees pakket het Engelse labelbestand van de IFRS-taxonomie waar het pakket
  naar verwijst. AIMM haalde tot nu toe geen taxonomie op. Deze stap gebruikt er alleen de
  labels van.

Alleen reguliere ondernemingen. Buiten deze stap blijven:

- **Een eigen indeling** in werkkapitaal, niet-kasposten en belasting.
- **Paren van posten**, zoals uitgaven tegenover afschrijving.
- **Vertaalde of ingekorte namen** voor standaardposten.
- **De weg van operationele kasstroom naar kas na leases en rente.** Die staat er al.
- **Een brug uit een eigen tussentotaal of bij de directe methode.**
- **Tussentijdse cijfers.**

## Bronproef

Gelezen op 24 december 2026 in de gedeelde broncache: het nieuwste jaarverslag van elke
reguliere onderneming in het register en de vaste lijst `loop-65`. Per verslag: de
rekenrelaties onder de operationele kasstroom, de feiten over het boekjaar zonder
uitsplitsing, en of de posten optellen tot het totaal.

**Verenigde Staten, elf 10-K's.** Bij alle elf sluit de uitsplitsing en begint zij bij
de groepswinst. Het aantal posten naast de winst is 8 tot 15. De vijf grootste dekken 68%
tot 95% van de absolute bedragen.

| Onderneming | Boekjaar tot | Posten | Eigen posten | Aandeel eigen posten in de absolute bedragen |
|---|---|---:|---:|---:|
| Netflix | 31-12-2025 | 13 | 4 | 89% |
| Genuine Parts | 31-12-2025 | 14 | 5 | 46% |
| Philip Morris | 31-12-2025 | 13 | 3 | 6% |
| Alphabet, UnitedHealth | 31-12-2025 | 12, 11 | 1, 1 | 1% |
| Walmart, Disney, Micron, Ford, Apple, Nike | 2025–2026 | 8–15 | 0 | 0% |

**Europa, tien ESEF-pakketten.** Bij alle tien sluit de uitsplitsing. Elk van de 30 eigen
posten heeft een naam in het pakket.

| Onderneming | Boekjaar | Startpunt | Uitkomst van de regels |
|---|---|---|---|
| ASML, TotalEnergies | 2024, 2025 | groepswinst | brug |
| Air Liquide, Airbus | 2024, 2025 | winst voor aandeelhouders en voor minderheden | brug |
| Ahold Delhaize | 2024 | winst uit voortgezette activiteiten, gelijk aan de groepswinst | brug |
| Shell, Iberdrola | 2025, 2024 | winst vóór belasting | brug met een afgeleide eerste regel |
| LVMH | 2024 | eigen begrip voor het bedrijfsresultaat | brug alleen als de verankering het als winst aanwijst; niet getoetst |
| Heineken | 2024 | eigen tussentotaal van 6.058 miljoen EUR | geen brug |
| Sligro | 2024 | ontvangsten en betalingen | geen brug: directe methode |

**Netflix, 2021–2025, miljoenen USD.** Elk jaar sluit exact, met dezelfde dertien posten.
De bedragen komen uit het verslag waaruit AIMM de kasopgave van dat jaar neemt:
0001065280-24-000030 (2021), 0001065280-25-000044 (2022) en 0001065280-26-000034 (2023–2025).
De namen zijn de regels van het kasstroomoverzicht in het 10-K over 2025.

| Regel | Begrip | 2021 | 2022 | 2023 | 2024 | 2025 | Som |
|---|---|---:|---:|---:|---:|---:|---:|
| Groepswinst | `us-gaap:NetIncomeLoss` | 5.116 | 4.492 | 5.408 | 8.712 | 10.981 | 34.709 |
| Additions to content assets, eigen post | `nflx:AdditionstoStreamingContentAssets` | −17.702 | −16.839 | −12.555 | −16.224 | −17.097 | −80.416 |
| Amortization of content assets, eigen post | `nflx:CostofServicesAmortizationofStreamingContentAssets` | 12.230 | 14.026 | 14.197 | 15.302 | 16.422 | 72.178 |
| Other non-cash items | `us-gaap:OtherNoncashIncomeExpense` | 377 | 534 | 512 | 495 | 577 | 2.495 |
| Other non-current assets and liabilities | `us-gaap:IncreaseDecreaseInOtherNoncurrentAssetsAndLiabilitiesNet` | −289 | −218 | −311 | −446 | −794 | −2.058 |
| Stock-based compensation expense | `us-gaap:ShareBasedCompensation` | 403 | 575 | 339 | 273 | 368 | 1.959 |
| Overige posten (8) | | 257 | −544 | −317 | −749 | −310 | −1.663 |
| Operationele kasstroom | `us-gaap:NetCashProvidedByUsedInOperatingActivities` | 393 | 2.026 | 7.274 | 7.361 | 10.149 | 27.204 |
| Kas min winst | | −4.724 | −2.466 | 1.866 | −1.350 | −832 | −7.505 |

**Shell, 2021–2025, miljoenen USD.** Elk jaar sluit exact en begint bij de winst vóór
belasting. De live app neemt de kasopgave van 2023–2025 uit het pakket over 2025 en die
van 2022 uit het pakket over 2024. Voor 2021 noemt zij de pakketten over 2021, 2022 en 2023.
De bedragen van 2021 zijn in alle drie gelijk. Het pakket over 2021 meldt twee posten onder
een ander begrip dan de latere pakketten: de afschrijvingen als
`ifrs-full:AdjustmentsForDepreciationAndAmortisationExpense` en het resultaat van
deelnemingen als eigen post. Met de posten van het nieuwste pakket, volgens regel 1, blijft
elke post één regel.

| Regel | Begrip | 2021 | 2022 | 2023 | 2024 | 2025 | Som |
|---|---|---:|---:|---:|---:|---:|---:|
| Groepswinst | `ifrs-full:ProfitLoss` | 20.630 | 42.874 | 19.636 | 16.521 | 18.119 | 117.780 |
| Verschil met winst vóór belasting, afgeleid | `ifrs-full:ProfitLossBeforeTax` min groepswinst | 9.199 | 21.941 | 12.991 | 13.401 | 11.637 | 69.169 |
| Afschrijvingen en waardeverminderingen | `ifrs-full:AdjustmentsForDepreciationAndAmortisationExpenseAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss` | 26.921 | 18.529 | 31.290 | 26.872 | 25.299 | 128.911 |
| Betaalde winstbelasting | `ifrs-full:IncomeTaxesPaidClassifiedAsOperatingActivities` | −5.476 | −13.120 | −13.712 | −12.002 | −11.638 | −55.948 |
| Ontvangen dividend | `ifrs-full:DividendsReceivedClassifiedAsOperatingActivities` | 3.929 | 4.398 | 3.674 | 3.632 | 4.572 | 20.205 |
| Niet uitgekeerde winst van deelnemingen | `ifrs-full:AdjustmentsForUndistributedProfitsOfInvestmentsAccountedForUsingEquityMethod` | −4.097 | −3.972 | −3.725 | −2.993 | −1.618 | −16.405 |
| Rentelasten | `ifrs-full:AdjustmentsForInterestExpense` | 3.096 | 2.135 | 2.360 | 2.415 | 2.714 | 12.720 |
| Overige posten (9) | | −9.098 | −4.371 | 1.677 | 6.841 | −6.222 | −11.173 |
| Operationele kasstroom | `ifrs-full:CashFlowsFromUsedInOperatingActivities` | 45.104 | 68.414 | 54.191 | 54.687 | 42.863 | 265.259 |
| Kas min winst | | 24.474 | 25.540 | 34.555 | 38.166 | 24.744 | 147.479 |

De eerste kolom van deze tabel is een omschrijving, niet de naam in de kaart.

**Namen.** Het Shell-pakket over 2025 geeft een label aan zijn eigen posten, maar niet aan
de elf standaardposten van de uitsplitsing. Het Engelse labelbestand van de IFRS-taxonomie
2024 staat op
`https://xbrl.ifrs.org/taxonomy/2024-03-27/full_ifrs/labels/lab_full_ifrs-en_2024-03-27.xml`.
Daarin is het standaardlabel van acht van die posten nagelezen, waaronder "Adjustments for
depreciation and amortisation expense and impairment loss (reversal of impairment loss)
recognised in profit or loss", "Adjustments for undistributed profits of investments
accounted for using equity method" en "Adjustments for interest expense". De labels van de
drie andere, waaronder betaalde winstbelasting en ontvangen dividend, zijn niet nagelezen;
de schets toont die twee uit het hoofd. Of de taxonomie ook
Nederlandse labels heeft, is niet onderzocht. Bij Netflix is van het labelbestand alleen
het begin gelezen; daar is "Amortization of content assets" het korte label van het begrip.

**Sligro, miljoenen EUR.** De live app toont bij vijf jaar cijfers over 2021–2024: over
2020 is er geen jaarverslag met cijfers. Groepswinst 20, 39, 6 en 24, samen 89.
Operationele kasstroom 73, 91, 142 en 97, samen 403.

## Acceptatietest eigenaar

1. Open **Netflix** (NFLX), **Verdienkracht**, vijf jaar, na **Opnieuw ophalen**. Direct
   onder **Wordt de winst ook kas?** staat de kaart **Waardoor verschilt de kas van de
   winst?** met "−7.505 miljoen USD minder kas dan winst" en "27.204 kas is 78,4% van 34.709
   winst" over 2021–2025. De waterval loopt van **Groepswinst** 34.709 naar **Operationele
   kasstroom** 27.204. Daartussen staan "Additions to content assets" −80.416 en
   "Amortization of content assets" +72.178, beide met "eigen post", dan "Other non-cash
   items" +2.495, "Other non-current assets and liabilities" −2.058, "Stock-based
   compensation expense" +1.959 en **Overige posten (8)** −1.663.
2. Kijk in dezelfde kaart onder **Wat trekt de kas per jaar boven of onder de winst?** De
   kolom van 2021 heeft +13.268 boven en −17.991 onder de nullijn, en onder het jaar staat
   **Kas min winst** −4.724. Voor 2025 is dat +17.368, −18.200 en −832. Naast 2025 staan
   "Amortization of content assets" en "Additions to content assets". In de waterval loopt
   het verloop rechts van "Amortization of content assets" elk jaar op. Onder **Bekijk
   bedragen** staan per jaar alle dertien posten en opent **Herkomst** het bedrag in het
   verslag.
3. Open **Shell** (Amsterdam), vijf jaar, na **Opnieuw ophalen**. De kaart toont
   "+147.479 miljoen USD meer kas dan winst" en "265.259 kas is 225,2% van 117.780 winst"
   over 2021–2025. De eerste regel onder de groepswinst is "Verschil met winst vóór
   belasting" +69.169 met "afgeleid volgens AIMM"; onder **Bekijk bedragen** staat daar voor
   2025 +11.637. Onder 2025 staat **Kas min winst** +24.744. De grootste post is +128.911 en heet
   "Adjustments for depreciation and amortisation expense and impairment loss (reversal of
   impairment loss) recognised in profit or loss", afgekapt na twee regels en voluit onder
   **Bekijk bedragen**. **Overige posten (9)** is −11.173.
4. Open **Sligro**, vijf jaar. De kaart heet **Van winst naar operationele kasstroom** en
   toont over 2021–2024 "403 kas is 452,8% van 89 winst", in miljoenen EUR. Het
   verschil van +314 is een gestreept vak met "niet uitgesplitst". Eronder staat: "Geen
   brug. Het verslag meldt ontvangsten en betalingen (de directe methode), geen posten
   vanaf de winst."
5. Maak het venster bij Shell 375 px breed. Elke naam staat boven haar staaf en alle vijf
   kolommen staan in beeld zonder opzij te schuiven.
6. Kopieer bij Netflix het cijferpakket. De brug staat erin als tekst, met dezelfde bedragen.
