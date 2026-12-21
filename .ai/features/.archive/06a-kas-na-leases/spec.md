# Stap 06a — Kas na leases en rente als hoofdmaat

**Status:** accepted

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
4. **Som over de periode.** De balk toont hoe ik van de operationele kasstroom via
   investeringen, leasebetalingen en het saldo van rente en dividend bij de eindstand kom.
   In de waterval en de periodebalk is een positief saldo zichtbaar als optelling.

**Ik zie één getal en lees alleen een conclusie die standhoudt.** Het getal is de som van
de bekende posten. Eronder staat wat ontbreekt of niet is in te delen, bijvoorbeeld
**vóór leasebetalingen**. Het scherm toont geen tweede percentage als bovengrens.
De analyse vergelijkt voor elk jaar en de hele periode de kas en de groepswinst in bedragen.
Waterval, periodebalk en jaarstaven tonen bij de eindstand hetzelfde voorbehoud als de
tegels. Ik kan een ontbrekende post onderscheiden van een nulbedrag en van een post
die al in de operationele kasstroom zit.

- **Niet in te delen ontvangsten** blijven buiten de som. Ik zie hun bedrag. Gebruik de
  [indeling van 09f](../../../../backend/aimm/normalisatie/ondernemingen/kasposten.py).
  Het voorbehoud omvat ontvangsten die alleen onder overige investeringskasstromen
  vallen en per jaar het positieve deel van het algemene overige saldo. Tel een
  ontvangst nooit dubbel, ook niet via een subtotaal.
  Desinvesteringen en financiële beleggingen, waaronder depositomutaties en terugontvangen
  hoofdsommen, blijven buiten de maat en geven geen voorbehoud.
- **Een betaling ontbreekt.** Ik zie welke. Het verschil met vorig jaar betreft dan alleen
  de bekende posten.
- **De conclusie blijft open** als de vergelijking nog kan veranderen of de omvang
  van mogelijke extra ontvangsten onbekend is.
  Dit geldt ook als uit de verslaggevingsregels of de
  uitgesplitste kasstroomstaat niet blijkt of ontvangen rente en dividend al operationeel
  zijn verwerkt, afzonderlijk zijn meegenomen of buiten de operationele kasstroom ontbreken.
- **Minder kas dan winst** houdt stand als de kas zelfs met alle mogelijke extra
  ontvangsten onder de groepswinst blijft.
- **Meer kas dan winst** houdt stand als de bekende posten al boven de groepswinst
  uitkomen, geen betaling ontbreekt en geen ontvangst mogelijk dubbel telt.

**Eén maat per periode.** De vergelijkbare jaren van de vrije kasstroom bepalen de periode.
Alle voorbehouden uit die jaren gelden voor de som. Ik zie welke jaren meetellen en waarom andere uitvallen.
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
- *Onderverhuur bij Ahold op naam herkennen.* De [architectuur](../../../../CLAUDE.md#architectuur)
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
| 2020 | 1.397 | 6.343 | 2.659 | 1.584 | 149 | 24 | 16 | 1.991 | 143% | 102 |
| 2021 | 2.246 | 5.468 | 2.371 | 1.569 | 138 | 16 | 28 | 1.434 | 64% | 103 |
| 2022 | 2.546 | 6.110 | 2.490 | 1.755 | 174 | 56 | 38 | 1.785 | 70% | 115 |
| 2023 | 1.874 | 6.466 | 2.434 | 1.815 | 226 | 160 | 22 | 2.173 | 116% | 117 |
| 2024 | 1.764 | 6.224 | 2.299 | 1.743 | 230 | 196 | 22 | 2.170 | 123% | 125 |
| 2025 | 2.264 | 6.989 | 2.564 | 1.944 | 261 | 130 | 28 | 2.378 | 105% | 138 |
| **2021–2025** | **10.694** | 31.257 | 12.158 | 8.826 | 1.029 | 558 | 138 | **9.940** | **92,9%** | 598 |
| **2020–2025** | **12.091** | 37.600 | 14.817 | 10.410 | 1.178 | 582 | 154 | **11.931** | **98,7%** | 700 |

De ontvangen onderhuur (598 over vijf jaar, 697 over zes) is
`aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables`, alleen verankerd aan
`ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities`.
Ter controle staan hieronder de jaarbedragen uit de gepubliceerde kasstroomstaten.

| Boekjaren | Overig saldo | Mutatie kortlopende deposito’s |
|---|---:|---:|
| [2020 / 2021](https://media.aholddelhaize.com/media/l0vl1bkp/summary-report-q4-2021.pdf#page=16) | +3 / −2 | −60 / +44 |
| [2022 / 2023](https://media.aholddelhaize.com/media/b0xlnc2o/interim-report-q4-2023.pdf#page=15) | −13 / −171 | geen afzonderlijke regel |
| [2024 / 2025](https://media.aholddelhaize.com/media/bdsnpbxm/ahold-delhaize-q4-2025-summary-report.pdf#page=17) | −16 / −61 | geen afzonderlijke regel |

Over vijf jaar blijft 9.940 + 598 = 10.538 onder 10.694 (98,5%). Over zes jaar komt
er ook 3 uit 2020 bij. Met 700 extra bereikt de kas 104,5% van de winst en blijft
de conclusie open.

**Shell · USD.** De leasebetalingen ontbreken. Betaalde en ontvangen rente zijn standaardposten
buiten de operationele kasstroom. Nu laat AIMM de betaalde rente weg, omdat zij ook leaserente
kan bevatten. Zolang de leasebetalingen niet zijn afgetrokken, is dubbeltelling uitgesloten.

| Periode | Vrije kasstroom | Ontvangen rente | Betaalde rente | Bekende posten | Groepswinst | % van winst |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 35.086 | 2.399 | 4.557 | 32.928 | 16.521 | 199% |
| 2025 | 23.916 | 1.956 | 4.104 | 21.768 | 18.119 | 120% |
| 2021–2025 | 162.118 | 7.808 | 20.793 | **149.133** | 117.780 | **126,6%** |
| 2019–2025 | 198.845 | 9.251 | 29.547 | **178.549** | 112.678 | **158,5%** |

Shell meldt onder *Other investing cash inflows* in [2019–2022](https://www.sec.gov/Archives/edgar/data/1306965/000130696523000011/a6-kshellannualaccounts2022.htm)
respectievelijk 2.921, 3.239, 2.928 en 2.060 en in [2023–2025](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017027/shellannualreportandacco.htm)
4.269, 4.576 en 2.625. Dat is 16.458 over vijf en 22.618 over zeven jaar.
Dezelfde staten tonen ontvangen dividend van joint ventures en deelnemingen onder
operationele kasstromen en ontvangen rente apart onder investeringen. De overige
ontvangsten zijn dus in omvang begrensd. Zonder nadere indeling door de XBRL-relaties
is de bovengrens (149.133 + 16.458) / 117.780 = **140,6%** over vijf jaar,
(178.549 + 22.618) / 112.678 = **178,5%** over zeven jaar en 21.768 + 2.625 =
**24.393** voor 2025. De vergelijking blijft ook zonder die ontvangsten open.

**Andere ondernemingen, 5 / 10 jaar**

| Onderneming | Bekende posten / groepswinst | Wat ontbreekt | Conclusie |
|---|---:|---|---|
| TotalEnergies | 112,1% / 127,3% | leasebetalingen; geen afzonderlijke rentepost | open |
| Apple | 103,7% / 105,4% | aflossing van financiële leases | open |
| Nike | 92,3% / 96,6% | aflossing van financiële leases | minder kas dan winst |
| Heineken, ASML, Airbus, Alphabet, GPC | geen | investeringen in alle of bijna alle jaren | open, zoals nu |

Voor [Nike](https://www.sec.gov/Archives/edgar/data/320187/000130817926000376/nke015577-ars.pdf#page=152)
volstaat US GAAP. [ASC 230-10-45-16(b)](https://kpmg.com/kpmg-us/content/dam/kpmg/frv/pdf/2026/statement-cash-flows.pdf#page=48)
rekent ontvangen rente en dividend tot de operationele kasstroom. Ook betaalde rente
en operationele leases zitten daar al in.
Alleen de aflossing van financiële leases kan als betaling ontbreken.

Bij **Nike · USD** toont *Other investing activities*
(`us-gaap:PaymentsForProceedsFromOtherInvestingActivities`) in kasstroomrichting
voor [2022 en 2023](https://www.sec.gov/Archives/edgar/data/320187/000032018723000039/nke-20230531.htm)
−19 en +52 en voor [2024–2026](https://www.sec.gov/Archives/edgar/data/320187/000032018726000088/nke-20260531.htm)
−15, +8 en −65. Alleen de twee ontvangsten tellen mee voor de bovengrens.
Over vijf jaar is dat (21.371 + 60) / 23.143 = **92,6%**.
In het oorspronkelijke verslag over [2017–2019](https://www.sec.gov/Archives/edgar/data/320187/000032018719000051/nke-531201910k.htm)
was er geen positief saldo. In de latere 10-K (`0000320187-21-000028`) verplaatste Nike
voor 2019 een ontvangst van 5 van verkoop van bedrijfsmiddelen naar overige investeringen.
AIMM volgt de nieuwste publicatie voor dat boekjaar. In [2020 en 2021](https://www.sec.gov/Archives/edgar/data/320187/000032018722000038/nke-20220531.htm)
kwam er 31 en 171 binnen. Over tien jaar is de bovengrens (40.184 + 267) / 41.611 =
**97,2%**. Beide blijven onder 100%.

**Wat nog onzeker is.** Bij TotalEnergies meldt de publicatie geen rente of dividend buiten de
operationele kasstroom. De bouwer stelt vast of dat uit de kasstroomstaat zelf volgt.
Lukt dat niet, dan blijft de conclusie ook om die reden open.

## Afbakening

Volg de [architectuur](../../../../CLAUDE.md#architectuur). Ontvangen rente en dividend zijn nieuwe
begrippen in de normalisatie, alleen met standaardposten uit de koppeltabel. ASML en Airbus
gebruiken voor dividend van deelnemingen andere standaardposten dan Ahold.
De bestaande bedragen per jaar blijven gelijk, behalve de betaalde rente van Shell, die bekend
wordt. De vormkeuzes van de [huidige weergave](../verdienkracht-vergelijking-in-beeld/design.md)
blijven gelden.

De stap staat los van [09 · Groei en herinvestering](../../09-groei-en-herinvestering/spec.md)
en kan ervoor worden gebouwd. Buiten deze stap blijven het vinden van ontbrekende
leasebetalingen en investeringen, waardering, banken en verzekeraars.

Werk bij uitvoering [Historische vrije kasstroom](../../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de [roadmap](../../../../docs/roadmap.md) bij.

## Acceptatietest eigenaar

Open **Verdienkracht** na **Opnieuw ophalen**. Bedragen in miljoenen.

1. **Ahold Delhaize → 5 jaar.** De tegels tonen **92,9%** (9.940 tegenover 10.694), met minder
   kas dan winst, en **2.378** voor 2025 (+208, +10% ten opzichte van 2024). Ik zie dat 598 aan
   ontvangsten niet is in te delen. De waterval toont 6.989 − 2.564 = 4.425, dan −1.944 en −103,
   en eindigt op 2.378. Voor 2025 zie ik **meer kas dan winst** (2.378 tegenover 2.264).
   De som toont 12.158, 8.826, 333 en 9.940, samen 31.257.
2. **Ahold Delhaize → 10 jaar.** De tegel toont **98,7%** (11.931 tegenover 12.091) over
   2020–2025. De conclusie is open, omdat 700 aan ontvangsten niet is in te delen.
3. **Shell → 5 en 10 jaar.** De tegels tonen **126,6%** over 2021–2025, **158,5%** over
   2019–2025 en **21.768** voor 2025, telkens **vóór leasebetalingen**. De waterval toont
   dat de leasebetalingen ontbreken en eindigt op **21.768 vóór leasebetalingen**.
   Van 16.458 en 22.618 aan overige ontvangsten zie ik welk bedrag niet is in te delen.
   Via **Bekijk bedragen → Herkomst** kan ik elk verschil met die totalen narekenen
   aan de hand van de via XBRL-relaties ingedeelde posten.
   Het oordeel is open. Nergens staat dat er meer kas overbleef dan winst.
   Bij de jaarstaaf van 2020 staat geen conclusie over kas tegenover winst, alleen **vóór leasebetalingen**.
4. **Nike → 5 jaar (2022–2026).** De tegel toont **92,3%**, vóór aflossing van financiële
   leases, en minder kas dan winst. Ik zie 60 aan niet in te delen ontvangsten.
   De bovengrens van 92,6% uit de bronproef staat niet op het scherm.
   De waterval toont rente en dividend als al verwerkt in de operationele kasstroom en eindigt
   op **2.184** voor 2026, vóór aflossing van financiële leases.
5. Via **Bekijk bedragen → Herkomst** vind ik bij Ahold de ontvangen rente van 130 en het
   dividend van 28 in 2025 terug bij hun XBRL-post.
6. Bij een bank en een verzekeraar verandert niets. Bij Ahold en Shell zijn namen en bedragen
   volledig leesbaar op 1280 en 375 pixels breed.
