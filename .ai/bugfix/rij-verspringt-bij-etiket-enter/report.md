# De lijst verspringt als de bovenste treffer het etiket Enter krijgt

## Symptoom en bronproef

Live app op 28 december 2026, na [Mijn aandelen: zoeken en lijst](../../features/.archive/mijn-aandelen-lijst/spec.md),
op 1280 × 800 in de weergave Lijst met twaalf aandelen.

Typ “al” in het zoekveld. Alphabet is de bovenste treffer en krijgt het etiket “Enter”.
De rij van Alphabet wordt 64 px hoog in plaats van 44 px. De ticker en het etiket staan
dan op een tweede regel onder de naam. Alles eronder schuift 20 px op, bij elke toets
waarmee de bovenste treffer wisselt.

Gemeten in de app: de kolom Aandeel is 272 px breed en biedt 248 px voor de tekst. Het
etiket vraagt 52 px, met zijn marge van 8 px. Zonder etiket houden drie van de twaalf
aandelen minder dan 52 px over:

| Aandeel | Naam met ticker | Vrije ruimte |
|---|---:|---:|
| Koninklijke Ahold Delhaize NV | 239 px | 9 px |
| Alphabet Inc Class A | 200 px | 48 px |
| Sligro Food Group NV | 197 px | 51 px |

De andere negen houden 58 px of meer over en verspringen niet.

De oorzaak ligt in de opmaak van de rij. Het etiket staat in de lopende tekst van de cel,
direct achter de ticker en zonder afbreekpunt ertussen. Past het niet, dan gaat de ticker
mee naar de volgende regel. In de weergave Per sector is dit niet waargenomen; daar is
het vlak breder.

## Gewenst gedrag

De rij van de bovenste treffer is even hoog als dezelfde rij zonder etiket. Typen laat
geen rij van hoogte wisselen doordat het etiket verschijnt of verdwijnt. De naam, de
ticker, het etiket en een signaal blijven alle vier leesbaar; er wordt niets afgekapt.
De treffer blijft herkenbaar aan de lichte achtergrond en het etiket “Enter”.

Dit geldt in beide weergaven en voor elke naam, zonder regel per aandeel. Een naam die
zonder etiket al twee regels nodig heeft, mag die houden. De kolommen, de volgorde, de
werking van Enter en de toegankelijke namen blijven gelijk.

## Acceptatie

1. Open Mijn aandelen op 1280 × 800 en kies Lijst. Typ “al”: de rij van Alphabet is 44 px
   hoog, met het etiket “Enter”, en TotalEnergies en Walt Disney staan op dezelfde plek
   als vóór het typen van de tweede letter.
2. Wis de term en typ “kon”: de rij van Koninklijke Ahold Delhaize is even hoog als
   zonder zoekterm en toont het etiket.
3. Wis de term en typ “sli”: de rij van Sligro houdt haar hoogte van 58 px met het signaal
   “2025 ontbreekt in de jaarcijfers.” en toont het etiket.
4. Typ “n”, “ne” en “net” na elkaar: geen rij wisselt van hoogte en Enter opent telkens
   de treffer met het etiket.
5. Herhaal stap 1 en 2 in Per sector en op 390 px breed in de lijst. Geen vlak of blok
   wordt hoger door het etiket; op een aanraakscherm mag het etiket ontbreken als dat nu
   ook zo is.
