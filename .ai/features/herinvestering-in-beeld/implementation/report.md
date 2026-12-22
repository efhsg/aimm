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
- **Plek van het verschil.** Een verschil staat tussen zijn punten of ernaast, dichter bij het eigen jaar dan bij het
  volgende. Het komt nooit voorbij het punt waar overschot en tekort wisselen. Past het liggend nergens in de eigen
  band, dan staat het onder het eigen jaartal, buiten de grafiek.
- **Smal.** Zodra een bedrag een ander zou raken of een verschil geen plek heeft, staan de jaren onder elkaar, elk op een eigen regel. De namen staan
  dan in een legenda en “hoogstens” bij een punt wordt “≤” met uitleg. Dat gebeurt op een telefoon, en bij Apple met tien
  jaar ook op een breed scherm.
- **Tekort.** De bedragen staan aan de buitenkant van de band. Bij een tekort staat de investering dus onder haar punt.
- **Grens van de investering.** De reden van “minstens” staat onder het beeld als het verschil open is.

## Bedragen bij ASML, Sligro en Netflix

De analyse levert bij deze drie alleen investeringen. De kaart toont dus één lijn, zonder band en zonder gemiddelde.

| Aandeel | Bruto kasinvesteringen, 5 jaar |
|---|---|
| ASML | 2021–2025: minstens 1.626 · minstens 2.212 · minstens 3.142 · 3.206 · 2.710 |
| Sligro | 2022–2024: minstens 61 · minstens 83 · minstens 52 |
| Netflix | 2021–2025: minstens 525 · 408 · 349 · 440 · 688 |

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
- **Gelijke bedragen (R1-F1).** De rasterstap volgde het verschil tussen het hoogste en laagste bedrag, ook als de
  schaal bij nul begon. Bij één bedrag was de stap daardoor één euro. Nu volgt de stap het getoonde bereik. In de browser, op 1280 en 375
  pixels, met bedachte jaren door de echte analyse berekend:

  | Invoer | Rasterlijnen op 1280 | Punten in beeld |
  |---|---:|---:|
  | Eén bedrag van 61, vier jaren open | 2 | 1 van 1 |
  | Vijf keer 61 | 2 | 5 van 5 |
  | Twee jaren met 700 tegenover 700 | 2 | 4 van 4 |
  | Twee keer 0 | 1 | 2 van 2 |
  | Ahold Delhaize, schaal vanaf 1.500 en verschillen ongewijzigd | 3 | 10 van 10 |

  Zonder enkel bedrag blijft de grafiek weg en staan de redenen er. De twee andere grafieken met `rondeStap` hebben
  deze fout niet: hun bereik telt nul altijd mee.
- **Omslag tussen overschot en tekort (R2-F1).** De plek van een verplaatst verschil hield geen rekening met het
  kruisen van de lijnen. Dezelfde grens bepaalt nu de kleur van de band en de plek van het bedrag. Proef: tien jaren
  met investeringen 850, 900, 800, 850, 900, 800, 850, 800, 720 en 420 tegenover steeds 700. Ook gespiegeld (−20 naast
  +280) en beide in omgekeerde volgorde, op 700 pixels grafiekbreedte en op telefoon. In de browser is per verschil gemeten of
  de tekst een band met de andere betekenis raakt.

  | Proef | Vóór | Nu |
  |---|---|---|
  | Vier omslagreeksen, 700 pixels | +20 of −20 in de verkeerde band | geen |
  | Review en gespiegeld, telefoon | +20 of −20 in de verkeerde band | geen |
  | Eén klein verschil tussen twee grote van de andere soort | verkeerde band | geen, staat onder het jaartal |
  | Tien jaren die steeds wisselen | tot zes bedragen raken de verkeerde band | geen |

  Ahold Delhaize blijft op 700 pixels staand, met dezelfde verschillen. −40 blijft gearceerd en minstens −40 niet, ook
  samen in één grafiek. Ahold, Shell, Disney, Apple en Nike met tien jaar tonen geen overlappende of afgesneden tekst.
- TypeScript en `scripts/architectuur.sh` geven geen fouten. `scripts/check.sh` is niet gedraaid.

## Wat open blijft

- Een schaal die niet op nul begint, vergroot het verschil voor het oog. De beginwaarde staat erbij.
- Een tekort en meer dan één valuta zijn alleen met bedachte jaren beproefd.
- De andere kaarten zijn niet beeld voor beeld vergeleken. Hun code en stijlregels zijn niet gewijzigd.
- Er is geen automatische test toegevoegd.
