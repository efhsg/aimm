# Labels in de marge- en kasgrafiek zijn afgebroken, afgedekt of suggereren een bedrag

## Symptoom

De cijfers in **Verdienkracht** kloppen, maar op vier plekken laat de weergave
iets anders zien dan er staat. Gezien bij Shell.

1. **Omzetbedragen breken midden in het getal af (375 pixels, 5 en 10 jaar).**
   Onder de margestaven staat 344.877 als "344.87" met "7" op de volgende
   regel. Dat geldt voor elk jaar. De belegger kan 344,87 lezen in plaats van
   344.877 miljoen USD.
2. **Het vak "Onbekend" lijkt een bedrag (elke breedte).** In de waterval is het
   gestippelde vak voor leases en rente precies even hoog als de staaf van
   42.863 ernaast. Het lijkt alsof leases en rente de hele operationele
   kasstroom kunnen opeten.
3. **Een label dekt de vergelijkingslijn af (1280 pixels, 10 jaar).** Het label
   van 2019 (6,7% · 22.946) staat boven een korte staaf. Het witte vlak erachter
   onderbreekt de lijn van de gemiddelde marge en laat van het aslabel "10%"
   alleen "10" over.
4. **De gemiddelde lijn loopt door een aslabel (1280 pixels, 5 jaar).** De lijn
   op 11,1% streept het aslabel "10%" door.

Gezien op 21 december 2026 op `main` (`9b164bd`), live op `a5e7e4d`, via
http://aimm-dev.localhost:8504/?verdienkracht=30.

## Oorzaak

1. De pagina staat overal toe dat tekst op elke plek afbreekt
   ([verdienkracht.module.css](../../../../frontend/app/verdienkracht.module.css#L2),
   `overflow-wrap: anywhere`). Dat is bedoeld voor lange codes. Het omzetbedrag
   ([rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx#L150)) erft
   dit. In een kolom van 57 pixels past "344.877" op 13 pixels niet, dus breekt
   het getal. De watervalnamen en de cijfers in de staaf hebben hier al een
   uitzondering op; het omzetbedrag niet.
2. Het vak krijgt de volle hoogte van de grafiek
   ([winstkwaliteit.tsx](../../../../frontend/app/verdienkracht/winstkwaliteit.tsx#L145)).
   Bij Shell is dat ook de hoogte van de hoogste staaf. Het vak staat bovendien
   op dezelfde nullijn. Het [ontwerp](../../../features/.archive/verdienkracht-vergelijking-in-beeld/design.md)
   vroeg een vak zonder hoogte die een bedrag suggereert.
3. Past de tekst niet in de staaf, dan staat ze erboven op een wit vlak van 80%
   van de kolombreedte
   ([verdienkracht.module.css](../../../../frontend/app/verdienkracht.module.css#L673)),
   vóór de lijn en de aslabels. Dat vlak moet de tekst leesbaar houden over de
   streeplijn, maar is breder dan de tekst.
4. De aslabels staan in de eerste jaarkolom, 16 pixels boven hun rasterlijn
   ([rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx#L129)).
   Ligt het gemiddelde vlak boven een rasterlijn, dan loopt de lijn door het
   label. Ook oorzaak 3 raakt de aslabels alleen doordat ze in die kolom staan.

Oorzaak 3 en 4 hebben dezelfde wortel: de as heeft geen eigen ruimte naast de
staven. Het ontwerp had daarvoor een aparte strook links.

## Gewenst gedrag

1. Een bedrag in een grafiek breekt nooit af. Past het niet, dan wordt het
   kleiner of staat het verticaal, zoals in **Kas en groepswinst per jaar**.
2. Het vak **Onbekend** is geen staaf: geen hoogte die met een bedrag te
   vergelijken is, en los van de nullijn. Het blijft op zijn plek in de waterval.
3. De lijn van de gemiddelde marge is in elke jaarkolom zichtbaar, zonder dat
   een cijfer onleesbaar wordt.
4. Aslabels, staaflabels en de gemiddelde lijn raken elkaar niet, waar het
   gemiddelde ook ligt.

Verander geen uitkomsten. De regel dat lange codes mogen afbreken, blijft gelden
in tabellen en bij **Herkomst**.

## Buiten dit rapport

- Op 375 pixels staan zeven jaren in twee rijen en zijn de aslabels verborgen.
  Dat zijn bestaande keuzes.
- 99,99% kasdekking toont als "100,0%" met de tekst "Onder 100%". De review van
  [AIMM #74](http://localhost:8503/template-chain-run/detail?id=669&p=36) vond
  dit aanvaardbaar, omdat de tekst en beide bedragen kloppen.
- [06a](../../../features/.archive/06a-kas-na-leases/spec.md) vervangt het vak **Onbekend**
  door bedragen zodra die vaststaan. Waar ze open blijven, zoals bij Shell,
  blijft het vak nodig.

## Acceptatie

Open **Verdienkracht** voor Shell.

1. **375 pixels, 5 en 10 jaar.** Elk omzetbedrag staat op één regel, met
   **344.877** voor 2019 en **266.886** voor 2025. Geen bedrag valt buiten zijn
   kolom of over een buurbedrag.
2. **Waterval, 1280 en 375 pixels.** Het vak **Onbekend** is duidelijk lager dan
   de staaf van **42.863** en staat niet op de nullijn.
3. **1280 pixels, 10 jaar.** De lijn van **6,9%** loopt zichtbaar door bij 2019.
   Het label **6,7% · 22.946** en het aslabel **10%** zijn volledig leesbaar.
4. **1280 pixels, 5 jaar.** De lijn van **11,1%** loopt niet door het aslabel
   **10%**.
5. **Ahold Delhaize, 5 jaar.** De omzet van 2025 is **92.352** op één regel en
   de kostensplitsing **73,5 · 22,7** staat er nog.

## Reparatie

### Oorzaak

De margegrafiek had geen eigen ruimte voor haar tekst. De aslabels stonden in de
eerste jaarkolom, het label naast een korte staaf kreeg een vaste marge van 12 pixels
in het vak, en de pagina liet elk getal op elke plek afbreken. Op 375 pixels gold
bovendien een latere regel van 14 pixels voor de vette marge, zodat de bedoelde
kleinere letter daar niet werkte. Het vak **Onbekend** kreeg de volle hoogte van
de waterval.

### Herstel

Alleen rapportage (`frontend/app`); geen uitkomst is gewijzigd.

- **As in een eigen strook** links van de staven
  ([rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx)), elk label op de
  hoogte van zijn rasterlijn. Gemiddelde lijn en staaflabels kunnen de as niet meer
  raken. Op een smal scherm blijft de as verborgen, zoals eerst.
- **Ruimte voor labels.** Past de tekst niet in een staaf, dan staat ze erboven of,
  bij verlies, eronder. Ligt de gemiddelde lijn daar, dan wijkt het label uit tot
  boven of onder de lijn. Het vak reserveert die ruimte voor alle jaren, zodat geen
  label over de kostensplitsing valt (Airbus 2020). Het witte vlak is zo breed als
  de tekst, zodat de lijn ernaast zichtbaar blijft.
- **Getallen breken niet af.** De margegrafiek breekt alleen tussen woorden
  (`overflow-wrap: normal`, zoals de waterval), dus alleen de kostensplitsing kan
  tussen haar twee cijfers naar een tweede regel. Op ≤480 pixels staan alle cijfers
  in de grafiek op `--fs-1`. Regels die breder zijn dan hun staaf, steken aan beide
  kanten even ver uit in plaats van alleen rechts.
- **Vak Onbekend** ([winstkwaliteit.tsx](../../../../frontend/app/verdienkracht/winstkwaliteit.tsx))
  is zo hoog als zijn tekst en staat midden in de grootste ruimte naast de nullijn.
  Het blijft de laatste kolom van de waterval.

De afbreekregel voor tabellen en **Herkomst** is ongewijzigd.

### Bewijs

- `sh scripts/check.sh`: 63 backendtests geslaagd, TypeScript zonder fouten.
- Eigen worktree, opnieuw gebouwde webcontainer, Shell en Ahold Delhaize uit de
  gedeelde broncache, Playwright op 1280 en 375 pixels:
  - Shell 5 en 10 jaar: elk omzetbedrag op één regel (**344.877** voor 2019,
    **266.886** voor 2025). Geen staaflabel raakt de gemiddelde lijn, een aslabel of
    de kostensplitsing. Aslabels op 1280 pixels: 0% · 5% · 10% · 15% (5 jaar) en
    −10% · 0% · 10% (10 jaar). Bij 10 jaar staat **6,7% · 22.946** boven de lijn van
    6,9%, die doorloopt.
  - Waterval Shell: vak **Onbekend** 31 pixels hoog (46 op 375 pixels) tegenover
    140 pixels voor **42.863**. De onderkant ligt 55 pixels boven de nullijn.
  - Ahold Delhaize 5 jaar: **92.352** op één regel, kostensplitsing
    **73,5 · 22,7** aanwezig (op 375 pixels over twee regels, tussen de cijfers).
  - Verliesstaaf Shell 2020 op 375 pixels: **−14,1%** en **−25.530** liggen
    symmetrisch in hun kolom (5 en 3 pixels speling aan elke kant). Vóór het
    centreren stak −25.530 2,2 pixels rechts buiten de kolom.
- Meting van de monitor: Shell, Ahold, Heineken, TotalEnergies, ASML, Airbus,
  Apple, Alphabet, Nike en GPC, elk over 5 en 10 jaar op 1280 en 375 pixels, met
  onderschepte api-antwoorden uit analyses van de gedeelde broncache. Alle 40
  metingen goed, ook Airbus 2020. Die meting liep op de code vóór het centreren van
  overstekende regels in een staaf.

### Grenzen

- Playwright rondt tekstbreedtes af: een bedrag van zes cijfers meet 51 pixels op
  zowel 12 als 13 pixels, en Chrome op dpr 2 meet 54,08 pixels op 13 pixels. De
  speling is daarom met die Chrome-maat berekend. Op 12 pixels is dat ongeveer
  49,9 pixels, en bij 6% bredere tekst 52,9 pixels. Dat past in de kolom van 57
  pixels (53 zonder de binnenrand), ook met het witte vak in een verliesstaaf
  (2 × 1 pixel rand). Een omzet van zeven cijfers past op 375 pixels niet meer en
  steekt dan zonder afbreken uit.
- Tekst ín een staaf wijkt niet uit voor de gemiddelde lijn. In de gemeten gevallen
  raakt de lijn die tekst niet.
- Op 375 pixels breekt **Onbekend** als "Onbe-kend" af binnen zijn smalle vak.
  Dat deed het vóór deze wijziging ook. Het is een woord, geen bedrag.

### Herstel R1-F1: tekst in de staaf wijkt ook uit voor de gemiddelde lijn

**Wat misging.** Alleen een label buiten de staaf toetste of de gemiddelde lijn het
raakt. Tekst ín de staaf stond altijd onderaan, ook als de lijn erdoor liep. Bij
marges van −12%, 4%, 4%, 4% en 5% ligt het gemiddelde van 1% op 11,8 pixels boven
nul en liep de lijn door de bedrijfsresultaten van alle vier positieve staven.

**Herstel** ([rapport.tsx](../../../../frontend/app/verdienkracht/rapport.tsx)).
Eén toets voor elke plek van de tekst: het gebied van de tekst moet vrij zijn van
de lijn, inclusief haar witte rand. Tekst staat alleen in de staaf als ze daar past
én de lijn haar niet raakt (onderaan, bij verlies bovenaan). Anders staat ze boven
of onder de staaf, waar ze al uitwijkt voor de lijn en het vak er ruimte voor maakt.
Voor labels buiten de staaf verandert er niets.

**Bewijs.**
- `sh scripts/check.sh`: 63 tests geslaagd, TypeScript zonder fouten.
- Webcontainer opnieuw gebouwd.
- Synthetisch geval uit de bevinding: Shell met een onderschept api-antwoord met
  marges −12, 4, 4, 4, 5 en gemiddelde 1, op 1280 en 375 pixels, 5 jaar.
  - 2022–2025 staan nu boven hun staaf, vrij van de lijn.
  - 2021 (−12,0%) blijft in de verliesstaaf, ook vrij van de lijn.
- Shell zonder aanpassing:
  - 5 jaar (1280 en 375 pixels): alle teksten blijven in de staaf en vrij.
  - 10 jaar (1280 pixels): de lijn van 6,9% ligt binnen de 44 pixels die voor de
    tekst in de staven 2021–2025 gereserveerd zijn. Die labels staan nu boven de
    staaf; 2020 blijft in de verliesstaaf. Niets raakt de lijn, en **6,7% · 22.946**
    en de aslabels zijn leesbaar.

**Grens.** De toets rekent met de gereserveerde 44 pixels en niet met de werkelijke
teksthoogte van ongeveer 42. Bij een lijn die de tekst net niet zou raken, gaat de
tekst dus ook naar buiten. Dat kost hooguit wat ruimte boven het vak. De meting van
de monitor over tien ondernemingen liep op de code van vóór dit herstel.

<!-- promptmanager-loop-run-trace run=670 -->
### Runspoor AIMM #75

Dit runspoor vat het opgeslagen bewijs van AIMM #75 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #75
- Keten: `Bugfix`
- Branch: `delivery/run-670-grafieklabels-misleiden` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `7f03720a4ed5`, spec `94260f8c9e36`

#### Release

- Releasecommit: `f815de376a66`
- Mergecommit: `80312154c65f`
- Gedeployde commit: `80312154c65f`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `7f03720a4ed5`, spec `94260f8c9e36`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `7f03720a4ed5`, spec `94260f8c9e36`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `291035060edd` samengevoegd na de acceptatie: merge `f815de376a66`
- Controles op het samengevoegde resultaat (item #11698): overgenomen van item #11691, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `aec90cbbf9b9`, spec `94260f8c9e36`, bevindingen: 2
  - hoog: Alleen labels buiten een staaf wijken uit voor de gemiddelde lijn, waardoor bij bijvoorbeeld vijf jaarmarges van −12%, 4%, 4%, 4% en 5% de lijn van 1% op 11,8 pixels boven nul door de bedrijfsresultaten in alle vier positieve staven loopt en de belegger die bedragen moeilijk kan aflezen.
  - middel: De vaste vijf kolommen en minimale lettergrootte laten op een scherm van 320 pixels circa 46 pixels per jaar over voor een zes-cijferig omzetbedrag van circa 50 pixels, waardoor de nu onafbreekbare bedragen van Shell en vergelijkbare ondernemingen over buurbedragen kunnen vallen.
  - Tegelijk met de controles (item #11684): controles green in 19 s, review in 47 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `7f03720a4ed5`, spec `94260f8c9e36`, bevindingen: 1
  - laag: Het herstelverslag vermeldt alleen de eerdere monitormeting en mist de in stuurbericht #48 gevraagde bevestiging dat alle 52 metingen met onderschepte API-antwoorden op de herstelde versie van 20:22 slaagden, waardoor het beschikbare bewijs voor R1-F1 onvolledig is vastgelegd.
  - Tegelijk met de controles (item #11691): controles green in 20 s, review in 22 s

#### Acceptatieproeven

- Versie `6453069ad724`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-21 20:27:50: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
