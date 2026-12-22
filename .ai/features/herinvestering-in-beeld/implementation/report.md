# Groei en herinvestering in beeld — verslag van de bouw

## Resultaat

De kaart toont het gemiddelde verschil, twee lijnen met het verschil als band, wat vaststaat en daarna het
voorbehoud. De tabel is vervallen. De definities staan onder **Bekijk bedragen**. Analyse, normalisatie en opslag
zijn niet gewijzigd.

- `herinvestering.tsx` kiest titel, kerncijfer en teksten uit de opgeslagen analyse.
- `verschilgrafiek.tsx` tekent de lijnen, de band en de bedragen.
- `design.md` beschrijft de nieuwe vorm, de schaal en de arcering.

Keuzes binnen de spec:

- **Titel.** Een ondergrens beantwoordt de vraag alleen boven nul. Twee jaren met “minstens −40” houden de titel
  “Groei en herinvestering”.
- **Smal.** Zodra een bedrag een ander zou raken, staan de jaren onder elkaar, elk op een eigen regel. De namen staan
  dan in een legenda en “hoogstens” bij een punt wordt “≤” met uitleg. Dat gebeurt op een telefoon, en bij Apple met tien
  jaar ook op een breed scherm.
- **Tekort.** De bedragen staan aan de buitenkant van de band. Bij een tekort staat de investering dus onder haar punt.
- **Grens van de investering.** De reden van “minstens” staat onder het beeld als het verschil open is.

## Afwijking van de bronproef in de spec

De huidige analyse geeft bij drie aandelen meer bedragen dan de bronproef. Vermoedelijk komt dat door stap 09k, die al
op deze branch staat. De kaart toont ze, want ze komen uit de opgeslagen analyse. Stap 6 van de acceptatietest klopt
daardoor niet meer.

| Aandeel | Spec | Nu |
|---|---|---|
| ASML | geen bedrag, geen grafiek | Investeringen 2021–2025: minstens 1.626 · minstens 2.212 · minstens 3.142 · 3.206 · 2.710. Eén lijn, geen band |
| Sligro | geen bedrag, geen grafiek | Investeringen 2022–2024: minstens 61 · 83 · 52. Eén lijn, geen band |
| Netflix | 2022–2025 | Ook 2021: minstens 525. Daarna 408 · 349 · 440 · 688 |

## Bewijs

Beproefd in de eigen testomgeving met leveringen uit de gedeelde broncache, zonder bronvraag, in Chromium. Bedragen in miljoenen.

- **Ahold Delhaize.** +338 over 2021–2025, 2.432 tegenover 2.094. Verschillen +498, +357, +301, +155 en +378. Bij tien
  jaar toont 2020 alleen 2.659. “afgeleid uit tabel” staat één keer onder het beeld.
- **Shell.** +3.252 over 2022–2025, 21.035 tegenover 17.783. 2021 toont alleen 19.000, met de reden.
- Bij beide zijn alle jaarbedragen en gemiddelden in beeld gelijk aan het antwoord van de API.
- **Disney.** “hoogstens” bij de punten, “minstens 4.165” voor 2025. Geen gemiddelde, wel de reden.
- **Bedachte jaren, door de echte analyse berekend.** 700 tegenover 740 geeft −40 in een gearceerde band. 700 tegenover
  hoogstens 740 geeft minstens −40 zonder arcering. Ook samen in één grafiek. Zonder enkel bedrag verschijnt geen
  grafiek, bij twee valuta staan de bedragen in tekst.
- **Leesbaarheid.** Negen aandelen met 5 en 10 jaar op 1280, 768 en 375 pixels, deels in donker, en negen bedachte
  gevallen op 1280 en 375. Geen overlappende of afgesneden tekst in de grafiek en geen fouten in de browserconsole.
- TypeScript en `scripts/architectuur.sh` geven geen fouten. `scripts/check.sh` is niet gedraaid.

## Wat open blijft

- Een schaal die niet op nul begint, vergroot het verschil voor het oog. De beginwaarde staat erbij.
- Een tekort en meer dan één valuta zijn alleen met bedachte jaren beproefd.
- De andere kaarten zijn niet beeld voor beeld vergeleken. Hun code en stijlregels zijn niet gewijzigd.
- Er is geen automatische test toegevoegd.
