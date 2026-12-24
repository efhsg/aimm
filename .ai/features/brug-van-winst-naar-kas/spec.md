# Waarom wordt de winst wel of niet kas?

**Status:** draft

## Resultaat

**Welke posten verklaren het verschil tussen de groepswinst en de operationele kasstroom?**

Op **Verdienkracht** laat de kaart **Wordt de winst ook kas?** nu zien hoeveel kas er
tegenover de winst staat. Zij zegt niet waardoor dat verschil ontstaat. Na deze stap zie ik
in dezelfde kaart de brug: van de groepswinst via de posten van het verslag zelf naar de
operationele kasstroom, per boekjaar en opgeteld over de periode.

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

De kaart volgt het [ontwerp](../../../docs/ontwerp/design.md). De
[schets](../../../docs/ontwerp/brug-van-winst-naar-kas/kaart.html) toont de brug voor Netflix, Shell en Sligro.
Zij wijkt nog af van **Wat ik zie**: een eigen kaart, een waterval in plaats van staven vanaf nul en de
posten per jaar open in beeld. Erwin kiest welke van de twee geldt.

## Wat ik zie

- **De brug over de periode.** Bovenaan de groepswinst, onderaan de operationele kasstroom.
  Daartussen de vijf posten met het grootste bedrag, positief of negatief, en één regel
  **Overige posten** met hun aantal. Elke regel is een staaf vanaf nul met het bedrag erbij.
- **De naam uit het verslag.** Elke post heet zoals het verslag haar noemt. Een eigen post
  van het bedrijf is als zodanig herkenbaar.
- **Het teken is het effect op de kas.** Een plus betekent meer kas dan winst door deze
  post, een min minder.
- **Het sluit zichtbaar.** Groepswinst plus alle posten is de operationele kasstroom. Dat
  staat er als som.
- **Per boekjaar** onder **Bekijk bedragen**: alle posten, ook de kleine, met **Herkomst**
  zoals bij de andere kaarten.
- **Wat de brug niet zegt.** Zij verklaart de cijfers, niet de oorzaken. Twee posten die
  bij elkaar horen, zoals uitgaven en afschrijving, staan los van elkaar.
- **Een jaar zonder brug** staat er met de reden en telt niet mee in de som. De kaart noemt
  de jaren die wel meetellen.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde brug als tekst.

## Waar de brug vandaan komt

De volgorde is vast en geldt voor publicaties in de EU en de VS.

1. **De uitsplitsing van het verslag.** De rekenrelaties van de publicatie splitsen de
   operationele kasstroom uit. Elke post telt met het teken uit die relatie, niet op naam.
   Een eigen post van het bedrijf telt mee omdat de rekenrelatie haar draagt. De posten
   komen uit dezelfde publicatie en periode als de operationele kasstroom van dat jaar.
2. **Zij moet sluiten.** De posten tellen binnen de afronding op tot het gemelde totaal.
   Anders is er voor dat jaar geen brug.
3. **Zij moet bij een winst beginnen.**
   - **Begint zij bij de groepswinst** die de kaart al toont, dan zijn de overige posten
     de brug. De groepswinst mag in het verslag uit twee delen bestaan: het deel voor
     aandeelhouders en dat voor minderheden.
   - **Begint zij bij een andere winst**, zoals de winst vóór belasting, dan is de eerste
     regel het verschil tussen die winst en de groepswinst. De status is "afgeleid", met
     de berekening onder **Herkomst**. Een eigen begrip geldt alleen als winst als de
     verankering van de publicatie dat aanwijst.
   - **Begint zij niet bij een winst**, dan is er geen brug. De reden staat erbij: het
     verslag meldt ontvangsten en betalingen (de directe methode), of het begint bij een
     eigen tussentotaal.
4. **Open.** Zonder rekenrelatie, bij tegenstrijdige publicaties of als winst en kasstroom
   verschillende activiteiten betreffen, blijft de brug van dat jaar open met de reden.

AIMM deelt de posten niet zelf in. Er komt geen eigen totaal voor werkkapitaal of
niet-kasposten: dat vraagt een indeling per begrip die bij eigen posten niet te bewijzen is.

## Wat de uitkomst betrouwbaar houdt

- **Dezelfde winst en dezelfde kas.** De brug begint en eindigt bij de bedragen die de
  kaart al toont. Wijkt een van beide af van de uitsplitsing, dan is er geen brug.
- **De periode.** De som telt de jaren waarin de brug bestaat en winst en kasstroom
  vergelijkbaar zijn. Dat kunnen meer jaren zijn dan bij kas na leases en rente: een
  ondergrens voor de investeringen raakt de brug niet.
- **Dezelfde post over de jaren.** Hetzelfde begrip is dezelfde post. Noemt een later
  verslag een post anders, dan zijn het twee regels.
- **De naam.** Een Europees pakket bevat de naam van elke eigen post. Een Amerikaanse
  indiening heeft daarvoor een labelbestand dat AIMM nog niet ophaalt. Deze stap haalt het
  op bij dezelfde indiening. Een eerder opgehaalde levering toont tot **Opnieuw ophalen**
  de naam van het begrip, herkenbaar als zodanig.
- **Rangorde.** De vijf grootste posten volgen uit het absolute bedrag over de periode.
  Bij gelijke bedragen beslist de volgorde van het verslag.
- **Aandelenbeloning.** De bestaande regel over aandelenbeloning blijft. Meldt het verslag
  haar als post, dan staat zij ook in de brug.
- **Geen oordeel** en **geen uitzondering per onderneming.**

## Afbakening

Normalisatie levert per boekjaar de posten van de uitsplitsing met begrip, naam, teken,
bedrag en bron, en wijst het startpunt aan. Analyse berekent de afgeleide eerste regel, de
rangorde, de som over de periode en de status volgens de [architectuur](../../../CLAUDE.md#architectuur). Rapportage toont de
opgeslagen uitkomst. Ophalen haalt bij een Amerikaanse indiening het labelbestand erbij.
Bestaande cijfers blijven gelijk.

Alleen reguliere ondernemingen. Buiten deze stap blijven:

- **Een eigen indeling** in werkkapitaal, niet-kasposten en belasting.
- **Paren van posten**, zoals uitgaven tegenover afschrijving.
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

| Regel | Begrip | 2021 | 2022 | 2023 | 2024 | 2025 | Som |
|---|---|---:|---:|---:|---:|---:|---:|
| Groepswinst | `us-gaap:NetIncomeLoss` | 5.116 | 4.492 | 5.408 | 8.712 | 10.981 | 34.709 |
| Eigen post | `nflx:AdditionstoStreamingContentAssets` | −17.702 | −16.839 | −12.555 | −16.224 | −17.097 | −80.416 |
| Eigen post | `nflx:CostofServicesAmortizationofStreamingContentAssets` | 12.230 | 14.026 | 14.197 | 15.302 | 16.422 | 72.178 |
| Standaardpost | `us-gaap:OtherNoncashIncomeExpense` | 377 | 534 | 512 | 495 | 577 | 2.495 |
| Standaardpost | `us-gaap:IncreaseDecreaseInOtherNoncurrentAssetsAndLiabilitiesNet` | −289 | −218 | −311 | −446 | −794 | −2.058 |
| Standaardpost | `us-gaap:ShareBasedCompensation` | 403 | 575 | 339 | 273 | 368 | 1.959 |
| Overige posten (8) | | | | | | | −1.663 |
| Operationele kasstroom | `us-gaap:NetCashProvidedByUsedInOperatingActivities` | 393 | 2.026 | 7.274 | 7.361 | 10.149 | 27.204 |

**Shell, 2025, miljoenen USD** uit het pakket 21380068P1DRHMJ8KU70-2025-12-31: groepswinst
18.119, winst vóór belasting 29.756, operationele kasstroom 42.863. De afgeleide eerste regel
is 29.756 − 18.119 = 11.637. De grootste posten daarna: afschrijvingen en bijzondere
waardeverminderingen 25.299, betaalde winstbelasting −11.638, handelsschulden en overige
schulden −5.959, ontvangen dividend 4.572.

## Acceptatietest eigenaar

1. Open **Netflix** (NFLX), **Verdienkracht**, vijf jaar, na **Opnieuw ophalen**. De kaart
   **Wordt de winst ook kas?** toont over 2021–2025 de brug van 34.709 naar 27.204 miljoen
   USD. De vijf regels daartussen zijn die uit de tabel hierboven, met de namen uit het
   verslag, en **Overige posten (8)** is −1.663. Onder **Bekijk bedragen** staan per jaar
   alle dertien posten en opent **Herkomst** het bedrag in het verslag.
2. Open **Shell** (Amsterdam), vijf jaar. Voor 2025 is de eerste regel het verschil tussen
   groepswinst en winst vóór belasting, 11.637 miljoen USD, met de status "afgeleid".
3. Open **Sligro**. De kaart meldt dat er geen brug is omdat het verslag ontvangsten en
   betalingen meldt.
4. Kopieer bij Netflix het cijferpakket. De brug staat erin als tekst, met dezelfde bedragen.
