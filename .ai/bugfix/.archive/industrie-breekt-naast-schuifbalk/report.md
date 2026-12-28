# De industrie breekt in de lijst zodra de pagina een schuifbalk heeft

## Symptoom en bronproef

Live app op 28 december 2026, na
[koers / winst in de lijst](../../../features/.archive/mijn-aandelen-koers-winst/spec.md) (AIMM #273),
in de Browser-pane op 1280 × 800 in de weergave Lijst, op naam.

Bij ASML en Micron staat “Semiconductors & Semiconductor Equipment” op twee regels. Hun rijen
zijn 64 px hoog in plaats van 44 px en de tabel eindigt op 770 px in plaats van 730 px. De spec
vraagt dat de langste waarden van nu op één regel passen en dat een gewone rij 44 px blijft.

Gemeten:

- De pagina is 921 px hoog en heeft dus een verticale schuifbalk. Die neemt 15 px: het
  document is 1265 px breed en de tabel 1215 px.
- De kolommen zijn 295, 284, 78, 149, 78, 73, 212 en 46 px. Alleen Industrie, de tweede, rekt
  mee; de andere zeven staan vast in `frontend/app/aandelen.module.css`.
- “Semiconductors & Semiconductor Equipment” is in Inter op 13 px 278,2 px breed en vraagt met
  de celranden 294,2 px. De kolom komt 10 px tekort.

Zonder schuifbalk is de tabel 1230 px en Industrie 299 px; dan past het. De proeven van de lus
draaiden in een browser zonder zichtbare schuifbalk en zagen de fout daardoor niet. Ook zonder
de twee hogere rijen is de pagina hoger dan 800 px, dus op dit scherm is de schuifbalk er altijd.

De vaste kolommen hebben ruimte over. Nagerekend in Inter vragen de langste waarden van nu,
met celranden: het rendement 62,4 px, de boekjaren 144,5 px (“2025 · staat niet vast”), het
getal van koers / winst 60,8 px (“254,3”), de kop “Koers / winst ↕” 107,8 px over haar twee
kolommen en de beslissing 188,3 px (“Houden · buiten je grens”).

## Gewenst gedrag

In de lijst past de langste industrie van nu op één regel, ook als de pagina een verticale
schuifbalk van 15 px heeft. Een gewone rij is dan 44 px hoog. De andere langste waarden van nu
blijven op één regel passen: “Koninklijke Ahold Delhaize NV” met zijn ticker, “2021–2022 en
2025”, “2025 · staat niet vast”, “254,3” en “Houden · buiten je grens”. Er komt geen regel per
aandeel of per industrie. Een nog langere naam of industrie mag blijven breken in haar cel,
zoals nu. De telefoonweergave en Per sector blijven gelijk.

## Acceptatie

1. Open Mijn aandelen in Lijst, op naam, in een venster waarin het document 1265 px breed is:
   1280 × 800 met een zichtbare schuifbalk, of 1265 × 800 zonder. Bij ASML en Micron staat de
   industrie op één regel. Elke rij is 44 px hoog, behalve een rij met een signaal. De tabel
   eindigt met twaalf aandelen niet lager dan 730 px.
2. In hetzelfde venster passen ook de naam van Ahold Delhaize met zijn ticker, de boekjaren
   “2021–2022 en 2025” bij Bank of America en het getal bij Genuine Parts op één regel, en
   staat geen tekst over een andere kolom heen.
3. Sorteer op koers / winst en terug op naam: geen rij wisselt van hoogte.
4. Herhaal stap 1 op 1280 × 800 zonder schuifbalk en op 1100 px breed: de industrie van ASML
   staat op één regel of breekt alleen als de kolom werkelijk te smal is, en niets schuift
   opzij.

## Reparatie

**Oorzaak.** De zes vaste kolommen kregen samen 636 px, meer dan hun langste teksten vragen. Industrie
is de enige kolom die meerekt en droeg dus elk tekort van de pagina, zoals de 15 px van een schuifbalk.

**Herstel.** In [aandelen.module.css](../../../../frontend/app/aandelen.module.css) krijgt elke vaste kolom
1 tot 2 px meer dan haar langste tekst vraagt, samen 623 px. Aandeel en Industrie delen de rest, met hetzelfde
maximum van 295 px voor Aandeel. Er is geen regel per aandeel of industrie.

| Kolom | Was | Nu | Langste tekst, met celranden |
|---|---|---|---|
| Aandeel | 295 | 295 | 294, “Rendement 2025 staat niet vast, zie details.” |
| Industrie, document 1265 px | 284 | 297 | 295, “Semiconductors & Semiconductor Equipment” |
| Rendement | 78 | 77 | 76, “100,0%” en “−12,3%” |
| Boekjaren | 149 | 147 | 145, “2025 · staat niet vast” |
| Koers / winst, getal | 78 | 75 | 74, “1.254,3” |
| Koers / winst, getal en jaar samen | 151 | 144 | 143, “Bezig met bijwerken” |
| Beslissing | 212 | 209 | 208, “Afwachten · buiten je grens” |

**Waarom niet uit één kolom.** De krapste teksten noemt de bronproef niet. “Afwachten · buiten je grens” is
langer dan “Houden · buiten je grens”, en de signaalregel over het rendement vult Aandeel bijna helemaal. Haal je de
ruimte alleen bij Beslissing of alleen bij Aandeel, dan breekt een van die twee.

**Bewijs.** Chromium in de eigen testomgeving, met zichtbare schuifbalk (15 px) waar dat erbij staat. De
lijst telt twaalf aandelen: zeven klaargezet uit de broncache en vijf nagebootste rijen, waaronder Micron. Koersen,
beslissingen en enkele jaarcijfers zijn in het antwoord aan de browser ingevuld om de langste teksten te tonen.

| Venster | Uitkomst |
|---|---|
| 1280 × 800 met schuifbalk, vóór herstel | Industrie 284 px; ASML en Micron 64 px hoog |
| 1280 × 800 met schuifbalk en 1265 × 800 zonder | Industrie 297 px; elke rij 44 px, behalve de drie met “buiten je grens” (68 px, ook vóór herstel). Alle teksten uit de tabel op één regel |
| 1280 × 800 zonder schuifbalk | Industrie 312 px; dezelfde rijhoogtes |
| 1100 px met schuifbalk en 1000 px zonder | Aandeel 213 en 163 px, Industrie 199 en 164 px; daar breken lange namen en industrieën. De vaste kolommen blijven op één regel |
| Alle vijf | Geen tekst buiten haar cel, niets schuift opzij, en sorteren op koers / winst en terug laat elke rijhoogte gelijk |

De tabel eindigt in de proef op 788 px. Zonder de 3 × 24 px van “buiten je grens” is dat 716 px, en met één
signaalregel van 14 px, zoals bij Sligro, 730 px. Dat laatste is nagerekend.

De telefoonweergave en Per sector gebruiken deze kolommen niet. Er is geen automatische test bijgekomen: dit is op
het scherm te zien.

**Grenzen.** Er blijft 2 px over voor Industrie bij een document van 1265 px. Bij een bredere schuifbalk dan 17 px
of een smaller venster breekt de langste industrie nog. Vijf boekjaren met een gat in het midden, “2021–2022 en
2024–2025”, vragen 179 px en breken in haar cel, zoals ook vóór dit herstel.

<!-- promptmanager-loop-run-trace run=871 -->
### Runspoor AIMM #276

Dit runspoor vat het opgeslagen bewijs van AIMM #276 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #276
- Keten: `Bugfix`
- Branch: `delivery/run-871-industrie-breekt-naast-schuifbalk` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `8725949096d9`, spec `3ce488b9231f`

#### Release

- Automatisch geaccepteerd op 2026-12-28 20:57:11 na een positieve acceptatieproef (item #14879).
- Releasecommit: `21e5594859b1`
- Mergecommit: `b70eff14566e`
- Gedeployde commit: `b70eff14566e`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8725949096d9`, spec `3ce488b9231f`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8725949096d9`, spec `3ce488b9231f`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8725949096d9`, spec `3ce488b9231f`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `56698e919d78` samengevoegd vóór de review: merge `90b83684139c`
- Controles op het samengevoegde resultaat (item #14874): uitkomst green
- Hoofdbranch `46c3232c3cdc` samengevoegd na de acceptatie: merge `21e5594859b1`
- Controles op het samengevoegde resultaat (item #14881): uitkomst green; deze controles gaven de geaccepteerde release vrij

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `8725949096d9`, spec `3ce488b9231f`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14874): controles green in 389 s, review in 100 s

#### Acceptatieproeven

- Versie `90b83684139c`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
