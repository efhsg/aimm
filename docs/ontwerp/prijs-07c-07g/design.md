# Ontwerp — Prijs na 07c tot en met 07g

**Status:** Erwin koos op 23 december 2026 de brede tegel voor koers / winst en de tussentijdse
winst in de tegel winst per aandeel, schrapte de kaart met balken bij banken en nam drie beelden
over uit het verbetervoorstel. Het ontwerp is daarna getoetst op Sligro, Netflix en een telefoon.
Er staan geen keuzes open.

Hoort bij de specs [07c](../../../.ai/features/.archive/07c-actualiteit-van-de-winst/spec.md),
[07d](../../../.ai/features/.archive/07d-winst-sinds-het-jaarverslag/spec.md),
[07e](../../../.ai/features/.archive/07e-uitkering-in-de-prijs/spec.md),
[07f](../../../.ai/features/.archive/07f-koers-tegenover-gemiddelde-winst/spec.md),
[07g](../../../.ai/features/.archive/07g-koers-tegenover-boekwaarde/spec.md) en
[Prijs, elk feit één keer](../../../.ai/features/.archive/prijs-leesbaarheid/spec.md).
Het volgt het [ontwerp van AIMM](../design.md).

De vijf stappen raken hetzelfde scherm. Los ontworpen zou **Prijs** zeven tegels krijgen
en drie getallen voor koers / winst op drie plekken. Dit ontwerp toont het scherm zoals het
eruitziet als alle stappen er zijn, met de cijfers van 21 en 22 december 2026.

| Schets | Toont |
|---|---|
| [Shell](shell.html) | Een reguliere onderneming na 07c, 07d, 07e en 07f |
| [Bank of America](bank-of-america.html) | Een bank na 07g |
| [Shell op een telefoon](shell-telefoon.html) | Hetzelfde scherm op 390 px breed |
| [Sligro](sligro.html) | Randgevallen: verlies, ontbrekend jaarverslag, geen tussentijds bericht, open kas |
| [Netflix](netflix.html) | Randgevallen: groei, alles buiten de band, splitsing, bovengrens van de kas, geen dividend |
| [Verbetervoorstel](verbetervoorstel.html) | De drie beelden die Erwin overnam. Ze staan nu in de schets voor Shell |
| [Keuze tegels](keuze-tegels.html) | De twee varianten waaruit Erwin koos: A de brede tegel (gekozen), B losse tegels (vervallen) |

De schetsen zijn naslag voor vorm en plaats. Voor bedragen, tekst en wat open blijft gelden
de specs. De koerslijn in de schets is getekend, niet berekend. De labels 07c tot en met 07f
wijzen alleen in de schets aan welke stap een onderdeel toevoegt.

## Wat het ontwerp toont

**Reguliere onderneming**

- **Eén brede tegel voor koers / winst.** Een schaal vanaf nul draagt de band van de eigen
  historie en één punt per winst: de jaarwinst (dicht), het gemiddelde over vijf jaar van 07f en 07i
  (licht gevuld) en de laatste twaalf maanden van 07d (open, gestreept, met `≈`). Boven elk
  punt staat de waarde, eronder welke winst het is en hoe oud zij is. Er is geen groot getal.
- **Twee rijen tegels met elk één vraag.** Boven: wat betaal ik voor de winst (koers / winst,
  verwaterde winst per aandeel). Onder: wat krijg ik voor de prijs (beurswaarde, kasrendement,
  uitkeringsrendement).
- **De tegel winst per aandeel toont staven per boekjaar** met het gemiddelde als streeplijn. Sinds
  [07i](../../../.ai/features/.archive/07i-gemiddelde-winst-per-aandeel/spec.md) is elke staaf de winst van dat jaar per aandeel van het laatste boekjaar.
  In een eigen vlak ernaast staat de tussentijdse winst naast dezelfde periode een jaar eerder.
- **Het uitkeringsrendement van 07e heeft een balk in twee delen:** dividend donker, inkoop licht.
  Twee streeplijnen op dezelfde schaal tonen het kasrendement van het jaar en dat met de gemiddelde kas.
- **De kaart "Draagt de kas de uitkering?"** toont per boekjaar één staaf: kas na leases en
  rente min dividend en inkoop. Een overschot loopt vanaf de nullijn omhoog, een tekort
  gearceerd omlaag. Onder elk jaar staan beide bedragen.
- **De koerskaart noemt beide veranderingen naast elkaar.** Die met dividend staat in een
  licht vlak, zodat het verschil met "zonder dividend" opvalt. De as noemt de valuta.
- **De kaart "Is deze prijs hoog voor dit bedrijf?" toont per boekjaar twee verbonden punten:**
  open voor de winst van het jaar ervoor, dicht voor de winst van het jaar zelf. De lengte
  van de lijn is de verschuiving door het nieuwe jaarverslag. De laatste koers / winst staat in een eigen vlak
  met de datum van haar slotkoers,
  met de jaarwinst als open punt en de laatste twaalf maanden als gestreept punt.
- **Eén beeldtaal voor zekerheid,** zoals elders in AIMM: dicht is gemeld, open is toen
  bekend of nog niet bevestigd, gestreept met `≈` is geschat.

**Bank of verzekeraar**

- **Drie tegels:** koers / boekwaarde, rendement op boekwaarde en koers / winst.
  Daaronder volgt alleen **Bekijk bedragen**, zoals spec 07g vraagt.

## Vaste keuze: de brede tegel

Erwin koos op 23 december 2026 variant A uit de [schets met beide varianten](keuze-tegels.html).
De reden: één koers / winst misleidt, en op één schaal zie ik de spreiding zonder te lezen.

- **Eén tegel, twee kolommen breed.** Zij vervangt de tegel koers / winst van 07. Er komt
  geen eigen tegel voor 07f en geen vergelijkingsregel voor 07d.
- **De schaal** heeft één punt per winst met een uitkomst: de jaarwinst (dicht), het
  gemiddelde van 07f (licht gevuld) en de laatste twaalf maanden van 07d (open, gestreept,
  met `≈`). Boven elk punt staat de waarde, eronder welke winst het is en haar leeftijd.
  Zie verder [de drie beelden](#vaste-keuze-drie-beelden-uit-het-verbetervoorstel).
- **Elke stap voegt iets toe.** 07c brengt de schaal met de band en het punt van de jaarwinst
  met haar leeftijd. 07d en 07f voegen elk één punt toe. Een punt zonder uitkomst ontbreekt;
  de statusregel noemt de reden.
- **De naam** is "Koers / winst" bij één punt en noemt het aantal bij meer:
  "Koers / winst, op drie winsten".
- **Eén statusregel** voor de hele tegel, met elk feit één keer.
- **Het gemiddelde en de laagste en hoogste jaarwinst van 07f** staan in de tegel
  met de winst per aandeel, niet in een eigen tegel. 07i vervangt de noemer: het aantal aandelen van het laatste boekjaar.
- **Op een telefoon** vult de schaal de breedte en houdt elk punt zijn waarde en naam.
- **De balk in het uitkeringsrendement** en het lichte vlak om de verandering met dividend
  horen bij deze variant.

De bouwer legt deze tegel vast in het [ontwerp van AIMM](../design.md#opbouw-van-een-tegel),
als uitzondering op de vaste opbouw van een tegel.

## Vaste keuze: drie beelden uit het verbetervoorstel

Erwin nam op 23 december 2026 alle drie de beelden over uit het
[verbetervoorstel](verbetervoorstel.html). De reden: een getal hoort naast zijn vergelijkingspunt
te staan, en de beslissende vergelijking hoort een beeld te zijn, geen statusregel.

1. **Koers / winst naast de eigen historie.**
   - De schaal begint bij nul. Een afgekapte schaal maakt de afstanden groter dan ze zijn.
   - Op de schaal staat de band van koers / winst aan het eind van eerdere boekjaren, op de
     winst van het jaar zelf: laagste tot hoogste, met een streeplijn voor het midden. Dit zijn
     de waarden van 07b.
   - De waarden van de punten zijn even groot. Er is geen groot getal meer: dat gaf de
     oudste winst de meeste nadruk.
   - Bij verlies in het laatste boekjaar ontbreekt het punt van de jaarwinst en meldt de
     tegel het verlies, zoals 07.
   - Ligt een punt ver buiten de rest, zoals ≈ 107 bij Sligro, dan loopt de schaal door tot
     dat punt. Zij wordt niet onderbroken.
2. **Draagt de kas de uitkering?** Een kaart met per boekjaar het verschil tussen kas en
   uitkering, vanuit één nullijn. In de tegel uitkeringsrendement staan twee streeplijnen
   voor het kasrendement. Bij Shell blijkt dat de uitkering alleen in 2025 groter was dan
   de kas; over 2021–2025 was zij ≈ 83%.
3. **Waar staat de winst nu?** De tegel winst per aandeel toont staven per boekjaar, het
   gemiddelde als streeplijn en in een eigen vlak de tussentijdse winst naast dezelfde periode
   een jaar eerder. Het vlak scheidt hele boekjaren van een deel van een jaar.

## Vaste keuze: randgevallen, telefoon en een kortere historiekaart

Erwin liet op 23 december 2026 het ontwerp toetsen op [Sligro](sligro.html),
[Netflix](netflix.html) en een [telefoon](shell-telefoon.html), en de historiekaart inkorten.
De toets leverde deze regels op. Ze gelden voor elk aandeel.

**Historiekaart**

- Een pijl loopt van het open naar het dichte punt: van de winst die toen bekend was naar de
  winst van het jaar zelf. Liggen de punten te dicht bijeen voor een pijlpunt, dan blijft de lijn.
- Onder de grafiek staat één zin, met het bereik en het midden van beide reeksen. De laatste
  koers / winst staat er niet meer in; die staat in de brede tegel.
- Liggen twee waarden in de laatste kolom dicht bijeen, dan houden hun labels afstand.
  De punten zelf mogen elkaar raken.
- Is de winst van het jaar ervoor een verlies, dan ontbreekt het open punt en staat
  "jaar ervoor: verlies" onder het jaartal.

**Brede tegel koers / winst**

- Raken de namen onder twee punten elkaar, dan zakt de tweede naam een regel.
- De schaal loopt door tot het verste punt, ook bij ≈ 107. Zij wordt niet afgekapt.
- Een getal op de as dat de tekst "midden" zou raken, valt weg. Het streepje blijft.

**Tegel winst per aandeel**

- Het gemiddelde staat als legendaregel boven de grafiek, niet als label op de streeplijn.
- Een waarde die de streeplijn zou raken, staat in de staaf.
- Een verliesjaar ligt gearceerd onder de nullijn.
- Zonder tussentijds bericht ontbreekt het vlak. De statusregel noemt de reden.

**Kaart "Draagt de kas de uitkering?"**

- Heeft geen enkel jaar een verschil, dan komt er geen lege grafiek. Er staat "Open", met
  per jaar wat wel bekend is en waarom de rest ontbreekt.
- Is van de kas alleen een bovengrens bekend, dan is de staaf licht met een gestreepte rand
  en staat `≤` voor het verschil.
- Zonder dividend toont de balk in de tegel alleen de inkoop.

**Telefoon**

- Er verdwijnt geen cijfer.
- In de brede tegel houdt de schaal de band en de punten. De waarden en namen staan in een
  lijst eronder, met hetzelfde punt ervoor.
- De kaarten met staven per jaar gaan liggen: één regel per jaar. Bij kas en uitkering staat
  de nullijn verticaal, een overschot loopt naar rechts en een tekort gearceerd naar links.
- In de historiekaart liggen de twee punten per jaar op één regel, met de pijl ertussen.

**Wat de toets niet oplost**

- Eén uitschieter drukt de rest samen. Bij Netflix staat 99,1 eind 2021 en liggen 24,9 en
  ≈ 18,2 daardoor op elkaar.
- Bij Sligro vult het verlies van 2020 de halve grafiek van de winst per aandeel.
- Banken en verzekeraars zijn niet op een telefoon getekend.

## Vaste keuze: de tussentijdse winst bij winst per aandeel

Erwin koos op 23 december 2026 om de tussentijdse winst te houden. De statusregel van de
tegel met de winst per aandeel noemt de winst van het lopende boekjaar tot en met het
laatste bericht, tegenover dezelfde periode een jaar eerder. Sinds de drie beelden staan beide
bedragen ook als staven in een eigen vlak. Bij Shell: "eerste halfjaar 2026:
2,91 tegen 1,39 USD". Zo zie ik waar het punt van 07d vandaan komt.

Het zijn de twee gemelde bedragen die 07d al optelt. Er komt geen nieuw cijfer bij.
Zonder tussentijds bericht ontbreekt de regel.

## Vaste keuze: geen kaart met balken bij banken

Erwin schrapte op 23 december 2026 de kaart met drie balken voor beurswaarde, boekwaarde en
winst. Zij toonde niets wat de drie tegels en **Bekijk bedragen** niet al zeggen.
De belegger kon er geen andere conclusie uit trekken.

Wat bij een bank wel iets toevoegt, staat buiten deze stappen: koers / boekwaarde en
rendement per boekjaar, en het rendement tegenover de kapitaalkosten van stap 13.

## Wat dit vraagt van het ontwerp van AIMM

Na de keuzes werkt de bouwer [design.md](../design.md) bij, onder
[Prijs](../design.md#prijs): de brede tegel met schaal en band, de staven in de tegel winst per aandeel, de kaart
"Draagt de kas de uitkering?", de twee rijen, de twee punten per
boekjaar en de drie tegels voor banken en verzekeraars. Punt 3 onder
[Gaten voor het prijsscherm](../design.md#gaten-voor-het-prijsscherm) blijft open: een
vergelijking met andere bedrijven heeft nog geen vorm.
