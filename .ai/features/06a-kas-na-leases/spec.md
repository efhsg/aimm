# Stap 06a — Kas na leases en rente als hoofdmaat

**Status:** concept

## Resultaat

**Hoeveel van de groepswinst blijft over als kas, nadat het bedrijf zijn investeringen, huur en rente heeft betaald?**

Bij een reguliere onderneming beoordeel ik in **Verdienkracht** de kas op één maat:

**kas na leases en rente** = operationele kasstroom − bruto investeringen
− leasebetalingen − betaalde rente + ontvangen rente + ontvangen dividend.

Leases, rente en dividend tellen alleen mee voor zover zij nog buiten de operationele
kasstroom staan. Zo meet dezelfde maat hetzelfde, waar een bedrijf ze ook boekt.
Bij Ahold Delhaize staat nu groot 178,6% van de winst. Volgens deze maat is het 92,9%.

1. **Tegels.** *Kas na leases en rente / groepswinst* over de periode en
   *Kas na leases en rente* van het nieuwste jaar vervangen de twee tegels over
   vrije kasstroom. De opbouw van de tegels blijft gelijk.
2. **Waterval.** Na de vrije kasstroom volgen de leasebetalingen en het **saldo van
   rente en dividend**. De eindstand valt het meest op.
3. **Kas en groepswinst per jaar.** De donkere staaf toont kas na leases en rente.
4. **Som over de periode.** De balk verdeelt de operationele kasstroom in investeringen,
   leasebetalingen, het saldo van rente en dividend en wat overblijft.

**Ik lees alleen een conclusie die standhoudt.** AIMM kan niet elke post vinden of indelen:

- **Een betaling ontbreekt.** Alle bekende posten tellen mee. Het getal heet dan
  **hooguit**, met de betaling die ontbreekt. Onder 100% houdt "minder kas dan winst"
  stand. Vanaf 100% blijft de conclusie open.
- **Een ontvangst is niet in te delen.** Meldt de publicatie een overige
  investeringsontvangst die geen standaardpost voor rente, dividend of verkoop is,
  dan telt zij niet mee en zie ik het bedrag. Zou zij het percentage tot 100% of
  hoger brengen, dan blijft de conclusie open.
- **Bij een bovengrens** zegt het verschil met vorig jaar alleen iets over de bekende
  posten, niet over kas na leases en rente. Dat staat er dan bij.

**Eén maat per periode.** De vergelijkbare jaren van de vrije kasstroom bepalen de periode.
Ontbreekt in één van die jaren een betaling, dan is het hele percentage een bovengrens.
Een som laat zo geen jaar stil weg. Ik zie welke jaren meetellen en waarom andere uitvallen.
De analyse levert de maat, de conclusie en de uitleg. De rapportage rekent niet.

## Waarom deze maat

De groepswinst houdt rekening met huur en met betaalde én ontvangen rente. De kas moet
dat ook doen, anders vergelijk ik ongelijke bedragen.

**De gangbare maat volstaat niet.** Vrije kasstroom is geen IFRS-begrip. De definitie,
ook van [Morningstar](https://www.morningstar.com/investing-terms/free-cash-flow), is
operationele kasstroom min investeringen. Zij veronderstelt dat huur en rente in de
operationele kasstroom zitten. Onder US GAAP geldt dat voor rente, dividend en
operationele leases. Onder IFRS 16 staat de aflossing van leases onder financiering en
onder IAS 7 mag elk bedrijf kiezen waar rente en dividend staan.

**Die keuze loopt in de praktijk uiteen.** Heineken, ASML en Airbus zetten ontvangen
rente in de operationele kasstroom, Ahold en Shell onder investeringen. Onder
[IFRS 18](https://kpmg.com/us/en/articles/2026/ifrs-18-changes-statement-cash-flows.html)
gaan de meeste ondernemingen vanaf 2027 beide verplaatsen. Zonder correctie verandert
de vrije kasstroom dan door alleen een andere indeling.

**Leases aftrekken is gangbaar.** De IFRS Foundation noemt de maat zonder leases voor een
huurder niet vergelijkbaar ([The Essentials nr. 5, p. 4](https://www.ifrs.org/-/media/feature/resources-for/investors/the-essentials/the-essentials-feb-2019.pdf#page=4)).
Ahold rekent zelf ook leases, rente, onderverhuur en dividend van joint ventures mee
([jaarverslag 2025, p. 56](https://media.aholddelhaize.com/media/um1hqw4v/annual-report-2025.pdf#page=56)).

**Afgewogen**
- *Alleen betalingen aftrekken.* Dat geeft bij Ahold 86,4%. Ontvangen rente zit wel in de
  winst, dus die maat valt te laag uit en verschilt per boekingswijze. Erwin koos op
  21 december 2026 voor de nettomaat.
- *De vrije kasstroom van de onderneming zelf.* Elk bedrijf heeft een eigen definitie.
- *Onderverhuur bij Ahold op naam herkennen.* De [architectuur](../../../CLAUDE.md#architectuur)
  verbiedt dat. De publicatie verankert de post alleen aan overige investeringskasstromen.
- *Ontbrekende bedragen op nul zetten of schatten.* Ontbrekend is geen nul.
- *Verkoop van bedrijfsmiddelen meetellen.* De maat vergelijkt met bruto investeringen.

## Bronproef

Op 21 december 2026 berekend uit de XBRL-feiten in de gedeelde broncache (lijst `loop-65`,
geen bronverzoeken). Bedragen in miljoenen.

**Ahold Delhaize · EUR** · [ESEF 2025](https://filings.xbrl.org/724500C9GNBV20UYRX36/2025-12-28/ESEF/NL/0/aholddelhaize-2025-12-28-en.json)
en eerdere jaarverslagen

| Boekjaar | Groepswinst | Operationele kasstroom | Bruto investeringen | Leases | Betaalde rente | Ontvangen rente | Ontvangen dividend | Kas na leases en rente | % van winst | Niet in te delen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 1.397 | 6.343 | 2.659 | 1.584 | 149 | 24 | 16 | 1.991 | 143% | 99 |
| 2021 | 2.246 | 5.468 | 2.371 | 1.569 | 138 | 16 | 28 | 1.434 | 64% | 103 |
| 2022 | 2.546 | 6.110 | 2.490 | 1.755 | 174 | 56 | 38 | 1.785 | 70% | 115 |
| 2023 | 1.874 | 6.466 | 2.434 | 1.815 | 226 | 160 | 22 | 2.173 | 116% | 117 |
| 2024 | 1.764 | 6.224 | 2.299 | 1.743 | 230 | 196 | 22 | 2.170 | 123% | 125 |
| 2025 | 2.264 | 6.989 | 2.564 | 1.944 | 261 | 130 | 28 | 2.378 | 105% | 138 |
| **2021–2025** | **10.694** | 31.257 | 12.158 | 8.826 | 1.029 | 558 | 138 | **9.940** | **92,9%** | 598 |
| **2020–2025** | **12.091** | 37.600 | 14.817 | 10.410 | 1.178 | 582 | 154 | **11.931** | **98,7%** | 697 |

De kolom **niet in te delen** is `aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables`,
verankerd aan `ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities`.
Met dat bedrag erbij is het over vijf jaar 98,5%: "minder kas dan winst" houdt stand.
Over de langere periode is het 104,4%: de conclusie blijft open.

**Shell · USD.** De leasebetalingen ontbreken. Betaalde en ontvangen rente zijn standaardposten
buiten de operationele kasstroom. Nu laat AIMM de betaalde rente weg, omdat zij ook leaserente
kan bevatten. Zolang de leasebetalingen niet zijn afgetrokken, is dubbeltelling uitgesloten.

| Periode | Vrije kasstroom | Ontvangen rente | Betaalde rente | Hooguit | Groepswinst | % van winst |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 35.086 | 2.399 | 4.557 | 32.928 | 16.521 | 199% |
| 2025 | 23.916 | 1.956 | 4.104 | 21.768 | 18.119 | 120% |
| 2021–2025 | 162.118 | 7.808 | 20.793 | **149.133** | 117.780 | **126,6%** |
| 2019–2025 | 198.845 | 9.251 | 29.547 | **178.549** | 112.678 | **158,5%** |

**Andere ondernemingen, 5 / 10 jaar**

| Onderneming | Percentage | Wat ontbreekt | Conclusie |
|---|---:|---|---|
| TotalEnergies | 112,1% / 127,3% | leasebetalingen; geen afzonderlijke rentepost | open |
| Apple | 103,7% / 105,4% | aflossing van financiële leases | open |
| Nike | 92,3% / 96,6% | aflossing van financiële leases | minder kas dan winst |
| Heineken, ASML, Airbus, Alphabet, GPC | geen | investeringen in alle of bijna alle jaren | open, zoals nu |

Onder US GAAP zitten rente, dividend en operationele leases al in de operationele kasstroom.
Alleen de aflossing van financiële leases kan ontbreken.

**Wat nog onzeker is.** Bij TotalEnergies meldt de publicatie geen rente of dividend buiten de
operationele kasstroom. De bouwer stelt vast of dat uit de kasstroomstaat zelf volgt.
Lukt dat niet, dan blijft de conclusie ook om die reden open.

## Afbakening

Volg de [architectuur](../../../CLAUDE.md#architectuur). Ontvangen rente en dividend zijn nieuwe
begrippen in de normalisatie, alleen met standaardposten uit de koppeltabel. ASML en Airbus
gebruiken voor dividend van deelnemingen andere standaardposten dan Ahold.
De bestaande bedragen per jaar blijven gelijk, behalve de betaalde rente van Shell, die bekend
wordt. De vormkeuzes van de [huidige weergave](../.archive/verdienkracht-vergelijking-in-beeld/design.md)
blijven gelden.

De stap staat los van [09 · Groei en herinvestering](../09-groei-en-herinvestering/spec.md)
en kan ervoor worden gebouwd. Buiten deze stap blijven het vinden van ontbrekende
leasebetalingen en investeringen, waardering, banken en verzekeraars.

Werk bij uitvoering [Historische vrije kasstroom](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de [roadmap](../../../docs/roadmap.md) bij.

## Acceptatietest eigenaar

Open **Verdienkracht** na **Opnieuw ophalen**. Bedragen in miljoenen.

1. **Ahold Delhaize → 5 jaar.** De tegels tonen **92,9%** (9.940 tegenover 10.694), met minder
   kas dan winst, en **2.378** voor 2025 (+208, +10% ten opzichte van 2024). Ik zie dat 598 aan
   ontvangsten niet is in te delen. De waterval toont 6.989 − 2.564 = 4.425, dan −1.944 en −103,
   en eindigt op 2.378. De som toont 12.158, 8.826, 333 en 9.940, samen 31.257.
2. **Ahold Delhaize → 10 jaar.** De tegel toont **98,7%** (11.931 tegenover 12.091) over
   2020–2025. De conclusie is open, omdat 697 aan ontvangsten niet is in te delen.
3. **Shell → 5 en 10 jaar.** De tegels tonen **hooguit 126,6%** en **hooguit 158,5%**, en
   **hooguit 21.768** voor 2025. Ik lees dat de leasebetalingen ontbreken. Nergens staat dat er
   meer kas overbleef dan winst.
4. **Nike → 5 jaar (2022–2026).** De tegel toont **hooguit 92,3%** en concludeert dat er minder
   kas overbleef dan winst. Ik lees dat de aflossing van financiële leases ontbreekt.
5. Via **Bekijk bedragen → Herkomst** vind ik bij Ahold de ontvangen rente van 130 en het
   dividend van 28 in 2025 terug bij hun XBRL-post.
6. Bij een bank en een verzekeraar verandert niets. Bij Ahold en Shell zijn namen en bedragen
   volledig leesbaar op 1280 en 375 pixels breed.
