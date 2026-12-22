# Verslag — verloop in de tegels, status één keer

## Resultaat

Alleen de rapportage in `frontend/app` en het [ontwerp van AIMM](../../../../../docs/ontwerp/design.md) zijn gewijzigd.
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

<!-- promptmanager-loop-run-trace run=703 -->
## Runspoor AIMM #108

Dit runspoor vat het opgeslagen bewijs van AIMM #108 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #108
- Keten: `Implementation`
- Branch: `delivery/run-703-verdienkracht-verloop-en-status` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `269313a6f51a`, spec `4a0fd83b341a`

### Release

- Releasecommit: `bef8d4ecc533`
- Mergecommit: `0cc20642e4a5`
- Gedeployde commit: `0cc20642e4a5`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `269313a6f51a`, spec `4a0fd83b341a`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `269313a6f51a`, spec `4a0fd83b341a`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `269313a6f51a`, spec `4a0fd83b341a`
- Eerdere controlerondes: 1

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `d90bddf6c783`, spec `4a0fd83b341a`, bevindingen: 3
  - hoog: Bij Disney over tien jaar verdwijnt het bekende rendement van 8,7% in 2019 uit de minigrafiek doordat een geïsoleerd jaar zonder aangrenzende lijn geen punt krijgt, waardoor de belegger alleen de stijging vanaf 1,7% in 2021 ziet terwijl 2019 wel meetelt in het gemiddelde van 5,6% en in het aria-lab…
  - middel: De liggende herinvesteringsgrafiek controleert de verschilbedragen onvoldoende op lijncontact, waardoor op 375 pixels bij Shell de labels +1.899 en +2.029 beide reeksen overlappen en bij Disney vier grensbedragen hetzelfde probleem hebben, in strijd met de vastgelegde plaatsingsregel.
  - middel: De vierde tegel laat het vaststaande jaaroordeel weg doordat alleen begrenzing() wordt weergegeven, waardoor bij vijf jaar onder meer Ahold Delhaize het oordeel ‘Meer kas dan winst’ en Disney ‘Minder kas dan winst’ uit de bronproef verliezen en de belegger daarvoor de kaskaart moet openen.
  - Tegelijk met de controles (item #12174): controles green in 61 s, review in 109 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `269313a6f51a`, spec `4a0fd83b341a`, bevindingen: 1
  - laag: Bij Ahold Delhaize raakt de lijn nog het tekstvak van +301 bij vijf jaar en 390 pixels en van +155 bij tien jaar en 480 pixels, doordat de plaatsing met 14 pixels hoogte rekent terwijl de browser 18 pixels meet.
  - Tegelijk met de controles (item #12181): controles green in 50 s, review in 140 s

### Acceptatieproeven

- Versie `bef8d4ecc533`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 18:30:29: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
