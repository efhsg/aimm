# Schrijf een bugfixrapport

**Doel.** Een bugfixlus herstelt wat het rapport beschrijft en mag zelf opleveren. Het rapport slaagt als de
bouwer de oorzaak herstelt en niet alleen het geval, en de lus in één keer aantoont dat de belegger weer het
juiste ziet.

**Wanneer.** Iets wijkt af van wat een spec, de architectuur of de bron zegt, en het herstel past bij één
eigenaar. Vraagt het een nieuwe afspraak tussen modules of meer dan één soort beslissing, schrijf dan een
[spec](schrijf-spec.md). Welke bugs via de lus gaan, staat in [CLAUDE.md](../../CLAUDE.md) onder Werkwijze.

**Vorm.** `.ai/bugfix/<naam>/report.md` met Symptoom, Oorzaak, Gevolg, `## Gewenst gedrag` en `## Acceptatie`.
De lus leest precies die twee koppen, zoals ze bij de start zijn, en review en acceptatie toetsen de bouw aan
elke zin eronder. Wijzig het rapport niet terwijl de lus loopt: dat maakt haar controles ongeldig en kost een
herstelronde. Blijkt een eis onjuist, dan beslist Erwin.

**Eerst lezen.** Reproduceer het symptoom op oorspronkelijke invoer en volg de beslissing van bron tot
scherm. Schrijf pas als je weet welke keuze de fout mogelijk maakte.

**Wat het rapport beantwoordt.** Dezelfde vijf vragen als een [spec](schrijf-spec.md), zo verdeeld:

- *Symptoom.* Wat de belegger nu ziet, met aandeel, periode en bedrag van de startversie.
- *Oorzaak.* De keuze die de fout mogelijk maakte en waar zij doorwerkt. Beschrijf de soort; de bouwer zoekt
  de verwante gevallen.
- *Gewenst gedrag.* De uitkomst voor de belegger en wie erover beslist, niet de bewerking. Staat er
  "er verandert niets" naast een beginsel, zeg dan welke voorgaat.
- *Acceptatie.* Een korte proef die kan mislukken, de hele soort dekt en in de testomgeving van de lus te doen
  is. Neem het geval op dat het eerst misgaat. De review beproeft ook een mislukte lezing en een ontbrekend
  gegeven.

**Laat toetsen.** Eén reproduceerbaar symptoom met een bekende oorzaak kan direct de lus in. Elk ander
rapport gaat eerst door de specreview: `start-loop spec .ai/bugfix/<naam>` met één vraag over de belofte waar
je het minst zeker van bent ([start-loop](start-loop.md)). Zij kost minuten; een tegenstrijdigheid die pas in
de lus blijkt, kost een herstelronde of een besluit van Erwin.

**Klaar** als het rapport de vragen met bronbewijs beantwoordt, de roadmap het noemt waar het een bekende
afwijking herstelt en alles op `main` staat.
