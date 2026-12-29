# Het nagerekende aantal aandelen staat zonder schattingsmerk naast hetzelfde aantal met merk

## Symptoom

Op **Prijs** van Ahold Delhaize (`AD.AS`) staat onder het aantal aandelen de controle over het boekjaar:

> Over boekjaar 2025: −0,1%; Winst voor aandeelhouders ÷ verwaterde winst per aandeel · 905.600.000;
> EODHD commonStockSharesOutstanding per 31 december 2025 · 905.000.000

Hetzelfde aantal heeft elders het merk voor een schatting:

| Plek | Tekst |
|---|---|
| Prijs, gemiddeld aantal aandelen 2025 | ≈ 905.600.000 · ≈ 2.264 miljoen EUR ÷ 2,50 EUR · … · berekend · geschat |
| Verdienkracht, Aandelen en winst per aandeel 2025 | ≈ 905,6 miljoen aandelen · afgeleid · geschat |

Bij Sligro (`SLIGR.AS`) is het hetzelfde: de controle noemt 44.444.444 zonder merk, de andere twee plekken
"≈ 44.444.444" en "≈ 44,4 miljoen aandelen".

Vastgesteld op 29 december 2026 op de live versie `c0eb0fc`, in het cijferpakket van beide aandelen over 5 jaar.
De tekst van de controle is gelijk aan die van vóór stap 2a (`a25f006`); het is een bestaand verschil.
Review 6 van AIMM #297 vond het als R6-F1.

## Oorzaak

[`_nagerekend`](../../../backend/aimm/analyse/prijs.py) neemt het aantal uit winst en winst per aandeel over
voor de controle op het jaarcijfer van EODHD. Zij geeft alleen de waarde door. Wat Analyse verder over dat aantal
weet, dat het een schatting is, gaat daarbij verloren. De herkomst op het scherm en de toelichting in het
cijferpakket tonen daarna wat zij krijgen: een aantal zonder merk.

Sinds stap 2a kiest één module in Analyse of een bedrag geschat is
([vaststelling.py](../../../backend/aimm/analyse/vaststelling.py)). Deze controle valt daar nog buiten.

## Gevolg

De belegger en het model lezen bij dezelfde 905.600.000 op de ene plek een schatting en op de andere een vast
getal. Het getal zelf klopt en de controle slaagt of faalt er niet anders door.

## Gewenst gedrag

Geen getal wijzigt en de uitkomst van de controle blijft gelijk.

- Waar Analyse een aantal als schatting merkt, draagt elke weergave van dat aantal het merk, ook in de controle
  over het boekjaar en in de toelichting van het cijferpakket.
- Analyse beslist dat op de plek die er sinds stap 2a over gaat. Het scherm toont wat de uitkomst zegt.
- Bij Disney (`DIS.US`), ASML (`ASML.AS`) en Micron (`MU.US`) noemt dezelfde controle ook een aantal uit winst
  en winst per aandeel, terwijl de andere plekken daar het gerapporteerde aantal tonen. Of dat nagerekende
  aantal daar een schatting is, volgt uit wat Analyse erover zegt; het rapport schrijft het niet voor.
- Zichtbaar anders wordt alleen het merk bij het nagerekende aantal in de controle. Dat is de bedoeling.

## Acceptatie

- [ ] Ahold Delhaize, Prijs, controle over boekjaar 2025: het aantal uit winst en winst per aandeel draagt
      hetzelfde merk als "≈ 905.600.000" bij het gemiddeld aantal aandelen. Het jaarcijfer van EODHD,
      905.000.000, houdt zijn tekst.
- [ ] Sligro, controle over boekjaar 2024: hetzelfde voor 44.444.444.
- [ ] Het geval dat het eerst misgaat, een onderneming met een gerapporteerd aantal: bij Disney toont de controle
      het nagerekende aantal met of zonder merk zoals Analyse het zegt, en "1.759.000.000 · gewogen gemiddelde,
      verwaterd · gerapporteerd" blijft ongewijzigd.
- [ ] De proef mislukt als alleen de tekst van de controle is aangepast: haal het merk van dit aantal uit de
      uitkomst en het verdwijnt ook uit de controle; zet het erin en het staat er.
- [ ] Alle twaalf aandelen over 5 en 10 jaar: geen getal in het cijferpakket wijzigt, en buiten deze controle
      wijzigt geen tekst.
