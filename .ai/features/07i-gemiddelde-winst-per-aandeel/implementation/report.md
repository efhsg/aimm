# 07i · Gemiddelde winst per aandeel van het laatste boekjaar — bouwverslag

## Resultaat

Op **Prijs** deelt het punt "gemiddeld" de koers door de gemiddelde winst voor gewone aandeelhouders, per aandeel van het
laatste boekjaar. De staven tonen de winst van elk jaar per aandeel van dat boekjaar. Eén zin zegt hoeveel de laatste winst
van het gemiddelde afwijkt. **Bekijk bedragen** toont per jaar de gemelde winst per aandeel, de winst, het aantal aandelen en
de deling, met **Herkomst**. Het cijferpakket gebruikt dezelfde onderdelen en noemt hetzelfde punt, dezelfde zin en status.

| Beslissing | Plaats |
|---|---|
| Winst uit het eigen of anders het volgende verslag (`aanvulling`), alleen in de boekjaren van Prijs | [aandeelhouders.py](../../../../backend/aimm/normalisatie/ondernemingen/aandeelhouders.py) |
| Winst en aantal zoals in kaart 11 | [kapitaalallocatie.py](../../../../backend/aimm/analyse/kapitaalallocatie.py) |
| Gemiddelde, verschil, `≈` en grenzen | [gemiddeldewinst.py](../../../../backend/aimm/analyse/gemiddeldewinst.py) |
| Zelfde begrip, aandelenbasis en koers | [prijs.py](../../../../backend/aimm/analyse/prijs.py) |
| Weergave | [gemiddeldewinst.tsx](../../../../frontend/app/gemiddeldewinst.tsx), [prijs.tsx](../../../../frontend/app/prijs.tsx) |

Een aanvulling staat apart van de bestaande bedragen, zodat Verdienkracht en kaart 11 gelijk blijven. Openen van **Prijs**
rekent een opgeslagen uitkomst opnieuw uit de opgeslagen leveringen.

## Herstel: welke aanname niet gold

| Bevinding | Aanname | Waar zij besliste | Nu |
|---|---|---|---|
| R1-F1 | Zonder herkenbare post voor beëindigde activiteiten omvat de winst alleen voortgezette activiteiten | Prijs: elk jaar in het gemiddelde. Prijs en kaart 11: het afgeleide aantal aandelen en de vergelijkbaarheid van winst en winst per aandeel | Normalisatie legt bewijs vast (`voortgezet`). Eén regel in `kapitaalallocatie.py` beslist voor Prijs en kaart 11; zonder bewijs blijft het jaar of het aantal open met de reden |
| R1-F2 | Elk later verslag mag een ontbrekende winst aanvullen | De aanvulling in `aandeelhouders.py` | Alleen het verslag over het jaar zelf of het volgende jaar. Elke publicatie en periode wordt eenmaal genormaliseerd |
| R2-F1 | Het verslag dat de winst per aandeel van een jaar levert, is ook de juiste bron voor de winst van dat jaar | De gewone selectie in `aandeelhouders.py`: `Winsten.bruikbaar` neemt de winst per aandeel zo nodig uit elk later verslag en de winst ging mee. Vandaar naar het gemiddelde, het punt, de staven, de zin en het verschil | De winst voor Prijs komt uit het eigen verslag, anders uit het volgende, anders blijft het jaar open met de reden. `aandeelhouders.py` beslist dat op één plaats |
| Omvang van de aanvulling | De winstkeuze voor Prijs geldt voor elk opgeslagen boekjaar en krijgt altijd een eigen kopie | `aandeelhouders.py`: tien boekjaren in plaats van vijf, ook als het bedrag er al stond. Zo kreeg Alphabet extra winsten over 2016 en 2017 | Alleen de vijf boekjaren van Prijs, en alleen als het eigen of het volgende verslag iets anders geeft dan de bestaande winst |
| R1-F3 | Een percentage heeft altijd een richting | De rij in **Bekijk bedragen** | Bij een onzekere richting staat er geen percentage, maar dezelfde zin als in de tegel |

**Waarom kaart 11 haar bron houdt.** Kaart 11 deelt winst door winst per aandeel en heeft beide uit één verslag nodig. Haar bedragen blijven
daarom staan. Volgt de winst per aandeel een ander verslag dan dat over het jaar zelf en geeft het eigen of
volgende verslag een andere winst, dan legt Normalisatie die voor Prijs apart vast. Is de winst gelijk, dan gebruikt Prijs de
bestaande bronpost. Het aantal aandelen van het laatste boekjaar blijft uit één verslag komen.

**Het bewijs voor voortgezette activiteiten** is een gemelde winst uit voortgezette activiteiten die gelijk is aan de hele winst. Ontbreekt
die post, dan moet de winst vóór belasting min de belasting op voortgezette activiteiten exact de hele winst geven. Een verkoopwinst
onder een eigen begrip laat die som niet sluiten. Shell sluit in elk jaar van 2019 tot en met 2025, bijvoorbeeld 29.756 − 11.637 = 18.119
miljoen USD over 2025. De twee posten staan bij Shell onder **Herkomst**. Normalisatie
legt het bewijs alleen vast bij een jaar met zo'n winst per aandeel, en in alle jaren van Prijs zodra het voor één daarvan geldt.

## Bewijs

**Reviewproeven**

- **R1-F1.** Winsten van 100, 100 en 300 miljoen met een verkoopwinst van 200 onder een eigen begrip: 2025 telt niet mee en het afgeleide
  aantal is open, met de reden. Twee jaren blijven over, te weinig voor een gemiddelde. Zonder het bewijs over 2025 is bij Shell ook
  het punt open; zonder dat over 2023 valt alleen dat jaar weg.
- **R1-F2.** Het verlies over 2023 staat alleen in het verslag over 2025: geen aanvulling. Staat het in dat over 2024, dan wel.
  Twee en drie normalisaties, elk voor een andere publicatie of periode.
- **R2-F1.** Nagebouwd op de cijfers van Netflix, met in elk jaar dezelfde winst en over 2023 alleen in het verslag over 2025 een
  winst per aandeel, met een herzien verlies van tweemaal die winst. Meldt het eigen verslag de winst, dan blijft die staan en is het verschil
  met het gemiddelde 0%. Meldt alleen het verslag over 2024 haar, dan telt dat bedrag. Meldt alleen dat over 2025 haar, dan telt 2023
  niet mee, met de reden. Melden de verslagen over 2024 en 2025 hetzelfde bedrag, dan telt de bestaande bronpost en komt er niets bij.
- **R1-F3.** Winsten van 100, 101 en 101 miljoen met een marge van een half miljoen: tegel en **Bekijk bedragen** tonen beide "Of de winst
  over 2025 boven of onder het gemiddelde over 2021–2025 ligt, is door afronding niet vast te stellen." De uitkomst is in het scherm van
  Shell gezet, vandaar die jaren.

**Bronproef van de spec**, opnieuw genormaliseerd uit de broncache, met de koersen van de app op `main`:

| Aandeel | Gemiddeld | Punt | Laatste winst tegenover het gemiddelde |
|---|---:|---:|---:|
| Shell Amsterdam, 23 december | 3,8919 USD | 12,54 | −22,9% |
| Ahold Delhaize, 24 december | 2,3617 EUR | 15,46 | +5,9% |
| Alphabet A, 22 december | 7,2296 USD | 40,1 | +49,5% |
| Netflix, 23 december | 1,5981 USD | 40,5 | +58,2% |
| Disney, 22 december | 3,7264 USD | 35,5 | +51,0% |
| Micron, 23 december | 16,997 USD | 45,4 | +337% |

**Sligro**, genormaliseerd uit levering `20f46251510c`: 2020 telt mee met −70 miljoen EUR, uit het verslag over 2021 (feit `f17174`).
Het gemiddelde is 0,0855 EUR. Bij 9,13 EUR geeft dat 106,8; in de testomgeving stond de koers op 9,50 EUR en het punt op ≈ 111.

**Scherm**, in de testomgeving met leveringen uit de broncache en koersen van 24 december: Shell (Londen), Ahold Delhaize, Micron,
Sligro, Netflix en ING op 1280 px; Shell, Micron en Sligro ook op 375 px. Geen scriptfouten en geen horizontale overloop.
Bij Shell Londen toont het scherm ≈ 12,6; de notering in Amsterdam is alleen in de berekening beproefd.

**Nagebootste situaties**, op de echte cijfers van Shell en Netflix en bekeken in het scherm: een splitsing na het laatste boekjaar,
verlies in het laatste jaar met een gemeld en met een afgeleid aantal, een bovengrens op een winst, een ontbrekend jaar, twee jaren
en een uitkomst uit een gesprek van vóór deze stap.

**Controles**

- `sh scripts/vergelijk.sh 370d911`: 20 leveringen. Geen bestaand bedrag en geen uitkomst van Verdienkracht verschilt. Er komt
  geen winst bij, ook niet bij Alphabet. Naast `publicatiekeuze` zijn er 203 toegevoegde velden, alle bij Shell; daarom eindigt de
  opdracht met status 1.

| Wat overblijft | Waar | Waarom nodig |
|---|---|---|
| Winst over 2020, −70 miljoen EUR | Sligro (buiten `loop-65`) | De winst ontbrak; het verslag over 2021 meldt haar |
| Bewijs `voortgezet`, 2021–2025 | Shell | Zonder dit bewijs telt een jaar niet mee op Prijs |
| Bewijs `voortgezet`, 2019–2020 | Shell | Zonder dit bewijs verandert kaart 11, die deze jaren ook gebruikt |
| Bewijs `voortgezet`, 2016 | NextEra (buiten `loop-65`) | Alleen over dat jaar betreft de winst per aandeel voortgezette activiteiten |

  Dit zijn alle aanvullingen bij de 32 ondernemingen in de broncache. Een los onderdeel uit de jaarrekeningrijen volstaat niet als bewijs
  voor Shell: die rijen kunnen uit een later verslag komen dan de winst.
- De lijst `loop-65` bevat Sligro, Netflix en Micron niet. Vóór dit herstel is hun reeks los vergeleken met die op `main`: alleen
  `publicatiekeuze` verschilde, en bij Sligro kwam de aanvulling voor 2020 erbij. Na het herstel zijn hun winsten en uitkomsten gelijk.
- Backendtests: 355 geslaagd. `architectuur.sh`: geen schendingen. `opslagcontrole.sh`: 36 van 36 leveringen.
- Nieuwe test: een later verslag verdringt de winst van een jaar niet, terwijl kaart 11 winst en winst per aandeel uit één verslag houdt.
- Nieuwe test: het bewijs dat de winst alleen voortgezette activiteiten omvat.
- Nieuwe test: de richting van "minstens" en "hoogstens" bij een gemeld en een afgeleid aantal. Een omgekeerde grens valt anders
  niet op. De bestaande test van het oude gemiddelde bewaakt nu alleen nog de aandelenbasis van de gemelde winst per aandeel.

## Resterende risico's

- Onder de ondernemingen in de broncache melden Shell, Iberdrola en (over 2016) NextEra een winst per aandeel uit alleen voortgezette
  activiteiten. Alleen het gemiddelde van Shell is beproefd. Iberdrola meldt elk jaar beëindigde activiteiten, zodat haar gemiddelde
  open hoort te blijven; haar prijs is niet opgehaald.
- De som voor voortgezette activiteiten moet exact sluiten. Een verslag met een afrondingsverschil laat het jaar open.
- **Bekijk bedragen** kan naast de winst uit het eigen verslag een gemelde winst per aandeel uit een later verslag tonen. Die telt niet mee
  in het gemiddelde; **Herkomst** noemt haar verslag.
- De nagebootste situaties zijn niet met een echte publicatie bevestigd.
- Een afgeleid aantal aandelen erft de onzekerheid van de laatste winst. Het scherm noemt dat bij het punt en bij de staven.

De schetsen van Shell (ook telefoon), Netflix en Sligro, het ontwerp, de README en de roadmap volgen de nieuwe berekening.
