# Bronproef: Uitkering en kas, Vereiste groei en Prijs door de jaren op het cijfercontract

29 december 2026, op de versie met de kaart Koers en jaarwinst op het contract (lus #310). De proef leest alleen: de
opgeslagen uitkomst van Prijs en het antwoord van `/api/gesprekspakket` voor de twaalf aandelen in de app, over 5 en
10 jaar, op een wegwerpkopie van de database met de gedeelde broncache alleen-lezen.

## Wat de kaarten nu tonen

| Kaart | Schermcode | Deel van de uitkomst | Cijfers bij twaalf aandelen | Soorten |
|---|---|---|---|---|
| Uitkering en kas | [uitkering.tsx](../../../../frontend/app/uitkering.tsx) | `uitkering` | 330 | 6 |
| Vereiste groei | [vereistegroei.tsx](../../../../frontend/app/vereistegroei.tsx) | `vereiste_groei` | 93 | 5 |
| Prijs door de jaren | [prijshistorie.tsx](../../../../frontend/app/prijshistorie.tsx) | `historie` | 132 | 2 |

De aantallen zijn over 5 en 10 jaar gelijk: de kaarten tonen altijd dezelfde boekjaren. Bank of America heeft geen
van de drie: een bank heeft op Prijs de kaart met boekwaarde. Sligro, Alphabet en Nike hebben minder cijfers omdat
een deel van de kaart er open is.

| Soort cijfer | Aantal | Open | Grens | Merk `≈` | Voorbeeld, Ahold Delhaize |
|---|---|---|---|---|---|
| Betaald dividend per boekjaar | 55 | 7 | 15 | 0 | 2025: 1.070 miljoen EUR · gerapporteerd |
| Betaalde inkoop van eigen aandelen | 55 | 5 | 0 | 0 | 2025: 1.008 miljoen EUR · vóór verrekening van uitgifte · gerapporteerd |
| Uitgekeerd | 55 | 4 | 19 | 0 | 2025: 2.078 miljoen EUR · dividend + inkoop · berekend |
| Kas na leases en rente | 55 | 6 | 14 | 5 | 2025: 2.378 miljoen EUR · 138 miljoen EUR aan ontvangsten niet in te delen · berekend |
| Kas min uitkering | 55 | 6 | 25 | 5 | 2025: 300 miljoen EUR · berekend; 2021: −416 miljoen EUR |
| Uitgekeerd deel van de kas | 55 | 20 | 11 | 5 | 2025: 87,38% · berekend; 2021: 129,01% |
| Vereiste groei per jaar bij een eis, op de kas over het laatste jaar | 32 | 0 | 4 | 4 | eis 8%, 2025: 0,4% · berekend |
| Vereiste groei per jaar bij een eis, op de gemiddelde kas | 28 | 0 | 4 | 4 | eis 10%, 2021–2025: 3,5% · berekend · overschrijding onzeker |
| Eigen groei per jaar van de groepswinst | 11 | 2 | 0 | 1 | 2021–2025: 0,2% per jaar · berekend |
| Eigen groei per jaar van de winst per aandeel | 11 | 0 | 0 | 2 | 2021–2025: 3,6% per jaar · berekend |
| Deel van de koers zonder groei bij een eis | 11 | 0 | 0 | 11 | eis 8%, 2025: ≈ 86% · berekend · geschat |
| Koers / winst aan een jaareinde, op de winst van het jaar zelf en van het jaar ervoor | 110 | 7 | 0 | 0 | 2025 op winst 2025: 13,8 · slotkoers 24 december 2025: 34,57 EUR ÷ 2,50 EUR |
| Laagste, middelste en hoogste | 22 | 0 | 0 | 0 | 10,57 · 13,83 · 16,60 op de winst van het jaar zelf; 10,24 · 16,18 · 23,18 op die van het jaar ervoor |

## Gevallen die de eerste twee kaarten niet hadden

- **Twee cijfers met dezelfde naam en periode.** "Laagste, middelste en hoogste" staat er twee keer; alleen de
  grondslag verschilt: de winst van het jaar zelf of van het jaar ervoor. De vorm heeft daarvoor `basis`.
- **Drie waarden in één regel.** Laagste, middelste en hoogste zijn drie cijfers. Lus #310 gaf de vorm `waarden` voor
  een regel met meer bedragen, elk met zijn eigen kenmerk.
- **Een cijfer bij een aanname van de belegger.** De vereiste groei geldt bij een rendementseis van 7, 8, 9 of 10%.
  De eis is geen periode en geen grondslag.
- **Een toets naast de waarde.** "Overschrijding onzeker" zegt of de vereiste groei boven de rente ligt. De kaart
  vertaalt daarvoor een code naar woorden.
- **Een cijfer dat op twee kaarten staat.** Betaald dividend, betaalde inkoop, uitgekeerd, kas na leases en rente en
  het uitgekeerde deel van de kas staan ook op Prijsmaatstaven: 54 keer hetzelfde begrip en dezelfde periode. Waarde,
  status en merk zijn op beide kaarten gelijk.
- **Een som over de periode met uitgesloten jaren.** De kaart beslist zelf welk jaar meetelt (`inSom`) en schrijft
  waarom een jaar buiten de som blijft.

## Wat de kaarten nu zelf beslissen

- **Uitkering en kas** stelt redenen samen uit losse velden: "kas open: …", "verhouding tot de kas open: …",
  "dividend en inkoop open: …". Zij voegt gelijke redenen samen en kiest of een jaar in de som telt.
- **Vereiste groei** schrijft de naam van elk cijfer, vertaalt de toets tegen de rente, schrijft het voorbehoud bij
  een bovengrens van de kas en de uitleg bij `≈`. Zij noemt de koersbron bij naam.
- **Prijs door de jaren** schrijft per jaar waarom een punt ontbreekt en voegt de reden van beide grondslagen samen.
  De openingsvraag schrijft het voorbehoud over het begin van de notering nog een keer.
- De cijferlijst van het gesprek leest alle drie de kaarten uit de schermweergave terug.

## Waarom een cijfer open is

| Soort | Reden | Aantal | Bij |
|---|---|---|---|
| Betaald dividend | Het verslag meldt geen afzonderlijke post voor dividend; de betaling kan in een andere post zitten | 6 | Netflix, Alphabet |
| Betaalde inkoop | Het verslag meldt geen afzonderlijke post voor inkoop van eigen aandelen | 4 | Sligro |
| Dividend, inkoop en uitgekeerd | Er is geen jaarverslag met kasstromen over dit boekjaar verwerkt | 3 | Sligro |
| Uitgekeerd | Een van beide delen is open | 3 | Sligro |
| Kas na leases en rente | De kas van Verdienkracht is dat jaar open, met haar eigen reden | 6 | Sligro, Disney |
| Kas min uitkering | Volgt uit de open kas | 6 | Sligro, Disney |
| Uitgekeerd deel van de kas | Een deel van de uitkering of de kas is open, of van de kas staat alleen een grens vast | 20 | ASML, Sligro, Micron, Alphabet, Netflix, Disney |
| Koers / winst aan een jaareinde | Verlies per aandeel; koers / winst is dan niet zinvol | 6 | Genuine Parts, Micron, Shell, Sligro |
| Koers / winst aan een jaareinde | Twee versies van het jaarverslag melden een ander bedrag en een volgend verslag ontbreekt | 1 | TotalEnergies |
| Eigen groei van de groepswinst | Open bij Disney en Micron; de reden staat niet als eerste regel in de cijferlijst en is niet nagelezen | 2 | Disney, Micron |

Analyse levert de reden van het uitgekeerde deel van de kas al zelf. Bij Micron over 2025: "Van de kas staat alleen
een bovengrens vast. Dat zij positief is, is niet bewezen; een percentage blijft daarom open." In de cijferlijst staat
die zin als laatste regel, na twintig regels over de cijfers waaruit het percentage volgt.

## Toets aan de vier criteria

De maatstaf is een betrouwbare prijsanalyse, niet volledigheid.

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | deels | De uitkomst wordt bij elk gebruik opnieuw berekend, zonder handwerk. Of een kaart op het contract blijft, bewaakt nog niets: de architectuurcontrole leest de schermcode niet. Dat volgt in een eigen stap buiten een bouwlus. |
| 2. Generiek | deels | De vorm kent geen kaart, model of bron. Maar Vereiste groei noemt de koersbron bij naam, en drie kaarten vertalen codes van Analyse naar eigen zinnen. Een nieuwe reden of bron vraagt nu een wijziging in de schermcode. |
| 3. Robuust | voldoet, met één gat | Een grens blijft een grens, een open cijfer houdt zijn reden en een jaar dat buiten de som blijft, wordt genoemd. Het gat: die redenen bereiken het gekopieerde cijferpakket alleen voor zover de schermcode ze daar herhaalt. |
| 4. Voldoende | voldoet voor uitkering en waardering door de jaren, deels voor de vereiste groei | Zie de tabel. |

**Aanpassing bij 2 en 3.** Analyse levert naam, reden, toets, voorbehoud en bron bij het cijfer. De kaarten en het
cijferpakket lezen dat ene cijfer. Wat de kaart nu al toont, staat daarna ook in het pakket en de cijferlijst.

**Velden voor de prijsanalyse op deze kaarten**

| Doel | Veld | Bron | Volledig bij elf ondernemingen, vijf boekjaren | Betrouwbaarheid |
|---|---|---|---|---|
| Wat keert het bedrijf uit? | betaald dividend, betaalde inkoop | XBRL, kasstroomoverzicht | dividend 48 van 55 (15 daarvan een bovengrens), inkoop 50 van 55 | een bovengrens als het verslag alleen het totale dividend meldt; inkoop vóór verrekening van uitgifte |
| Kan de kas dat dragen? | kas na leases en rente | berekend door Verdienkracht uit XBRL | 49 van 55 (14 een grens) | dezelfde kas, met dezelfde voorbehouden, als op Verdienkracht |
| Hoeveel van de kas gaat naar aandeelhouders? | uitgekeerd deel van de kas | berekend | 35 van 55 | open zodra een van beide open is of de verhouding geen betekenis heeft |
| Welke groei zit in de koers? | vereiste groei bij een eis | berekend uit beurswaarde en kas | 60 van 60 cellen bij de ondernemingen met de kaart | hangt af van het aantal aandelen; zonder peildatum draagt de uitkomst `≈` |
| Is die groei blijvend mogelijk? | toets tegen de rente | rentebron per valuta | niet geteld | alleen een toets, geen bedrag |
| Hoe duur was het aandeel eerder? | koers / winst aan elk jaareinde | slotkoers van de koersbron, winst uit XBRL | 103 van 110 | de slotkoers is die van de laatste handelsdag van het boekjaar |

## Wat bewust niet wordt vastgelegd

- **Dividend per aandeel op deze kaarten.** Uitkering en kas rekent met betaalde bedragen uit het kasstroomoverzicht.
  De dividendreeks per aandeel dient alleen de koersverandering op Koers en jaarwinst.
- **Een eigen rendementseis.** De vier eisen zijn vast. Een eigen aanname hoort bij Waardering.
- **Een langere historie dan de boekjaren met XBRL.** Meer jaren veranderen het beeld van laag, midden en hoog nauwelijks
  en vragen bronnen zonder standaardbegrippen.

## Aannames en risico's voor de prijsanalyse

- **De beurswaarde rust op het aantal aandelen.** Bij drie aandelen heeft dat aantal geen peildatum (Ahold Delhaize,
  Sligro, Shell). Het deel van de koers zonder groei draagt bij alle elf ondernemingen `≈`. Dat merk moet elke lezer
  bereiken.
- **Een bovengrens voor dividend** maakt het uitgekeerde deel van de kas een bovengrens. Wie het woord mist, leest een
  te hoge uitkering als feit.
- **Een jaar dat buiten de som blijft** verandert de verhouding over de periode. De reden moet bij de som staan.
- **De kas komt uit Verdienkracht.** Een voorbehoud daar geldt hier ook; de kaart mag het niet opnieuw formuleren.
- **De meting is van één dag.** De vereiste groei verschuift met elke slotkoers; de uitkering en de historie niet.
