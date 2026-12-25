# Bouwverslag 13 · Vereiste groei

## Resultaat

Op **Prijs** staat bij een reguliere onderneming de kaart "Welke groei vraagt de koers?". Zij toont hoeveel de kas blijvend moet groeien
bij 7, 8, 9 en 10% rendement, op de kas van het laatste jaar en op de gemiddelde kas, met elk voorbehoud onder de regel en de status
tegenover de rente in woorden. Ernaast staat de eigen groei van groepswinst en winst per aandeel. Eronder staan de rente met datum,
het rekenvoorbeeld bij 8%, de aanname en de bronnen. **Bekijk bedragen** geeft de invoer en de percentages met twee decimalen.
Het cijferpakket en **Bespreek deze kaart** gebruiken dezelfde uitkomst.

## Waar de beslissingen staan

| Beslissing | Plaats |
|---|---|
| Rente ophalen bij Eurostat (EUR) en US Treasury (USD) | `ophalen/rente.py` |
| Welke rente bij de kas hoort, en controle van het bestand | `normalisatie/rente.py`, `normalisatie/lezers/rente.py` |
| Volgorde van opvragen: deze maand, en zonder geldige rente de vorige | `_haal_rente` in `app.py` |
| Laatste rente per valuta, los van jaarcijfers en broncache | `Renten` in `opslag.py`, tabel `rentebronnen` |
| Vereiste groei, status tegenover de rente, deel zonder groei | `analyse/vereistegroei.py` |
| Eigen groei over vijf boekjaren | `winstgroei` in `analyse/groei.py` |
| Beeld en tekst | `frontend/app/vereistegroei.tsx` |

`PRIJSVERSIE` is 25. Opgeslagen prijzen worden bij de volgende opening bijgewerkt. Jaarstukken worden daarvoor niet opgehaald.

## Bronproef

Doorgerekend met de leveringen in de gedeelde broncache en de koersen en rentes uit de spec. Alle percentages uit de tabellen in de spec kloppen.

| Proef | Uitkomst |
|---|---|
| Shell bij 8% | 1,7245% op de kas van 2025, −1,1349% op de gemiddelde kas |
| Netflix, 63,07 USD en 5,04% rente | vijf keer "Meer dan de rente": 5,1584 en 6,1232; 5,4623, 6,4388 en 7,4153 |
| Ahold Delhaize bij 10% | 2,3648% en 3,5435% "Overschrijding onzeker"; met de ontvangsten 3,1792% |
| Eigen groei, groepswinst en per aandeel | Shell −3,19 en 3,94; Netflix 21,04 en 22,49; Ahold Delhaize 0,20 en 3,60 |

In de app van deze worktree, met koersen van 24 december 2026:

| Aandeel | Uitkomst |
|---|---|
| Alphabet A | tabel open met de reden van de beurswaarde; eigen groei en 46% zonder groei blijven staan |
| ING | geen kaart |
| NextEra | tabel open met reden; eigen groei 17,2 en 16,2% blijft staan |
| TotalEnergies | "vóór leasebetalingen en betaalde rente"; alle acht percentages "Overschrijding van de rente niet uitgesloten" |

## Netflix en ontbrekende betalingen

De kaart neemt bij Netflix de status van de tegel **Kasrendement** over: "afgeleid uit toelichting", zonder waarschuwing voor leaseaflossing. De spec volgt dit nu.
Bewijs over 2025, SEC-indiening 0001065280-26-000034: `us-gaap:LeaseCost` 710,961 miljoen USD is precies `OperatingLeaseCost` 503,637
plus `ShortTermLeaseCost` 207,324. Er zijn dus geen kosten van financiële leases. Voor 2023 en 2024 geldt dezelfde indiening, voor 2022
0001065280-25-000044 en voor 2021 0001065280-24-000030.
De status "vóór" is beproefd bij TotalEnergies, waar de betalingen werkelijk ontbreken.

## Herstel na de review

| Bevinding | Onjuiste aanname | Waar zij besliste | Herstel |
|---|---|---|---|
| R1-F1 | Rapportage mag een rekenstap herhalen om hem te tonen | het jaarbedrag bij Bekijk bedragen | Analyse levert `ontvangsten_per_jaar`, het bedrag waarmee zij rekent. Het scherm toont dat: bij Ahold Delhaize 119,6 in plaats van 120 miljoen EUR |
| R1-F2 | De datum bepaalt of een maand cijfers heeft | de keuze van de maand bij de Treasury | De inhoud beslist. AIMM vraagt deze maand op en alleen zonder geldige rente ook de vorige. Een storing stopt de opvraag. Een oudere rente vervangt nooit een nieuwere |
| R1-F3 | Wat als getal te lezen is, is een rente | de lezer, de controle na het ophalen en het lezen van een bewaard bestand | De lezer slaat een dag zonder eindig getal over en neemt de dag ervoor. Is er geen geldige dag, dan weigert de controle het bestand. Een onleesbaar bewaard bestand geeft een open rente met reden |

| Proef, met de echte bestanden van de Treasury | Uitkomst |
|---|---|
| 5 december, bestand met de dagen tot en met 4 december | 5,01% van 4 december; alleen december opgevraagd |
| 1 december, december nog leeg | 4,93% van 30 november |
| Januari 2027, waar de Treasury nu HTTP 404 geeft | 5,04% van 24 december |
| Netflix, alle waarden NaN, rente al bewaard | melding; rente van 24 december blijft, met dezelfde toets |
| Netflix, alle waarden NaN, niets bewaard of NaN bewaard | rente open met reden, percentages zonder toets |
| Ahold Delhaize bij 10% | 598 miljoen over vijf jaar is 119,6 per jaar; 3,54% en 3,18% |

Bij de drie proeven met NaN bleven koers, percentages en alle andere prijsuitkomsten gelijk. De percentages en kasvoorbehouden van Shell, Netflix,
Ahold Delhaize en TotalEnergies zijn op het scherm na het herstel ongewijzigd.

## Keuzes

- **Eigen groei** komt uit de winst zelf en niet uit de groeikaart van Verdienkracht. Die blijft open als de omzet open is, zoals bij NextEra.
  Een boekjaar dat in de jaarcijfers ontbreekt, is geen begin of eind. Doorgerekend geeft Sligro daarom 2021–2024 en noemt 2020.
- **Eén status voor alle vier de percentages** staat één keer onder de naam van de regel, zodat de tabel op een telefoon leesbaar blijft.

## Bewijs

- Standaardcontrole: 368 tests en de typecontrole slagen. Architectuur: geen schendingen. Opslagcontrole vóór het herstel: 36 van 36 leveringen; het herstel raakt die stap niet.
- `test_vereistegroei.py` bewaakt twee stille risico's: een te stellige overschrijding van de rente, en een achterhaalde of ongeldige rente als grens.
  Het toetst ook dat negatieve kas geen percentage geeft.
- Rentestoring nagespeeld bij Netflix. De laatste rente bleef met haar datum staan, koers en percentages bleven gelijk. Zonder opgeslagen rente
  bleven de percentages staan met de reden waarom niet is getoetst. Na herstel kwam de rente terug.
- Schermproef op 1280 en 375 pixels: niets schuift opzij, alle vier de kolommen zijn leesbaar.
- Een prijsuitkomst van vóór deze stap, zonder deze kaart, geeft een cijferpakket zonder de kaart en zonder fout. Zo'n oud gesprek is niet op het scherm geopend.

## Wat open blijft

- **Andere valuta dan EUR en USD** hebben geen rentebron. De percentages blijven dan staan zonder toets. Dit is alleen met een test beproefd.
- **Negatieve kas** kwam bij de beproefde ondernemingen niet voor en is alleen met een test beproefd.
- **Eurorente is een spotrente, de Amerikaanse een rente op pari**, zoals de spec vermeldt.
- **Niet geprobeerd:** een echt antwoord van een specialist over deze kaart.

`docs/ontwerp/design.md` en de README zijn bijgewerkt. De spec en de roadmap niet.
