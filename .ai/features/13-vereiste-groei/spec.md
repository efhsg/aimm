# Welke groei vraagt de koers?

**Status:** accepted · stap 13 op de [roadmap](../../../docs/roadmap.md)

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
| op de kas over 2025 | ≈ 0,8% | ≈ 1,7% | ≈ 2,7% | ≈ 3,6% |
| op de gemiddelde kas 2021–2025 | ≈ −2,1% | ≈ −1,1% | ≈ −0,2% | ≈ 0,7% |

- **Ernaast: de eigen groei.** Ik zie de jaarlijkse groei van de groepswinst en de winst
  per aandeel over de laatste vijf boekjaren van Verdienkracht, met de gebruikte jaren
  erbij. Ook als de gemiddelde kas ontbreekt, blijft die periode gelden.
- **Eronder: het deel zonder groei.** "Rekenvoorbeeld bij 8%. Zonder groei verklaart de winst over 2025
  ≈ 79% van de koers."
- **Altijd zichtbaar: de aanname.** "De groei houdt voor altijd aan en de uitkering volgt
  de kas. Kortere, snellere groei vraagt een hoger percentage."
- **Bron en datum** van koers, kas en rente.

Alle vier de kolommen staan er steeds, zonder voorkeur. De 8% onder de tabel is alleen een rekenvoorbeeld.
Een negatief percentage betekent dat de kas mag krimpen. Dat staat er in woorden bij.

**De grens.** Blijvende groei ligt niet hoger dan de rente op tienjaars staatsleningen in
de valuta van de kas. Vraagt de koers aantoonbaar meer, dan staat naast het percentage in die cel "Meer dan de rente", met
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
| Beurswaarde open, zoals bij Alphabet A | De tabel blijft open met de reden van de tegel. Eigen groei en het deel zonder groei blijven staan |
| Kas nul of negatief | De regel blijft open: zonder positieve kas is geen vereiste groei te berekenen. De andere regel kan wel bekend zijn |
| Kas is "hoogstens" een bedrag | De vereiste groei is "minstens" het percentage, en omgekeerd. Bij "minstens" op of onder de rente of "hoogstens" boven de rente staat erbij "Overschrijding van de rente niet uitgesloten" |
| Kas met een voorbehoud | Bij de betreffende regel zie ik elk voorbehoud van de tegel Kasrendement, ook bij geschatte of afgeleide kas. Is een ontbrekende betaling nog niet afgetrokken, dan staat bij vereiste groei op of onder de rente "Overschrijding van de rente niet uitgesloten" |
| Mogelijke extra ontvangsten volgens de kasanalyse | "Meer dan de rente" geldt alleen als de vereiste groei ook met die ontvangsten over dezelfde kasjaren boven de rente blijft. Kan de overschrijding wegvallen of is het bedrag onbekend, dan zie ik naast het berekende percentage boven de rente "Overschrijding onzeker" en bij die regel het bedrag indien bekend |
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
| Shell, kas 2025 | ≈ 6,17% | 0,8% | 1,7% | 2,7% | 3,6% |
| Shell, gemiddelde kas 2021–2025 | ≈ 9,24% | −2,1% | −1,1% | −0,2% | 0,7% |
| Netflix, kas 2025 | 3,65% | 3,2% | 4,2% | Meer dan de rente (5,16%) | Meer dan de rente (6,12%) |
| Netflix, gemiddelde kas 2022–2025 | 2,41% | 4,5% | Meer dan de rente (5,46%) | Meer dan de rente (6,44%) | Meer dan de rente (7,42%) |
| Ahold Delhaize, kas 2025 | ≈ 7,5% | −0,4% | 0,5% | 1,4% | 2,4% |
| Ahold Delhaize, gemiddelde kas 2021–2025 | ≈ 6,2% | 0,7% | 1,7% | 2,6% | Overschrijding onzeker (3,54%) |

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
- **Shell.** Volgens 07e bedraagt de kas ≈ 16.507 miljoen USD in 2025 en gemiddeld
  ≈ 123.617 ÷ 5 miljoen USD bij een beurswaarde van 267.577 miljoen USD.
- **Netflix.** Het [cijferpakket](../../../docs/onderzoek/duiding-d2-proef/pakketten/netflix-10-jaar.md)
  geeft 9.461,053 miljoen USD in 2025 en gemiddeld 6.231,789 miljoen USD over 2022–2025.
  De tegel Kasrendement leidt de aflossing van financiële leases over 2021–2025
  inmiddels af als nul uit de leasetoelichting. In SEC-indiening 0001065280-26-000034
  bedraagt de totale leasekost over 2025 710,961 miljoen USD, gelijk aan de operationele
  leasekosten van 503,637 miljoen USD plus de kortlopende leasekosten van 207,324 miljoen USD.
  Voor de beurswaarde op 21 december rekenen we met 63,07 USD × 4.106.325.903 aandelen.
- **TotalEnergies.** Bij TTE.PA ontbreken leasebetalingen en betaalde rente in de kasanalyse.
  De tegel Kasrendement vermeldt "vóór leasebetalingen en betaalde rente".
- **Ahold Delhaize.** De kas uit het kengetallenonderzoek bedraagt 2.378 miljoen EUR in 2025
  en gemiddeld 1.988 miljoen EUR over 2021–2025 bij een [beurswaarde](../../../.ai/bugfix/.archive/beurswaarde-open-bij-bewezen-klasse/report.md) van 31.882 miljoen EUR.
  Volgens [06a](../.archive/06a-kas-na-leases/spec.md) blijft 598 miljoen EUR aan ontvangen
  onderhuur buiten de kas over die vijf jaar. Met die 119,6 miljoen EUR per jaar komt de
  gemiddelde kas op 2.107,6 miljoen EUR. Bij 10% daalt de vereiste groei dan van 3,54%
  naar 3,18%, onder de rente van 3,26%.
- **Amerikaanse rente.** 5,04% op 24 december 2026, tien jaar
  ([Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value_month=202612)).
- **Eurorente.** 3,26% op 21 december 2026, tien jaar, staatsleningen met AAA in het
  eurogebied ([Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_euryld_d?format=JSON&maturity=Y10&yld_curv=SPOT_RT&bonds=CGB_EA_AAA&lastTimePeriod=3)).
  Dit is een spotrente, de Amerikaanse is een rente op pari. Dat verschil is klein genoeg
  voor een grens, niet voor een vergelijking tussen beide.
- **Snelle groei misleidt.** Duurt de groei van Netflix tien jaar en volgt daarna 2%, dan
  vraagt dezelfde koers bij 8% op de kas van 2025 geen 4,2% maar 8,2% per jaar.
- **De rente als grens** is een vuistregel. Geen bedrijf groeit eeuwig sneller dan de economie en
  op lange termijn benadert de risicovrije rente die groei
  ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/terminalvalue.htm)).
- **Hoge groei houdt zelden aan**
  ([Chan, Karceski en Lakonishok, samenvatting](https://www.nber.org/papers/w8282)).
- **Niet beproefd:** andere valuta dan EUR en USD, en ondernemingen met negatieve kas.

## Acceptatietest eigenaar

De percentages bewegen mee met koers en rente. De kas, winst en eigen groei hieronder liggen
vast in de broncache.

1. **Shell Amsterdam.** Ik zie twee regels met vier percentages. Voor 8% reken ik beide na
   met (0,08 × beurswaarde − kas) ÷ (beurswaarde + kas) in procenten. De eigen groei is
   −3,2% voor de groepswinst en 3,9% voor de winst per aandeel.
2. **Netflix.** Bij beide regels zie ik "afgeleid uit toelichting", overeenkomstig de
   tegel Kasrendement. Is de uitkomst hoger dan de getoonde Amerikaanse rente, dan staat er "Meer dan
   de rente" met de uitleg. Bij 63,07 USD en 5,04% rente geldt dat op de kas van 2025
   voor 9% en 10% en op de gemiddelde kas over 2022–2025 voor 8%, 9% en 10%.
   Bij de overige percentages staat geen waarschuwing voor een ontbrekende leaseaflossing.
   Bij de eigen groei zie ik 2021–2025 met per jaar 21,0% groei van de groepswinst
   en 22,5% groei van de winst per aandeel.
   **TotalEnergies.** Bij beide regels zie ik "vóór leasebetalingen en betaalde rente".
   Bij elk percentage op of onder de getoonde rente staat "Overschrijding van de rente niet uitgesloten".
3. **Ahold Delhaize.** Bij 36,52 EUR reken ik bij 10% op de kas van 2025 ≈ 2,4% na
   en op de gemiddelde kas ≈ 3,54%. Bij die tweede regel zie ik 598 miljoen EUR aan
   niet in te delen ontvangsten over 2021–2025. Met die ontvangsten reken ik ≈ 3,18% na.
   Bij 3,26% rente staat naast 3,54% "Overschrijding onzeker".
4. **Alphabet A.** De tabel noemt de reden van de open beurswaarde. De eigen groei en
   het deel van de koers zonder groei staan er wel.
5. **ING.** De kaart staat er niet.
6. Ik zie de aanname over blijvende groei zonder iets open te klappen. Nergens staat goedkoop,
   duur of een advies.
7. Op een telefoon zijn alle vier de kolommen, de eenheid en de datums leesbaar.

## Buiten deze stap

- Kapitaalkosten per bedrijf, vereiste marge, tijdelijke snelle groei en de vraag of de groei
  te financieren is: stap 14.
- Een eigen rendementseis en mijn koop- en houdgrens: stap 15.
