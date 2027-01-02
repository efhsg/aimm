# Tot welk rendement kan het bedrijf de nodige groei uit zijn winst betalen?

**Status:** accepted · [roadmap](../../../docs/roadmap.md) · ontwerp op het
[canvas](https://claude.ai/artifact/EVNv5rkZNqNB1fMnyjv7GT) (de schermen met "Gekozen") en als [vast
blad](../../../docs/ontwerp/winst-over-in-een-blik/kaart.html) · opmaak volgens
[design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik lees tot welk rendement het bedrijf de nodige groei uit zijn winst kan betalen, of de inkoop van eigen aandelen dat
in de weg zit, en of het op één goed jaar rust.**

De kaart **Bleef er winst over voor die groei?** op Prijs vergelijkt nu bedragen in miljoenen, voor één rendement en één
kasbedrag tegelijk. De belegger moet zelf wisselen om te ontdekken of zijn keuze iets uitmaakt. Waardoor het bedrijf te
weinig overhoudt, ziet hij niet.

Straks vervalt die kaart. In de kaart erboven, **Welke groei vraagt de koers?**, komt een blok dat groei met groei
vergelijkt, in procenten per jaar. Alle vier de rendementen en beide kasbedragen staan er tegelijk, zonder knoppen.

| Slotkoersen van 31 december 2026 | Mogelijk uit de winst | Zonder het beste jaar | Zonder inkoop | Tot welk rendement? |
|---|---:|---:|---:|---|
| Shell | 1,0% | −0,4% | 5,9% | Tot en met 9% op de gemiddelde kas. Op de kas van 2025 nog geen 7%. |
| Disney | 1,4% | 0,7% | 3,3% | Nog geen 7%. |
| Micron | 14,5% | 1,4% | 15,1% | Dat staat niet vast. |
| Sligro | hoogstens 1,3% | staat niet vast | inkoop onbekend | Nog geen 7%. |

**De bestaande bedragen en grenzen veranderen niet:** winst, dividend, inkoop, wat per jaar en gemiddeld overbleef, het
kapitaal zonder kas en de vereiste groei. Ook het oordeel over het gemiddelde blijft per rendement en kasbedrag gelijk.
Is het kapitaal zonder kas niet aantoonbaar positief, dan blijft dat oordeel zichtbaar. In plaats van de balk en de
drie percentages uit de winst staat er waarom die percentages ontbreken.

## De regel

> mogelijk uit de winst = gemiddeld overgebleven na dividend en inkoop ÷ kapitaal zonder kas
>
> zonder inkoop = hetzelfde, met de gemiddelde inkoop erbij opgeteld
>
> zonder het beste jaar = het gemiddelde van de andere jaren ÷ hetzelfde kapitaal

Alle drie gaan uit van de jaren van het bestaande gemiddelde. Zij hangen niet af van het rendement of het kasbedrag.
Voor elk percentage bepaalt Analyse welke grenzen volgen uit alle mogelijke combinaties van bedrag en positief
kapitaal zonder kas. De kaart toont wat vaststaat, ook beide grenzen als het percentage tussen twee grenzen ligt.

**Het beste jaar** is het jaar waarin het meeste overbleef. Het staat er alleen als vaststaat welk jaar dat is, er minstens
drie jaren meetellen en het gemiddelde niet zeker negatief is. Het verandert het antwoord niet.

**Het oordeel per punt.** Er zijn acht punten: vier rendementen op twee kasbedragen. Voor elk geldt het bestaande oordeel
genoeg, te weinig of open. Voor "zonder inkoop" geldt dezelfde vergelijking, met hetzelfde kapitaal en dezelfde grenzen.

**Het antwoord** noemt per kasbedrag het hoogste rendement waarvoor het genoeg is. De nodige groei stijgt met het rendement.
Bij positief kapitaal loopt het oordeel daarom van genoeg via open naar te weinig.

| Oordeel bij 7, 8, 9 en 10% | Het antwoord voor dat kasbedrag |
|---|---|
| alle genoeg | minstens 10% |
| de eerste genoeg, de rest te weinig | tot en met het laatste rendement dat genoeg is |
| de eerste genoeg, daarna open, eventueel gevolgd door te weinig | zeker tot en met het laatste rendement dat genoeg is, en zo nodig vanaf welk rendement het zeker te weinig is |
| geen genoeg, de eerste open, de rest te weinig | tot waar het onzeker is, en dat hoger niet haalbaar is |
| alle te weinig | nog geen 7% |
| alle open | staat niet vast |

Het kasbedrag met het hoogste zekere rendement komt eerst. Bij gelijke stand of als geen van beide een zeker rendement
heeft, komt het hoogste nog open rendement eerst. Is het antwoord voor beide gelijk, dan staat het er één keer, zonder
kasbedrag. Voor elk kasbedrag waarvoor de vereiste groei ontbreekt, is het antwoord "Open", met de reden.
Bij niet-positief kapitaal kan de toets al uitsluitsel geven waar de nodige groei zeker nul of lager is.
Volgt op "te weinig" nog "open", vermeld dan tot welk rendement het te weinig is en dat het daarboven open blijft.

**Eén zin eronder** verklaart het antwoord. De eerste die past:

1. de inkoop is in een of meer jaren onbekend: het antwoord geldt nog vóór die inkoop. Er is dan geen "zonder inkoop" en
   geen beste jaar;
2. alles is open: wat onbekend is en, als dat te bepalen is, of de winst de groei dekt die minstens nodig is;
3. er was inkoop, en zonder inkoop is niets open: het antwoord zonder de inkoop van eigen aandelen;
4. in elk ander geval staat er geen zin.

## Wat ik zie

De belegger wil weten welk rendement het bedrijf uit zijn eigen winst kan waarmaken, en of de inkoop van eigen aandelen
in de weg zit. De kop noemt dat rendement en de grafiek laat zien waarom. Wat daar niet aan
bijdraagt, staat achter een klik.

Waar canvas en spec verschillen, geldt de spec.

- **Plaats:** onder de tabel met de vereiste groei en de eigen groei. Wat nu al op de kaart staat, blijft staan. De
  waardering volgt direct na deze kaart.
- **Vraag boven het antwoord:** "Tot welk rendement voor jou kan het bedrijf de nodige groei uit zijn winst betalen?" De
  regels van de grafiek zetten daaronder de groei die nodig is tegenover de groei die mogelijk is uit de winst.
- **Grafiek:** drie regels op één schaal, met de groei per jaar in procenten bovenaan en een duidelijke nullijn. De eerste
  twee tonen de groei die nodig is op de kas van het laatste jaar en op de gemiddelde kas, elk met vier tekens boven hun
  rendement. De derde is een balk: donker wat in het bedrijf bleef, gearceerd wat naar inkoop ging, met beide percentages.
  Een licht vlak trekt wat mogelijk is door achter de twee regels met
  wat nodig is. Streeplijnen markeren beide percentages.
- **Het oordeel zit in het teken:** genoeg, te weinig of niet vast. Elk heeft een eigen vorm, zodat het ook zonder kleur
  leesbaar is. Het volgt het oordeel uit de analyse en niet de plek in de grafiek. De legenda noemt het vlak en alleen
  de tekens die voorkomen.
- **Het beste jaar** staat als merkteken in de balk, met het percentage als dat jaar niet meetelt.
- **Grenzen:** staat de nodige groei alleen als ondergrens vast, dan zegt de regel dat er meer nodig kan zijn. Een
  bovengrens van de balk heeft een licht vak met gestreepte rand en het woord "hoogstens".
- **Lastige maten:** bleef er gemiddeld niets over, dan begint de arcering bij nul en staat het negatieve percentage er,
  met de oorzaak: verlies, of meer uitgekeerd dan verdiend. Is de balk veel langer dan de rest, dan is hij zichtbaar
  afgebroken. Het percentage blijft juist. Getallen en namen overlappen elkaar niet.
- **Zonder vereiste groei** vervallen alleen de tekens voor het betreffende kasbedrag en staat de reden erbij.
  De balk blijft staan als het kapitaal positief is.
- **Onder de grafiek:** alleen de legenda en de aanname dat 1% groei ook 1% meer kapitaal vraagt.
- **Afronding:** één decimaal. De tabel erboven toont al `≈` en het voorbehoud van de vereiste groei; het blok herhaalt dat
  op de kaart niet.
- **Bekijk per jaar en hoe het is berekend**, ingeklapt: winst, dividend, inkoop en wat overbleef per jaar, met het
  gemiddelde; de delingen met twee decimalen, ook die zonder het beste jaar; dat minder inkoop niet gratis is, omdat
  aandeelhouders dan nu minder krijgen; of het bedrijf gemiddeld verlies leed of meer uitkeerde dan het verdiende; en
  elke zin die nu onder de vervallen kaart staat en nog klopt. Daaronder valt dat een tekort uit kas of met leningen kan
  zijn betaald. Bij negatieve vereiste groei legt de kaart uit dat die groei geen extra kapitaal vraagt en voor de
  toets als nul telt. Een tekort is dan nog steeds te weinig.
- **Telefoon:** dezelfde inhoud onder elkaar, zonder zijwaarts schuiven.
- **Gesprek en cijferpakket:** de cijfers van het blok horen bij **Vereiste groei**: de percentages, het antwoord, het
  oordeel per teken, de bedragen per jaar en elk voorbehoud. Daar staat ook bij dat een antwoord op een schatting rust.
  **Winst over voor de groei** is niet meer te kiezen. Een ouder gesprek met die kaart blijft te openen en te lezen.
- De kaart geeft geen oordeel over de prijs en geen advies. Banken en verzekeraars krijgen het blok niet.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Wat overbleef, de grenzen, de drie percentages en het oordeel per punt | Analyse, [winstover.py](../../../backend/aimm/analyse/winstover.py) |
| Het antwoord en de zin eronder | Analyse, [winstoverkaart.py](../../../backend/aimm/analyse/winstoverkaart.py) |
| De uitleg van de maatstaf | [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md#winst-over-voor-de-vereiste-groei); de bouwer vult het aan |
| Schaal, tekens, balk en afronding | Rapportage, [vereistegroei.tsx](../../../frontend/app/vereistegroei.tsx), zonder bedragen te vergelijken om een antwoord te kiezen |

Wat na deze stap niemand meer toont, verdwijnt ook uit de analyse: het bedrag dat de groei vraagt, het verschil, het
oordeel per boekjaar en de telling. De opgeslagen prijsuitkomsten worden volgens de bestaande werkwijze opnieuw berekend.
De bouwer werkt [design.md](../../../docs/ontwerp/design.md#de-kaart-welke-groei-vraagt-de-koers) en de verwijzingen naar
de vervallen kaart bij.

**Bij botsing:**

- *Het antwoord* rekent met onafgeronde waarden en gaat voor de afgeronde percentages. Bij Genuine Parts staat 2,7%
  naast 2,7%, en toch is het te weinig: hoogstens 2,69 tegen 2,70.
- *Een grens* gaat voor een mooi antwoord. Bij Microsoft is 9,6% mogelijk en minstens 5,0 tot 8,0% nodig. Dat laatste kan
  meer zijn, dus het antwoord is "Dat staat niet vast." en nooit "minstens 10%".
- *Er verandert niets aan de bedragen* gaat niet over het beeld: bedragen per jaar staan voortaan achter een klik.
- *Oude gesprekken* gaan voor opruimen: wat nodig is om ze te lezen, blijft.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache en de slotkoersen van 31 december 2026. De bouwer vergelijkt
eenmaal de oude en nieuwe uitkomsten van alle aandelen; de acceptatie gebruikt dat bewijs voor dezelfde versie.

1. **Shell** (47,06 EUR): "Tot en met 9% op de gemiddelde kas. Op de kas van 2025 nog geen 7%." Zonder de inkoop is het
   minstens 10%. De balk toont 1,0% en 5,9%, en −0,4% zonder 2022. De kaart **Bleef er winst over voor die groei?** is
   weg.
2. **Shell, uitgeklapt:** 2025 heeft winst 17.837, dividend 8.472, inkoop 13.879 en uitkomst −4.514 miljoen USD. Het
   gemiddelde is 2.557,8 en de delingen geven 0,99% en 5,94%.
3. **Disney** (133,12 USD): "Nog geen 7%.", met 1,4% en 3,3%. Zonder de inkoop is het genoeg tot en met 8% op de kas
   van 2026 en tot en met 7% op de gemiddelde kas.
4. **Hier gaat het het eerst mis: grenzen.**
   - Genuine Parts (116,59 USD): op de gemiddelde kas is 7% onzeker en hoger niet haalbaar. Op de kas van 2025 nog geen
     7%. Zonder inkoop is het hoogstens 4,5%, zonder de belofte dat dat genoeg is.
   - Micron (680,03 USD): "Dat staat niet vast." De winst dekt wel de groei die minstens nodig is. Zonder 2026, het
     beste jaar, zakt 14,5% naar 1,4%.
   - Sligro (9,41 EUR): "Nog geen 7%.", nog vóór de inkoop van eigen aandelen. Er staat geen percentage "zonder
     inkoop", geen beste jaar, en de onbekende inkoop is geen nul.
5. **Zonder vereiste groei:** Marvell toont "Open" met de reden, en −4,6% zonder tekens.
   Bij Adyen ontbreekt ook positief kapitaal zonder kas. De kaart vermeldt waarom er geen balk of percentages uit
   de winst zijn.
   In een rekenvoorbeeld met kapitaal nul, gemiddeld een tekort en vereiste groei van precies 0% bij 7% rendement
   en positieve groei daarboven blijft zonder balk zichtbaar dat het bij 7% te weinig is en daarboven open blijft.
6. Op 375 pixels breed zijn bij Shell en Genuine Parts het antwoord, de tekens, de balk en alle percentages te lezen zonder
   overlap of zijwaarts schuiven.
7. **Een gesprek** dat vóór deze stap met **Winst over voor de groei** is gevoerd, opent nog met zijn cijfers.
8. **Navertellen.** Erwin laat iemand die de kaart niet kent Shell zien. Die vertelt na voor welk rendement de winst
   genoeg is en wat de inkoop daarmee te maken heeft. Dit doet hij na de oplevering; de Loop wacht er niet op.

De bestaande test van de grenzen bewaakt na aanpassing dat een ondergrens van de nodige groei nooit "genoeg"
bewijst en een onbekende inkoop nooit als nul telt.

## Buiten deze stap

- **Of 1% groei werkelijk 1% kapitaal vraagt.** De jaarcijfers meten dat niet. Het blok noemt het als aanname.
- **Of zulke groei blijvend is.** De toets aan de rente staat al op de kaart, bij de vereiste groei.
- **Een ander gemiddelde.** Het beste jaar weglaten toont alleen waarop het antwoord rust. Eén slecht jaar, zoals het
  dividend van D'Ieteren in 2024, staat bij de bedragen per jaar.
- **Minder open antwoorden.** Bij Microsoft, NVIDIA, Alphabet en Micron staat de kas alleen als bovengrens vast. Dat
  hoort bij normalisatie.
- **Een eigen rendementseis, tien jaar of een kolom in Mijn aandelen.**

## Bronproef

Op 2 januari 2027 is de regel doorgerekend op de opgeslagen uitkomsten van alle negentien aandelen met deze kaart, met de
koersen van 31 december 2026 (Samsung 30 december). De oordelen zijn per punt gelijk aan de bestaande: `+` genoeg,
`−` te weinig, `?` open, telkens bij 7, 8, 9 en 10%.

| | Mogelijk uit de winst | Zonder beste jaar | Zonder inkoop | Kas laatste jaar | Gemiddelde kas | Antwoord |
|---|---:|---:|---:|:---:|:---:|---|
| Ahold Delhaize | 0,49% | 0,12% (2022) | 3,98% | `++−−` | `−−−−` | Tot en met 8% op de kas van 2025. Op de gemiddelde kas nog geen 7%. |
| Shell | 0,99% | −0,36% (2022) | 5,94% | `−−−−` | `+++−` | Tot en met 9% op de gemiddelde kas. Op de kas van 2025 nog geen 7%. |
| TotalEnergies | 1,26% | 0,71% (2021) | 5,25% | `+−−−` | `++++` | Minstens 10% op de gemiddelde kas. Tot en met 7% op de kas van 2025. |
| ASML | 8,17% | 2,64% (2024) | 31,35% | `++++` | `???−` | Minstens 10% op de kas van 2025. Op de gemiddelde kas is tot en met 9% onzeker en hoger niet haalbaar. |
| Disney | 1,40% | 0,67% (2025) | 3,28% | `−−−−` | `−−−−` | Nog geen 7%. |
| Nike | −5,29% | n.v.t. | 14,75% | `−−−−` | `−−−−` | Nog geen 7%. |
| Sligro | hoogstens 1,31% | open | open | `−−−−` | `−−−−` | Nog geen 7%. |
| Zscaler | hoogstens −10,55% | n.v.t. | open | `−−−−` | `−−−−` | Nog geen 7%. |
| Genuine Parts | hoogstens 2,69% | open | hoogstens 4,53% | `−−−−` | `?−−−` | Op de gemiddelde kas is 7% onzeker en hoger niet haalbaar. Op de kas van 2025 nog geen 7%. |
| Netflix | hoogstens 7,13% | open | hoogstens 19,52% | `????` | `???−` | Op de kas van 2025 staat het niet vast. Op de gemiddelde kas is tot en met 9% onzeker en hoger niet haalbaar. |
| Micron | 14,52% | 1,40% (2026) | 15,13% | `????` | `????` | Dat staat niet vast. |
| Microsoft | 9,58% | 7,83% (2026) | 13,99% | `????` | `????` | Dat staat niet vast. |
| NVIDIA | 17,13% | 9,37% (2026) | 28,51% | `????` | `????` | Dat staat niet vast. |
| Alphabet | hoogstens 8,92% | hoogstens 5,24% (2025) | hoogstens 24,18% | `????` | `????` | Dat staat niet vast. |

- **Zonder vereiste groei:** Samsung (hoogstens 10,54%), Sandisk (hoogstens 5,04%), Marvell (−4,60%) en D'Ieteren (hoogstens
  −14,53%) houden de balk of het negatieve percentage. Adyen heeft geen positief kapitaal zonder kas en dus geen percentage.
- **Waar de voor de hand liggende bouw faalt.** Wie alleen de getoonde percentages vergelijkt, zegt bij Microsoft,
  NVIDIA en Micron "minstens 10%" en belooft bij Genuine Parts en Netflix dat minder inkoop genoeg is. Bij Shell, Disney
  en Nike merkt hij niets.
- **Geen enkel aandeel** krijgt nu "zeker tot en met", of "minstens 10%" op beide kasbedragen. Die antwoorden volgen uit de
  regel en zijn niet op een echt aandeel beproefd.
- **Het ontwerp** toont Shell (ook op de telefoon), Disney, Nike, Sligro, ASML, Genuine Parts, Microsoft en Micron. Een
  aandeel zonder vereiste groei is niet getekend.
- **Navertelproef.** Vier keer heeft een AI-lezer zonder voorkennis de schermen van Shell en Micron naverteld, de laatste
  keer ook Nike. Alle vier haalden eruit dat de inkoop het verschil maakt en dat Micron op 2026 rust. Hun misverstanden over
  "de koers vraagt", "dragen", "niets over" en losse rendementen zijn verwerkt. Steeds bleef "kas" lezen als geld op de bank;
  dat woord komt uit de bestaande kaart en blijft hier. De laatste woordkeus is niet opnieuw beproefd, en een mens heeft het
  ontwerp nog niet naverteld.
