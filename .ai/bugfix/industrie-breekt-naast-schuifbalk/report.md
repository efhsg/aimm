# De industrie breekt in de lijst zodra de pagina een schuifbalk heeft

## Symptoom en bronproef

Live app op 28 december 2026, na
[koers / winst in de lijst](../../features/.archive/mijn-aandelen-koers-winst/spec.md) (AIMM #273),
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
