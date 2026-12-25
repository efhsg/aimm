# Welke groei vraagt de koers?

**Status:** concept · stap 13 op de [roadmap](../../../docs/roadmap.md)

## Resultaat

**Hoeveel moet de kas per aandeel blijvend groeien om deze koers te verklaren?**

Ik zie de vereiste groei bij vier rendementseisen, naast de groei die het bedrijf liet
zien. Zo beoordeel ik of de koers weinig of veel van het bedrijf vraagt. AIMM voorspelt
niets en noemt het aandeel niet goedkoop of duur.

Bij Shell Amsterdam vroeg de koers van 21 december 2026 bij een rendementseis van 8%
≈ 1,7% groei per jaar op de kas van 2025. Op de gemiddelde kas over 2021–2025 mocht de
kas ≈ 1,1% per jaar krimpen. De winst per aandeel groeide in die jaren 3,9% per jaar.

Kas, winst, koers en beurswaarde staan al in AIMM. Nieuw is alleen de rente op
staatsleningen, als grens voor blijvende groei.

## Wat ik zie

Op **Prijs** komt de kaart **Welke groei vraagt de koers?** Dit is Shell Amsterdam:

| Vereiste groei per jaar bij een rendementseis van | 7% | 8% | 9% | 10% |
|---|---:|---:|---:|---:|
| op de kas over 2025 | ≈ 0,8% | ≈ 1,7% | ≈ 2,6% | ≈ 3,6% |
| op de gemiddelde kas 2021–2025 | ≈ −2,0% | ≈ −1,1% | ≈ −0,2% | ≈ 0,7% |

- **Ernaast: de eigen groei.** Groepswinst en winst per aandeel, per jaar over dezelfde
  boekjaren als het gemiddelde.
- **Eronder: het deel zonder groei.** "Zonder groei verklaart de winst over 2025 bij 8%
  ≈ 79% van de koers."
- **Altijd zichtbaar: de aanname.** "De groei houdt voor altijd aan en de uitkering volgt
  de kas. Kortere, snellere groei vraagt een hoger percentage."
- **Bron en datum** van koers, kas en rente.

Alle vier de kolommen staan er steeds. AIMM kiest geen rendementseis en licht er geen uit.
Een negatief percentage betekent dat de kas mag krimpen. Dat staat er in woorden bij.

**De grens.** Blijvende groei ligt niet hoger dan de rente op tienjaars staatsleningen in
de valuta van de kas. Vraagt de koers meer, dan staat in die cel "Meer dan de rente", met
onder de tabel: "Hier vraagt de koers meer dan blijvende groei kan leveren. Deze
eenvoudige berekening volstaat dan niet."

## Berekening

- Kasrendement = kas na leases en rente ÷ beurswaarde, zoals de tegel **Kasrendement**.
- **Vereiste groei** = (rendementseis − kasrendement) ÷ (1 + kasrendement).
- **Deel zonder groei** = 1 ÷ (koers / winst × rendementseis).
- **Eigen groei per jaar** volgt uit het eerste en laatste boekjaar van de periode.

AIMM vergelijkt met de rente vóór afronding.

## Afspraken

| Situatie | Wat ik zie |
|---|---|
| Beurswaarde open, zoals bij Ahold Delhaize | De tabel blijft open met de reden van de tegel. Eigen groei en het deel zonder groei blijven staan |
| Kas nul of negatief | De regel blijft open: zonder positieve kas is geen vereiste groei te berekenen. De andere regel kan wel bekend zijn |
| Kas is "hoogstens" een bedrag | De vereiste groei is "minstens" het percentage, en omgekeerd |
| Kas geschat of afgeleid | Hetzelfde voorbehoud als bij de tegel |
| Verlies of open jaarwinst | Het deel zonder groei blijft open. Eigen groei staat in woorden, zoals bij Verdienkracht |
| Geen rente voor de valuta van de kas | De percentages blijven staan. Erbij staat dat AIMM niet kon toetsen of de groei blijvend kan zijn |
| Rentebron niet bereikbaar | De laatst opgeslagen rente met haar datum. Koers en jaarcijfers veranderen niet |
| Bank of verzekeraar | Geen kaart, want kas na leases en rente past niet bij dit bedrijfsmodel |

## Uitgangspunt

Volg de [architectuur](../../../CLAUDE.md#architectuur). Ophalen haalt de rente op, Opslag
bewaart haar los van jaarcijfers en broncache, Analyse rekent en Rapportage toont. Een
storing bij de rente houdt de andere uitkomsten niet tegen. Er zijn geen regels per
onderneming. Volg het [ontwerp van AIMM](../../../docs/ontwerp/design.md); de bouwer werkt
het bij.

De berekening volgt [Vereiste blijvende groei](../../../docs/theorie/ondernemingen/rekenkader.md#vereiste-blijvende-groei)
in het rekenkader. De [omgekeerde toets met kapitaalkosten](../../../docs/theorie/ondernemingen/rekenkader.md#omgekeerde-toets-met-kapitaalkosten),
inclusief investeringen die meebewegen, hoort bij stap 14.

## Bronproef

Berekend op 25 december 2026.

| Vereiste groei | Kasrendement | 7% | 8% | 9% | 10% |
|---|---:|---:|---:|---:|---:|
| Shell, kas 2025 | ≈ 6,2% | 0,8% | 1,7% | 2,6% | 3,6% |
| Shell, gemiddelde kas | ≈ 9,2% | −2,0% | −1,1% | −0,2% | 0,7% |
| Netflix, kas 2025 | 3,65% | 3,2% | 4,2% | Meer dan de rente (5,16%) | Meer dan de rente (6,12%) |
| Ahold Delhaize, kas 2025 | ≈ 7,5% | −0,4% | 0,5% | 1,4% | 2,4% |
| Ahold Delhaize, gemiddelde kas | ≈ 6,2% | 0,7% | 1,7% | 2,6% | Meer dan de rente (3,54%) |

| Eigen groei per jaar, 2021–2025 | Groepswinst | Winst per aandeel |
|---|---:|---:|
| Shell | −3,2% | 3,9% |
| Netflix | 21,0% | 22,5% |
| Ahold Delhaize | 0,2% | 3,6% |

- **Koersen.** Shell 44,62 EUR en Netflix 63,07 USD op 21 december 2026, uit de specificaties
  van [07b](../.archive/07b-prijs-in-perspectief/spec.md) en
  [07e](../.archive/07e-uitkering-in-de-prijs/spec.md). Ahold 36,52 EUR op 24 december, met
  873,0 miljoen aandelen uit de koersbron volgens het
  [kengetallenonderzoek](../../../docs/onderzoek/fundamentele-kengetallen.md).
- **Shell** is berekend uit de afgeronde kasrendementen van 07b. De laatste decimaal kan
  daardoor verschillen.
- **Amerikaanse rente.** 5,04% op 24 december 2026, tien jaar
  ([Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value_month=202612)).
- **Eurorente.** 3,26% op 21 december 2026, tien jaar, staatsleningen met AAA in het
  eurogebied ([Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_euryld_d?format=JSON&maturity=Y10&yld_curv=SPOT_RT&bonds=CGB_EA_AAA&lastTimePeriod=3)).
  Dit is een spotrente, de Amerikaanse is een rente op pari. Dat verschil is klein genoeg
  voor een grens, niet voor een vergelijking tussen beide.
- **Snelle groei misleidt.** Duurt de groei van Netflix tien jaar en volgt daarna 2%, dan
  vraagt dezelfde koers bij 8% geen 4,2% maar 8,2% per jaar.
- **De rente als grens** is een vuistregel. Geen bedrijf groeit eeuwig sneller dan de economie en
  op lange termijn benadert de risicovrije rente die groei
  ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/terminalvalue.htm)).
- **Hoge groei houdt zelden aan**
  ([Chan, Karceski en Lakonishok, samenvatting](https://www.nber.org/papers/w8282)).
- **Niet beproefd:** andere valuta dan EUR en USD, en ondernemingen met negatieve kas.

## Acceptatietest eigenaar

De percentages bewegen mee met koers en rente. De kas, winst en eigen groei hieronder liggen
vast in de broncache.

1. **Shell Amsterdam.** Ik zie twee regels met vier percentages. Voor 8% reken ik na met de
   tegel **Kasrendement**: (8 − kasrendement) ÷ (100 + kasrendement) × 100. De eigen groei is
   −3,2% voor de groepswinst en 3,9% voor de winst per aandeel.
2. **Netflix.** Is de uitkomst hoger dan de getoonde Amerikaanse rente, dan staat er "Meer dan
   de rente" met de uitleg. Bij de koers van 21 december geldt dat voor 9% en 10%.
3. **Ahold Delhaize.** Is de beurswaarde open, dan noemt de tabel de reden. De eigen groei en
   het deel van de koers zonder groei staan er wel.
4. **ING.** De kaart staat er niet.
5. Ik zie de aanname over blijvende groei zonder iets open te klappen. Nergens staat goedkoop,
   duur of een advies.
6. Op een telefoon zijn alle vier de kolommen, de eenheid en de datums leesbaar.

## Buiten deze stap

- Kapitaalkosten per bedrijf, vereiste marge, tijdelijke snelle groei en de vraag of de groei
  te financieren is: stap 14.
- Een eigen rendementseis en mijn koop- en houdgrens: stap 15.
- Herstel van de open beurswaarde bij Ahold Delhaize.
