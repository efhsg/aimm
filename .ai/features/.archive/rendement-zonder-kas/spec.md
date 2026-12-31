# Wat verdient het bedrijf zonder de opgepotte kas?

**Status:** accepted · [roadmap](../../../../docs/roadmap.md#wat-komt-hierna) ·
[onderzoek](../../../../docs/onderzoek/rendement-op-extra-kapitaal.md) · kaart volgens [design.md](../../../../docs/ontwerp/design.md) ·
[ontwerp](../../../../docs/ontwerp/rendement-zonder-kas/kaart.html)

## Resultaat

**Leverde het kapitaal dat erbij kwam evenveel op als het kapitaal dat er al was?**

De kaart **Wat verdient het bedrijf op elke 100 USD kapitaal?** van Verdienkracht rekent met alle kas in het kapitaal. Bij
Alphabet stijgt het rendement daardoor licht, terwijl het bedrijf zelf per 100 USD minder ging verdienen. De kaart krijgt één
extra lijn, **Rendement zonder kas**, en alleen waar die vaststaat één conclusie:

| Onderneming | Rendement nu | Zonder kas, nieuw | Kapitaal zonder kas | Bedrijfsresultaat | Conclusie |
|---|---|---|---:|---:|---|
| Alphabet, 2021 → 2025 | 28,2% → 30,2% | 55,9% → 40,9% | +124% | +64% | gedaald |
| Genuine Parts, 2021 → 2025 | 15,2% → 8,8% | hoogstens 17,1% → hoogstens 9,2% | +36% tot +60% | −17% | gedaald |
| Netflix, 2021 → 2025 | 18,3% → 30,5% | 23,2% → 38,7% | +29% | +115% | gestegen |
| Shell, 2021 → 2025 | 7,3% → 9,5% | 8,2% → 10,8% | −6% | +24% | geen extra kapitaal |
| Ahold Delhaize, 2021 → 2025 | 11,2% → 10,6% | 12,4% → 12,4% | +7% | +7% | open: hangt af van het gekozen jaar |

Erwin zag het ontwerp op het canvas en vroeg daarna om deze spec (31 december 2026). Het bestaande rendement, de marge, de omloop
en de verklaring van de verandering houden hun waarden en hun plaats.

## De berekening

**Rendement zonder kas** = bedrijfsresultaat / gemiddeld kapitaal zonder kas × 100%.

- Kapitaal zonder kas is het aangewend kapitaal van de kaart min de kas, op dezelfde balansdatum en in dezelfde valuta. Het
  gemiddelde is dat van begin- en eindstand.
- De kas is die van **Kan het bedrijf een klap aan?**, met dezelfde inhoud en grenzen. De kas aan het begin is die van het vorige boekjaar.
- Is de kas alleen als maximum bekend, dan is het rendement zonder kas *hoogstens* het berekende percentage, en bij een
  verlies *minstens*. Dat geldt ook als maar één van beide standen een maximum is.
- Het jaar blijft open, met de reden, als het rendement zelf open is, een kasstand ontbreekt of niet op de datum of in de valuta
  van de balans staat, of het kapitaal zonder kas niet positief is. Het blijft ook open als de balans alleen de voortgezette
  activiteiten telt: de kas is dan van de hele groep.

**De conclusie** gaat over de laatste vijf boekjaren, ook bij de keuze voor 10 jaar. Nodig zijn minstens vier opeenvolgende
jaren met een rendement zonder kas, tot en met het nieuwste. Een jaarovergang die de kaart voor het rendement beperkt vergelijkbaar
noemt, breekt die reeks af. Vier vergelijkingen moeten hetzelfde zeggen: eerste met laatste jaar, een jaar later beginnen, een
jaar eerder stoppen, en de eerste twee met de laatste twee jaren, elk als totaal resultaat gedeeld door totaal kapitaal.

| Alle vier zeggen | Uitkomst |
|---|---|
| meer kapitaal en een lager rendement | gedaald |
| meer kapitaal en een hoger rendement | gestegen |
| niet meer kapitaal | geen extra kapitaal |
| iets anders, of niet alle vier hetzelfde | open: het hangt af van het gekozen jaar |

Bij een kasmaximum kan de kas per balansdatum onafhankelijk variëren van nul tot het maximum op die datum.
De conclusie staat alleen vast als zij voor elke combinatie geldt. De getoonde groei van het gemiddelde kapitaal
zonder kas loopt van de laagste tot de hoogste mogelijke groei tussen het eerste en laatste jaar. Rekenen gebeurt vóór afronding.

## Wat ik zie

- **De lijn** staat in de bestaande grafiek, op dezelfde as, met een eigen vorm, een eigen naam en de waarde bij elk punt. Zij volgt de
  keuze voor 5 of 10 jaar, stopt bij een open jaar en gaat verder waar het weer bekend is.
- **Gedaald of gestegen** staat vet boven de grafiek, met de twee percentages en hun jaren. Daaronder staan de groei van het
  kapitaal zonder kas en van het bedrijfsresultaat, en dat een ander begin- of eindjaar hetzelfde beeld geeft. Wordt het
  resultaat negatief of was het dat, dan staan er bedragen in plaats van een groeipercentage.
- **Geen extra kapitaal, open of te weinig jaren** is één regel onder de grafiek, met de reden. Er staat dan geen conclusie boven.
- **Let op** bij gedaald: pas toegevoegd kapitaal kan later nog resultaat opleveren.
- De kaart zegt wat *zonder kas* betekent en dat de omloop met kas rekent. Een *hoogstens* staat bij de lijn en in de conclusie, met de reden.
- **Bekijk bedragen** toont per jaar de kas aan begin en eind, het gemiddelde kapitaal zonder kas en het rendement, met Herkomst.
- Cijferpakket, dialoog en de tekst voor een schermlezer bevatten dezelfde lijn, grenzen en conclusie.

De kaart zegt *daalde* of *steeg*, nooit dat de investeringen dat veroorzaakten. Kleur noch tekst noemt een richting goed of slecht.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Kas en balans per boekjaar | Normalisatie, ongewijzigd |
| Rendement zonder kas, grenzen, open jaren, conclusie en woorden | Analyse, model voor ondernemingen |
| Beeld en plaats | Rapportage, zonder eigen berekening of keuze |

Alles volgt uit opgeslagen jaarcijfers, zonder nieuwe bron of opvraag. Banken en verzekeraars houden hun eigen maat en krijgen de lijn niet.

**Bij botsing.** Gaat de extra lijn ten koste van de leesbaarheid van de bestaande waarden, dan wijken de labels en niet de cijfers.
Is een bedrag in deze spec onjuist, dan gaat de berekening voor en meldt de bouwer het verschil.

## Acceptatietest eigenaar

Alles is te bewijzen met de leveringen in de gedeelde broncache.

1. **Alphabet.** Boven de grafiek lees ik dat het rendement zonder kas daalde van 55,9% in 2021 naar 40,9% in 2025, met +124% kapitaal
   en +64% resultaat. Het bestaande rendement blijft 28,2% en 30,2%. Bij 10 jaar blijft de conclusie dezelfde.
2. **Ahold Delhaize, waar het het eerst misgaat.** Er staat geen conclusie boven de grafiek, wel onder de grafiek dat het van het gekozen
   jaar afhangt. Een bouw die alleen het eerste met het laatste jaar vergelijkt, noemt hier een richting.
3. **Genuine Parts.** De lijn en de conclusie zeggen *hoogstens*. Boven de grafiek zie ik een gedaald rendement en
   +36% tot +60% kapitaalgroei van 2021 tot 2025. Bij 10 jaar is de lijn open in 2018–2020, waar de balans alleen
   voortgezette activiteiten telt. Het bestaande rendement staat er in die jaren zoals nu.
4. **Iberdrola.** Er staat geen conclusie, want de jaren 2021–2023 zijn onderling beperkt vergelijkbaar en 2024 is open. Een bouw die
   alleen bekende jaren telt, noemt hier een stijging.
5. **Apple op 375 pixels breed.** De lijn loopt tot 101,4% en alle waarden zijn te lezen.

## Buiten deze stap

- **Tegel, Mijn aandelen, vergelijking en beslissing** houden het rendement met kas. Wie daar van maat wil wisselen, kiest een andere stap.
- **Een percentage rendement op nieuw kapitaal.** Het verspringt met het gekozen jaar; zie het [onderzoek](../../../../docs/onderzoek/rendement-op-extra-kapitaal.md#waarom-geen-percentage).
- **Langlopende beleggingen** blijven in het kapitaal, omdat de kas van AIMM ze niet telt.
- **Kortlopende schuld** gaat van het kapitaal af, zoals nu. Wat een verschuiving van lange naar korte schuld doet, is niet nagerekend.
- **Goodwill, belasting en kapitaalkosten.** Zie het onderzoek.

## Bronproef

Op 30 en 31 december 2026 nagerekend met de code op `main`, op 21 reguliere ondernemingen in de broncache. Percentages zijn zonder kas.

| Uitkomst | Ondernemingen |
|---|---|
| Gedaald | Alphabet, Genuine Parts, Heineken (14,6 → 9,4), UnitedHealth (22,3 → 11,4) |
| Gestegen | Netflix, Walmart 2022–2026 (18,2 → 18,5) |
| Geen extra kapitaal | Shell |
| Open: hangt af van het gekozen jaar | Ahold Delhaize, Apple, ASML, Disney, Ford, Micron, Nike, Philip Morris, TotalEnergies |
| Te weinig aansluitende jaren | Airbus, Iberdrola, LVMH, NextEra, Sligro |

Genuine Parts is de enige met alleen een kasmaximum. De 32 onderzochte combinaties gaven steeds *gedaald*.
Volgens de SEC-balansen van [2021](https://www.sec.gov/Archives/edgar/data/40987/000004098722000013/gpc-20211231.htm)
en [2025](https://www.sec.gov/Archives/edgar/data/40987/000004098726000003/gpc-20251231.htm) lag het gemiddelde kapitaal
zonder kas in duizenden USD in 2021 tussen 6.805.891,5 en 7.658.325 en in 2025 tussen 10.403.995 en 10.882.580.
De laagste groei volgt uit 10.403.995 / 7.658.325 − 1 (+35,85%), de hoogste uit 10.882.580 / 6.805.891,5 − 1 (+59,90%).

Bij de 11 live ondernemingen valt de datum van elke kasstand in de laatste zes jaren samen met die van de balans, behalve waar Sligro over 2020 geen balans heeft.

| Alphabet, miljoenen USD | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Gemiddeld kapitaal | 278.898 | 295.489 | 308.271 | 340.856 | 426.835 |
| Gemiddelde kas | 138.172 | 126.706 | 112.339 | 103.286 | 111.250 |
| Bedrijfsresultaat | 78.714 | 74.842 | 84.293 | 112.390 | 129.039 |
| Rendement zonder kas | 55,9% | 44,3% | 43,0% | 47,3% | 40,9% |
