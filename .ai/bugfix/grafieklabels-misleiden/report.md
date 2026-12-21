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
   ([verdienkracht.module.css](../../../frontend/app/verdienkracht.module.css#L2),
   `overflow-wrap: anywhere`). Dat is bedoeld voor lange codes. Het omzetbedrag
   ([rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx#L150)) erft
   dit. In een kolom van 57 pixels past "344.877" op 13 pixels niet, dus breekt
   het getal. De watervalnamen en de cijfers in de staaf hebben hier al een
   uitzondering op; het omzetbedrag niet.
2. Het vak krijgt de volle hoogte van de grafiek
   ([winstkwaliteit.tsx](../../../frontend/app/verdienkracht/winstkwaliteit.tsx#L145)).
   Bij Shell is dat ook de hoogte van de hoogste staaf. Het vak staat bovendien
   op dezelfde nullijn. Het [ontwerp](../../features/.archive/verdienkracht-vergelijking-in-beeld/design.md)
   vroeg een vak zonder hoogte die een bedrag suggereert.
3. Past de tekst niet in de staaf, dan staat ze erboven op een wit vlak van 80%
   van de kolombreedte
   ([verdienkracht.module.css](../../../frontend/app/verdienkracht.module.css#L673)),
   vóór de lijn en de aslabels. Dat vlak moet de tekst leesbaar houden over de
   streeplijn, maar is breder dan de tekst.
4. De aslabels staan in de eerste jaarkolom, 16 pixels boven hun rasterlijn
   ([rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx#L129)).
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
- [06a](../../features/06a-kas-na-leases/spec.md) vervangt het vak **Onbekend**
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
