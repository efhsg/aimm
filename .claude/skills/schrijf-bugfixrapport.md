# Schrijf een bugfixrapport

**Doel.** Een bugfixlus herstelt wat het rapport beschrijft en mag zelf opleveren. Het rapport slaagt als de
bouwer de oorzaak herstelt en niet alleen het geval, en de lus in één keer aantoont dat de belegger weer het
juiste ziet.

**Wanneer.** Iets wijkt af van wat een spec, de architectuur of de bron zegt, en het herstel past bij één
eigenaar. Vraagt het een nieuwe afspraak tussen modules of meer dan één soort beslissing, schrijf dan een
[spec](schrijf-spec.md). Volgt dit op een vorige lus in hetzelfde onderdeel, beoordeel dan het patroon en niet het
nieuwe geval: welke aanname delen ze, en verandert nog een lus het oordeel van de belegger?

**Vorm.** `.ai/bugfix/<naam>/report.md` met Symptoom, Oorzaak, `## Gewenst gedrag` en `## Acceptatie`.
De lus leest precies die twee koppen, zoals ze bij de start zijn, en review en acceptatie toetsen de bouw aan
elke zin eronder. Wijzig het rapport niet terwijl de lus loopt: dat maakt haar controles ongeldig en kost een
herstelronde. Blijkt een eis onjuist, dan beslist Erwin.

**Eerst lezen.** Reproduceer het symptoom op oorspronkelijke invoer en volg de beslissing van bron tot
scherm. Schrijf pas als je weet welke keuze de fout mogelijk maakte.

**Wat het rapport beantwoordt.** De vragen van een [spec](schrijf-spec.md), per kop:

- *Symptoom.* Wat de belegger nu ziet, met aandeel, periode en bedrag van de startversie.
- *Oorzaak.* De keuze die de fout mogelijk maakte en waar zij doorwerkt. Beschrijf de soort; de bouwer zoekt
  de verwante gevallen.
- *Gewenst gedrag.* Benoem de uitkomst voor de belegger, wie erover beslist en de grens van het herstel.
  Neem alleen garanties op die nodig zijn voor het oordeel of de betrouwbaarheid ervan.
- *Acceptatie.* De kleinste proef die laat zien dat de oorzaak weg is: het gemelde geval en het geval dat het
  eerst misgaat als alleen het gemelde is hersteld. De bouwer legt de uitkomst in de testomgeving vast.
  Acceptatie gebruikt dat bewijs voor de oorspronkelijke eisen. Een tegenvoorbeeld uit de review kan een eis
  weerleggen, maar voegt geen eis toe.

**Laat toetsen.** Eén reproduceerbaar symptoom met een bekende oorzaak kan direct de lus in. Elk ander
rapport gaat eerst door de specreview: `start-loop spec .ai/bugfix/<naam>` ([start-loop](start-loop.md)). Zij
kost minuten; een tegenstrijdigheid die pas in de lus blijkt, kost een herstelronde of een besluit van Erwin.

**Klaar** als het rapport de vragen met bronbewijs beantwoordt, de roadmap het noemt waar het een bekende
afwijking herstelt en alles op `main` staat.
