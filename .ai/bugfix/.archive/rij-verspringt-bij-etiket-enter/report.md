# De lijst verspringt als de bovenste treffer het etiket Enter krijgt

## Symptoom en bronproef

Live app op 28 december 2026, na [Mijn aandelen: zoeken en lijst](../../../features/.archive/mijn-aandelen-lijst/spec.md),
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

## Reparatie

**Keuze.** Het etiket staat voortaan op de bovenrand van de treffer, links boven de naam, in
plaats van achter de ticker. Naast een lange naam is niet genoeg plaats (Ahold Delhaize houdt
9 px over); alleen de witruimte boven de regel is er bij elke naam.

**Oorzaak.** In beide weergaven was het etiket deel van de tekst en kon het die laten afbreken.
De fout zat ook in Per sector: Ahold Delhaize ging daar van 64 naar 86,5 px. Smallere schermen
troffen meer aandelen, zoals Netflix, Sligro en Walt Disney op 1000 px en Micron op 390 px.

**Herstel.** Eén stijlregel, `.toets` in `frontend/app/aandelen.module.css`, haalt het etiket uit de
tekststroom. In `frontend/app/aandelenstand.tsx` staat het nu vóór de naam, in de tabelrij en in
het vlak. `docs/ontwerp/design.md` noemt de plek.

**Bewijs.** Dezelfde browserproef vóór en na het herstel, in de testomgeving van de worktree.
Zeven aandelen kwamen uit de broncache. Micron, Netflix, Shell, Sligro (met signaal), Walt Disney en
een verzonnen naam van meerdere regels zijn in de browser toegevoegd met cijfers van Alphabet. Koersen en
beslissingen ontbraken. Per beeld zestien zoektermen, waaronder die uit de acceptatie:

| Beeld | Vóór | Na |
|---|---|---|
| Lijst 1280 px | Alphabet 44 → 64, Ahold 44 → 63,5 | Alphabet 44, Ahold 43,5, Sligro 57,5 |
| Lijst 1000 px | o.a. Alphabet 64 → 84, Netflix 44 → 63,5 | geen rij hoger |
| Per sector 1280 px | Ahold 64 → 86,5 | Ahold 64 |
| Lijst 390 px | Micron 104 → 125,5 | geen vlak hoger |
| Per sector 390 px | Micron 65 → 86,5 | geen vlak hoger |

- Met “al” staan TotalEnergies en Walt Disney in de lijst op 1280 px 20 px hoger dan vóór het
  herstel. De verzonnen naam stond daar tussen hen in.
- Enter opent bij “n”, “ne” en “net” op 1280 px in beide weergaven de treffer met het etiket.
- Het etiket bedekt geen tekst, ook niet onder een tussenkop bij sorteren op rendement. Het blijft
  leesbaar bij toetsenbordfocus. Een klik op de onderste helft opent het aandeel. De naam van de link bevat het etiket niet.
- `scripts/check.sh` slaagt (483 tests) en `scripts/architectuur.sh` meldt geen schendingen.

**Grenzen.** Hoogten kunnen een halve tot één pixel verschillen als een rij door het filteren de
eerste of laatste wordt. Dat komt van de scheidingslijn, was er al en staat los van het etiket.
Op een aanraakscherm blijft het etiket zichtbaar, zoals voorheen; dat is niet op een toestel beproefd.
Er is geen automatische test toegevoegd.

### Aanvulling bij R1-F1: het etiket nam klikken van de sorteerknop weg

**Keuze.** Het etiket hangt nu binnen de treffer aan de bovenrand, boven de naam. Dit vervangt de plek
op de rand uit de eerste reparatie; de metingen van de rijhoogte hierboven gingen over die plek.

**Oorzaak.** Het etiket stak 8 px boven de treffer uit. Dat vlak hoort bij een ander onderdeel: in de lijst
de sorteerknop of een tussenkop, per sector de sectorkop. Door `pointer-events: none` ging een klik op de
bovenste helft naar de sorteerknop. Onder de treffer uitsteken zou hetzelfde doen met de link van de volgende rij.
Alleen de witruimte binnen de treffer is van de treffer zelf: tot de letters van de naam zo'n 15 px, bij É minder.

**Herstel.** `.toets` in `frontend/app/aandelen.module.css` is 11 px hoog, gevuld in plaats van omrand, en
begint op de bovenrand van de treffer. De letter blijft 12 px. Een klik op het etiket gaat naar de link van de treffer.
`docs/ontwerp/design.md` noemt de nieuwe plek.

**Bewijs.** Browserproef in de testomgeving van de worktree: zeven aandelen uit de broncache, en in de browser
nagebootst Sligro (met signaal), Walt Disney, Micron, Netflix, “Électricité Ångström” en een naam van meerdere regels.
Twaalf zoektermen in lijst op 1280, 1000 en 390 px en Per sector op 1280 en 390 px, samen zestig situaties:

| Toets | Eerste reparatie | Nu |
|---|---|---|
| Lijst 1280 px, “al”: klik 4 px onder de bovenrand van het etiket | sortering keert om | opent Alphabet |
| Klik op de kop Aandeel, 4 px boven de eerste rij | niet apart gemeten | sorteert, en nogmaals terug |
| Klik op de naam van de tweede rij | niet apart gemeten | opent TotalEnergies |
| Elk meetpunt op het etiket hoort bij de treffer | nee | ja, in alle zestig |
| Het etiket bedekt letters, ook accenten | niet bij “al” | nee, in alle zestig |
| Een rij of vlak wordt hoger door het etiket | nee | nee, in alle zestig |

Onder een tussenkop (sorteren op rendement, “bank”) geldt hetzelfde. In het donkere thema en bij toetsenbordfocus
is het etiket leesbaar. `scripts/check.sh` slaagt (483 tests); `scripts/architectuur.sh` meldt geen schendingen.

**Grens.** Het etiket staat dicht op de naam, want meer witruimte is er binnen een rij van 44 px niet.

<!-- promptmanager-loop-run-trace run=862 -->
### Runspoor AIMM #267

Dit runspoor vat het opgeslagen bewijs van AIMM #267 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #267
- Keten: `Bugfix`
- Branch: `delivery/run-862-rij-verspringt-bij-etiket-enter` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `f582f4a8e5a5`, spec `0722138c1f36`

#### Release

- Automatisch geaccepteerd op 2026-12-28 16:54:43 na een positieve acceptatieproef (item #14773).
- Releasecommit: `3f68c032843b`
- Mergecommit: `6344ced4d138`
- Gedeployde commit: `6344ced4d138`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f582f4a8e5a5`, spec `0722138c1f36`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f582f4a8e5a5`, spec `0722138c1f36`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `f582f4a8e5a5`, spec `0722138c1f36`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `710a75dc9b43`, spec `0722138c1f36`, bevindingen: 1
  - hoog: Bij 1280 × 800 en zoekterm ‘al’ valt de bovenste helft van het etiket door de negatieve verschuiving en pointer-events: none over de sorteerknop Aandeel, waardoor een klik 4 px onder de bovenrand de volgorde omkeert en Enter vervolgens TotalEnergies opent in plaats van Alphabet.
  - Tegelijk met de controles (item #14761): controles green in 178 s, review in 79 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `f582f4a8e5a5`, spec `0722138c1f36`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14768): controles green in 184 s, review in 72 s

#### Acceptatieproeven

- Versie `3f68c032843b`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
