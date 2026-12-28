# Het etiket Enter past niet in de rij van de treffer

## Symptoom en bronproef

Live app op 28 december 2026, na het herstel van
[de verspringende lijst](../.archive/rij-verspringt-bij-etiket-enter/report.md), op 1280 × 800 in de
weergave Lijst. Typ “al”. Het etiket “Enter” hangt als lipje bovenin de rij van Alphabet.
Gemeten: het lipje is 42 × 11 px met een letter van 12 px. Het eindigt op 199 px en de naam
begint op 200 px. Het leest als een stempel dat net niet past.

De rij biedt geen betere plek. Naast een lange naam is geen ruimte: Koninklijke Ahold Delhaize
houdt 9 px over. Boven en onder de rij raakt het etiket een ander onderdeel, zoals de
sorteerknop. Dat staat in het vorige rapport. De oorzaak ligt in het ontwerp van
[Mijn aandelen: zoeken en lijst](../../features/.archive/mijn-aandelen-lijst/spec.md), dat het
etiket bij de treffer vroeg. Erwin koos op 28 december 2026 voor de hint in het zoekveld.

## Gewenst gedrag

De hint staat in het zoekveld, waar ik typ. Staat er een zoekterm met minstens één treffer,
dan toont het veld “Enter” op de plek waar een leeg veld “/” toont. Zonder treffer toont het
veld geen toetshint. Een leeg veld toont “/”, zoals nu. Op een aanraakscherm en in de
telefoonweergave toont het veld geen toetshint, ook niet “Enter”.

De rij of het vlak van de treffer heeft geen etiket meer. De treffer blijft herkenbaar aan de
lichte achtergrond en aan een tweede kenmerk dat niet van kleur afhangt, zoals een streep aan
de linkerkant. Dat kenmerk verschuift geen tekst en maakt geen rij of vlak hoger of breder.
Voor een schermlezer zegt het zoekveld welk aandeel Enter opent.

De werking van “/”, Enter en Escape, de knop om de term te wissen, de teller en de melding bij
geen treffer blijven gelijk. Dit geldt in beide weergaven, zonder regel per aandeel. De
voorbeelden [lijst gezocht](../../../docs/ontwerp/mijn-aandelen-lijst/lijst-gezocht.html) en
[per sector gezocht](../../../docs/ontwerp/mijn-aandelen-lijst/per-sector-gezocht.html) tonen
het bedoelde beeld. Werk de paragraaf Mijn aandelen in het ontwerp bij.

## Acceptatie

1. Open Mijn aandelen op 1280 × 800 en kies Lijst. Het lege zoekveld toont “/”. Typ “al”: het
   veld toont “Enter”. De rij van Alphabet heeft een lichte achtergrond en een streep links,
   en geen etiket. Elke naam in de lijst begint op dezelfde afstand van de linkerrand als
   zonder zoekterm, en geen rij is hoger dan zonder zoekterm.
2. Druk op Enter: Verdienkracht van Alphabet opent. Ga terug en typ “tesla” erbij tot er geen
   treffer is: het veld toont geen toetshint en de melding over geen treffer staat er.
3. Wis de term. Typ “n”, “ne” en “net” na elkaar: het veld toont telkens “Enter”, geen rij
   wisselt van hoogte en Enter opent de gemarkeerde treffer.
4. Typ “al” en klik op de kop Aandeel, vlak boven de eerste rij: de volgorde keert om en de
   markering staat bij de nieuwe bovenste treffer.
5. Kies Per sector en typ “ne”: het veld toont “Enter” en het vlak van Netflix is gemarkeerd,
   zonder etiket. Geen vlak is hoger dan zonder zoekterm.
6. Herhaal stap 1 en 5 op 390 px breed. Het veld toont geen toetshint, de treffer is
   gemarkeerd en niets schuift opzij.
