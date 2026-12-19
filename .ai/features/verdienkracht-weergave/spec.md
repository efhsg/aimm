# Verdienkracht in één oogopslag

**Status:** draft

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
  Gestippeld volgt de variant na aftrek van aandelenbeloning. Daarnaast staat het verschil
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
  Met de logaritme van de verhouding tussen eind- en beginwaarde tellen beide bijdragen op tot
  de totale verandering. Het [rekenkader](../../../docs/theorie/ondernemingen/rekenkader.md#historische-verdienkracht)
  legt dezelfde vermenigvuldiging al vast.
- **Waterval.** Dit is de gangbare vorm voor een brug van beginbedrag naar eindbedrag.
  De hoofdmaat blijft de [vrije kasstroom volgens Morningstar](../.archive/06-winstkwaliteit/spec.md#bewezen-oplossing).

## Afbakening

Volg de [bestaande architectuur](../../../CLAUDE.md#architectuur). Analyse berekent per gekozen
periode de nieuwe vergelijkingswaarden: verschil met het vorige jaar, gemiddelde marge, index,
bijdrage van marge en omloop, kas gedeeld door winst en de verandering van de vrije kasstroom.
Rapportage toont de opgeslagen uitkomst en rondt alleen af voor weergave.
Zonder begin- of eindwaarde blijft een vergelijking open met de reden.
Een bijdrage van marge en omloop vereist positieve begin- en eindwaarden.

Geen nieuwe brongegevens of definities. Niet in deze stap:

- **Rendement op operationeel kapitaal en de verdeling van het aangewend kapitaal over kas en
  overige activa.** Die vragen eerst een definitie in het rekenkader en nieuwe balansposten.
  Het [ontwerp](design.md#volgende-stap) toont waar ze komen.
- **Vereiste marge, koers en waarde per aandeel.** Die horen bij stap 07, 13 en 14 van de
  [roadmap](../../../docs/roadmap.md). Tot dan toont alleen de kerncijferstrook dat de prijs ontbreekt.

Banken en verzekeraars houden hun huidige weergave.

## Acceptatietest eigenaar

Open **Verdienkracht** voor [Apple](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm)
na **Opnieuw ophalen**. Controleer de getallen per periode.

| Wat ik zie | 10 jaar (2017–2026) | 5 jaar (2022–2026) |
|---|---|---|
| Operationele marge 2026 | 33,0%, +1,0 procentpunt, gemiddeld 28,9% | 33,0%, +1,0 procentpunt, gemiddeld 31,3% |
| Rendement op aangewend kapitaal 2026 | 73,8%, in 2017 23,7% | 73,8%, in 2022 56,3% |
| Kasstroom / groepswinst | 105%: 895.766 tegenover 849.948 miljoen USD | 104%: 554.657 tegenover 534.719 miljoen USD |
| Vrije kasstroom 2026 | 136.056 miljoen USD, +38% ten opzichte van 98.767 | gelijk |
| Index 2026: rendement / omloop / marge | 311 / 252 / 123 | 131 / 120 / 109 |
| Bijdrage aan de verandering van het rendement | omloop ruim 80%, marge minder dan 20% | omloop ongeveer 70%, marge ongeveer 30% |

In de waterval van 2026 zie ik 145.097 − 9.041 = 136.056 en gestippeld − 13.789 = 122.267.
Bij het verschil tussen kasstroom en winst staat alleen 2025 onder de nullijn, met −528.

Bekijk de pagina zonder kleur, bijvoorbeeld met een grijswaardenfilter. De drie indexlijnen
en de stippelvariant blijven te onderscheiden. Open daarna Ahold Delhaize. Ontbreekt een maat,
dan staat de reden bij het kerncijfer en blijven de andere kaarten intact.
