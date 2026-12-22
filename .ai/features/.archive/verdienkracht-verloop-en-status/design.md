# Ontwerp — verloop in de tegels, status één keer

Hoort bij de [spec](spec.md). Het ontwerp is op 22 december 2026 met Erwin op het canvas
gemaakt, met de cijfers van Shell over 2021–2025 zoals ze die dag op het scherm stonden.
De [schets](../../../../docs/ontwerp/verdienkracht-verloop-en-status/shell-5jaar.html) bevat
de drie onderdelen onder elkaar. Ze is naslag voor vorm en maten. Voor tekst en
schattingsmarkeringen geldt de [spec](spec.md#weergave), ook bij veranderingen.

| Onderdeel | In de schets |
|---|---|
| Tegels met minigrafiek en één statusregel | Deel 1 |
| Kaart "Wordt de winst ook kas?" | Deel 2 |
| Plaats van labels in een lijngrafiek | Deel 3 |

## Vaste keuzes

- **`≈` vervangt het woord "geschat" bij een getal.** Erwin koos dit op 22 december 2026.
  Elke kaart met `≈` legt één keer uit wat `≈` daar betekent. Het woord blijft staan in die
  uitleg, in **Bekijk bedragen** en in het `aria-label` van een grafiek. Ook de naam en
  reeksaanduiding van de vervangingsbehoefte blijven staan.
- **`≈` zegt niet waar een bedrag vandaan komt.** "Afgeleid volgens AIMM", "afgeleid uit
  tabel" en "afgeleid uit toelichting" blijven woorden, één keer per tegel of kaart.
- **Eén beeldtaal voor zekerheid.** Een doorgetrokken lijn, dicht punt of dicht vak is
  gerapporteerd. Een stippellijn of open punt is geschat of open. Een lijn draagt daarom
  geen `≈` bij elk punt.
- **Elke tegel toont zijn verloop.** Erwin nam de minigrafiek op 22 december 2026 op,
  omdat de belegger visueel is ingesteld. De streeplijn van het gemiddelde hangt
  zichtbaar aan een uitschieter; de zin eronder hoeft dat niet meer uit te leggen.
- **Een minigrafiek heeft geen waarden bij de punten.** Het nieuwste jaar is het getal
  van de tegel. De andere waarden staan in de kaart waar de link heen gaat en in het `aria-label`.
- **Een oordeel is een plaats in het beeld.** In de tegel kas / groepswinst staat per jaar
  een punt voor de kas en een streep voor de winst. Ligt het punt boven de streep, dan
  was er meer kas dan winst. De rapportage plaatst twee opgeslagen bedragen en rekent geen verschil uit.
  In deze tegel betekent een open punt alleen een open conclusie. Dat de kas is geschat,
  meldt de `≈` bij de verhouding.
- **Een tegel heeft één statusregel.** Daarin staat alleen wat het getal, de vergelijking
  of het oordeel begrenst, en elk feit één keer. Bedragen die het oordeel niet veranderen,
  staan in de kaart.
- **De kaart van winst naar kas houdt haar drie beelden.** De titel wordt een vraag
  zodra minstens één getoond jaar die beantwoordt. Het kerncijfer staat bovenaan zoals in een tegel, en het oordeel per jaar staat onder het jaartal.
- **Labels in een lijngrafiek raken elkaar niet.** Per jaar staat de hoogste waarde boven
  haar punt en de laagste eronder. Gelijke waarden krijgen één label. Het nieuwste jaar
  staat alleen in het eindlabel. Het eerste punt houdt afstand tot de as.

## Wat verandert in het ontwerp van AIMM

De bouwer werkt [design.md](../../../../docs/ontwerp/design.md) in dezelfde stap bij.

| Deel | Nu | Wordt |
|---|---|---|
| [Opbouw van een tegel](../../../../docs/ontwerp/design.md#opbouw-van-een-tegel) | Vijf regels | Zes regels: de minigrafiek komt tussen het getal en de vergelijking |
| [Grafieken](../../../../docs/ontwerp/design.md#4-grafieken), labels | Elk punt draagt zijn waarde | Geldt niet voor een minigrafiek. Voor lijngrafieken komen de drie plaatsingsregels erbij |
| [Onzekerheid](../../../../docs/ontwerp/design.md#6-onzekerheid), geschat | "geschat" bij het bedrag en bij elke uitkomst die erop rust | `≈` vóór het getal, en één uitleg per kaart |
| Onzekerheid, afgeleid | Bij de grafiek en bij het bedrag | Eén keer per tegel of kaart |

## Niet getekend

- Tien jaar. Bij tien jaar staan de punten in de tegel kas / groepswinst dicht op elkaar.
- Telefoon en donker.
- Een aandeel met ontbrekende jaren, een grens of een open conclusie. De spec beschrijft die gevallen.
- De grafiek van de herinvestering. Daar gelden dezelfde regels voor labels.
