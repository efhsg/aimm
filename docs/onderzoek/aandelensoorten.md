# Wat is een onderneming met meer soorten aandelen waard?

Bronproef van 31 december 2026, met de code op `main`, de opgeslagen 10-K's in `proef-09k-28` en de koersen van
30 december uit de app. Bij Alphabet, Nike en Ford toont AIMM geen beurswaarde, omdat er meer dan één soort aandelen is.

## Uitkomst

**De soorten zijn op te tellen als het verslag aantoont dat ze dezelfde winst per aandeel krijgen.** De aantallen staan
per soort in XBRL op het voorblad van het 10-K. Hun som past bij het gewogen aantal waarmee de onderneming zelf haar
winst per aandeel berekent.

| | Alphabet | Nike | Ford |
|---|---:|---:|---:|
| Peildatum voorblad | 28 jan 2026 | 8 jul 2026 | 6 feb 2026 |
| Aantallen per soort (mln) | A 5.822 · B 837 · C 5.438 | A 281,4 · B 1.202,1 | gewoon 3.918,6 · B 70,9 |
| Som (mln) | 12.097 | 1.483,5 | 3.989,5 |
| Gewogen verwaterd aantal in het verslag (mln) | 12.230 | 1.481 | 3.979 |
| Verschil som | −1,1% | +0,2% | +0,3% |
| Laatste kwartaalcijfer EODHD (mln) | 12.368 | 1.487,1 | 4.076 |
| Verschil som | −2,2% | −0,2% | −2,1% |
| Winst per aandeel per soort | gelijk: 10,91 gewoon, 10,80–10,82 verwaterd | één bedrag voor alle | één bedrag voor alle |

De bestaande marge is 5%. Alle verschillen vallen daarbinnen.

## Het voorblad kan verouderd zijn

Alphabet gaf in 2026 nieuwe aandelen uit. De balans in het 10-Q van 29 oktober 2026 meldt het totaal van alle soorten rechtstreeks
in XBRL (`us-gaap:CommonStockSharesOutstanding`, zonder uitsplitsing): **12.294 mln op 30 september 2026**. Dat is 1,6% meer dan
de som van het voorblad, 0,5% boven het verwaterde aantal over 2025 en 0,6% onder het laatste kwartaalcijfer van EODHD. Nike en Ford
melden zo'n totaal niet; daar geldt het voorblad. Hun gewogen gewone aantal in het laatste 10-Q (1.483,6 en 3.990 mln) past bij de som.

Sinds juni 2026 staan bij Alphabet ook 19 mln preferente aandelen uit (`us-gaap:PreferredStockSharesOutstanding`). Zij horen niet bij de
beurswaarde van de gewone aandelen, maar kunnen wel een deel van de kas opeisen: 234 mln USD dividend in de eerste negen maanden van 2026.

## Wat de belegger erbij krijgt

| | Koers | Beurswaarde | Kasrendement laatste boekjaar |
|---|---:|---:|---|
| Alphabet, 12.294 mln aandelen | 282,05 USD | 3.468 miljard USD | hoogstens 2,1% (71.278 mln) |
| Nike, 1.483,5 mln aandelen | 32,47 USD | 48,2 miljard USD | 4,5% (2.184 mln), vóór aflossing van financiële leases |

Ford staat niet in de app; daar zijn alleen de aantallen getoetst.

## Tegenproeven

- **Berkshire Hathaway 2025.** Winst per aandeel 46.563 USD voor A en 31,04 USD voor B
  ([10-K](https://www.sec.gov/Archives/edgar/data/1067983/000119312526083899/brka-20251231.htm)). De soorten zijn niet gelijk:
  optellen zou de beurswaarde ver missen. De regel weigert terecht.
- **Visa 2025.** De som van het voorblad is 1.822 mln, het verwaterde aantal 1.966 mln: −7,3%. Dat valt maar net buiten de marge.
  De winst per aandeel verschilt wel duidelijk: 10,20 USD voor A en 40,82 USD voor C
  ([10-K](https://www.sec.gov/Archives/edgar/data/1403161/000140316125000089/v-20250930.htm),
  [persbericht](https://s1.q4cdn.com/050606653/files/doc_financials/2025/q4/Q4-2025-Earnings-Release_vF.pdf)).
  **De controle op het aantal alleen is dus niet genoeg.**

Deze bedragen komen uit zoekresultaten over de verslagen, niet uit verwerkte XBRL.

## Regel die hieruit volgt

Gebruik het nieuwste gemelde totaal van alle soorten op een balans. Ontbreekt dat, of is het ouder dan het voorblad van het laatste 10-K, tel dan de soorten
op dat voorblad op. Het aantal telt als aan alle voorwaarden is voldaan:

1. Het verslag meldt winst per aandeel als één bedrag, of per soort met gelijke bedragen.
2. Het aantal past binnen 5% bij het gewogen verwaterde aantal in het laatste jaarverslag.
3. Het aantal past binnen 5% bij het laatste kwartaalcijfer van EODHD.

Anders blijft de beurswaarde open met de reden. Alle begrippen zijn standaard-XBRL; er is geen uitzondering per onderneming.

## Grenzen

- **Verschil in verwaterde winst.** Bij Alphabet wijken de soorten 0,02 USD af door de verwatering. Vergelijk daarom de gewone
  winst per aandeel, die gelijk is.
- **Eén koers voor alle soorten.** Alphabet C heeft een eigen koers en is 45% van het aantal. Een koersverschil van 1% tussen A
  en C geeft 0,45% verschil in beurswaarde. Soort B heeft geen beurskoers.
- **Leeftijd.** Zonder gemeld totaal komt het aantal uit het 10-K en kan het ruim een jaar oud zijn. De levering bevat geen 10-Q-voorbladen.
  Controle 3 begrenst dat; de peildatum hoort bij het bedrag zichtbaar te zijn.
- **Europa.** Geen ESEF-verslag in deze selectie meldt aantallen per soort. De regel is daar niet beproefd.
- **Iberdrola** blijft open om een [andere reden](../../.ai/bugfix/.archive/beurswaarde-open-bij-bewezen-klasse/report.md).
