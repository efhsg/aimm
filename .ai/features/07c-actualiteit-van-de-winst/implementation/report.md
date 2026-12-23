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
  Alle 178 backendtests slagen, de architectuurcontrole
  vindt geen schendingen en de opslagcontrole verwerkt 33 van 33 leveringen.

## De acceptatietabel loopt achter bij Sligro

De tabel noemt alleen 2022–2024 met 36,1 in het midden. Volgens de regel onder "Wanneer een uitkomst open blijft" blijft
het open punt staan en telt het mee als het jaar zelf verlies had. Daarom telt eind 2020 mee: 16,94 EUR / 0,75 EUR (winst
over 2019, vergelijkend cijfer uit het jaarverslag over 2021) = 22,6. Het midden is dan 29,3. De regel gaat voor. De spec is
niet gewijzigd.

## Keuzes en grenzen

- Ontbreekt de koers aan het boekjaareinde, dan geldt die ene reden voor beide punten, ook na een verliesjaar (Shell 2021).
- Verschillen de jaren van beide reeksen, zoals bij Sligro, dan noemt de zin de jaren per reeks.
- "Ouder dan in beide reeksen" staat er alleen als een jaarverslag ontbreekt en de winst meer dan twaalf maanden oud is.
- Bij uitschieters, zoals 261,6 bij Genuine Parts, liggen de andere punten dicht bijeen. De waarden blijven leesbaar.
- De grenzen van 07b voor een onzekere aandelenbasis gelden ook hier. Er is geen architectuurconflict gevonden.
