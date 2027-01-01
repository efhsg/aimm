# Wanneer staat vast dat het hele dividend naar de eigen aandeelhouders ging?

**Status:** concept · [roadmap](../../../docs/roadmap.md) · weergave ongewijzigd, volgens
[design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Ik zie het dividend als vast bedrag zodra het jaarverslag zelf bewijst dat er geen dividend aan
minderheidsaandeelhouders in zit.**

Nu is het dividend een bovengrens zodra de kasstroom alleen het totale dividend meldt. Alles wat ervan afhangt,
blijft dan begrensd of open. Straks, met de koersen van 30 december 2026:

| | Nu | Straks |
|---|---|---|
| Genuine Parts, dividend 2025 | hoogstens 563,8 mln USD | 563,8 mln USD |
| Genuine Parts, kas min uitkering 2024 en 2025 | minstens −21 en minstens −143 mln USD, geen conclusie | −21 en −143 mln USD: de uitkering was groter dan de kas |
| Genuine Parts, uitkering 2021–2025 | hoogstens 86% van de kas | 86% van de kas |
| Genuine Parts, uitkeringsrendement | hoogstens 3,5% | 3,5% |
| ASML, uitkering 2024, 2025 en 2024–2025 | hoogstens 31%, 74% en 55% van de kas | 31%, 74% en 55% van de kas |
| ASML, kas min uitkering 2021, 2022 en 2023 | hoogstens 1.407, 2.583 en 2.613 mln EUR | hoogstens 38, 23 en 264 mln EUR |
| ASML, uitkeringsrendement | hoogstens 1,7% | 1,7% |
| Sligro, dividend 2022, 2023 en 2024 | hoogstens 13, 24 en 13 mln EUR | 13, 24 en 13 mln EUR |
| Sligro, kas min uitkering 2022 en 2024 | open | hoogstens −8 en −4 mln EUR: de uitkering was groter dan de kas |

Geen dividendbedrag verandert. Alleen de grens vervalt. De andere bedragen in de tabel volgen daaruit volgens de
bestaande regels van Analyse. Bij ASML telde over 2021–2023 alleen de inkoop mee in het verschil, omdat het dividend
een bovengrens was. Bij Sligro blijft de inkoop van eigen aandelen open; het dividend geeft nu wel een ondergrens
van de uitkering.

Dit is een zichtbare wijziging op bestaande kaarten. Erwin vroeg na de bronproef van 1 januari 2027 om deze spec.

## De regel

Het dividend blijft het bedrag dat het verslag rechtstreeks in XBRL meldt. De regels hieronder bewijzen alleen
wiens dividend het is. Zij leiden geen bedrag af.

**Volgorde.** De bestaande volgorde blijft gelden en gaat voor:

1. Het verslag meldt het dividend aan de aandeelhouders van de moedermaatschappij als eigen standaardpost.
2. Het verslag meldt het totaal en het dividend aan minderheidsaandeelhouders zo dat vaststaat wat van de moeder is.
3. Het verloop van het eigen vermogen wijst hetzelfde bedrag toe aan de aandeelhouders van de moedermaatschappij.

Blijft daarna alleen het totaal over, dan gelden twee nieuwe bewijzen. Slaagt er een, dan is het totaal het
dividend van de eigen aandeelhouders, zonder grens.

**A. Het verloop kent geen minderheidsdeel.** Het verloop van het eigen vermogen meldt over hetzelfde boekjaar en
in dezelfde valuta een totaal dividend dat gelijk is aan het totaal in de kasstroom. Het verdeelt dat totaal
volledig over standaardonderdelen van het vermogen van de aandeelhouders van de moedermaatschappij, zoals de
ingehouden winst. Bij het minderheidsbelang staat geen bedrag of nul.

**B. De kasstroom sluit aan op het toegekende dividend.** Het betaalde totaal is gelijk aan het te betalen dividend
op de beginbalans, plus het dividend dat het verloop van het eigen vermogen over het boekjaar aan de aandeelhouders
van de moedermaatschappij toekent, min het te betalen dividend op de eindbalans. Alle drie zijn rechtstreeks
gemelde standaardbedragen uit hetzelfde verslag. Het verloop toont in dat boekjaar geen dividend bij het
minderheidsbelang.

**Gelijk is exact gelijk**, in de eenheid waarin het verslag meldt. Er is geen marge. Ontbreekt een bedrag, meldt
het verslag het tegenstrijdig of sluit de som niet, dan blijft het dividend een bovengrens met de bestaande reden.

**Een extensiebegrip of eigen onderdeel van het vermogen bewijst niets.** Draagt zo'n onderdeel een bedrag dat voor
het bewijs nodig is, dan slaagt het bewijs niet.

**Wat telt als bewijs, staat in Herkomst.** Bij A het bedrag uit het verloop met zijn onderdeel. Bij B de drie
bedragen met hun peildatum of periode. Elk met begrip en vindplaats, in de bestaande vorm voor een bevestiging.

## Wat ik zie

- Dividend, uitkering, het verschil met de kas, het deel van de kas en het uitkeringsrendement staan op hun
  bestaande plek in de bestaande vorm. Er komt geen kaart, tegel of tekstsoort bij.
- Waar het bewijs slaagt, vervallen "hoogstens" en de reden over minderheidsaandeelhouders bij het dividend.
  De zin dat de kas van de hele groep is, blijft staan: die gaat over de kas.
- Waar het niet slaagt, blijft alles zoals nu.
- Cijferpakket, dialoog en vergelijking volgen dezelfde uitkomst.

## Wie beslist

| Beslissing | Eigenaar |
|---|---|
| Of het dividend een bedrag of een bovengrens is, en met welk bewijs | Normalisatie, `ondernemingen/uitkering.py` |
| Welke standaardbegrippen en onderdelen van het vermogen daarbij horen | de koppeltabellen voor IFRS en US GAAP; de bouwer kiest ze met bronbewijs |
| Wat uit een bedrag of grens volgt voor verschil, percentage en rendement | Analyse, ongewijzigd |
| Weergave | Rapportage, ongewijzigd |

De opgeslagen jaarcijfers worden opnieuw genormaliseerd volgens de bestaande werkwijze.

**Bij botsing.** De regel gaat voor een voorbeeldbedrag; de bouwer meldt het verschil. De bestaande volgorde gaat
voor de nieuwe bewijzen. Een onderneming waar geen van beide bewijzen slaagt, houdt elk bedrag, elke grens en elke
reden. Er komt geen regel per onderneming.

## Acceptatietest eigenaar

Te bewijzen met de leveringen in de gedeelde broncache en de koersen van 30 december 2026. De acceptatie gebruikt
het bewijs van de bouwer voor dezelfde versie.

1. **Genuine Parts.** Het dividend over 2021–2025 is 465,6, 495,9, 526,7, 554,9 en 563,8 mln USD, zonder
   "hoogstens". In 2024 en 2025 was de uitkering 21 en 143 mln USD groter dan de kas; beide jaren tellen als
   bewezen tekort. Over 2021–2025 is de uitkering 86% van de kas. Herkomst toont bij 2025 de drie
   bedragen van de aansluiting: 134.355, 572.778 en 143.291 duizend USD.
2. **ASML.** De uitkering is 31% van de kas over 2024, 74% over 2025 en 55% over 2024–2025, zonder "hoogstens".
   Kas min uitkering is over 2021, 2022 en 2023 hoogstens 38, 23 en 264 mln EUR. Herkomst toont bij 2025 de
   2.550,3 mln EUR uit het verloop, bij de ingehouden winst.
3. **Sligro.** Het dividend over 2022–2024 is 13, 24 en 13 mln EUR, zonder "hoogstens". De inkoop blijft open.
   In 2022 en 2024 was de uitkering minstens 8 en 4 mln EUR groter dan de kas.
4. **Samsung en Alphabet blijven een bovengrens**, met dezelfde bedragen en reden als nu. Bij Samsung meldt het
   verloop over 2025 een dividend bij het minderheidsbelang en wijkt het totaal af van de kasstroom. Bij Alphabet
   ontbreekt het te betalen dividend.
5. **Het geval dat het eerst misgaat, nagebootst.** Neem Genuine Parts en verhoog het te betalen dividend op de
   balans van eind 2024 met één eenheid van het verslag. Het dividend over 2024 en 2025 is dan weer een
   bovengrens; de andere jaren blijven vast. Neem ASML en zet bij 2025 een bedrag bij het minderheidsbelang in
   het verloop. Het dividend over 2025 is dan weer een bovengrens.
6. **Shell, Ahold Delhaize en Nike** houden hun dividend, grens, bron en herkomst.

De kleinste automatische test bewaakt punt 5.

## Buiten deze stap

- **Samsung.** Het verloop splitst het dividend tussen moeder en minderheid, de kasstroom niet. Een schatting van
  het deel van de moeder is een eigen afweging en hoort bij een latere stap.
- **Alphabet.** Zonder te betalen dividend is er geen aansluiting. Het bedrag blijft een bovengrens.
- **Inkoop van eigen aandelen** die alleen als saldo of in een andere post is gemeld, zoals bij Sligro.
- **Een marge voor afronding.** Bij Nike sluit de som over 2025 en 2026 op 2 en 3 mln USD na; Nike meldt het
  dividend al rechtstreeks.
- **De kaart "Bleef er winst over voor die groei?"** Het
  [ontwerp](https://claude.ai/artifact/W2X98ue72KxySjqEuiSu7U) staat op het canvas en krijgt een eigen spec.
  Deze stap maakt daar de meeste "open" jaren vast.
- **Banken en verzekeraars** houden hun eigen route.

## Bronproef

Nagerekend op 1 januari 2027 op de jaarverslagen in de broncache, met een leesscript buiten de app. In de app
stond het dividend toen bij 20 ondernemingsjaren als bovengrens; bij 13 daarvan slaagt een van de twee bewijzen.

**Bewijs A.** Bedragen in mln van de verslagvaluta.

| | Boekjaar | Kasstroom, totaal dividend | Verloop, totaal | Verloop, bij ingehouden winst | Verloop, bij minderheidsbelang |
|---|---|---:|---:|---:|---|
| ASML | 2021 | 1.368,3 | 1.368,3 | 1.368,3 | geen kolom |
| ASML | 2022 | 2.559,8 | 2.559,8 | 2.559,8 | geen kolom |
| ASML | 2023 | 2.348,3 | 2.348,3 | 2.348,3 | geen kolom |
| ASML | 2024 | 2.452,9 | 2.452,9 | 2.452,9 | geen kolom |
| ASML | 2025 | 2.550,3 | 2.550,3 | 2.550,3 | geen kolom |
| Sligro | 2022 | 13 | 13 | 13 | geen kolom |
| Sligro | 2023 | 24 | 24 | 24 | geen kolom |
| Sligro | 2024 | 13 | 13 | 13 | geen kolom |
| Samsung | 2025 | 9.897.183 | 9.896.172 | 9.808.728 | 87.444 |

De begrippen zijn `ifrs-full:DividendsPaidClassifiedAsFinancingActivities` voor de kasstroom en
`ifrs-full:DividendsPaid` op `ifrs-full:ComponentsOfEquityAxis` voor het verloop. ASML meldt het bedrag over
2021–2024 bij `RetainedEarningsMember` en over 2025 bij `RetainedEarningsExcludingProfitLossForReportingPeriodMember`.
In de verslagen van ASML en Sligro komt geen begrip voor een minderheidsbelang voor. Samsung meldt het bedrag
van de moeder zowel bij `EquityAttributableToOwnersOfParentMember` als bij `RetainedEarningsMember`; de bestaande
regel 3 slaagt daar niet, omdat dat bedrag afwijkt van de kasstroom. Over 2024 staat bij het minderheidsbelang
10% van het totaal.

**Bewijs B, Genuine Parts.** Bedragen in duizenden USD, uit de 10-K's over 2021–2025.

| Boekjaar | Te betalen begin | Toegekend aan de moeder | Te betalen eind | Som | Betaald volgens de kasstroom |
|---|---:|---:|---:|---:|---:|
| 2021 | 114.043 | 467.482 | 115.876 | 465.649 | 465.649 |
| 2022 | 115.876 | 506.232 | 126.191 | 495.917 | 495.917 |
| 2023 | 126.191 | 533.118 | 132.635 | 526.674 | 526.674 |
| 2024 | 132.635 | 556.651 | 134.355 | 554.931 | 554.931 |
| 2025 | 134.355 | 572.778 | 143.291 | 563.842 | 563.842 |

De begrippen zijn `us-gaap:PaymentsOfDividends`, `us-gaap:DividendsPayableCurrent` en
`us-gaap:DividendsCommonStockCash` op `us-gaap:StatementEquityComponentsAxis` bij `us-gaap:ParentMember`.
Genuine Parts heeft een minderheidsbelang van 17 mln USD. In die kolom van het verloop staat alleen een eigen
begrip van het bedrijf, geen dividend.

**Tegenproef voor B.** Bij Nike, dat het dividend al rechtstreeks meldt, sluit de som over 2024 exact en wijkt zij
over 2025 en 2026 met 2 en 3 mln USD af; Nike meldt in miljoenen. De regel slaagt daar dus niet en doet geen kwaad.
Microsoft, Disney en Micron melden geen te betalen dividend als standaardpost.

**Alphabet.** Betaald 7.363 en 10.049 mln USD over 2024 en 2025. Het verslag meldt geen te betalen dividend.
Het toegekende dividend per aandelensoort is afgerond gemeld en telt over 2025 op tot 10.003 mln USD.
Het verloop heeft geen kolom voor een minderheidsbelang, maar het verslag meldt wel een minderheidsbelang
van 3.400 mln USD in geconsolideerde entiteiten.
