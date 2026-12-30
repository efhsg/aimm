# Bronproef: Weerbaarheid, Rendement op kapitaal en Klant en concurrentie op het cijfercontract

30 december 2026, op `28efbfc` (live). De proef leest alleen: de opgeslagen uitkomst van Verdienkracht en het antwoord
van `/api/gesprekspakket` voor de twaalf aandelen in de app, op een wegwerpkopie van de database.

## Wat de kaarten nu tonen

| Kaart | Schermcode | Cijfers over 5 jaar | Soorten | Open | Aandelen |
|---|---|---|---|---|---|
| Weerbaarheid ("Kan het bedrijf een klap aan?") | [weerbaarheid.tsx](../../../../frontend/app/verdienkracht/weerbaarheid.tsx), 498 regels | 644 | 7 | 63 | 11 |
| Rendement op kapitaal | [rendement.tsx](../../../../frontend/app/verdienkracht/rendement.tsx), 373 regels | 480 | 14 | 17, en 3 met een streepje en "open" als status | 12, ook de bank |
| Klant en concurrentie | [klant.tsx](../../../../frontend/app/verdienkracht/klant.tsx), 71 regels | 165 | 3 | 33 | 11 |

Weerbaarheid toont altijd alle beschikbare jaren tot tien, wat ik ook als periode kies. De andere twee volgen de keuze:
bij Ahold Delhaize 40 en 15 cijfers over 5 jaar, 48 en 18 over 10 jaar.

| Kaart | Soort | Aantal | Open | Grens | Voorbeeld, Ahold Delhaize 2025 |
|---|---|---|---|---|---|
| Weerbaarheid | Bedrijfsresultaat | 92 | 2 | 0 | 3.542 miljoen EUR · gerapporteerd |
| Weerbaarheid | Rente | 92 | 18 | 12 | 815 miljoen EUR · afgeleid uit meerdere posten |
| Weerbaarheid | Resultaat gedeeld door rente | 92 | 17 | 12 | 4,3 keer; vier keer het woord "verlies" bij andere aandelen |
| Weerbaarheid | Kas | 92 | 10 | 0 | 3.605 miljoen EUR · gerapporteerd |
| Weerbaarheid | Vervalt binnen een jaar | 92 | 3 | 12, en 77 een bereik | hoogstens 12.591 miljoen EUR · grens |
| Weerbaarheid | Kas gedeeld door wat binnen een jaar vervalt | 92 | 10 | 12, en 70 een bereik | minstens 0,29 keer, onzeker |
| Weerbaarheid | Financiële verplichtingen, ook later | 92 | 3 | 89 een bereik | 4.577 miljoen EUR tot 27.901 miljoen EUR |
| Rendement | Begin- en eindstand, gemiddeld kapitaal | 165 | 5 | 0 | 34.446,0, 32.295,0 en 33.370,5 miljoen EUR |
| Rendement | Bedrijfsresultaat, netto-omzet | 110 | 2 | 0 | 3.542,0 en 92.352,0 miljoen EUR |
| Rendement | Rendement, marge, omzet per 100 kapitaal | 165 | 5 | 0 | 10,61%, 3,84% en 276,75 per 100 |
| Rendement, bank | begin- en eindstand en zes eigen soorten | 40 | 8 | 0 | Bank of America 2021: 12,51% op 271.495,0 miljoen USD |
| Klant | Netto-omzet, kostprijs, kostprijs per 100 netto-omzet | 165 | 33 | 0 | 92.352 en 67.838 miljoen EUR; 73,46 |

Een grens is "minstens" of "hoogstens"; een bereik heeft twee grenzen, zoals "2.478 tot 7.952". Van wat binnen een jaar
vervalt en van alle financiële verplichtingen staat bij geen enkel aandeel één vast bedrag.

## Gevallen die de eerdere kaarten niet hadden

- **Een bereik met twee grenzen**: wat binnen een jaar vervalt ligt bij Nike in 2026 tussen 2.478 en 7.952 miljoen USD,
  en de kas dekt dat 1,14 tot 3,64 keer.
- **Een oordeel naast een verhouding**: "onzeker", "tekort", "overschot", "genoeg" of "niets vervalt". Analyse levert het
  woord, de kaart maakt er de zin van.
- **Een oordeel over de hele reeks**: het krapste jaar, de laagste ondergrens of het verliesjaar.
- **Een stel-berekening**: wat er met de rentedekking gebeurt als het resultaat opnieuw zo daalt als eerder. Bij Ahold
  Delhaize is dat een daling van 26% zoals van 2022 naar 2024. Vijf uitkomsten: een daling, verlies, geen daling, nu
  verlies, nu open.
- **Een balansstand met zijn onderdelen** in één cel: begin- en eindstand met totale activa, kortlopende verplichtingen
  en wat daarvan is afgestoten.
- **Een ontleding**: welk deel van de verandering van het rendement uit marge komt en welk deel uit omloop.
- **Een groep bronposten met een rol**: zeker financiering, kan financiering bevatten, telt niet mee, gaat eraf.

## Wat de kaarten nu zelf beslissen

- **Weerbaarheid schrijft haar hele verhaal zelf**: de openingszinnen over het krapste jaar en de kas nu, de zin per jaar,
  de zin bij de stel-berekening, de namen van zes van de zeven cijfers, de koppen boven de groepen posten, waarom iets een
  grens is en welke redenen samen op één regel staan.
- **Rendement** schrijft "Niet vast te stellen", de verwijzing "reden hierboven", de zinnen bij de ontleding en de
  opmerking dat rendement van banken en ondernemingen niet onderling vergelijkbaar is.
- **Klant** schrijft "De kostprijs per 100 is open", kiest het eerste en laatste jaar en zet het voorbehoud bij de omzet.
- Drie andere plekken gebruiken woorden van deze kaarten: de tegels op Kerncijfers, de vergelijking en Waardering lezen
  `dekkingtekst`, `kasdekkingtekst` en `kostprijsnamen`.

## Waarom een cijfer open is

| Kaart | Reden | Aantal | Bij |
|---|---|---|---|
| Weerbaarheid | Het verslag meldt alleen een saldo van rentelasten en rentebaten | 20, rente en dekking | Nike |
| Weerbaarheid | Het verslag meldt geen eigen bedrag voor geldmiddelen en kasequivalenten | 14, kas en dekking | Genuine Parts |
| Weerbaarheid | Geen opgeslagen verslag meldt de balans aan het eind van dit boekjaar | 8 | ASML, Shell |
| Weerbaarheid | Geen brutorente en geen totale financieringslasten in een standaardbegrip | 6 | TotalEnergies |
| Rendement | De begin- of eindbalans is niet bevestigd of onzeker tussen verslagen | 6 | Sligro, Bank of America |
| Klant | De publicatie vermeldt geen afzonderlijke kostprijs als XBRL-bedrag | 15 | Disney, Shell, TotalEnergies |
| Klant en Rendement | **geen reden in de cijferlijst** | 19 | Disney, Shell, TotalEnergies, Sligro |

De laatste regel is een gat. Bij Disney, Shell en TotalEnergies staat de reden wel bij "Kostprijs per 100 netto-omzet",
maar niet bij de kostprijs zelf. Bij Sligro ontbreekt boekjaar 2020; de cijferlijst zegt dat bij vier cijfers niet.
Drie gemiddelde kapitalen (Sligro 2023, Bank of America 2023 en 2024) staan in de cijferlijst als "— EUR · open" of
"— USD · open" in plaats van "open".

## Toets aan de vier criteria

De maatstaf is een betrouwbaar kwaliteitsoordeel: verdient het bedrijf genoeg op zijn kapitaal, houdt het zijn prijs vast en
kan het een klap aan?

| Criterium | Oordeel | Reden |
|---|---|---|
| 1. Permanent | deels | De uitkomst wordt bij elk gebruik opnieuw berekend. `weerbaarheid.tsx` staat nog in `nog_zelf`; rendement en klant benoemen hun cijfers via het gedeelde `bronverantwoording.tsx`, dat er ook in staat. |
| 2. Generiek | deels | De bank past in dezelfde vorm. Maar een nieuw oordeel, een nieuwe reden of een nieuwe rol van een bronpost krijgt op Weerbaarheid geen woorden zonder wijziging van de schermcode. |
| 3. Robuust | deels | Grenzen en bereiken blijven zichtbaar en elke bronpost met twijfel heeft een eigen groep. Het gat: 19 open cijfers zonder reden en de zinnen die alleen de kaart kent. |
| 4. Voldoende | voldoet voor rendement, deels voor weerbaarheid en klant | Zie de tabel. |

**Aanpassing bij 2 en 3.** Analyse levert oordeel, zin, rol van een post, reden en voorbehoud als onderdeel van het cijfer.
Elk open cijfer heeft een reden uit de uitkomst.

**Velden voor het kwaliteitsoordeel op deze kaarten**

| Doel | Veld | Bron | Volledig | Betrouwbaarheid |
|---|---|---|---|---|
| Verdient het genoeg op zijn kapitaal? | rendement op aangewend kapitaal | berekend uit resultaat en twee balansen | 53 van 55 | open als een balans tussen verslagen verschilt |
| Bank: idem | rendement op eigen vermogen vóór belasting | berekend | 3 van 5 | open in 2023 en 2024 door een onzekere balans |
| Kan het de rente betalen? | resultaat gedeeld door rente | berekend | 75 van 92 | een ondergrens als alleen totale financieringslasten bekend zijn |
| Kan het betalen wat vervalt? | kas gedeeld door wat binnen een jaar vervalt | berekend uit de balans | 82 van 92 | vaak een bereik: handelsschulden kunnen financiering bevatten |
| Houdt het zijn prijs vast? | kostprijs per 100 netto-omzet | berekend | 39 van 55 | open waar de publicatie geen kostprijs meldt |

## Wat bewust niet wordt vastgelegd

- **Een kostprijs die de publicatie niet meldt.** Een eigen indeling van kosten naar functie zou per onderneming verschillen.
- **Een splitsing van handelsschulden in financiering en overig.** Het verslag zegt dat niet; het bereik toont de twijfel.
- **De oorzaak van een verandering in rendement.** De ontleding verklaart het cijfer, niet waarom.

## Aannames en risico's voor het kwaliteitsoordeel

- **Een bereik leest snel als een getal.** Wie alleen "minstens" ziet, mist dat de kas onvoldoende kan zijn. Het oordeel
  "onzeker" moet bij het cijfer staan.
- **Totale financieringslasten zijn ruimer dan rente.** De dekking is dan een ondergrens; dat woord moet elke lezer bereiken.
- **De stel-berekening is geen verwachting.** Zij herhaalt een eerdere daling. Zonder die zin leest zij als een voorspelling.
- **De meting is van één dag** en van twaalf aandelen.
