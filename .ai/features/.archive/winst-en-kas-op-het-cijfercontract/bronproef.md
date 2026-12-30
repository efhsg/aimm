# Bronproef: Winst en kas en Brug van winst naar kas op het cijfercontract

30 december 2026, op `532e74d` (live). De proef leest alleen: de opgeslagen uitkomst van Verdienkracht en het
antwoord van `/api/gesprekspakket` voor de twaalf aandelen in de app, op een wegwerpkopie van de database.

## Wat de kaarten nu tonen

| Kaart | Schermcode | Cijfers over 5 jaar | Soorten | Aandelen met de kaart |
|---|---|---|---|---|
| Winst en kas ("Wordt de winst ook kas?") | [winstkwaliteit.tsx](../../../../frontend/app/verdienkracht/winstkwaliteit.tsx), [kasmaat.ts](../../../../frontend/app/verdienkracht/kasmaat.ts) | 715 | 14 | 11 |
| Brug van winst naar kas ("Waardoor verschilt de kas van de winst?") | [kasbrug.tsx](../../../../frontend/app/verdienkracht/kasbrug.tsx) | 645 | 98 | 9 |

Bank of America heeft geen van beide. Over 10 jaar heeft Ahold Delhaize 78 en 84 cijfers in plaats van 65 en 70:
deze kaarten volgen de gekozen periode.

**Winst en kas**, per boekjaar:

| Soort | Aantal | Open | Grens | Merk `≈` | Voorbeeld, Ahold Delhaize 2021 |
|---|---|---|---|---|---|
| Groepswinst | 55 | 5 | 0 | 0 | 2.246 miljoen EUR · gerapporteerd |
| Operationele kasstroom | 55 | 1 | 0 | 0 | 5.468 miljoen EUR · gerapporteerd |
| Verschil vóór investeringen | 55 | 6 | 0 | 0 | 3.222 miljoen EUR · berekend |
| Bruto investeringen | 55 | 3 | 17 | 0 | 2.371 miljoen EUR · gerapporteerd |
| Vrije kasstroom volgens Morningstar | 55 | 3 | 17 | 0 | 3.097 miljoen EUR · berekend |
| Betaalde rente | 55 | 11 | 0 | 0 | 138 miljoen EUR · gerapporteerd |
| Ontvangen rente, ontvangen dividend, saldo | 165 | 4 | 0 | 0 | 16, 28 en −94 miljoen EUR |
| Leasebetalingen of aflossing van financiële leases | 55 | 26 | 0 | 5 | 1.569 miljoen EUR · gerapporteerd |
| Kas na leases en rente | 55 | 6 | 14 | 5 | 1.434 miljoen EUR · berekend |
| Niet in te delen ontvangsten | 55 | 3 | 0 | 0 | 103 miljoen EUR · gerapporteerd |
| Aandelenbeloning (toelichting) | 55 | 15 | 0 | 0 | 48 miljoen EUR · gerapporteerd |

**Brug van winst naar kas** toont per boekjaar de groepswinst, de operationele kasstroom en daartussen de posten
van het kasstroomoverzicht onder de naam die de publicatie ze geeft. Van de 98 soorten zijn er 96 zulke posten,
zoals "Adjustments for depreciation and amortisation expense" bij Ahold Delhaize (+3.068 miljoen EUR over 2021).

## Gevallen die de eerdere kaarten niet hadden

- **Een conclusie in woorden boven de cijfers**: "Minder kas dan winst", "Meer kas dan winst", "Evenveel kas als
  winst" of open, over de periode en per jaar. Analyse levert een code, de kaart kiest de woorden.
- **Een totaal over de periode** naast de jaren: "Opgeteld over 2021–2025" met per post het bedrag, de grens en hoe
  het is vastgesteld. Het staat alleen in een zin onder Bekijk bedragen.
- **Een post met de naam van de publicatie.** De brug heeft geen vaste lijst begrippen; elke onderneming heeft haar
  eigen posten, en een eigen begrip van de onderneming hoort erbij.
- **Een waterval per jaar** ("Wat blijft over in 2025?") waarvan de uitkomst de kop en de staven noemt.
- **Een bedrag dat al in een ander bedrag zit**: "al in operationele kasstroom" bij rente of leases.
- **Een cijfer uit een andere publicatie dan de rest van het jaar**: de groepswinst kan uit een ander verslag en in
  een andere valuta komen dan de kasstroom.

## Wat de kaarten nu zelf beslissen

- **De woorden bij de conclusie** en bij de reden waarom zij open is: `kasmaat.ts` vertaalt de codes `grens`,
  `ontvangsten` en `betalingen` naar zinnen en kiest enkelvoud of meervoud.
- **Welk feit één keer genoemd wordt.** `begrenzing` laat een ontbrekende betaling weg bij het getal als zij al bij
  de open conclusie staat.
- **De zinnen bij de kas van één jaar**: "Vóór … : niet bekend en niet afgetrokken", "Een deel van de ontvangsten is
  niet in te delen", "Alleen een bovengrens bekend".
- **De status van een bedrag op het scherm** komt uit een lijst merktekens die de kaart aan elkaar rijgt.
- De cijferlijst van het gesprek leest beide kaarten uit via `cijfer(…)`; beide bestanden staan nog in de lijst
  `nog_zelf` van regel A6 in de architectuurcontrole.

De namen van de bedragen komen al uit de uitkomst (`winstkwaliteit.regels`).

## Waarom een cijfer open is

De grootste redenen; Winst en kas heeft 83 open cijfers.

| Kaart | Reden | Aantal | Bij |
|---|---|---|---|
| Winst en kas | Geen afzonderlijke XBRL-post | 24 | Shell, Sligro, TotalEnergies |
| Winst en kas | Geen verslag over dit boekjaar meldt de aflossing van financiële leases | 7 | Alphabet, Genuine Parts, Micron |
| Winst en kas | De toelichting noemt een leasebetaling zonder het financieringsdeel; de leningrente is niet apart bevestigd | 10 | ASML |
| Winst en kas | Het verslag licht zijn leasekosten niet sluitend toe | 5 | Nike |
| Winst en kas | De nettowinst sluit niet aantoonbaar aan op de winststaat en de operationele kasstroom | 8 | Micron |
| Brug van winst naar kas | **geen reden in de cijferlijst** | 36 | ASML, Genuine Parts, Nike |

De laatste regel is een gat: 36 open posten van de brug hebben in de cijferlijst geen enkele toelichting. Of de kaart
de reden wel toont, is niet nagelezen.

## Toets aan de vier criteria

De maatstaf is een betrouwbaar kwaliteitsoordeel: wordt de winst ook kas, en waardoor verschilt zij?

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | deels | De uitkomst wordt bij elk gebruik opnieuw berekend. Beide schermbestanden staan nog in `nog_zelf`; na deze stap kunnen ze eraf. |
| 2. Generiek | deels | De namen komen uit de uitkomst en de brug volgt de posten van de publicatie. Maar een nieuwe reden of conclusie bij Analyse krijgt op de kaart geen woorden zonder wijziging van `kasmaat.ts`. |
| 3. Robuust | deels | Een grens blijft een grens en een ontbrekende betaling staat erbij. Het gat: 36 open posten van de brug zonder reden in de cijferlijst, en de reden van een open conclusie die alleen de kaart formuleert. |
| 4. Voldoende | voldoet voor de vraag of winst kas wordt, deels voor leases en rente | Zie de tabel. |

**Aanpassing bij 2 en 3.** Analyse levert conclusie, reden, voorbehoud en status als onderdeel van het cijfer. Elke
open post krijgt zijn reden uit de uitkomst en zij staat overal bij het cijfer.

**Velden voor het kwaliteitsoordeel op deze kaarten**

| Doel | Veld | Bron | Volledig bij elf ondernemingen, vijf boekjaren | Betrouwbaarheid |
|---|---|---|---|---|
| Hoeveel winst? | groepswinst | XBRL, winst-en-verliesrekening | 50 van 55 | open waar zij niet aansluit op de kasstroom |
| Hoeveel kas uit bedrijfsvoering? | operationele kasstroom | XBRL, kasstroomoverzicht | 54 van 55 | rechtstreeks gemeld |
| Wat kosten de bedrijfsmiddelen? | bruto investeringen | XBRL | 52 van 55, waarvan 17 een grens | een grens als een investeringspost niet is in te delen |
| Wat blijft over na leases en rente? | kas na leases en rente | berekend | 49 van 55, waarvan 14 een grens | leases en rente ontbreken het vaakst: 26 en 11 van 55 open |
| Waardoor verschilt kas van winst? | posten van de brug | XBRL, kasstroomoverzicht | 9 van 11 ondernemingen | de naam is die van de publicatie; 36 posten open zonder reden |

## Wat bewust niet wordt vastgelegd

- **Een Nederlandse naam voor elke post van de brug.** De publicatie noemt haar posten zelf; vertalen vraagt een
  lijst per taxonomie en verandert het oordeel niet.
- **Het groeideel van de investeringen.** De kaart zegt dat de cijfers dat niet laten zien. Herinvestering schat het.
- **Leasebetalingen uit tekst buiten de bestaande toestemming.** Waar XBRL ze niet meldt, blijft de kas een bedrag
  vóór die betaling, met de zin erbij.

## Aannames en risico's voor het kwaliteitsoordeel

- **Een kas vóór een ontbrekende betaling is te hoog.** De conclusie blijft dan open; die samenhang moet elke lezer
  bereiken, niet alleen de kaart.
- **De groepswinst uit een andere publicatie** kan een andere valuta hebben dan de kasstroom. De vergelijking is dan
  alleen in woorden mogelijk.
- **Een post die al in de operationele kasstroom zit** mag niet opnieuw worden afgetrokken. De uitkomst zegt welke;
  de kaart mag dat niet zelf afleiden.
- **De meting is van één dag** en van twaalf aandelen; de brug van een nieuwe onderneming heeft andere posten.
