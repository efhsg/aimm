# Het etiket Enter past niet in de rij van de treffer

## Symptoom en bronproef

Live app op 28 december 2026, na het herstel van
[de verspringende lijst](../rij-verspringt-bij-etiket-enter/report.md), op 1280 × 800 in de
weergave Lijst. Typ “al”. Het etiket “Enter” hangt als lipje bovenin de rij van Alphabet.
Gemeten: het lipje is 42 × 11 px met een letter van 12 px. Het eindigt op 199 px en de naam
begint op 200 px. Het leest als een stempel dat net niet past.

De rij biedt geen betere plek. Naast een lange naam is geen ruimte: Koninklijke Ahold Delhaize
houdt 9 px over. Boven en onder de rij raakt het etiket een ander onderdeel, zoals de
sorteerknop. Dat staat in het vorige rapport. De oorzaak ligt in het ontwerp van
[Mijn aandelen: zoeken en lijst](../../../features/.archive/mijn-aandelen-lijst/spec.md), dat het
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
voorbeelden [lijst gezocht](../../../../docs/ontwerp/mijn-aandelen-lijst/lijst-gezocht.html) en
[per sector gezocht](../../../../docs/ontwerp/mijn-aandelen-lijst/per-sector-gezocht.html) tonen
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

## Reparatie

**Oorzaak.** De hint hoorde bij de toets, maar stond bij de treffer. Een rij heeft daar geen ruimte voor,
dus elke plek in de rij bleef knellen.

**Herstel.**

- `Zoekveld` in `frontend/app/aandelenlijst.tsx` kiest de toetshint: “Enter” bij een treffer, “/” in een leeg
  veld en anders niets. Het gebruikt dezelfde `treffer` als de toets Enter, dus hint en werking lopen gelijk.
- Een verborgen tekst bij het veld zegt “Enter opent Alphabet Inc Class A.” Die is de beschrijving van het
  veld en is ook een statusmelding, zodat een schermlezer een wisselende treffer tijdens het typen kan melden.
- Het etiket en zijn stijl zijn weg uit `frontend/app/aandelenstand.tsx` en `frontend/app/aandelen.module.css`.
- Eén stijlregel tekent de streep van 3 px over de link van de treffer, in beide weergaven. Het is een rand,
  omdat een schaduw bij hoog contrast verdwijnt.
- Met een term houdt het veld rechts 64 px vrij, ook zonder treffer. Zo verspringt het kruisje niet tussen toetsen.
- De paragraaf Mijn aandelen in `docs/ontwerp/design.md` is bijgewerkt.

**Bewijs.** Dezelfde browserproef vóór en na het herstel, in de testomgeving van de worktree. Zeven aandelen
kwamen uit de broncache. Netflix, Micron, Sligro, Walt Disney, “Électricité Ångström” en een verzonnen naam van
meerdere regels zijn in de browser toegevoegd, zonder cijfers. Elf zoektermen in vijf beelden: Lijst op 1280,
1000 en 390 px en Per sector op 1280 en 390 px.

| Toets | Vóór | Na |
|---|---|---|
| Hint bij een treffer, 1280 en 1000 px | “/” | “Enter” |
| Hint zonder treffer (“altesla”) | “/” | geen |
| Hint op 390 px, en op een nagebootst aanraakscherm van 1280 px | geen | geen |
| Etiket in de treffer | ja, in alle beelden | nergens |
| Streep links op de treffer | nee | ja, in alle beelden |
| Rij of vlak hoger dan zonder term (marge 1 px voor de scheidingslijn) of breder | nee | nee |
| Naam in Lijst op dezelfde afstand van links | ja | ja |
| Pagina schuift opzij | nee | nee |

- Enter opent bij “al”, “n” en “net” op 1280 px in beide weergaven de gemarkeerde treffer.
- Met “al” keert een klik 4 px boven de eerste rij de volgorde om. Walt Disney staat dan bovenaan en is gemarkeerd.
- Escape wist de term, waarna “/” terug is. De toets “/” zet de cursor in het veld.
- Bij “altesla” staat de melding over geen treffer er met haar twee knoppen.
- De streep is ook zichtbaar in het donkere thema en bij hoog contrast.
- `scripts/check.sh` slaagt (483 tests) en `scripts/architectuur.sh` meldt geen schendingen.

**Grenzen.** Niet beproefd met een echte schermlezer of op een echt aanraakscherm. Met alleen
spaties in het veld staat er geen hint: er is dan geen zoekterm en het veld is niet leeg. Er is geen
automatische test toegevoegd.

<!-- promptmanager-loop-run-trace run=863 -->
### Runspoor AIMM #268

Dit runspoor vat het opgeslagen bewijs van AIMM #268 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #268
- Keten: `Bugfix`
- Branch: `delivery/run-863-etiket-enter-naar-zoekveld` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `f43f37e8fae3`, spec `1298f0e1f5d4`

#### Release

- Automatisch geaccepteerd op 2026-12-28 17:21:36 na een positieve acceptatieproef (item #14783).
- Releasecommit: `5a74278317d7`
- Mergecommit: `fdc4a9576fa0`
- Gedeployde commit: `fdc4a9576fa0`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f43f37e8fae3`, spec `1298f0e1f5d4`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f43f37e8fae3`, spec `1298f0e1f5d4`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f43f37e8fae3`, spec `1298f0e1f5d4`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `f43f37e8fae3`, spec `1298f0e1f5d4`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14778): controles green in 148 s, review in 27 s

#### Acceptatieproeven

- Versie `5a74278317d7`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
