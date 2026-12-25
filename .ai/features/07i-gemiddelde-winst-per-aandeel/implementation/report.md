# 07i · Gemiddelde winst per aandeel van het laatste boekjaar — bouwverslag

## Resultaat

Op **Prijs** deelt het punt "gemiddeld" de koers door de gemiddelde winst voor gewone aandeelhouders, per aandeel van het
laatste boekjaar. De staven tonen de winst van elk jaar per aandeel van dat boekjaar. Eén zin zegt hoeveel de laatste winst
van het gemiddelde afwijkt. **Bekijk bedragen** toont per jaar de gemelde winst per aandeel, de winst, het aantal aandelen en
de deling, met **Herkomst**. Het cijferpakket gebruikt dezelfde onderdelen en noemt hetzelfde punt, dezelfde zin en status.

| Beslissing | Plaats |
|---|---|
| Ontbrekende winst uit het volgende verslag (`aanvulling`) | [aandeelhouders.py](../../../../backend/aimm/normalisatie/ondernemingen/aandeelhouders.py) |
| Winst en aantal zoals in kaart 11 | [kapitaalallocatie.py](../../../../backend/aimm/analyse/kapitaalallocatie.py) |
| Gemiddelde, verschil, `≈` en grenzen | [gemiddeldewinst.py](../../../../backend/aimm/analyse/gemiddeldewinst.py) |
| Zelfde begrip, aandelenbasis en koers | [prijs.py](../../../../backend/aimm/analyse/prijs.py) |
| Weergave | [gemiddeldewinst.tsx](../../../../frontend/app/gemiddeldewinst.tsx), [prijs.tsx](../../../../frontend/app/prijs.tsx) |

Een aanvulling staat apart van de bestaande bedragen, zodat Verdienkracht en kaart 11 gelijk blijven. Openen van **Prijs**
rekent een opgeslagen uitkomst opnieuw uit de opgeslagen leveringen.

## Bewijs

**Bronproef van de spec**, berekend uit de opgeslagen jaarcijfers en koersen van de app op `main`:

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

- `sh scripts/vergelijk.sh 370d911`: 20 leveringen. Alleen `publicatiekeuze` verschilt; 0 overige verschillen. De opdracht eindigt
  daarom met status 1.
- De lijst `loop-65` bevat Sligro, Netflix en Micron niet. Hun reeks is los vergeleken met de opgeslagen reeks op `main`:
  alleen `publicatiekeuze` verschilt, en bij Sligro komt de aanvulling voor 2020 erbij.
- Backendtests: 348 geslaagd. `architectuur.sh`: geen schendingen. `opslagcontrole.sh`: 36 van 36 leveringen.
- Nieuwe test: de richting van "minstens" en "hoogstens" bij een gemeld en een afgeleid aantal. Een omgekeerde grens valt anders
  niet op. De bestaande test van het oude gemiddelde bewaakt nu alleen nog de aandelenbasis van de gemelde winst per aandeel.

## Resterende risico's

- Een winst per aandeel uit alleen voortgezette activiteiten naast een gemeld resultaat uit beëindigde activiteiten is niet met een
  echte publicatie beproefd. Het jaar telt dan niet mee, met de reden.
- De nagebootste situaties zijn niet met een echte publicatie bevestigd.
- Een afgeleid aantal aandelen erft de onzekerheid van de laatste winst. Het scherm noemt dat bij het punt en bij de staven.

De schetsen van Shell (ook telefoon), Netflix en Sligro, het ontwerp, de README en de roadmap volgen de nieuwe berekening.
