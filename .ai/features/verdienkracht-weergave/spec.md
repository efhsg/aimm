# Verdienkracht in één oogopslag

**Status:** accepted

## Resultaat

**Wat zegt de verdienkracht over de kwaliteit van het bedrijf, en waar zit het verschil?**

Bij een reguliere onderneming zie ik in **Verdienkracht** bovenaan een strook met kerncijfers.
Elk kerncijfer heeft een vergelijkingspunt, zodat ik zonder kleur zie of het beter of slechter is.
Het [ontwerp](design.md) toont de opbouw. Alle getallen komen uit de opgeslagen analyse.

| Kerncijfer | Vergelijkingspunt |
|---|---|
| Operationele marge van het nieuwste jaar | verschil met het vorige jaar in procentpunten en het gemiddelde van de jaarmarges over de gekozen periode |
| Rendement op aangewend kapitaal van het nieuwste jaar | waarde in het eerste jaar van de gekozen periode |
| Operationele kasstroom gedeeld door groepswinst | de twee totalen over de gekozen periode |
| Vrije kasstroom volgens Morningstar van het nieuwste jaar | waarde en procentuele verandering ten opzichte van het vorige jaar |
| Prijs | de status **Nog niet berekend** |

Daaronder volgen drie kaarten. De keuze voor vijf of tien jaar geldt voor alle kaarten en kerncijfers.

- **Waar blijft elke 100 omzet?** De gestapelde staaf per jaar blijft. De omzetgrafiek wordt lager.
- **Rendement op kapitaal vóór belasting.** Eén lijngrafiek toont rendement, operationele marge
  en omzet per 100 aangewend kapitaal als index: het eerste getoonde jaar is 100. Eén zin noemt
  welk deel van de verandering van het rendement uit de marge komt en welk deel uit de omloop.
  De legenda toont per maat de echte begin- en eindwaarde. De drie losse staafgrafieken vervallen.
  Bij een ontbrekend jaar heeft de lijn een onderbreking.
- **Van winst naar kas.** De kaart begint met een waterval voor het nieuwste jaar:
  operationele kasstroom, min bruto investeringen, gelijk aan vrije kasstroom.
  Aandelenbeloning staat apart als kosten die de winst drukken zonder dezelfde kasuitgave.
  Daarnaast staat het verschil
  tussen operationele kasstroom en groepswinst per jaar als staaf vanaf één nullijn.
  Een negatief verschil loopt naar beneden. De bestaande tabel staat ingeklapt onder **Bekijk bedragen**.

Lijnen en staven onderscheiden zich ook zonder kleur, met streep- of stippelpatroon of label.
Elk getal blijft herleidbaar via **Bekijk bedragen**, met publicatie, periode en valuta.
De melding bij een ontbrekend jaar noemt in gewone taal welk jaarverslag welk bedrag mist,
zonder accessienummer. De kop noemt de afsluitmaand van het boekjaar.

## Bewezen oplossing

- **Vergelijkingspunt bij het kerncijfer.** Morningstar en Stock Analysis zetten bij een
  kerncijfer het vorige jaar of een meerjarig gemiddelde.
- **Ontleding van het rendement.** De DuPont-analyse splitst het rendement in marge en omloop.
  Voor dit [product](../../../docs/theorie/ondernemingen/rekenkader.md#historische-verdienkracht)
  gebruiken we [Angs logaritmische ontleding (LMDI)](https://doi.org/10.1016/j.enpol.2003.10.010).
  De logveranderingen tellen exact op. Zo verdelen we de rendementsverandering zonder
  restpost of keuze welke factor eerst verandert. Dit verklaart de cijfers, geen oorzaken.
- **Waterval.** Dit is de gangbare vorm voor een brug van beginbedrag naar eindbedrag.
  De hoofdmaat blijft de [vrije kasstroom volgens Morningstar](../.archive/06-winstkwaliteit/spec.md#bewezen-oplossing).

## Afbakening

Volg de [bestaande architectuur](../../../CLAUDE.md#architectuur). Analyse berekent per gekozen
periode de nieuwe vergelijkingswaarden: verschil met het vorige jaar, gemiddelde marge, index,
bijdrage van marge en omloop, kas gedeeld door winst en de verandering van de vrije kasstroom.
Rapportage toont de opgeslagen uitkomst en rondt alleen af voor weergave.

- Tel operationele kasstroom en groepswinst op volgens de [bestaande jaarselectie](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom).
  Ontbreken alleen investeringen, dan telt het jaar voor deze vergelijking nog mee.
  Toon alleen de kasverschillen van de meegetelde jaren op één schaal.
- Vergelijk de vrije kasstroom van het nieuwste en het vorige boekjaar alleen bij dezelfde
  valuta en dezelfde activiteiten. Bij 16 EUR gevolgd door 16 USD vervallen verschil,
  richting en groeipercentage. Toon beide bedragen met valuta en vermeld de reden.
- Gebruik voor elke index het eerste getoonde jaar. Zonder positieve basis vervalt alleen
  die index. Toon werkelijke jaarwaarden, ook verliezen, en laat negatieve indices in beeld.
- Deel voor kas per winst alleen door positieve totale groepswinst en voor procentuele
  kasstroomgroei alleen door positieve vrije kasstroom van vorig jaar. Van −100 naar −50
  is een verbetering met 50. Geef bijdragen alleen bij positieve begin- en eindwaarden
  van alle drie maten en een veranderd rendement. Verdubbelt de marge bij halve omloop,
  dan blijft het rendement gelijk en zijn er geen procentuele aandelen in de verandering.
- Ontbreekt een vereist eindpunt of is de verhouding onbruikbaar, vermeld dan de reden
  bij die vergelijking. Behoud bedragen met valuta en afzonderlijk vaststelbare ontwikkelingen,
  inclusief de richting waar die vaststaat.
  Toon bestaande waarschuwingen per maat en jaar bij de grafiek. Benoem ook in de verklaring
  hoe bijvoorbeeld een herziening, valutawissel of niet-aansluitende balans de vergelijking
  beperkt. Schrijf zo'n verschil niet zonder voorbehoud toe aan de bedrijfsvoering.

Geen nieuwe brongegevens of definities. Niet in deze stap:

- **Rendement op operationeel kapitaal en de verdeling van het aangewend kapitaal over kas en
  overige activa.** Die vragen eerst een definitie in het rekenkader en nieuwe balansposten.
  Het [ontwerp](design.md#volgende-stap) toont waar ze komen.
- **Vereiste marge, koers en waarde per aandeel.** Die horen bij stap 07, 13 en 14 van de
  [roadmap](../../../docs/roadmap.md). Tot dan toont alleen de kerncijferstrook dat de prijs ontbreekt.

Banken en verzekeraars houden hun huidige weergave.

## Acceptatietest eigenaar

### Vaste bronproef Apple

De eigenaar accepteert voor deze spec de achteraf vastgelegde Apple-proef als voldoende
onderbouwing voor de procentuele bijdragen van marge en omloop aan de rendementsverandering.

Gebruik de geconsolideerde resultatenrekening en balans van de gekoppelde 10-K’s.
Bedragen in miljoenen USD, balansstanden als activa min kortlopende verplichtingen.

| Boekjaar | Bedrijfsresultaat | Omzet | Begin | Eind |
|---|---:|---:|---:|---:|
| [2017](https://www.sec.gov/Archives/edgar/data/320193/000032019317000070/a10-k20179302017.htm) | 61.344 | 229.234 | 321.686 − 79.006 | 375.319 − 100.814 |
| [2022](https://www.sec.gov/Archives/edgar/data/320193/000032019322000108/aapl-20220924.htm) | 119.437 | 394.328 | 351.002 − 125.481 | 352.755 − 153.982 |
| [2026](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm) | 158.063 | 478.834 | 359.241 − 165.631 | 404.548 − 169.915 |

Neem voor de operationele kasstroom de vergelijkende kasstroomoverzichten van
[2019](https://www.sec.gov/Archives/edgar/data/320193/000032019319000119/a10-k20199282019.htm)
(64.225, 77.434, 69.391), 2022 (80.674, 104.038, 122.151),
[2024](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm)
(110.543 voor 2023) en 2026 (118.254, 111.482, 145.097). Voor 2017 gebruikt
deze proef dus de latere 64.225 in plaats van de oorspronkelijke 63.598.
De laatste vijf jaren sluiten aan bij [Stock Analysis](https://stockanalysis.com/stocks/aapl/financials/cash-flow-statement/).

| Wat ik zie | 10 jaar (2017–2026) | 5 jaar (2022–2026) |
|---|---|---|
| Operationele marge 2026 | 33,0%, +1,0 procentpunt, gemiddeld 28,9% | 33,0%, +1,0 procentpunt, gemiddeld 31,3% |
| Rendement op aangewend kapitaal 2026 | 73,8%, in 2017 23,7% | 73,8%, in 2022 56,3% |
| Operationele kasstroom / groepswinst | 118,0% bij 1.003.289 tegenover 849.948 | 113,6% bij 607.527 tegenover 534.719 |
| Vrije kasstroom 2026 | 136.056 miljoen USD, +38% ten opzichte van 98.767 | gelijk |
| Index 2026: rendement / omloop / marge | 311 / 252 / 123 | 131 / 120 / 109 |
| Bijdrage aan de verandering van het rendement | omloop 81,5%, marge 18,5% | omloop 68,2%, marge 31,8% |

Controleer onafhankelijk van de index met de ongeronde broncijfers. Deel het bedrijfsresultaat
door het gemiddelde kapitaal voor het rendement. Vermenigvuldig de margeverandering in
procentpunten met het gemiddelde van beide omloopsnelheden (omzet per 1 kapitaal).
Deel door de rendementsverandering in procentpunten. Deze controle, het gemiddelde van
beide mogelijke volgorden, geeft voor marge en omloop 19,5% en 80,5% over tien jaar
en 31,8% en 68,2% over vijf jaar. Het verschil van één procentpunt over tien jaar komt
doordat deze controle het gezamenlijke effect van de twee veranderingen gelijk verdeelt.
LMDI verdeelt het naar verhouding van de logveranderingen.

De waterval eindigt in 2026 bij 145.097 − 9.041 = 136.056. Aandelenbeloning van
13.789 staat apart. Alleen in 2025 staat het verschil met de groepswinst onder nul (−528).
Zoals in [stap 06](../.archive/06-winstkwaliteit/spec.md#acceptatietest-eigenaar) blijft
de aanvullende vergelijking open wegens onbekende aflossing op financiële leases.
De vrije kasstroom en de operationele vergelijking blijven voor alle tien jaren zichtbaar.

### Schermproef met de actuele levering

Open **Verdienkracht** voor Apple en Ahold Delhaize na **Opnieuw ophalen**. Wissel tussen
vijf en tien jaar. Controleer dat de periode bij de kerncijfers en kaarten meewisselt.
Vergelijk via **Bekijk bedragen** de begin- en eindwaarden en de totalen van operationele kasstroom en groepswinst
met de opgeslagen jaarbedragen voor de vermelde jaren. Controleer de reden voor elk hiaat.
Zonder kleur blijven de drie lijnen, de richting van de verschillen en de afzonderlijke
toelichting op aandelenbeloning herkenbaar.
