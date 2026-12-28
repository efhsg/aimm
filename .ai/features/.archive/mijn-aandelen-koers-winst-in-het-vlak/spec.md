# Mijn aandelen: koers / winst in het vlak

**Status:** accepted · op de [roadmap](../../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: koers / winst in de lijst](../mijn-aandelen-koers-winst/spec.md)

## Resultaat

**Wat betaal ik voor deze kwaliteit, ook op mijn telefoon?** In elk vlak staat op de tweede
regel hoeveel keer de winst per aandeel ik betaal, in plaats van de kale koers. Zo lees ik
kwaliteit en prijs ook op de telefoon en in Per sector in één blok, en kan ik op de telefoon
op prijs sorteren.

```
Alphabet Inc Class A                  28,8%
GOOGL · 27,1 × winst 2025         2021–2025
Interactive Media & Services
```

Nu toont alleen de lijst op een breed scherm koers / winst. Onder 1000 px en in Per sector
staat de koers, zoals 292,91 USD. Die zegt niets over de prijs en is tussen aandelen niet te
vergelijken.

Het getal is dezelfde prijsindicator als in de lijst: koers / winst op de laatste jaarwinst
uit de opgeslagen uitkomst van Prijs. Er komt geen nieuwe bron, berekening of maat bij; de
wijziging ligt in Rapportage. Volg het [ontwerp](../../../../docs/ontwerp/design.md) en werk
daarin de paragraaf Mijn aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-VlakTelefoon)
en in de repository. De getallen zijn die van de live app op 28 december 2026, ’s avonds.

- [Telefoon](../../../../docs/ontwerp/mijn-aandelen-koers-winst-in-het-vlak/telefoon.html): de
  lijst op 375 px, alle twaalf op naam.
- [Telefoon gesorteerd](../../../../docs/ontwerp/mijn-aandelen-koers-winst-in-het-vlak/telefoon-gesorteerd.html):
  op koers / winst, met “Filter en sorteer” open.
- [Per sector](../../../../docs/ontwerp/mijn-aandelen-koers-winst-in-het-vlak/per-sector.html):
  hetzelfde vlak op 1280 px.

## Afspraken

- **Eén vlak, overal gelijk.** Het vlak van Per sector en het blok van de telefoonweergave
  tonen dezelfde tweede regel, op elke breedte.
- **De tweede regel.** Links staat de ticker, een punt, het getal en “× winst” met het boekjaar:
  “GOOGL · 27,1 × winst 2025”. Het getal heeft één decimaal en staat in `--text`, vet; de rest
  blijft in de stille stijl. Rechts blijven de boekjaren van het rendement staan. De kale
  koers vervalt uit het vlak.
- **Zelfde getal als de lijst.** Getal en boekjaar zijn die van de kolom Koers / winst op een
  breed scherm, en volgen net zo de opgeslagen uitkomst van Prijs, zonder herladen.
- **Zonder getal.** Op de plek van getal en boekjaar staat in de stille stijl dezelfde status
  als in de lijst. Om de hoogte gelijk te houden mag de tekst korter, zolang ik herken wat
  er met koers / winst aan de hand is. Bijvoorbeeld “nog geen koers”, “bijwerken…”,
  “niet zinvol” of “staat niet vast”. De reden voluit staat in het venster achter ⋮.
  Laden en leesfouten houden hun woorden van nu.
- **Hoogte van het vlak.** Passen de boekjaren naast de tekst links, dan blijft het vlak
  even hoog als nu. Anders staan de boekjaren op een eigen regel, zoals nu. De beschikbare
  breedte in het vlak bepaalt wat past. Bij gelijkblijvende breedte verandert de hoogte
  niet door het bijwerken van koersen en uitkomsten. Alleen een foutmelding die verschijnt
  of verdwijnt mag de hoogte veranderen.
- **Sorteren op de telefoon.** “Filter en sorteer” biedt ook “Koers / winst, laag naar hoog” en
  “Koers / winst, hoog naar laag”. De volgorde is die van de lijst: gelijke getallen op naam,
  zonder getal altijd onderaan. De regel eronder zegt “op koers / winst”. De uitzondering dat
  de telefoonweergave dan op naam staat, vervalt.
- **Voetregel.** De zin “Koers / winst: de slotkoers gedeeld door de winst per aandeel over
  het genoemde boekjaar.” staat nu in elke weergave.
- **De koers zelf** staat in het venster achter ⋮ en op Prijs, zoals bij de lijst.
- **Wat blijft.** De eerste regel met naam en rendement, het sterretje bij een voorbehoud, de
  industrie in de telefoonweergave, de signalen, de beslissing met haar link, de koersregel,
  Per sector met zijn vaste volgorde en de lijst op een breed scherm.

## Grenzen

- Analyse beslist wat koers / winst is en wanneer zij niet zinvol is. Rapportage rekent niet en
  toont dezelfde indicator als in de lijst.
- Mijn aandelen leest alleen opgeslagen uitkomsten en werkt koersen bij zoals nu.
- Geen oordeel: een laag getal zegt niet dat het aandeel goedkoop is.

## Bronproef

Op 28 december 2026, ’s avonds, in de live app. De lijst toonde deze getallen: Alphabet 27,1 ·
ASML 49,4 · Bank of America 12,5 · Genuine Parts 254,3 · Ahold Delhaize 14,6 · Micron 10,2 ·
Netflix 25,9 · Nike 15,9 · Shell 16,3 · Sligro 17,4 · TotalEnergies 14,6 · Walt Disney 24,2.
Het boekjaar is 2024 bij Sligro, 2026 bij Micron, Nike en Walt Disney en 2025 bij de andere
acht.

Op 375 × 812 is het document 375 px breed en heeft de tekst in een blok 257 px. Tussen links
en rechts zit 8 px. Gemeten in Inter op 13 px met tabelcijfers en een vet getal:

| Tekst | Breedte |
|---|---|
| “GOOGL · 27,1 × winst 2025”, de langste ticker | 171,3 px |
| “SHELL · 16,3 × winst 2025” | 165,2 px |
| “GOOGL · 292,91 USD”, zoals nu | 133,9 px |
| “2021–2025” | 73,9 px |
| “2021–2022 en 2025” | 129,9 px |
| “GOOGL · bezig met bijwerken” | 180,7 px |
| “GOOGL · koers / winst niet zinvol” | 201,0 px |
| “GOOGL · koers / winst staat niet vast” | 224,4 px |

De gewone regel past dus met 3,8 px over: 171,3 + 8 + 73,9 = 253,2 px. Bij Bank of America en
Sligro staan de boekjaren nu al op een eigen regel en dat blijft zo. Bij GOOGL met 2021–2025
vraagt “bezig met bijwerken” in totaal 262,6 px, “koers / winst niet zinvol” 282,9 px en
“koers / winst staat niet vast” 306,3 px. Geen van die drie teksten past in deze opmaak
naast de boekjaren. Tijdens het bijwerken is nog onbekend of er een getal volgt.

In Per sector op 1280 × 800 heeft de pagina geen schuifbalk. Een vlak is 395,3 px breed en
de tekst heeft 327,3 px. De gewone regel past ruim, ook met “2021–2022 en 2025” ernaast:
171,3 + 8 + 129,9 = 309,2 px. Met een schuifbalk van 15 px blijft er 322 px over.

Nu zijn de blokken op de telefoon 84 of 85 px hoog, met een industrie of naam van twee regels
104 tot 107 px, en de vlakken in Per sector 64 of 65 px.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 375 × 812 in Lijst, op naam. In elk blok lees ik op de tweede regel
   de ticker, een vet getal en “× winst” met een boekjaar, en rechts de boekjaren van het
   rendement. De kale koers staat er niet meer. De blokken zijn even hoog als vóór deze stap:
   84 of 85 px bij Alphabet en Genuine Parts. Alleen bij Bank of America en Sligro staan de
   boekjaren op een eigen regel.
2. Open de lijst op 1280 × 800 en vergelijk Netflix en TotalEnergies: getal en boekjaar zijn
   in het blok op de telefoon dezelfde als in de kolom Koers / winst.
3. Kies op 375 px via “Filter en sorteer” “Koers / winst, laag naar hoog”. De getallen lopen op
   van boven naar beneden en de regel eronder zegt “op koers / winst”. Laad de pagina opnieuw:
   de volgorde staat er nog. Kies “hoog naar laag”: de volgorde is omgekeerd.
4. Kies Per sector op 1280 × 800. Elk vlak toont dezelfde tweede regel als op de telefoon,
   niets breekt en elk vlak zonder signaal is 64 of 65 px hoog.
5. Open het overzicht op 375 px als koersen aan de beurt zijn. Tijdens het bijwerken wisselt
   geen blok van hoogte, en de getallen verschijnen vanzelf.
6. Open ⋮ bij Alphabet: de koers met haar dag staat er, zoals bij de lijst. De voetregel
   bevat in beide weergaven de zin over koers / winst.
7. Een aandeel zonder koers of met verlies kan ik niet zelf oproepen. Als bewijs volstaat een
   browserproef van de bouwer op 375 px met een notering zonder opgeslagen koers, een
   uitkomst die nog wordt aangevuld en een die de analyse niet zinvol noemt. Die toont de
   drie herkenbare statussen, de reden achter ⋮ en bij sorteren alle drie onderaan. Meet
   bij GOOGL met 2021–2025 de hoogte tijdens het bijwerken en zodra de analyse koers / winst
   niet zinvol noemt. Zonder foutmelding zijn beide metingen gelijk (84 of 85 px, zoals
   in proef 1) en blijven de boekjaren naast de status staan.
