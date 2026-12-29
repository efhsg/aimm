# Verslag: de winst per jaar naast koers / winst

## Resultaat

In de lijst staan rechts van het boekjaar van koers / winst staafjes met de winst per jaar, het laatste jaar donker. Aanwijzen geeft de bedragen,
een klik opent Verdienkracht. Achter ⋮ staan in elke weergave de staven van de tegel op Prijs met de valuta en de zin over het verschil met het gemiddelde.

## Keuzes

- **Eén bron.** `prijsindicator` in [analyse](../../../../../backend/aimm/analyse/__init__.py) geeft `reeks` door uit de opgeslagen uitkomst van Prijs, als
  het aantal aandelen vaststaat en minstens één jaar meetelt. `_REEKS` legt de velden één keer vast, voor de kern en voor de lijst. Er is geen nieuwe berekening of analyseversie:
  de start maakt elke kern al opnieuw uit de bewaarde uitkomst.
- **Dezelfde staven en woorden.** Het venster gebruikt `Winststaven`, `staafnaam` en `verschilzin` van de tegel. `staventekst` geeft de tegel, het venster en de staafjes dezelfde tekst.
- **Staafjes in hele pixels.** Zo blijft een klein bedrag scherp zichtbaar. Bij verlies kost de nullijn 1 px en houdt de schaal 1 px vrij voor afronden.
- **Een eigen link.** De link van de rij ligt over de hele rij, dus een aanwijzing op de staafjes zou daar niet verschijnen. De staafjes liggen erboven
  en verwijzen naar dezelfde pagina, buiten de tabvolgorde.

## Bewijs

Eigen testomgeving op 29 december 2026: de twaalf aandelen van de bronproef uit de broncache, echte koersen, Chromium.

| Proef | Uitkomst |
|---|---|
| Lijst op 1280 × 800 | Elf aandelen met vijf staafjes, Bank of America zonder. Rijen 44 px; Sligro 58 px door haar signaal. Industrie van ASML en Micron op één regel |
| Bedragen | Gelijk aan de bronproef, behalve Sligro 2020 (zie Grenzen). De tegels van Genuine Parts en Sligro op Prijs noemen dezelfde bedragen |
| Genuine Parts, Micron, Ahold Delhaize | Hoogtes 10 · 13 · 15 · 10 · 1 px; 1 · 1 onder de lijn · 1 · 1 · 12 px; 13 · 15 · 11 · 10 · 13 px |
| Aanwijzen en klikken bij Genuine Parts | De tegelnaam met vijf bedragen; de klik opent Verdienkracht |
| Sorteren, laag naar hoog | Micron bovenaan, Genuine Parts onderaan |
| Venster | Genuine Parts “≈ 92,5% onder”, Micron 2023 gearceerd onder de nullijn en “≈ 337% boven”, Bank of America zonder staven |
| 375 × 812 en Per sector | Geen staafjes in het vlak, wel staven achter ⋮. De code van het vlak is niet gewijzigd; de hoogtes zijn niet naast de vorige versie gemeten |
| Kern tegenover hele uitkomst | `prijsindicator` geeft voor alle twaalf hetzelfde antwoord |
| Standen van twaalf aandelen | Op de server 105 en 162 ms (mediaan van twee reeksen van twaalf), vorige versie 129 en 100 ms. In de browser 15 lezingen: mediaan 187 ms, één van de eerste duurde 636 ms |

Nagebootst in het antwoord dat de browser leest, met rijen van 44 px: een jaar dat niet meetelt laat zijn plek open en heet “open” achter ⋮; zonder reeks geen
staafjes en geen staven; bij verlies in het laatste jaar staat er “niet zinvol” zonder staafjes, met achter ⋮ het laatste jaar gearceerd onder de nullijn.

`sh scripts/architectuur.sh` geeft geen schendingen en de webbouw met typecontrole slaagt. De backendtests zijn hier niet gedraaid. Er is geen test bijgekomen.

## Herstel van R1-F1

**De aanname:** wat op één decimaal 0,0% is, betekent vrijwel gelijke winst. Zij besliste in `verschilzin` in
[gemiddeldewinst.tsx](../../../../../frontend/app/gemiddeldewinst.tsx) en werkte door in de tegel koers / winst op Prijs, de tekstvorm van die tegel en het venster achter ⋮.
Dezelfde functie leidde ook de kant en de grensrichting uit het teken af. Daardoor las “hoogstens 36,4% boven” alsof de winst zeker boven het gemiddelde lag.

**Het herstel:** `verschil` in [gemiddeldewinst.py](../../../../../backend/aimm/analyse/gemiddeldewinst.py) bewaart nu een `conclusie`: boven, onder of gelijk, de grens van
de afstand, en de kant die de grens openlaat. `verschilzin` zet die alleen in woorden. Bedragen en berekeningen zijn gelijk gebleven. `PRIJSVERSIE` ging omhoog, zodat de
opgeslagen uitkomsten zonder bronvraag opnieuw worden gemaakt; dat gebeurde in de testomgeving bij alle twaalf.

Browserproef met uitkomsten die Analyse zelf berekende, in het antwoord van de server gezet. Vier jaren van 100 en een laatste jaar zoals genoemd, in miljoenen.
De zin was op Prijs en achter ⋮ telkens dezelfde.

| Laatste jaar, en wat onzeker is | Zin | Bedrag in Prijs |
|---|---|---|
| Hoogstens 100,05 (reviewvoorbeeld) | is hoogstens vrijwel gelijk aan het gemiddelde … en kan ook eronder liggen | hoogstens 0,0% |
| 99,95, een eerder jaar is hoogstens 100 | is minstens vrijwel gelijk aan het gemiddelde … en kan ook erboven liggen | minstens 0,0% |
| Hoogstens 150 | ligt hoogstens 36,4% boven het gemiddelde … en kan ook eronder liggen | hoogstens +36,4% |
| 80, een eerder jaar is hoogstens 100 | ligt hoogstens 16,7% onder het gemiddelde … en kan ook erboven liggen | minstens −16,7% |
| 100,05, alles bewezen | is vrijwel gelijk aan het gemiddelde | 0,0% |
| Alphabet, echte cijfers | ligt ≈ 49,5% boven het gemiddelde | ≈ +49,5% |

Van de twaalf echte aandelen heeft geen enkel verschil een grens; hun waarden en zinnen zijn die van de bronproef. Eén kleine test bewaakt de drie gevallen rond 0,0%,
omdat een fout daar op het scherm niet opvalt. De elf betrokken backendtests slagen.

## Samenvoeging met main (867b38c3)

Het enige conflict was `PRIJSVERSIE` in [prijs.py](../../../../../backend/aimm/analyse/prijs.py): 35 hier, 37 op `main` door het aantal aandelen uit het jaarverslag.
Zij is nu 38. Met 37 zouden uitkomsten van `main` als actueel gelden terwijl `conclusie` erin ontbreekt, en verviel de zin over het verschil.
De rest van `prijs.py` is die van `main`. De 163 tests in `test_prijs.py` slagen op het samengevoegde resultaat, met de tests van beide kanten.
De browserproeven hierboven zijn van vóór de samenvoeging en niet herhaald.

## Grenzen

- Sligro 2020 is precies −1,575. Tegel en lijst ronden af op −1,58; de bronproef in de spec noemt −1,57.
- Boven 999,9 steekt koers / winst uit in de witruimte vóór het boekjaar. “1.254,3” raakt het jaar niet en de rij blijft 44 px.
- De staven achter ⋮ schalen met het venster mee. Op 375 px zijn hun bedragen daardoor ongeveer 10,5 px in plaats van 12 px, en bij bedragen boven duizend nog kleiner.
- Met vier browsers tegelijk op de testomgeving duurde het lezen van de standen 0,3 tot 1,8 seconde.
- Een gesprek van vóór dit herstel bewaart nog geen `conclusie`. Het verschil blijft daar in de bedragtabel staan, maar de zin vervalt.

<!-- promptmanager-loop-run-trace run=887 -->
## Runspoor AIMM #292

Dit runspoor vat het opgeslagen bewijs van AIMM #292 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #292
- Keten: `Implementation`
- Branch: `delivery/run-887-mijn-aandelen-winst-per-jaar` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `a29cecacc06c`, spec `7e6dc3687e14`

### Release

- Automatisch geaccepteerd op 2026-12-29 03:39:23 na een positieve acceptatieproef (item #15182) en het oordeel van de Supervisor (item #15186).
- Releasecommit: `d53826dfc1ff`
- Mergecommit: `8f2d1507f3cf`
- Gedeployde commit: `8f2d1507f3cf`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a29cecacc06c`, spec `7e6dc3687e14`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a29cecacc06c`, spec `7e6dc3687e14`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a29cecacc06c`, spec `7e6dc3687e14`
- Eerdere controlerondes: 1

### Hoofdbranch

- Hoofdbranch `89d49b2aaee5` samengevoegd vóór de review: merge `b1cece33a90d`
- Controles op het samengevoegde resultaat (item #15130): uitkomst green
- Conflict met hoofdbranch `867b38c3cf97` vóór de review in `backend/aimm/analyse/prijs.py`
- Hoofdbranch `d1b3a187691b` samengevoegd na de acceptatie: merge `d53826dfc1ff`
- Controles op het samengevoegde resultaat (item #15188): uitkomst green; deze controles gaven de geaccepteerde release vrij

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `7cc2ad6d622b`, spec `7e6dc3687e14`, bevindingen: 1
  - hoog: Het nieuwe venster neemt de bestaande conclusie van Rapportage over dat een afgerond verschil van 0,0% vrijwel gelijke winst betekent, terwijl een proef met vier jaar 100 miljoen en een laatste jaar van hoogstens 100,05 miljoen wegens mogelijke vergoedingen op andere eigenvermogensinstrumenten in A…
  - Tegelijk met de controles (item #15130): controles green in 673 s, review in 49 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `a29cecacc06c`, spec `7e6dc3687e14`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #15154): controles green in 546 s, review in 43 s

### Acceptatieproeven

- Versie `7ce80e5885d9`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
