# Bouwverslag 10 · Weerbaarheid

## Resultaat

Op **Verdienkracht** staat bij een reguliere onderneming onderaan de kaart "Kan het bedrijf een klap aan?".
Zij toont over alle beschikbare jaren tot tien hoeveel keer het resultaat de rente dekt en de kas wat binnen een jaar vervalt,
met het antwoord erboven, de kolom "stel" rechts en de grenzen in beeld. Op een telefoon staat er één regel per jaar.
**Bekijk bedragen** toont per jaar elk bedrag met **Herkomst**: welke posten zeker meetellen, welke alleen in de bovengrens en welke niet.
Het cijferpakket, de opdracht voor een specialist en **Bespreek deze kaart** gebruiken dezelfde uitkomsten.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Welke standaardbegrippen financieel, uitgesloten of kas zijn | groep `ondernemingen.weerbaarheid` in `ifrs.json` en `us-gaap.json` |
| Rente, kas en grenzen per balans | `normalisatie/ondernemingen/rentelast.py`, `verplichtingen.py` en `weerbaarheid.py` |
| Dekking, oordeel, krapste jaar en "stel" | `analyse/weerbaarheid.py` |
| Beeld en tekst | `frontend/app/verdienkracht/weerbaarheid.tsx` |

`PUBLICATIEKEUZE` is 130 en `ANALYSEVERSIE` 35. AIMM werkt opgeslagen aandelen daardoor vanzelf bij, zonder bronvraag.

## Uitkomst van de acceptatieproeven

Doorgerekend met de leveringen in de gedeelde broncache. Bedragen in miljoenen.

| Proef | Uitkomst |
|---|---|
| Ahold Delhaize | 3,7 (2024) en 4,3 (2025); stel 3,2 na −26,1%. Kort hoogstens 13.134 en 12.591, totaal 2025 4.577–27.901, beide jaren onzeker |
| Shell, scherm op vijf jaar | 2020 verlies van 25.530 in beeld; stel "verlies"; kas 2020 onzeker, zie hieronder |
| Micron | 2023 verlies, kas 9.594 voldoende; 2026 937 keer; stel "verlies" |
| Disney 2026 | 6.679 tegenover 7.899–27.678: 0,24–0,85, tekort. Totaal minstens 47.886 |
| Iberdrola 2025 | 3.670 tegenover 178–16.857: 0,22–20,6, onzeker en zonder arcering. Totaal 2.594–70.118 |
| Air Liquide 2024 | ≈ 18,8 op betaalde rente; 2020 en 2021 open |
| Walmart 2026 | rente minstens 2.318, dekking hoogstens 12,9; stel hoogstens 10,1. Laagste bovengrens: 7,9 in 2020 |
| Ford 2025 | verlies na rente in de bedrijfslasten; 38.487 kas, tekort; 51.752 van de 57.302 leningen bij Ford Credit |
| LVMH | rente open met reden; kas 9.631 tegenover 13.823–32.465, tekort |
| Sligro | 2023 laagste ondergrens, minstens 0,9; stel minstens 0,8 (2019–2023), resultaat 2020 open bij beide genoemd. Kas 2020: 13 tegenover 37–106, 0,12–0,35, tekort |
| Alphabet en ASML 2025 | kas 126.843; ASML 13.322 inclusief 405,9 tegenover 1.682–4.176. Beide voldoende |

## Herstel na de review

| Bevinding | Onjuiste aanname | Waar zij besliste | Herstel |
|---|---|---|---|
| R1-F1 | Zonder resultaat is er geen boekjaar | keuze van verslagen, balansdatum, kas, verplichtingen, kasoordeel en de reden op het scherm | De balans volgt een eigen balansdatum uit alle opgeslagen verslagen. Alleen de rentedekking hangt van het resultaat af |
| R1-F2 | Elke bekende kas- of beleggingspost staat naast de andere | optelling van kas en beleggingen | Een post die volgens de rekenrelaties in een getelde post zit, telt niet nog eens en staat in Herkomst onder "Zit al in dit bedrag" |
| R1-F3 | Staan handelsschulden en derivaten apart, dan is een eigen post zuiver financieel | ondergrens en daarmee elk zeker tekort | Vervangen, zie het herstel van eigen begrippen hieronder |
| R1-F4 | Een negatieve betaalde rente doet er alleen toe in het jaar en bij de rentebron waar AIMM haar gebruikt | keuze voor betaalde rente in alle andere jaren | De controle loopt vooraf over alle jaren van alle verslagen, los van de gekozen rentebron |
| R1-F5 | Het bedrag waarmee AIMM rekent, is het gemelde bedrag | rente, kas en beide verplichtingen in Herkomst, en de status bij Bekijk bedragen | Elke post bewaart het rekenbedrag, de bewerking en de oorspronkelijke feiten apart. "Zoals gerapporteerd" staat alleen bij die feiten |

**R1-F6** vroeg geen wijziging. Herkomst van Shell 2020 toont het verslag over 2021, 31 december 2020 als vergelijkende datum,
de post, 44.572, het publicatiekenmerk en een link naar de publicatie.

Over 22 ondernemingen veranderde door het herstel één uitkomst: Sligro 2020. Bij andere open jaren wijzigde alleen de tekst van de reden.
Disney 2026 toont nu het gemelde −1.906 naast de rente van 1.906. Ford 2025 toont 5.550 en 51.752 als feiten en 57.302 als optelling.

## Herstel van eigen begrippen (R1-F3, R2 en R3)

**Gedeelde aanname.** De betekenis van een eigen begrip van het bedrijf is af te leiden uit iets anders dan de gebruikte publicatie over
dat begrip zelf zegt: eerst uit de posten ernaast, daarna uit gelijke bedragen in een ander verslag of een andere post.

| Waar zij besliste | Gevolg |
|---|---|
| Soort van een eigen balanspost | Iberdrola 2025: 11.931 zeker en 6.861 uitgesloten op grond van het verslag over 2020 |
| Eigen post naast de brutorente | een verlies op aflossing, of rentebaten met toevallig hetzelfde bedrag, telde als rente |
| Eigen post voor betaalde leaserente | Air Liquide 2020 en 2021 kregen een dekking op bewijs uit het verslag over 2023 |

**Wat nu beslist.** Alleen de gebruikte publicatie. De overdracht tussen verslagen is op alle drie plaatsen verwijderd.

- **Verplichtingen.** De soort staat vast als alle bredere standaardankers van één soort zijn en geen standaardpost in de eigen
  rekenrelaties van een andere of onbekende soort is. Anders volgt de post zijn uitsplitsing, of telt hij alleen in hoogstens. Herkomst noemt dan het anker.
- **Rente.** Naast de brutorente telt alleen het standaardbegrip voor leaserente, als het in dezelfde som dezelfde kant op werkt. Een eigen last
  in het rentesaldo telt niet mee, maar kan wel rente zijn: de rente is dan minstens en de dekking hoogstens. Een eigen bate doet niets.
- **Betaalde rente.** De leaserente telt alleen als het verslag haar zelf aan de leasebetaling verankert.

| Proef | Uitkomst |
|---|---|
| Eigen post 100 = 60 handelsschulden + 40 leningen, 30 overig financieel, 80 kas | 40–70, overschot |
| Eigen post 100 zonder uitsplitsing, naast handelsschulden, derivaten en 30 overig, 80 kas | hoogstens 130, onzeker |
| 70 rente, eigen last 30, 95 resultaat | rente minstens 70, dekking hoogstens 1,36 |
| 70 rente, 5 leaserente, eigen bate 5, 77 resultaat | rente 75, dekking 1,03 |

De verbreding van een lening naar een gemengde post kan niet meer doorwerken: een ander verslag wordt niet meer geraadpleegd.

**Gevolg bij Iberdrola.** Het verslag over 2025 verankert de 11.931 en de 139 alleen aan het gemengde `CurrentFinancialLiabilities`, zonder eigen
uitsplitsing. Zeker blijft de 178 aan leases. Met 11.931, 4.609 en 139 erbij is hoogstens 16.857. De 6.861 aan door derden gefinancierde installaties
is alleen aan `NoncurrentLiabilities` verankerd. Zij is dus niet uitgesloten en telt in de bovengrens van het totaal.
Ook 2022–2024 worden onzeker. 2019 en 2020 blijven een tekort: het gebruikte verslag verankert de post daar zelf aan leningen en obligaties.
De toelichting laat over 2025 wel een tekort zien, maar die tekst is geen XBRL-bewijs.

**Gevolg bij Walmart.** Vanaf boekjaar 2021 staat de rente op leases onder een eigen begrip, zonder bewijs in het verslag dat het leaserente is.
De 481 over 2026 telt daarom niet mee. De rente is minstens 2.318 in plaats van 2.799, de dekking hoogstens 12,9 in plaats van 10,7 en stel hoogstens 10,1
in plaats van 8,4. Tot en met 2020 gebruikt AIMM verslagen met het standaardbegrip; die jaren blijven vast.
Het krapste jaar heet nu "laagste bovengrens", omdat de latere jaren lager kunnen liggen dan hun grens.

**Gevolg bij Air Liquide.** 2020 en 2021 zijn open. De laagste schatting is nu ≈ 15,9 in 2022 in plaats van ≈ 12,5 in 2020.

Bij de andere 19 van de 22 ondernemingen bleven in dat herstel alle bedragen, grenzen en oordelen gelijk.

## Herstel van R4

**Aanname.** Een deel dat in een post zit, bewijst wat de hele post is.

| Waar zij besliste | Gevolg |
|---|---|
| Een smaller anker bepaalde de soort van een eigen post | een subtotaal met 40 leningen en 60 overige financiële verplichtingen was geheel zeker (R4-F1) |
| Een zeker deel van de post waarnaar een lease verwijst | 5 opgelopen rente gold als bewijs dat de lease al meetelde (R4-F2) |
| Opgelopen rente of een deposito naast leningen die leases uitsluiten | de leases heetten "in de leningen", hoewel geen post ze kan bevatten |

**Wat nu beslist.** Een smaller anker telt niet meer als bewijs voor de hele post; Herkomst noemt het wel als onderdeel. Een lease telt alleen
als al meegenomen wanneer de post waarnaar het verslag verwijst geheel zeker is, of een zekere post leases kan bevatten. Opgelopen rente en
deposito's kunnen dat niet.

| Proef | Eerst | Nu |
|---|---|---|
| Eigen post van 40 leningen en 60 overig financieel, smaller anker leningen, 80 kas | 100, tekort | 40–100, onzeker |
| Dezelfde post met een breder anker leningen | 100, tekort | 40–100, onzeker: de uitsplitsing beslist |
| 60 leningen, 100 overig met daarin 5 rente en een verwezen lease van 30, 80 kas | 65–160, onzeker | 95–160, tekort |

Over de 22 ondernemingen veranderden twee uitkomsten, zonder ander oordeel:

- **Airbus, alle jaren.** De eigen financieringsposten hebben alleen een gemengd subtotaal als breder anker. Leningen en leases zijn smallere ankers.
  De ondergrens vervalt; de bovengrens blijft. Kort 2025 is hoogstens 10.409 in plaats van 5.186–10.409. De kas van 14.128 volstaat nog steeds, minstens 1,36 keer.
- **Alphabet 2023.** De financiële lease van 283 telt nu mee naast de operationele lease in dezelfde post: 3.074–42.771 in plaats van 2.791–42.771. Overschot blijft.

## Herstel van R5

**Aanname.** Elk onderdeel van een post telt daar bij op. Een rekenrelatie kan een onderdeel ook aftrekken.

| Waar zij besliste | Gevolg |
|---|---|
| Een post zonder bewezen soort uiteenleggen in zijn onderdelen | 100 leningen min 40 verrekenbare activa werd 100–140 in plaats van 60 (R5-F1) |
| Bepalen of een lease al in een getelde post zit | een lease die van een schuldpost is afgetrokken, gold als meegeteld |
| Bepalen of een belegging in de kas of in een andere belegging zit | een afgetrokken belegging gold als onderdeel |

**Wat nu beslist.** Trekt een post zonder bewezen soort iets af, dan telt alleen zijn saldo, en alleen in hoogstens. Welk onderdeel de aftrek verkleint,
laat de balans niet zien. Bevat zo'n post eigen vermogen, dan blijft de balans open. Wat een som aftrekt, geldt nergens meer als onderdeel ervan.

| Proef | Eerst | Nu |
|---|---|---|
| Eigen post 60 = 100 leningen − 40 activa, 80 kas, breder anker gemengd subtotaal of leningen | 100–140, tekort | hoogstens 60, overschot |
| 60 leningen waar een lease van 30 van is afgetrokken, die volgens het verslag in 100 overig zit | 60–160 | 90–160 |

De plek bij kas en beleggingen volgt dezelfde regel, maar is niet apart nagespeeld.
Over 182 boekjaren van de 22 ondernemingen veranderde geen enkele uitkomst. Aftrekposten staan daar vrijwel alleen in het eigen vermogen, zoals ingekochte
aandelen. Alleen Netflix heeft er één onder de verplichtingen, zonder gevolg voor de kaart. Het scherm is niet gewijzigd en niet opnieuw in de browser bekeken.

## Verschillen met de spec

De spec volgt nu de cache-uitkomsten voor Iberdrola, Walmart en Air Liquide. De toelichting van Iberdrola staat er nog als aparte bronproef.

- **Shell 2020.** De bronproef in de spec rekent met 41.677 handels- en overige schulden uit de SEC-balans. De app gebruikt het ESEF-jaarverslag over 2021,
  met 31 december 2020 als vergelijkend cijfer. Daar meldt `ifrs-full:TradeAndOtherCurrentPayables` 44.572
  (`21380068P1DRHMJ8KU70-2021-12-31-ESEF-GB-0`). De band is daardoor 16.899–61.471 en de dekking 0,52–1,88 in plaats van 0,54–1,88.
  De conclusie blijft onzeker. **Herkomst** noemt het verslag, de post en dat het een vergelijkend cijfer is.
- **ASML 2024.** De ESEF-verslagen over 2024 en 2025 melden 9.937,1 resultaat en 162,6 financieringslasten: minstens 61,1. De spec noemt 61,3.
  2024 blijft de laagste ondergrens.
- **Nauwere grenzen door XBRL-uitsplitsing.** Ford 2025: 59.322–106.666 in plaats van hoogstens 114.890. De rente van 1.453 is apart bewezen
  en uitgesloten delen zijn afgezonderd. Micron 2023: hoogstens 2.606 in plaats van 4.765. De conclusies zijn gelijk.

## Wat open blijft

- **Rentedekking.** TotalEnergies (2021–2025), Apple (2024–2026) en Nike melden geen bruikbare brutorente. LVMH heeft geen bedrijfsresultaat.
- **Sligro 2020.** De ESEF-verslagen over 2021 en 2022 melden als vergelijkend cijfer een bedrijfsresultaat van −76. De bestaande winstreeks neemt
  dat jaar niet op; de oorzaak is niet onderzocht. Het resultaat blijft daarom open, zoals de opdracht vraagt.
- **Kas.** Genuine Parts meldt vanaf 2019 alleen een totaal inclusief geblokkeerde kas.
- **Balans.** Shell 2019 en ASML 2019 hebben geen opgeslagen verslag met die balans. Bij Iberdrola 2021 ontbreken bruikbare rekenrelaties.
  Bij Ford is 2016–2018 kort niet uitgesplitst en sluit het totaal van 2019 niet.
- **NextEra** heeft in de cache geen verslagen; daar is de hele kaart open.

## Bewijs

- 22 ondernemingen genormaliseerd en geanalyseerd uit de broncache, over alle jaren.
- Opslagcontrole: 36 van 36 leveringen verwerkt. Architectuurcontrole: geen schendingen. Typecontrole: goed. Alle 343 tests slagen.
- `test_weerbaarheid.py` bewaakt: financiering die niet bewezen is, bewijst nooit een tekort of overschot (ook bij een eigen post met en zonder
  uitsplitsing, en met een breder of smaller anker), een saldo telt nooit voor meer dan zijn uitkomst, opgelopen rente bewijst niet dat een lease al telt, een belegging binnen een belegging telt eenmaal, een negatief jaar sluit betaalde rente overal uit, en naast de brutorente
  telt alleen bewezen leaserente.
- Browserproef na R4: Airbus 2025 en Alphabet 2023 op 390 pixels, met Herkomst. Geen fouten.
- Browserproef na R3: Iberdrola en Air Liquide op 390 pixels en Walmart op 1100, met Herkomst. Geen fouten.
- Herkomst nagerekend na de eerste ronde: bij alle 3.617 posten van de 22 ondernemingen sluit het rekenbedrag op de gemelde feiten.
- Browserproef na de eerste ronde: Sligro, Disney, Ford, Shell en Iberdrola op 1100 pixels, Sligro en Disney ook op 390. Geen fouten in de browser.
- Eerdere browserproef, vóór het herstel, in de eigen testomgeving met 13 ondernemingen, op 1100, 800 (donker) en 390 pixels breed. Bij Shell geeft de keuze voor 5 of 10 jaar
  dezelfde kaart. Het cijferpakket van Ahold Delhaize en de opdracht voor een specialist bevatten de kaart.
- Niet geprobeerd: een echt antwoord van een specialist over deze kaart.

`docs/roadmap.md`, `docs/ontwerp/design.md` en de README zijn bijgewerkt.
