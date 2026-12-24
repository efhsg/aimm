# 11 — Komt de groei bij mij als aandeelhouder aan?

**Status:** accepted

## Resultaat

**Hoeveel van de groei komt bij mij als aandeelhouder terecht?**

Op **Verdienkracht** beantwoordt één kaart bij een reguliere onderneming drie vragen,
in deze volgorde:

1. **Werd mijn aandeel een groter deel van het bedrijf?** Ik zie hoeveel de winst van
   het bedrijf groeide, hoeveel mijn deel per aandeel veranderde en wat dat samen
   deed met de winst per aandeel.
2. **Hoe verliep dat?** Ik zie per boekjaar hoe mijn deel per aandeel veranderde, met
   het aantal aandelen erbij.
3. **Wat betaalde het bedrijf daarvoor?** Ik zie per boekjaar welk deel van de winst
   naar inkoop van eigen aandelen ging, met het bedrag erbij.

Zo zie ik of de groei per aandeel uit het bedrijf komt of uit minder aandelen, en of
de inkoop het aantal aandelen ook werkelijk verlaagde. Onder **Herkomst** kan ik
de teller en het aantal narekenen met de XBRL-bedragen. Bij een schatting zie ik
welke aanname de conclusie bepaalt. Bij alleen een bovengrens blijven de gemelde
winst, de winst per aandeel en het verschil in groei zichtbaar zonder verklaring.

De kaart [Groeit de winst mee met de omzet?](../.archive/groei-van-omzet-tot-winst/spec.md)
laat het verschil tussen de groei van de groepswinst en die van de winst per aandeel
onverklaard. Deze stap verklaart het deel dat van het aantal aandelen komt. In de
[eerste ronde van D3](../../../docs/onderzoek/duiding-oogst/ronde-1/README.md) misten
specialisten bij vier bedrijven aandelen, inkoop en dividend.

De [schets](../../../docs/ontwerp/groei-per-aandeel/kaart.html) toont de kaart met de
cijfers van Ahold Delhaize, Shell, Micron en Sligro over vijf jaar, Netflix over tien jaar en
Ahold Delhaize op een telefoon. Zij volgt het [ontwerp](../../../docs/ontwerp/design.md).

## Wat ik zie

- **Het antwoord als keten.** Drie stappen: de groei van de winst waarop de winst per aandeel berust,
  de verandering van mijn deel per aandeel en als uitkomst de groei van de winst per
  aandeel. De tweede stap begint waar de eerste eindigt en eindigt waar de uitkomst
  eindigt. Bij elke stap staat het percentage.
- **Mijn deel per aandeel per boekjaar.** De verandering sinds het beginjaar als staaf
  vanaf nul: omhoog als het aantal aandelen daalt, net als in het antwoord. Het aantal
  aandelen in miljoenen staat eronder.
- **Inkoop als deel van de winst per boekjaar.** De staaf is het deel van de winst
  voor aandeelhouders dat naar inkoop ging. De winst zelf is een lijn op 100%. Het
  betaalde bedrag staat eronder. Een laatste kolom toont hetzelfde voor de hele periode.
- **Weinig tekst.** Het beeld draagt de uitkomst. Onder de keten staat één zin met
  de conclusie, zonder de getallen te herhalen. Onder het beeld staan hooguit één
  voorbehoud en één regel over de herkomst. Geen alinea die herhaalt wat het beeld toont.
- **Wat het aantal aandelen is.** Bij het aantal staat "gemiddeld over het jaar".
  Onder **Bekijk bedragen** staat dat het verwaterd is en daardoor kan afwijken van
  de stand van vandaag op **Prijs**.
- **Tien jaar en telefoon.** Bij tien jaar blijven alle waarden leesbaar. Op een
  telefoon staat het verloop als één regel per boekjaar.
- **Eén voorbehoud.** De kaart zegt niet of de inkoop goed geprijsd was. Een ander
  voorbehoud, zoals een boekjaar van 53 weken of de afrondingsmarge, staat in dezelfde regel.
- **Bekijk bedragen** en **Herkomst** werken zoals bij de andere kaarten.
- De kaart gebruikt hetzelfde begin- en eindjaar als de kaart over de groei van omzet tot winst.
- Het cijferpakket en de opdracht voor een specialist bevatten dezelfde uitkomsten als tekst.
- De kaart over de groei van omzet tot winst zegt niet langer dat AIMM het aantal aandelen niet toont.

## Waar het aantal aandelen vandaan komt

De volgorde is vast en geldt voor publicaties in de EU en de VS.

1. **Rechtstreeks gemeld.** Het standaardbegrip voor het gewogen gemiddelde aantal
   verwaterde aandelen: `us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding`
   of `ifrs-full:AdjustedWeightedAverageShares`. De aantallen staan op een gelijke
   aandelenbasis volgens dezelfde regels als de winst per aandeel: een splitsing telt
   alleen als zij uit de jaarverslagen blijkt.
2. **Afgeleid.** Deel de winst voor gewone aandeelhouders door de verwaterde winst
   per aandeel. Onder **Herkomst** staan de berekening en de status volgens de regels hieronder.
3. **Open.** Kan geen van beide, dan blijft het aantal open met de reden.

Eén kaart gebruikt één methode. Melden het begin- en het eindjaar het aantal
allebei rechtstreeks, dan geldt dat. Anders zijn alle jaren van de kaart afgeleid.

Voor de afleiding en de verklaring van de groei geldt dezelfde voorwaarde.
Winst, aantal en verwaterde winst per aandeel moeten over hetzelfde jaar, dezelfde
activiteiten en dezelfde aandelen gaan.

- **Winst voor aandeelhouders** is de winst die aan de aandeelhouders van de moeder
  toekomt, als standaardbedrag uit de winststaat. Meldt het verslag geen winst voor
  minderheden, dan is dat de groepswinst uit de winststaat. Dit bedrag vraagt geen
  aansluiting op de kasstroom, zoals de groepswinst in de kaart over winst en kas.
- **Teller volgens [07g](../.archive/07g-koers-tegenover-boekwaarde/spec.md).**
  Gebruik alleen XBRL-bedragen en hun relaties, geen tekstblokken. Neem eerst het
  standaardbedrag voor gewone aandeelhouders, anders de moederwinst min de gemelde
  vergoeding op andere eigenvermogensinstrumenten. Een eigen begrip telt alleen via
  verankering of rekenrelaties, nooit op naam. Voor aftrek moet daaruit blijken
  dat de vergoeding aan houders van andere eigenvermogensinstrumenten toekomt.
  De moederwinst zelf volstaat als de
  uitsplitsing en het verloop van het eigen vermogen over het hele jaar alleen gewoon
  eigen vermogen en eventuele minderheidsbelangen aantonen. In alle drie de gevallen
  heet het aantal "afgeleid".
- **Vergoeding onzeker.** Deel ook dan de moederwinst door de verwaterde winst per
  aandeel. Zonder aanwijzing voor andere instrumenten staat bij het aantal `≈` en
  bij de conclusie hetzelfde voorbehoud: "Een vergoeding op andere instrumenten is
  niet uitgesloten." Wijst de XBRL wel op zulke instrumenten, dan staat er "hoogstens"
  bij het aantal en volgt geen conclusie over mijn deel per aandeel uit die vergelijking.
  De gemelde winst, de winst per aandeel en hun groeiverschil blijven in beide gevallen staan.
- De totale winst past bij winst per aandeel uit voortgezette activiteiten alleen
  als het verslag geen resultaat uit beëindigde activiteiten meldt. Gebruik bij meer
  soorten aandelen de gemelde verwaterde winst per aandeel voor alle betrokken
  soorten samen. Ontbreekt die, dan kan de gezamenlijke winst alleen dienen als
  de verwaterde winst per aandeel voor alle soorten gelijk is.
- Bij verlies of een onverenigbare grondslag blijft het afgeleide aantal van dat jaar
  open met de reden.

## Wat de uitkomst betrouwbaar houdt

- **Mijn deel per aandeel.** Het omgekeerde van de verandering van het aantal aandelen.
  Daalt het aantal met 12,5%, dan wordt elk aandeel 1 / 0,875 = 1,143 keer zo groot
  een deel van het bedrijf: +14,3%.
- **De keten sluit.** Verschilt de bewezen teller van de moederwinst, dan begint
  de keten voor beide jaren met de **winst voor gewone aandeelhouders**, mits die
  in beide jaren vaststaat. De groei van de moederwinst blijft apart zichtbaar
  en de moederwinst blijft de maat voor inkoop.
  In begin- en eindjaar moet de winst in de keten binnen de afronding gelijk zijn
  aan het aantal maal de winst per aandeel.
  Dit geldt ook voor rechtstreeks gemelde aantallen. Bij een schatting met `≈` wegens
  een onzekere vergoeding geldt de verklaring alleen onder het genoemde voorbehoud.
  Terugrekenen met het afgeleide aantal bewijst de teller niet. Bij een bovengrens,
  onvergelijkbare tellers of een afwijking blijven de bekende cijfers staan met de
  reden waarom de verklaring openblijft. Het jaarverloop toont hoe mijn deel
  veranderde zodra de aantallen vergelijkbaar zijn.
  Groei vermenigvuldigt: −11,3% en +31,5% geven +16,7%, niet
  +20,2%. De keten staat daarom op een verhoudingsschaal, zodat de lengtes kloppen
  en de labels gewone procenten blijven.
- **Een eerlijke schaal.** De verandering van mijn deel per aandeel begint bij nul. De
  schaal toont minstens vijftien procentpunt, zodat een kleine verandering klein oogt.
  Een daling ligt onder de nullijn en is gearceerd.
- **De afrondingsmarge is zichtbaar.** Bij een afgeleid aantal telt de afronding
  van alle gebruikte bronbedragen mee. Kan de marge de uitkomst
  merkbaar veranderen, dan staat er `≈` en toont het verloop de marge per jaar.
- **De conclusie volgt de marge.** Overlappen de marges van begin- en eindjaar, dan
  zegt de kaart dat niet vast te stellen is of mijn deel per aandeel groeide. Zij noemt
  de grenzen waarbinnen de verandering ligt, en de reden.
- **De maat voor inkoop.** Het bedrag voor inkoop gedeeld door de winst voor
  aandeelhouders van hetzelfde jaar. Over de periode: de som van de inkoop gedeeld
  door de som van die winst. Bij een verlies staat er "verlies" in plaats van een
  percentage. De maat zegt niet of de inkoop betaalbaar of verstandig was.
- **Inkoop.** Het bedrag is het bestaande begrip uit [07e](../.archive/07e-uitkering-in-de-prijs/spec.md):
  betaald voor inkoop, vóór verrekening van uitgifte. Laat 07e de inkoop van een jaar
  open, dan blijft zij hier open met dezelfde reden, niet nul. De som is dan een ondergrens.
- **Per aandeel.** De groei per aandeel van de winst is de groei van de winst per
  aandeel die AIMM al toont, met dezelfde status en hetzelfde voorbehoud.
- **Geen winstgroeipercentage vanaf of naar verlies.** Dezelfde regel als bij de groei van omzet tot winst.
  Een gemeld aantal blijft staan. Vallen mogelijke aandelen door verlies buiten
  de telling, dan staat dat bij het jaar, ook waar de schets dit weglaat. Bij vergelijking
  met een winstjaar kan de verandering deels door de telling komen. De kaart trekt daaruit geen conclusie
  over mijn deel, ook niet als het om het begin- of eindjaar gaat.
- **Geen oordeel** en **geen uitzondering per onderneming.**

## Afbakening

Normalisatie levert het aantal aandelen en de winst voor aandeelhouders per boekjaar
en hergebruikt de bepaling van de winst voor gewone aandeelhouders van 07g.
Analyse berekent en bewaart de vergelijking, de marges, de status en de vaststelling
volgens de [architectuur](../../../CLAUDE.md#architectuur). Rapportage toont de
opgeslagen uitkomst. Bestaande cijfers blijven gelijk.

Alleen reguliere ondernemingen. Vijf dingen blijven buiten deze stap:

- **De prijs per ingekocht aandeel.** De inkoop gedeeld door de daling van het aantal
  aandelen lijkt die prijs te geven. Het gewogen gemiddelde loopt echter achter op
  de inkoop: bij Disney viel 9.000 van de 15.492 miljoen USD in het laatste jaar. De
  uitkomst zou te hoog zijn.
- **Kas per aandeel.** De [roadmap](../../../docs/roadmap.md) noemde de vrije kasstroom
  per aandeel. Die verschilt met dezelfde factor van het totaal als de winst en
  voegt dus niets toe. De uitkering tegenover de kas staat al op **Prijs** sinds 07e.
- **Dividend per aandeel.** De Europese ondernemingen in de broncache melden het als
  standaardbedrag over hooguit de laatste vier jaar; Ahold Delhaize en TotalEnergies
  melden het niet. Amerikaanse verslagen melden het wisselend als toegekend of als
  betaald, en Disney meldt het in deze periode niet per aandeel.
- **Aantallen ingekochte en uitgegeven aandelen.** Van de tien Amerikaanse leveringen
  in het register melden er vier het ingekochte aantal: Walmart, Netflix, Disney en
  UnitedHealth. Geen van de Europese meldt het.
- **Het actuele aantal tegenover het gemiddelde van het boekjaar** op **Prijs**, zoals
  bij de tegel van Bank of America. Dat raakt alle drie de bedrijfsmodellen.

## Bronproef

De bedragen komen uit de jaarverslagen in de gedeelde broncache, gelezen op
24 december 2026. Periode en winst per aandeel zijn die van de kaart over de groei
van omzet tot winst. Reken met de genormaliseerde bedragen en rond alleen af voor weergave.

| Onderneming | Periode | Aantal aandelen, miljoen | Verandering | Methode | Betaald voor inkoop | Deel van de winst |
|---|---|---:|---:|---|---:|---:|
| Ahold Delhaize | 2021 → 2025 | ≈ 1.035,0 → ≈ 905,6 | −12,5% | Afgeleid | 4.998 miljoen EUR | 46,7% |
| Shell | 2021 → 2025 | ≈ 7.821,4 → ≈ 5.945,7 | −24,0% | Afgeleid | 63.720 miljoen USD | 55,1% |
| Alphabet | 2021 → 2025 | ≈ 13.553,1 → ≈ 12.226,6 | ≈ −9,8% | Afgeleid | 279.005 miljoen USD | 63,1% |
| Netflix | 2021 → 2025 | 4.553,7 → 4.343,9 | −4,6% | Rechtstreeks | 22.036 miljoen USD | 63,5% |
| Disney | 2022 → 2026 | 1.827 → 1.759 | −3,7% | Rechtstreeks | 15.492 miljoen USD | 47,3% |
| ASML | 2021 → 2025 | 410,4 → 388,9 | −5,2% | Rechtstreeks | 20.650 miljoen EUR | 52,7% |
| Sligro | 2021 → 2024 | ≈ 44,4 → ≈ 44,4 | Niet vast te stellen | Afgeleid | Open | — |
| Micron | 2022 → 2026 | 1.122 → 1.143 | +1,9% | Rechtstreeks | 3.807 miljoen USD | 3,9% |

Mijn deel per aandeel verandert bij Ahold Delhaize met +14,3%, bij Shell met +31,5%,
bij Netflix met +4,8%, bij Disney met +3,9%, bij ASML met +5,5% en bij Micron met −1,8%.
Bij Sligro ligt het tussen −6% en +7%.

Per boekjaar sinds het beginjaar: Ahold Delhaize +3,3%, +7,1%, +10,9% en +14,3%.
Shell +5,6%, +15,1%, +23,0% en +31,5%. Micron +2,7%, +0,4%, −0,3% en −1,8%.

De winst voor aandeelhouders en de winst per aandeel groeien bij deze acht met:
Ahold Delhaize +0,8% en +15,2%, Shell −11,3% en +16,7%, Alphabet +73,8% en +92,7%,
Netflix +114,6% en +125,1%, Disney +214,8% en +227,3%, ASML +66,5% en +75,7%,
Sligro ≈ +20,0% en ≈ +20,0%, Micron +878,1% en +859,1%.

**Rechtstreeks gemeld.** Netflix meldde over 2021 455,372 miljoen aandelen; na de
splitsing van tien voor één is dat 4.553,72, tegenover 4.343,863 over 2025.

**Waarom ≈ bij Ahold Delhaize, Shell en Sligro?** In de ESEF-bedragen van het begin- en eindjaar
ontbreken het standaardbedrag voor gewone aandeelhouders en een afzonderlijke
vergoeding. Er is geen aanwijzing voor andere eigenvermogensinstrumenten.
Het verloop vermeldt wel geplaatst kapitaal, maar specificeert de soort niet.
Dat bewijst dus niet dat er het hele jaar alleen gewoon kapitaal was.

| Onderneming | Boekjaren | Moederwinst in miljoenen | Geplaatst kapitaal in miljoenen | Verwaterde winst per aandeel |
|---|---|---:|---:|---:|
| Ahold Delhaize (EUR) | 2021 → 2025 | 2.246 → 2.264 | 10 → 9 | 2,17 → 2,50 |
| Shell (USD) | 2021 → 2025 | 20.101 → 17.837 | 641 → 477 | 2,57 → 3,00 |
| Sligro (EUR) | 2021 → 2024 | 20 → 24 | 3 → 3 | 0,45 → 0,54 |

Ahold Delhaize meldt het kapitaal onder `IssuedCapitalMember` bij
`EquityAttributableToOwnersOfParent`, Shell en Sligro als `IssuedCapital`.
De aantallen en veranderingen hierboven veronderstellen bij deze drie dat er
geen vergoeding afgaat. Bij Sligro komt daar de afrondingsmarge bij.

**Afgeleid.** Bij Ahold Delhaize is 2.246 / 2,17 ≈ 1.035,0 en
2.264 / 2,50 ≈ 905,6 miljoen aandelen. De afronding laat 2021 tussen 1.032,4 en
1.037,6 miljoen: een marge van een kwart procent. De jaren ertussen zijn 1.002,4,
966,0 en 933,3 miljoen.
Bij Shell betreft de winst per aandeel voortgezette activiteiten. De verslagen
melden geen resultaat uit beëindigde activiteiten. Bij ASML meldt het verslag
geen winst voor minderheden; de groepswinst van 6.135 en 10.213 miljoen EUR is daar
de winst voor aandeelhouders.

**Alleen een bovengrens.** TotalEnergies meldt in de ESEF-publicatie van 2024
in het verloop van het eigen vermogen van de moeder 272 miljoen USD onder
`tot:DecreaseThroughPaymentsOnPerpetualSubordinatedNotes`. De post is verankerd
aan `ifrs-full:IncreaseDecreaseThroughOtherDistributionsToOwners` en staat apart
van het dividend. Die overige uitkering is een aanwijzing voor andere instrumenten.
Uit het anker en de rekenrelaties blijkt niet wie de uitkering ontving. De kaart
trekt de 272 miljoen daarom niet af en toont hoogstens 2.355,5 miljoen aandelen
(15.758 miljoen USD / 6,69 USD per aandeel). Het [jaarverslag](https://www.sec.gov/Archives/edgar/data/879764/000110465925029751/tot-20241231x20f.htm)
meldt 2.314,6 miljoen. Dat de aftrek vrijwel hetzelfde aantal zou opleveren,
bewijst de bestemming van de uitkering niet.

**Andere teller.** Philip Morris International meldt voor [2021, noot 11](https://www.sec.gov/Archives/edgar/data/1413329/000141332924000013/pm-20231231.htm)
en [2025, noot 9](https://www.sec.gov/Archives/edgar/data/1413329/000162828026005939/pm-20251231.htm)
9.109 en 11.348 miljoen USD moederwinst. Daarvan komt 26 en 32 miljoen toe aan
houders van aandelenbeloningen. Met de gemelde tellers van 9.083 en 11.316 miljoen
groeit de winst voor gewone aandeelhouders met 24,6%. Bij 1.559 en 1.558 miljoen
verwaterde aandelen (+0,1% voor mijn deel) sluit de keten binnen de afronding
aan op 5,83 en 7,26 USD per aandeel (+24,5%). De 10-K's melden beide tellers als
`us-gaap:NetIncomeLossAvailableToCommonStockholdersDiluted`. Dat is het
standaardbedrag dat de regel van 07g als eerste vraagt.

**Vergelijking van beide methoden.** In deze voorbeelden wijkt de verandering
van het aantal hooguit 0,3 procentpunt af:

| Onderneming | Periode | Rechtstreeks | Afgeleid |
|---|---|---:|---:|
| Alphabet | 2022 → 2025 | −7,1% | ≈ −7,0% |
| Netflix | 2021 → 2025 | −4,6% | −4,6% |
| Disney | 2022 → 2026 | −3,7% | −3,8% |
| ASML | 2021 → 2025 | −5,2% | −5,2% |
| Micron | 2022 → 2026 | +1,9% | +2,0% |
| Walmart | 2022 → 2026 | −4,7% | −5,0% |

**Alphabet.** Over [2021](https://www.sec.gov/Archives/edgar/data/1652044/000165204424000022/goog-20231231.htm)
staat het verwaterde aantal alleen per soort vermeld. De kaart gebruikt dus voor
alle jaren de afleiding. Voor A, B en C is de verwaterde winst per aandeel telkens
5,61 USD. De [SEC-winststaat in XBRL](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/R5.htm)
meldt `us-gaap:EarningsPerShareDiluted` zonder uitsplitsing naar soort voor
2024 en 2025 als 8,04 en 10,81 USD. [Noot 12](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)
bevestigt de totalen naast de verschillende bedragen per soort. Zo geeft
76.033 / 5,61 ≈ 13.553,1 en 132.170 / 10,81 ≈ 12.226,6 miljoen aandelen.
De 10-K over 2025 meldt de teller rechtstreeks als
`us-gaap:NetIncomeLossAvailableToCommonStockholdersDiluted`: 132.170 miljoen USD.
Over 2021 ontbreekt dat bedrag zonder uitsplitsing naar soort. Zolang het
tellerbewijs volgens 07g voor 2021 ontbreekt, geldt het voorbehoud dat een vergoeding
op andere instrumenten niet is uitgesloten. Onder die aanname groeide mijn deel
met circa 10,8%. Ter controle daalt het gemelde totaal van
13.159 miljoen in [2022](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000014/goog-20241231.htm)
naar 12.230 miljoen in 2025.

**Sligro: de marge beslist.** Het verslag meldt de winst in hele miljoenen en de winst
per aandeel in centen: 20, 39, 6 en 24 miljoen EUR en 0,45, 0,87, 0,14 en 0,54 EUR.
Het afgeleide aantal ligt daardoor in 2021 tussen 42,9 en 46,1 miljoen, in 2022 tussen
44,0 en 45,7, in 2023 tussen 37,9 en 48,1 en in 2024 tussen 43,1 en 45,8. De marges
van 2021 en 2024 overlappen. Het aantal veranderde tussen −6,4% en +6,9%; mijn deel
per aandeel dus tussen −6% en +7%. De kaart noemt die grenzen en geen richting.

**Tien jaar.** Netflix meldt over 2016 tot en met 2025, op gelijke aandelenbasis,
4.386,5, 4.468,1, 4.512,4, 4.517,6, 4.542,1, 4.553,7, 4.512,9, 4.495,0, 4.392,6 en
4.343,9 miljoen aandelen: −1,0% over tien jaar. De verslagen over 2016 tot en met 2018
melden geen post voor inkoop.

**Inkoop per jaar en de maat.** Ahold Delhaize betaalde 994, 997, 999, 1.000 en 1.008
miljoen EUR. Dat is 44,3%, 39,2%, 53,3%, 56,7% en 44,5% van de winst voor
aandeelhouders van elk jaar, en 4.998 van 10.694 miljoen over de periode: 46,7%.
Micron betaalde 2.432, 425, 300, 0 en 650 miljoen USD: 28,0%, verlies, 38,6%, 0,0% en
0,8%, en 3.807 van 97.140 miljoen over de periode: 3,9%. Het aantal aandelen steeg
daar van 1.122 naar 1.143 miljoen. Bij ASML was de inkoop in 2021 139,5% van de winst.

**Micron: winst uit de winststaat.** De winststaat van Micron meldt 8.687, −5.833,
778, 8.539 en 84.969 miljoen USD. AIMM laat de groepswinst van 2023–2026 in de kaart
over winst en kas nu open, omdat de aansluiting op de kasstroom daar niet is bewezen.
Deze kaart gebruikt het gemelde bedrag uit de winststaat.

**Micron in het verliesjaar.** Volgens het [jaarverslag 2023](https://www.sec.gov/Archives/edgar/data/723125/000072312523000067/a2023q410-kcopyforarsfiling.pdf#page=87)
telden in 2022 naast 1.112 miljoen gewone aandelen 10 miljoen mogelijke aandelen
mee. In 2023 telden alleen de 1.093 miljoen gewone aandelen mee. De +2,7% is dus
deels gevolg van de telling. De vergelijking van 2022 met 2026 blijft geldig.

**Sligro: inkoop open.** 07e laat de inkoop van Sligro open: het verslag meldt geen
afzonderlijke post voor inkoop van eigen aandelen.

Niet beproefd: een onderneming met beëindigde activiteiten in de periode en een
periode waarin de som van de winst nul of negatief is.
De regels daarvoor rusten op de [principes](../../../CLAUDE.md#principes).

## Acceptatietest eigenaar

1. Open Ahold Delhaize op **Verdienkracht**, vijf jaar. Bovenaan staat de keten:
   winst van het bedrijf +0,8%, mijn deel per aandeel +14,3% en als uitkomst winst
   per aandeel +15,2%. De tweede stap eindigt waar de uitkomst eindigt. Mijn deel per
   aandeel loopt per jaar op: +3,3%, +7,1%, +10,9% en +14,3%, bij 1.035 naar 906
   miljoen aandelen. Bij het aantal staat dat het het gemiddelde over het boekjaar is.
   De inkoop is elk jaar 39% tot 57% van de winst, onder de lijn van 100%. De
   kolom voor de hele periode toont 47% en 4.998 miljoen EUR. Onder het beeld staan
   één voorbehoud en één regel over de herkomst. Onder **Herkomst** staat de
   berekening van het aantal uit de bronproef. Bij de aantallen staat `≈` en de
   conclusie vermeldt dat een vergoeding op andere instrumenten niet is uitgesloten.
2. Open ASML en Netflix. Bij ASML staat 410,4 naar 388,9 miljoen aandelen, −5,2%,
   rechtstreeks gemeld, en in 2021 een inkoop van 139,5% van de winst, boven de lijn van 100%. Bij Netflix
   staat 4.553,7 naar 4.343,9 miljoen, −4,6%, met de splitsing onder **Herkomst**.
3. Open Micron. Mijn deel per aandeel daalde met 1,8%: het aantal aandelen steeg met
   1,9%, terwijl het bedrijf 3.807 miljoen USD voor inkoop betaalde, 3,9% van de winst.
   De staaf van −1,8% ligt onder de nullijn en is klein naast de +14,3% van Ahold Delhaize.
   Bij inkoop in 2023 staat "verlies" in plaats van een percentage. Bij 1.093 miljoen aandelen
   is zichtbaar dat mogelijke aandelen door het verlies niet meetellen. De +2,7%
   komt deels door de telling en bewijst geen even grote toename van mijn deel.
4. Open Shell en Sligro. Bij Shell loopt de winst van het bedrijf naar links: −11,3%.
   De stap van mijn deel per aandeel, +31,5%, eindigt waar de uitkomst eindigt: +16,7%.
   Het aantal daalde met circa 24,0% bij 63.720 miljoen USD inkoop. Bij Shell en
   Sligro staan `≈` en hetzelfde voorbehoud als in stap 1. Bij Sligro toont het verloop
   ook de afrondingsmarge per jaar. Mijn deel veranderde onder die aanname tussen
   −6% en +7%. De inkoop is open, met de reden van 07e.
5. Open Netflix en kies tien jaar. Het aantal aandelen daalde van 4.387 naar 4.344
   miljoen: −1,0%. Alle tien de jaren zijn leesbaar. Open daarna Ahold Delhaize op een
   telefoon: het verloop staat als één regel per boekjaar.
6. Open het cijferpakket van Ahold Delhaize. De uitkomsten en het voorbehoud uit stap 1 staan in de tekst.
   De kaart over de groei van omzet tot winst verwijst voor het aantal aandelen naar deze kaart.
7. Controleer bij TotalEnergies voor 2024 dat er "hoogstens 2.355,5 miljoen aandelen"
   staat. Onder **Herkomst** zie ik waarom de 272 miljoen USD niet is afgetrokken.
   De moederwinst voor de inkoop blijft 15.758 miljoen USD. Bij vergelijking met
   2024 blijven de winst, de winst per aandeel en hun groeiverschil zichtbaar
   zonder conclusie over de verandering van mijn deel per aandeel.
8. Open Alphabet over 2021–2025. De keten toont +73,8%, circa +10,8% voor mijn
   deel en +92,7% per aandeel. Zolang het tellerbewijs voor 2021 ontbreekt, staat
   er hetzelfde voorbehoud als in stap 1. Onder **Herkomst** zie ik dat 10,81 USD
   voor alle soorten samen geldt.
