# Stap 07c — Hoe actueel is de winst?: verslag

## Resultaat

- **Brede tegel koers / winst.** Een schaal vanaf nul met de band van de eigen historie, het midden en het punt van de
  laatste jaarwinst met haar leeftijd. Bij verlies of een ontbrekend gegeven vervalt het punt en blijft de band.
- **Kaart "Is deze prijs hoog voor dit bedrijf?"** Per boekjaar een open punt (winst van het jaar ervoor) en een dicht punt
  (winst van het jaar zelf), met een pijl en beide winsten per aandeel. Eén zin noemt beide reeksen.
- **Bekijk bedragen** toont per boekjaar beide berekeningen met herkomst en omrekening.

Er is geen bron, opvraag of begrip bijgekomen.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Winst van het jaar ervoor, met de koers op dezelfde aandelenbasis | `normalisatie/historie.py` (`voor`, `_op_basis`) |
| Leeftijd, verhouding en laagste, middelste en hoogste per reeks | `analyse/prijs.py` |
| Tegel met schaal en band | `frontend/app/winstschaal.tsx` |
| Kaart, zin en redenen | `frontend/app/prijshistorie.tsx` |

## Bewijs

Via de API van de eigen testomgeving, met jaarcijfers uit de broncache en koersen tot en met 22 december 2026.

| Aandeel | Laatste koers / winst en leeftijd | Op de winst van het jaar ervoor | Laagste · midden · hoogste |
|---|---|---|---|
| Shell · Amsterdam | 15,9 op 21 december · 11 maanden | 2022–2025: 11,0 · 5,8 · 11,0 · 14,6 | 5,8 · 11,0 · 14,6 |
| Ahold Delhaize | 14,4 · 11 maanden | 2021–2025: 23,2 · 12,4 · 10,2 · 16,2 · 18,3 | 10,2 · 16,2 · 23,2 |
| Sligro | 17,2 · 23 maanden | 2020: 22,6 · 2021: verlies · 2022–2024: 36,1 · 18,2 · 79,6 | 18,2 · 29,3 · 79,6 |
| Netflix | 25,0 · 11 maanden | 2021–2025: 99,1 · 26,2 · 48,9 · 74,1 · 47,3 | 26,2 · 48,9 · 99,1 |
| Disney | 23,5 · 2 maanden | 2022–2026: 86,5 · 47,1 · 74,4 · 41,7 · 14,9 | 14,9 · 47,1 · 86,5 |

- **07b.** De waarden op de winst van het jaar zelf zijn bij de vier aandelen uit de tabel gelijk aan de acceptatietabel.
  De code van Verdienkracht is niet gewijzigd. De tegels winst per aandeel, beurswaarde en kasrendement rekenen als voorheen.
- **Splitsing.** Bij Netflix 2025 toont **Bekijk bedragen** 93,76 × 10 ÷ 19,83 = 47,3.
- **Scherm.** Bekeken op 1280, 860, 820 en 390 px, ook donker, zonder overloop. Verlies in het laatste jaar en een open
  koers / winst zijn nagebootst door de uitkomst in de browser aan te passen. ING houdt de melding van 07.
- **Test.** Eén nieuwe test met drie gevallen in `backend/tests/test_prijs.py` bewaakt de omrekening als een splitsing al in
  de koers en nog niet in de winst zit. Een fout daar geeft een aannemelijk getal dat een factor tien verkeerd is.
  `test_prijs.py` slaagt met het herstel hieronder (84 gevallen).

## Aandelen vervangen tussen twee jaareinden (R1-F1)

**Oorzaak.** De winst van het jaar ervoor kan van vóór een aandelenvervanging zijn, terwijl de koers van erna is. Alleen de
splitsingslijst van de nieuwe notering toetste of beide op dezelfde aandelenbasis staan. Die lijst kent de vervanging niet.
Worden twee aandelen één, dan gaf een koers van 40 en een oude winst van 2 ten onrechte 20,0.

**Herstel.** Tellen de koersen pas vanaf een dag na het boekjaar van die winst, dan telt de winst alleen als het volgende
jaarverslag hetzelfde bedrag over dat jaar meldt. Anders blijft alleen het open punt weg, met de reden. Dat geldt voor elk
begin en elke onderbreking van de koersreeks: uit FIRDS, uit het jaarverslag of door een sprong in de koers.

**Bewijs.** Een test met drie gevallen, elk met een begin uit FIRDS en uit het jaarverslag. Een gelijk vergelijkend bedrag
geeft een uitkomst. Een ander bedrag (4 tegenover 2) of geen bedrag laat het punt open. Het dichte punt blijft 10,0. Op de
vorige versie faalden de vier onzekere gevallen. Bij de negen aandelen in de testomgeving is de hele uitkomst van Prijs vóór
en na het herstel gelijk. Shell eind 2022 blijft 11,0: de notering begon op 31 januari 2022 en het verslag over 2022
bevestigt de winst over 2021.

**Grens.** Het punt blijft ook open als het volgende verslag de winst om een andere reden herzag. AIMM kan dat verschil niet
van een omruil onderscheiden. De tegel koers / winst van 07 toetst een vervanging na het laatste boekjaar nog steeds alleen
aan de splitsingslijst. Die regel is hier niet gewijzigd.

## Keuzes en grenzen

- Ontbreekt de koers aan het boekjaareinde, dan geldt die ene reden voor beide punten, ook na een verliesjaar (Shell 2021).
- Verschillen de jaren van beide reeksen, zoals bij Sligro, dan noemt de zin de jaren per reeks.
- "Ouder dan in beide reeksen" staat er alleen als een jaarverslag ontbreekt en de winst meer dan twaalf maanden oud is.
- Bij uitschieters, zoals 261,6 bij Genuine Parts, liggen de andere punten dicht bijeen. De waarden blijven leesbaar.
- De grenzen van 07b voor een onzekere aandelenbasis gelden ook hier. Er is geen architectuurconflict gevonden.
