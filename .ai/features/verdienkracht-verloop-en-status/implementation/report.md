# Verslag — verloop in de tegels, status één keer

## Resultaat

Alleen de rapportage in `frontend/app` en het [ontwerp van AIMM](../../../../docs/ontwerp/design.md) zijn gewijzigd.
Elk onderdeel van de spec rust op de opgeslagen analyse-uitkomst; geen onderdeel vroeg een nieuwe uitkomst.

| Onderdeel | Waar |
|---|---|
| Minigrafiek | `minigrafiek.tsx`: één component voor de lijn en voor kas tegenover winst |
| Tegels en hun statusregel | `kerncijfers.tsx` |
| `≈`, afleiding, conclusie en open reden | `kasmaat.ts`, gedeeld door tegels en kaart |
| Kaart van winst naar kas | `winstkwaliteit.tsx`; de waterval ligt altijd, de staande variant is vervallen |
| Labels die wijken voor lijnen, punten en labels | `vrijePlek` in `grafieken.tsx`, gebruikt door alle lijngrafieken |
| Verschillen in de band van de herinvestering | `verschilgrafiek.tsx`; `raaktLijn` in `grafieken.tsx` toetst de hele tekst aan beide lijnen |

## Keuzes binnen de spec

- Blijft een conclusie open doordat een betaling ontbreekt, dan noemt de tegel die betaling alleen bij die conclusie.
- De bedragen per post over de periode verdwenen uit de legenda. Ze staan nu in **Bekijk bedragen**, onder de definitie.
- "minstens" en "hoogstens" staan in de waterval nog onder de naam, want grenzen blijven werken zoals nu.
- Bij tien jaar op een telefoon vervalt het procentteken bij de punten; de regel onder de grafiek noemt de eenheid.
- De verschillen in de band van de herinvestering dragen geen `≈`: de stippellijn en open punten zeggen daar hetzelfde.

- In een minigrafiek met een lijn krijgt een los jaar een punt. Zonder dat punt telde het wel mee in het gemiddelde,
  maar was het niet te zien.
- De vierde tegel sluit de vergelijking af met het oordeel over het jaar als dat vaststaat. Blijft het open, dan staat
  alleen de reden in de statusregel.
- Een verschil met een lijn door zijn tekst wijkt uit naar de plek onder zijn jaartal. Op een telefoon geldt dat voor
  Shell 2024 en 2025 en voor alle vier de ondergrenzen van Disney.

## Bewijs

Input: Shell, Ahold Delhaize, ASML, Sligro, Netflix, Disney en Bank of America uit de gedeelde broncache, in de eigen
testomgeving. Tekst en schermafdrukken van vóór en na de wijziging zijn vergeleken bij 1280 en 375 pixels, 5 en 10 jaar;
Shell ook in donker en bij 900 pixels.

- De tegels tonen de getallen uit de tabel van de spec. Alle acht punten van de acceptatietest zijn op het scherm nagelopen.
- Geen getal verdween bij de zes ondernemingen, met **Bekijk bedragen** en `aria-label` meegerekend.
  Eén verschil in notatie: de sommen staan nu met alle decimalen in **Bekijk bedragen**.
- In geen getekende grafiek raken twee labels elkaar, gemeten op hun tekstvakken.
- Bank of America is pixelgelijk bij 5 en 10 jaar en op een telefoon. **Prijs** is bij Bank of America pixelgelijk. Bij
  Shell is het beeld op het oog gelijk, maar niet byte voor byte; de oorzaak van dat kleine verschil is niet vastgesteld.
  De code van dat tabblad is niet gewijzigd.
- Shell, Ahold Delhaize, ASML, Sligro, Netflix en Disney bij 375, 900 en 1280 pixels, 5 en 10 jaar: door geen
  verschilbedrag, met grenswoord, loopt een lijn. Gemeten door de getekende lijnen per pixel tegen de tekstvakken te leggen.
- Disney, tien jaar: het rendement van 2019 (8,7%) is een los punt boven de streeplijn "gem. 5,6%".
- Vijf jaar, vierde tegel: Ahold Delhaize "Meer kas dan winst", Disney "Minder kas dan winst". Bij Shell staat
  2.625 miljoen USD één keer in de tegels. De rendementslijn van Sligro is bij 2023 onderbroken.
- TypeScript is foutloos.

Herhalen: `sh scripts/compose.sh up -d --build --wait` en `sh scripts/klaarzetten.sh SHEL.LSE AD.AS ASML.AS BAC.US`.
Sligro, Netflix en Disney staan niet in de standaardlijst. Voeg ze toe via **Zoeken**; hun leveringen staan in het register.

## Wat overblijft

- Niet in de broncache gezien en dus alleen in de code nagelopen: een jaar in een andere valuta, een tegel zonder
  gemiddelde, een omzetvoorbehoud en een som die zelf een grens is.
- In de liggende vorm van de herinvestering kan een lijn nog achter het lichtere bedrag bij een punt lopen. Gezien op een
  telefoon bij Shell over tien jaar (16.585) en Sligro (≥ 52), en bij 900 pixels bij Netflix (253, 408 en 440) en
  Disney (5.412) over tien jaar. Het bedrag heeft daar een rand in de kleur van de kaart.
