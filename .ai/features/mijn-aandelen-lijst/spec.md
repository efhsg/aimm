# Mijn aandelen: zoeken en lijst

**Status:** draft · op de [roadmap](../../../docs/roadmap.md) · vervolg op
[Mijn aandelen: gemiddeld rendement en beheer per aandeel](../.archive/mijn-aandelen-gemiddeld-rendement/spec.md)

## Resultaat

**Hoe vind ik snel één aandeel?** Ik typ een deel van de naam of de ticker en druk op Enter.
Het aandeel opent, zonder muis. Het zoekveld staat in beide weergaven van Mijn aandelen.

**Hoe bekijk ik mijn aandelen op een andere volgorde dan per sector?** Naast de weergave
**Per sector** is er de weergave **Lijst**: één regel per aandeel, te sorteren per kolom en te
beperken tot een sector of industrie. Alle dertien aandelen passen daar op één scherm.

```
Aandeel ↑               Industrie       Koers        Gem. rendement ↕           Beslissing ↕
Netflix Inc  NFLX       Entertainment   65,59 USD    21,2%  2021–2025                          ⋮
Shell PLC  SHELL        Oil, Gas & …    45,81 EUR    11,3%  2021–2025 · met voorbehoud         ⋮
```

De lijst toont dezelfde opgeslagen uitkomsten als de weergave per sector. Er komt geen nieuwe
bron, berekening of maat bij; de wijziging ligt in Rapportage. Volg het
[ontwerp](../../../docs/ontwerp/design.md) en werk daarin de paragraaf Mijn aandelen bij.

## Schermontwerp

De voorbeelden staan op het [canvas](https://claude.ai/artifact/QyetMmqTnmB3TsM6xo13ZV#artboard-LijstModus)
en in de repository. De cijfers en koersen zijn die van AIMM op 28 december 2026.

- [Lijst](../../../docs/ontwerp/mijn-aandelen-lijst/lijst.html): alle dertien op naam. Op 1280 × 800
  eindigt de lijst op 786 px.
- [Lijst op rendement](../../../docs/ontwerp/mijn-aandelen-lijst/lijst-op-rendement.html): elke maat
  in haar eigen groep.
- [Lijst met beslissingen](../../../docs/ontwerp/mijn-aandelen-lijst/lijst-met-beslissingen.html): de
  drie beslissingen zijn verzonnen.
- [Keuzelijst open](../../../docs/ontwerp/mijn-aandelen-lijst/keuzelijst-open.html): getekend; in de
  app is het de lijst van het systeem.
- [Lijst gezocht](../../../docs/ontwerp/mijn-aandelen-lijst/lijst-gezocht.html) en
  [per sector gezocht](../../../docs/ontwerp/mijn-aandelen-lijst/per-sector-gezocht.html): zoeken in
  beide weergaven.
- [Geen treffer](../../../docs/ontwerp/mijn-aandelen-lijst/geen-treffer.html).
- [Telefoon](../../../docs/ontwerp/mijn-aandelen-lijst/telefoon.html): de lijst op 390 px.

## Afspraken

- **Twee weergaven.** Rechtsboven staat de schakelaar “Per sector” en “Lijst”. De gekozen
  weergave is zichtbaar zonder kleur. De weergave per sector blijft zoals zij is.
- **Bovenrand.** Titel, zoekveld, in de lijst de keuzelijst, de teller, de schakelaar en
  “+ Aandeel toevoegen” staan op een breed scherm op één regel.
- **Zoeken.** Het zoekveld filtert bij elke toets op naam en ticker, ook midden in een woord en
  zonder onderscheid tussen hoofd- en kleine letters. De teller zegt hoeveel aandelen er staan,
  zoals “4 van 13”. Per sector vervalt een sector zonder treffer.
- **Toetsenbord.** De toets “/” zet de cursor in het zoekveld, behalve als ik al in een veld typ.
  Enter opent Verdienkracht van de bovenste treffer. Die treffer is herkenbaar aan een lichte
  achtergrond en het etiket “Enter”. Escape wist de zoekterm. Op een aanraakscherm staat de
  hint “/” er niet.
- **Geen treffer.** Er staat dan “Geen aandeel met “tesla” in Mijn aandelen.” met twee knoppen:
  de zoekterm wissen, en dezelfde term zoeken om toe te voegen. De tweede opent het venster
  Aandeel toevoegen met de term ingevuld.
- **Kolommen van de lijst.** Aandeel met ticker, Industrie, Koers, Gem. rendement met de
  boekjaren en “met voorbehoud”, Beslissing en de knop ⋮. De sector staat niet in de lijst; zij
  zit in de keuzelijst en in de weergave per sector. Een signaal staat onder de naam, in de
  woorden van nu.
- **Niets afkappen.** Een lange naam of industrie breekt binnen haar cel. Alleen die rij wordt
  hoger. Een gewone rij is één regel.
- **Openen.** Een klik op een rij opent Verdienkracht, zoals het vlak per sector. De beslissing
  houdt haar eigen link naar Beslissing en ⋮ zijn eigen venster.
- **Sorteren.** Een klik op de kop van Aandeel, Industrie, Gem. rendement of Beslissing sorteert;
  een tweede klik keert om. Een lichte pijl toont welke koppen sorteerbaar zijn, een donkere
  pijl de richting van nu. De lijst opent op naam. Koers is niet sorteerbaar: valuta door
  elkaar geven een volgorde zonder betekenis. Wat ontbreekt, staat altijd onderaan.
- **Sorteren op rendement.** Twee rendementsmaten staan nooit door elkaar. De meest voorkomende
  maat staat eerst, van hoog naar laag. Elke andere maat volgt in een eigen groep met haar naam,
  zoals “Andere maat: rendement op eigen vermogen vóór belasting”. Daarna volgt “Zonder
  rendement”. Omkeren keert de volgorde binnen elke groep om, niet de groepen.
- **Beslissing in de lijst.** De kolom toont de keuze met haar stand in woorden, als link naar
  Beslissing: “Houden · binnen je grens”. Buiten de grens krijgt zij een rand, een vlak in
  `--warn-bg` en vette tekst. Zonder nieuw jaarverslag staat alleen de keuze. Een melding bij
  de beslissing blijft zichtbaar in dezelfde cel. Zonder beslissing is de cel leeg. Sorteren
  zet eerst wat aandacht vraagt: buiten de grens, open, binnen de grens, nog niet getoetst.
- **Keuzelijst.** Alleen in de lijst. Zij noemt “Alle sectoren”, elke sector uit mijn aandelen
  en “Sector nog onbekend” als dat voorkomt. Een sector toont haar industrieën alleen als zij
  er in mijn aandelen meer dan één heeft. Zoekterm en keuze gelden samen.
- **Onthouden.** Weergave en sortering blijven staan, ook na het sluiten van de browser.
  Zoekterm en keuze blijven staan tot ik ze wis of het tabblad sluit, ook als ik een aandeel
  open en terugkom.
- **Telefoon.** Op 390 px is elke rij een blok met naam en rendement, ticker met koers en
  boekjaren, en de industrie. Keuzelijst en sortering zitten achter één knop “Filter en
  sorteer”; een regel eronder zegt wat nu geldt. Er schuift niets opzij.
- **Wat blijft.** De voetregel, Herkomst per aandeel, de standen per veld, het venster achter ⋮
  en de toegankelijke namen. Openen leest alleen opgeslagen uitkomsten.

## Bronproef

Opgeslagen standen van 28 december 2026: dertien aandelen, zeven industrieën met een bekende
sector, geen actieve beslissing. Twee sectoren hebben meer dan één industrie in de lijst.

De keuzelijst telt daarmee twaalf keuzes, in deze volgorde: Alle sectoren, Communication
Services, Entertainment, Interactive Media & Services, Consumer Discretionary, Distributors,
Textiles, Apparel & Luxury Goods, Consumer Staples, Energy, Financials, Information Technology,
Sector nog onbekend.

Gesorteerd op rendement van hoog naar laag:

| Groep | Aandelen in volgorde |
|---|---|
| Rendement op aangewend kapitaal (ROCE) | ASML 36,1% · Alphabet 28,8% · Micron 21,5% · Netflix 21,2% · Nike 18,9% · TotalEnergies 15,3% · Genuine Parts 14,7% · Shell 11,3% · Ahold Delhaize 10,1% · Walt Disney 5,7% · Sligro 4,4% |
| Andere maat: rendement op eigen vermogen vóór belasting | Bank of America 12,2% |
| Zonder rendement | Alibaba |

De zoekterm “al” geeft vier aandelen: Alibaba, Alphabet, TotalEnergies en Walt Disney. De term
“ne” geeft er vier: Genuine Parts, Netflix, TotalEnergies en Walt Disney.

De kolombreedtes van het voorbeeld zijn nagemeten in Inter, het lettertype van de app. De langste
waarden van nu passen op één regel: “Koninklijke Ahold Delhaize NV”, “Semiconductors &
Semiconductor Equipment” en “2022–2026 · met voorbehoud”.

## Acceptatietest eigenaar

1. Open Mijn aandelen op 1280 × 800 en kies Lijst. Ik zie alle dertien aandelen zonder scrollen,
   op naam: Alibaba bovenaan, Walt Disney onderaan. De bovenrand staat op één regel.
2. Druk op “/” en typ “al”. De teller zegt “4 van 13” en ik zie Alibaba, Alphabet, TotalEnergies
   en Walt Disney. Alibaba heeft het etiket “Enter”. Druk op Enter: Verdienkracht van Alibaba
   opent. Ga terug: de zoekterm staat er nog. Druk op Escape: alle dertien staan er weer.
3. Kies Per sector en typ “ne”. Ik zie drie sectoren met vier aandelen; Netflix heeft het etiket
   “Enter”. Wis de zoekterm en typ “tesla”: ik lees “Geen aandeel met “tesla” in Mijn aandelen.”
   De tweede knop opent Aandeel toevoegen met “tesla” ingevuld.
4. Kies Lijst en klik op de kop Gem. rendement. De volgorde en de groepen zijn die van de
   bronproef. Klik nogmaals: Sligro staat nu bovenaan, Bank of America en Alibaba blijven
   onderaan in hun groep. Klik op de kop Koers: er gebeurt niets.
5. Open de keuzelijst. Zij noemt de twaalf keuzes van de bronproef. Kies Energy: ik zie Shell en
   TotalEnergies en de teller zegt “2 van 13”. Kies Entertainment: ik zie Netflix en Walt Disney.
6. Leg in een geïsoleerde kopie bij Shell een beslissing vast die buiten de grens valt en bij
   Netflix een nieuwe beslissing. Bij Shell staat de keuze met “buiten je grens” in een omrand
   vlak; een klik opent Beslissing. Bij Netflix staat alleen de keuze. Klik op de kop
   Beslissing: Shell staat bovenaan, de aandelen zonder beslissing onderaan.
7. Sorteer op rendement en laad de pagina opnieuw. De lijst staat er nog, op rendement.
8. Herhaal stap 1, 2 en 5 op 390 px breed. Elke rij is een blok, de keuzelijst zit achter
   “Filter en sorteer”, het zoekveld toont geen “/” en niets schuift opzij.
