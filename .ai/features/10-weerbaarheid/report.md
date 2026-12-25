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

`PUBLICATIEKEUZE` is 127 en `ANALYSEVERSIE` 34. AIMM werkt opgeslagen aandelen daardoor vanzelf bij, zonder bronvraag.

## Uitkomst van de acceptatieproeven

Doorgerekend met de leveringen in de gedeelde broncache. Bedragen in miljoenen.

| Proef | Uitkomst |
|---|---|
| Ahold Delhaize | 3,7 (2024) en 4,3 (2025); stel 3,2 na −26,1%. Kort hoogstens 13.134 en 12.591, totaal 2025 4.577–27.901, beide jaren onzeker |
| Shell, scherm op vijf jaar | 2020 verlies van 25.530 in beeld; stel "verlies"; kas 2020 onzeker, zie hieronder |
| Micron | 2023 verlies, kas 9.594 voldoende; 2026 937 keer; stel "verlies" |
| Disney 2026 | 6.679 tegenover 7.899–27.678: 0,24–0,85, tekort. Totaal minstens 47.886 |
| Iberdrola 2025 | 3.670 tegenover 12.109–16.857: 0,22–0,30, tekort. De spec noemt 12.248, zie hieronder |
| Air Liquide 2024 | ≈ 18,8 op betaalde rente |
| Ford 2025 | verlies na rente in de bedrijfslasten; 38.487 kas, tekort; 51.752 van de 57.302 leningen bij Ford Credit |
| LVMH | rente open met reden; kas 9.631 tegenover 13.823–32.465, tekort |
| Sligro | 2023 laagste ondergrens, minstens 0,9; stel minstens 0,8 (2019–2023), resultaat 2020 open bij beide genoemd. Kas 2020: 13 tegenover 37–106, 0,12–0,35, tekort |
| Alphabet en ASML 2025 | kas 126.843; ASML 13.322 inclusief 405,9 tegenover 1.682–4.176. Beide voldoende |

## Herstel na de review

| Bevinding | Onjuiste aanname | Waar zij besliste | Herstel |
|---|---|---|---|
| R1-F1 | Zonder resultaat is er geen boekjaar | keuze van verslagen, balansdatum, kas, verplichtingen, kasoordeel en de reden op het scherm | De balans volgt een eigen balansdatum uit alle opgeslagen verslagen. Alleen de rentedekking hangt van het resultaat af |
| R1-F2 | Elke bekende kas- of beleggingspost staat naast de andere | optelling van kas en beleggingen | Een post die volgens de rekenrelaties in een getelde post zit, telt niet nog eens en staat in Herkomst onder "Zit al in dit bedrag" |
| R1-F3 | Staan handelsschulden en derivaten apart, dan is een eigen post zuiver financieel | ondergrens en daarmee elk zeker tekort | Vervangen door het herstel van R2-F1, hieronder |
| R1-F4 | Een negatieve betaalde rente doet er alleen toe in het jaar en bij de rentebron waar AIMM haar gebruikt | keuze voor betaalde rente in alle andere jaren | De controle loopt vooraf over alle jaren van alle verslagen, los van de gekozen rentebron |
| R1-F5 | Het bedrag waarmee AIMM rekent, is het gemelde bedrag | rente, kas en beide verplichtingen in Herkomst, en de status bij Bekijk bedragen | Elke post bewaart het rekenbedrag, de bewerking en de oorspronkelijke feiten apart. "Zoals gerapporteerd" staat alleen bij die feiten |

**R1-F6** vroeg geen wijziging. Herkomst van Shell 2020 toont het verslag over 2021, 31 december 2020 als vergelijkende datum,
de post, 44.572, het publicatiekenmerk en een link naar de publicatie.

Over 22 ondernemingen veranderde door het herstel één uitkomst: Sligro 2020. Bij andere open jaren wijzigde alleen de tekst van de reden.
Disney 2026 toont nu het gemelde −1.906 naast de rente van 1.906. Ford 2025 toont 5.550 en 51.752 als feiten en 57.302 als optelling.

## Herstel van R2-F1 en R2-F2

**Gedeelde aanname.** Wat een eigen begrip van het bedrijf betekent, volgt uit de posten die ernaast staan.
Dezelfde aanname zat achter R1-F3; de voorwaarde met een aparte restpost verplaatste haar alleen.

| Waar zij besliste | Gevolg |
|---|---|
| Een eigen post onder de financiële verplichtingen, naast handelsschulden, derivaten en een restpost | telde geheel als zeker, ook tegen haar eigen rekenrelaties in |
| Een eigen post die aan een schuldbegrip én een ander begrip is verankerd | één van beide koppelingen besliste over het hele bedrag |
| Een eigen last naast de brutorente in een rentesaldo | telde altijd als rente |

**Wat nu beslist.** Alleen bewijs over de post zelf. De posten ernaast tellen nergens meer mee.

- **Verplichtingen.** Een eigen begrip krijgt een soort als al zijn ankers in dezelfde richting één soort zijn en geen anker of eigen
  rekenrelatie een andere soort laat zien. Zegt het verslag zelf niets, dan telt de verankering uit een ander verslag van dezelfde
  onderneming, mits de bedragen op gedeelde datums gelijk zijn. Anders telt de post alleen in hoogstens, of volgt hij zijn uitsplitsing.
- **Rente.** Naast de brutorente telt alleen het standaardbegrip voor leaserente, of een eigen begrip waarvan een ander verslag over
  dezelfde periode hetzelfde bedrag onder dat standaardbegrip op dezelfde plaats in de som zet. Een andere eigen last telt niet mee; Herkomst zegt dat.

| Proef | Eerst | Nu |
|---|---|---|
| Eigen post 100 = 60 handelsschulden + 40 leningen, 30 overig financieel, 80 kas | 100–130, tekort | 40–70, overschot |
| Dezelfde post, maar verankerd aan leningen terwijl de eigen uitsplitsing handelsschulden toont | 100–130, tekort | 40–70, overschot |
| Eigen post 100 zonder uitsplitsing, naast handelsschulden, derivaten en 30 overig | 100–130, tekort | hoogstens 130, onzeker |
| 70 rente en een eigen last van 30 zonder bewijs | 100 rente | 70 rente, bij 95 resultaat 1,36 keer |

**Iberdrola.** Het verslag over 2020 verankert de eigen post voor bankschuld en obligaties aan de standaardbegrippen voor het kortlopende deel van
leningen en van obligaties. Het verslag over 2021 meldt voor eind 2020 hetzelfde bedrag, 7.703. Zo zijn de 11.931 over 2025 bewezen, en met
178 leases is 12.109 zeker. De 139 aan eigenvermogensinstrumenten is alleen aan een gemengd subtotaal of een restpost verankerd en
telt daarom alleen in hoogstens. Het tekort en de afgeronde dekking blijven gelijk. Het totaal wordt nauwer: 56.684–63.257 in plaats van 56.823–70.118.
Beperking: tussen de verslagen over 2021, 2022 en 2023 ontbreekt een gedeelde datum. Dat het begrip daar hetzelfde bleef, steunt op
hetzelfde begrip van dezelfde onderneming, zonder tegenstrijdig bedrag of anker.

**Walmart.** Het eigen leaserentebegrip meldt over de boekjaren tot en met januari 2019 en 2020 dezelfde 371 en 337 als het standaardbegrip in eerdere
verslagen. De rente en de dekking blijven daardoor gelijk.

Over de 22 ondernemingen veranderden alleen de grenzen van Iberdrola 2022–2025, zonder ander kasoordeel.

## Verschillen met de spec

- **Iberdrola 2025.** De spec en acceptatieproef 5 noemen 12.248 als ondergrens, inclusief de 139 uit de toelichting. De XBRL bewijst 12.109.
  Dat volgt het stuurbericht om alleen aantoonbaar financiële bedragen als zeker te tellen.
- **Shell 2020.** De bronproef in de spec rekent met 41.677 handels- en overige schulden uit de SEC-balans. De app gebruikt het ESEF-jaarverslag over 2021,
  met 31 december 2020 als vergelijkend cijfer. Daar meldt `ifrs-full:TradeAndOtherCurrentPayables` 44.572
  (`21380068P1DRHMJ8KU70-2021-12-31-ESEF-GB-0`). De band is daardoor 16.899–61.471 en de dekking 0,52–1,88 in plaats van 0,54–1,88.
  De conclusie blijft onzeker. **Herkomst** noemt het verslag, de post en dat het een vergelijkend cijfer is.
- **Walmart.** De regel telt de afzonderlijke rente op leases bij de brutorente: 2.318 + 481. Dat geeft 10,7 (2026), 7,9 (2020) en stel 8,4.
  De tabel in de spec noemt 11,0, 8,0 en 8,7, met een kleiner bedrag uit de toelichting. De regeltekst is gevolgd.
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
- Opslagcontrole: 36 van 36 leveringen verwerkt. Architectuurcontrole: geen schendingen. Typecontrole: goed. Alle 337 tests slagen.
- `test_weerbaarheid.py` bewaakt: financiering die niet bewezen is, bewijst nooit een tekort of overschot (ook bij een eigen post met en zonder
  uitsplitsing), een belegging binnen een belegging telt eenmaal, een negatief jaar sluit betaalde rente overal uit, en een last naast de rente
  telt alleen met bewijs dat zij leaserente is.
- Browserproef na R2: Herkomst van Iberdrola 2025 op 390 pixels noemt het verslag over 2020 en de standaardbegrippen als bewijs. Geen fouten.
- Herkomst nagerekend na de eerste ronde: bij alle 3.617 posten van de 22 ondernemingen sluit het rekenbedrag op de gemelde feiten.
- Browserproef na de eerste ronde: Sligro, Disney, Ford, Shell en Iberdrola op 1100 pixels, Sligro en Disney ook op 390. Geen fouten in de browser.
- Eerdere browserproef, vóór het herstel, in de eigen testomgeving met 13 ondernemingen, op 1100, 800 (donker) en 390 pixels breed. Bij Shell geeft de keuze voor 5 of 10 jaar
  dezelfde kaart. Het cijferpakket van Ahold Delhaize en de opdracht voor een specialist bevatten de kaart.
- Niet geprobeerd: een echt antwoord van een specialist over deze kaart.

`docs/roadmap.md`, `docs/ontwerp/design.md` en de README zijn bijgewerkt.
