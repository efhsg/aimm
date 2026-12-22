# Ontwerp — Prijs na 07c tot en met 07g

**Status:** Erwin koos op 23 december 2026 de brede tegel voor koers / winst. Twee keuzes staan nog open.

Hoort bij de specs [07c](../../../.ai/features/07c-actualiteit-van-de-winst/spec.md),
[07d](../../../.ai/features/07d-winst-sinds-het-jaarverslag/spec.md),
[07e](../../../.ai/features/07e-uitkering-in-de-prijs/spec.md),
[07f](../../../.ai/features/07f-koers-tegenover-gemiddelde-winst/spec.md),
[07g](../../../.ai/features/07g-koers-tegenover-boekwaarde/spec.md) en
[Prijs, elk feit één keer](../../../.ai/features/prijs-leesbaarheid/spec.md).
Het volgt het [ontwerp van AIMM](../design.md).

De vijf stappen raken hetzelfde scherm. Los ontworpen zou **Prijs** zeven tegels krijgen
en drie getallen voor koers / winst op drie plekken. Dit ontwerp toont het scherm zoals het
eruitziet als alle stappen er zijn, met de cijfers van 21 en 22 december 2026.

| Schets | Toont |
|---|---|
| [Shell](shell.html) | Een reguliere onderneming na 07c, 07d, 07e en 07f |
| [Bank of America](bank-of-america.html) | Een bank na 07g |
| [Keuze tegels](keuze-tegels.html) | De twee varianten waaruit Erwin koos: A de brede tegel (gekozen), B losse tegels (vervallen) |

De schetsen zijn naslag voor vorm en plaats. Voor bedragen, tekst en wat open blijft gelden
de specs. De koerslijn in de schets is getekend, niet berekend. De labels 07c tot en met 07f
wijzen alleen in de schets aan welke stap een onderdeel toevoegt.

## Wat het ontwerp voorstelt

**Reguliere onderneming**

- **Eén brede tegel voor koers / winst.** Het getal van 07 staat links. Daarnaast staat een
  schaal met één punt per winst: de jaarwinst (dicht), het gemiddelde over vijf jaar van 07f
  (licht gevuld) en de laatste twaalf maanden van 07d (open, gestreept, met `≈`). Onder elk
  punt staat welke winst het is. De leeftijd van 07c staat rechtsboven en bij het punt van 07d.
- **Twee rijen tegels met elk één vraag.** Boven: wat betaal ik voor de winst (koers / winst,
  verwaterde winst per aandeel). Onder: wat krijg ik voor de prijs (beurswaarde, kasrendement,
  uitkeringsrendement).
- **Het uitkeringsrendement van 07e heeft een balk in twee delen:** dividend donker, inkoop licht.
  De zin eronder noemt beide percentages en de verhouding tot de kas.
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
- **Eén kaart met drie balken op dezelfde schaal:** wat ik betaal, wat er staat en wat de
  bank verdiende. In de balk van de boekwaarde is goodwill gearceerd. Daaronder staan de drie
  delingen die de tegels opleveren. Zo zie ik zonder rekenen dat de koers boven de boekwaarde
  ligt en hoe klein de winst is tegenover beide.

## Vaste keuze: de brede tegel

Erwin koos op 23 december 2026 variant A uit de [schets met beide varianten](keuze-tegels.html).
De reden: één koers / winst misleidt, en op één schaal zie ik de spreiding zonder te lezen.

- **Eén tegel, twee kolommen breed.** Zij vervangt de tegel koers / winst van 07. Er komt
  geen eigen tegel voor 07f en geen vergelijkingsregel voor 07d.
- **Het grote getal** is koers / winst op de jaarwinst, zoals in 07. Bij verlies staat daar
  het verlies, zoals 07 dat toont.
- **De schaal** heeft één punt per winst met een uitkomst: de jaarwinst (dicht), het
  gemiddelde van 07f (licht gevuld) en de laatste twaalf maanden van 07d (open, gestreept,
  met `≈`). Boven elk punt staat de waarde, eronder welke winst het is en bij 07d haar leeftijd.
  De schaal loopt van net onder het laagste tot net boven het hoogste punt.
- **Elke stap voegt één punt toe.** Met alleen 07 en 07c ziet de tegel eruit als nu, met de
  leeftijd rechtsboven. Een punt zonder uitkomst ontbreekt; de statusregel noemt de reden.
- **De naam** is "Koers / winst" bij één punt en noemt het aantal bij meer:
  "Koers / winst, op drie winsten".
- **Eén statusregel** voor de hele tegel, met elk feit één keer.
- **Het gemiddelde en de laagste en hoogste jaarwinst van 07f** staan in de tegel
  "Verwaterde winst per aandeel", niet in een eigen tegel.
- **Op een telefoon** staat de schaal onder het grote getal en houdt elk punt zijn waarde en naam.
- **De balk in het uitkeringsrendement** en het lichte vlak om de verandering met dividend
  horen bij deze variant.

De bouwer legt deze tegel vast in het [ontwerp van AIMM](../design.md#opbouw-van-een-tegel),
als uitzondering op de vaste opbouw van een tegel.

## Open keuzes voor Erwin

2. **De halfjaarwinst in de tegel winst per aandeel.** De schets noemt daar "eerste halfjaar
   2026: 2,91 tegen 1,39 USD". Geen spec vraagt dat. Het verklaart wel waar ≈ 10,6 vandaan komt.
3. **De kaart met balken bij banken.** Spec 07g vraagt alleen de drie tegels en
   **Bekijk bedragen**. De kaart is een toevoeging van het ontwerp.

## Wat dit vraagt van het ontwerp van AIMM

Na de keuzes werkt de bouwer [design.md](../design.md) bij, onder
[Prijs](../design.md#prijs): de brede tegel met schaal, de twee rijen, de twee punten per
boekjaar en de schermopbouw voor banken en verzekeraars. Punt 3 onder
[Gaten voor het prijsscherm](../design.md#gaten-voor-het-prijsscherm) blijft open: een
vergelijking met andere bedrijven heeft nog geen vorm.
