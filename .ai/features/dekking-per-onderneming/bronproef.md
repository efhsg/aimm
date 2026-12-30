# Bronproef dekking · 30 december 2026

Eén keer uitgevoerd met de code op `main` (analyseversie 58), zonder netwerk en met de gedeelde broncache
alleen-lezen. Voor 32 ondernemingen is de nieuwste levering in het register gebruikt, en anders die uit de lijst
`proef-09k-28`. Prijs komt uit de opgeslagen uitkomsten van de twaalf aandelen in de app, met koersen van
29 december.

## Hele broncache: 22 reguliere ondernemingen

Laatste vijf boekjaren per onderneming, dus 110 jaren per vraag. Een antwoord mag een voorbehoud hebben.

| Vraag | Jaren beantwoord | Alle vijf jaren | Open in het laatste jaar |
|---|---|---|---|
| Winst per aandeel | 110 | 22 | – |
| Marge | 99 | 19 | LVMH, NextEra |
| Rendement | 90 | 15 | Airbus, LVMH, NextEra |
| Rentedekking | 84 | 15 | Apple, TotalEnergies, LVMH, Nike, NextEra |
| Kas tegenover verplichtingen | 57 | 8 | Heineken, Apple, Shell, UnitedHealth, TotalEnergies, Philip Morris, Iberdrola, NextEra, GPC, Ahold Delhaize |
| Kas tegenover winst | 56 | 5 | Heineken, Apple, Shell, UnitedHealth, LVMH, Micron, NextEra, Sligro, Ford, GPC, ASML |

- **De kasvragen zijn het grootste gat.** Omzet, resultaat en winst per aandeel staan bijna overal vast.
- **Kas tegenover verplichtingen** blijft meestal open omdat de bekende grenzen aan beide kanten van 1 liggen.
- **Kas tegenover winst** blijft om verschillende redenen open: alleen een bovengrens bekend (onder meer Ford en
  Heineken), aflossing van financiële leases (Apple, GPC) of ontvangsten die niet zijn in te delen (Shell).
- **Bij Ahold Delhaize staat Kas tegenover winst in alle vijf jaren vast.** De ontvangsten raken daar alleen de
  prijs. Het open punt bij kwaliteit is Kas tegenover verplichtingen.

## Banken en verzekeraars

| Groep | Laatste jaar | Eerdere jaren open |
|---|---|---|
| ABN AMRO, Bank of America, ING, Nordea, Santander | Marge en rendement bij alle vijf beantwoord | Marge 3 en rendement 5 van 25 jaren |
| NN, Sampo | Beide beantwoord | 1 tot 2 jaren per maat |
| Travelers, Progressive | Beide open: US GAAP kent geen vergelijkbare grondslag voor verzekeringsdiensten, of de groepswinst ontbreekt | Vrijwel alle |
| Tryg | Geen geconsolideerde XBRL-jaarcijfers | Alle |

## De twaalf aandelen in de app

V = vast, B = voorbehoud, O = open. De letters gaan van oud naar nieuw.

| Aandeel | Marge | Rendement | Kas / winst | Rente | Kas / verplichtingen | Kasrendement |
|---|---|---|---|---|---|---|
| Ahold Delhaize | VVVVV | VVVVV | VVVVV | VVVVV | OOOOO | B |
| Alphabet | VVVVV | VVVVV | VOVVV | VVVVV | VVVVV | O |
| ASML | VVVVV | VVVVV | OOVOO | BBBBB | VVVVV | V |
| Bank of America | VBBVV | VVOOV | n.v.t. | n.v.t. | n.v.t. | n.v.t. |
| Disney | VVVVV | BBBBB | OVVVV | VVVVV | OOVVV | V |
| GPC | VVVVV | VVVVV | OVVVO | VVVVV | OOOOO | V |
| Micron | VVVVV | VVVVV | OOOOO | VVVVV | VVVVV | B |
| Netflix | VVVVV | VVVVV | VVVVV | VVVVV | OVVVV | V |
| Nike | VVVVV | VVVVV | VVOOV | OOOOO | VVVVV | O |
| Shell | VVVVV | BBBBB | OVVVO | VVVVV | OOOOO | B |
| Sligro | OVVVV | OVVOV | OOOOO | OBBBB | VVVVV | O |
| TotalEnergies | VVVVV | BBBBB | OOOVV | OOOOO | OOOOO | V |

Koers / winst staat bij alle twaalf vast. Winst per aandeel is in alle jaren beantwoord bij de elf reguliere
ondernemingen; of een boekjaar van 53 weken daar een voorbehoud geeft, is niet nagegaan.

## Wat de cijfervorm nu wel en niet geeft

- `toets` geeft bij Kas tegenover verplichtingen al `overschot`, `tekort` of `onzeker`. Wie elk bereik een
  voorbehoud noemt, maakt ook Alphabet onzeker.
- Shell, TotalEnergies en Disney krijgen hun voorbehoud bij rendement uit `jaargrenzen`, niet uit het cijfer zelf.
- Bij Micron, Sligro, LVMH en NextEra ontbreekt `conclusie` in elk jaar van `kaskaart`, omdat geen jaar meetelt.
  Bij Micron en Sligro is nagegaan dat de reden in de tegel Kas tegenover winst staat.
- Alleen Bank of America is als bank ook op Prijs getoetst.
