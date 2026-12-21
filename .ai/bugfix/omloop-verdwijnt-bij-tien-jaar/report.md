# De keuze voor 10 jaar verbergt de omloop die vaststaat

## Symptoom

Bij Shell toont **5 jaar** de netto-omzet per 100 aangewend kapitaal als lijn
over 2021–2025, van 85,1 naar 91,9. Kies **10 jaar** en de hele grafiek
verdwijnt. Van de vijf bekende waarden blijft alleen 91,9 voor 2025 over, in
een legendaregel:

- kop **Rendement, marge en omloop**, zonder grafiek eronder;
- "Netto-omzet per 100 aangewend kapitaal 2019 — → 2025 91,9 · geen index:
  2019 ontbreekt (zie hieronder)";
- zeven regels tekst over wat ontbreekt.

De belegger die verder terug wil kijken, ziet dus minder dan met de korte
periode. De waarden voor 2021–2024 zijn op het scherm nergens meer te vinden
buiten **Bekijk bedragen**.

Gezien op 21 december 2026 op `main` (`a7072e3`) via
http://aimm-dev.localhost:8504/?verdienkracht=28, opgehaald op 20 december 2026.

## Oorzaak

- Analyse indexeert elke maat op het eerste getoonde jaar
  ([kerncijfers.py](../../../backend/aimm/analyse/kerncijfers.py#L139),
  `_ontleding`). Ontbreekt de waarde in dat jaar, dan krijgt de maat geen
  index, ook niet voor de jaren die wel vaststaan.
- Bij 10 jaar is 2019 het eerste jaar. Voor 2019–2020 staat het gemiddeld
  aangewend kapitaal niet vast. De omloop heeft daardoor geen index.
- Rapportage tekent alleen maten met een index
  ([rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L163)).
  Zonder index vervalt de lijn, en zonder lijnen de grafiek.

De keuze om alleen op het eerste getoonde jaar te indexeren maakt elke bekende
reeks afhankelijk van één jaar. Dat werkt door bij elke onderneming waarvan het
oudste jaar een open bedrag heeft.

## Gewenst gedrag

Wat in de korte periode vaststaat, blijft in de lange periode zichtbaar.

1. Een maat met waarden in een deel van de periode blijft als lijn of staven
   zichtbaar voor die jaren. De jaren zonder waarde blijven leeg.
2. De grafiek zegt welk jaar de basis is als dat niet het eerste getoonde jaar
   is, of toont de waarden zelf in plaats van een index. De bouwer kiest.
3. Een ontbrekend jaar onderbreekt de lijn. Er komt geen verbinding over het
   gat.

Verander geen uitkomsten. De ontleding van het rendement blijft alleen staan
als begin- en eindjaar beide een waarde hebben.

## Acceptatie

Open **Verdienkracht** voor Shell en kies **10 jaar**.

1. De omloop voor 2021–2025 is in de grafiek afleesbaar: 85,1 in 2021 en 91,9
   in 2025.
2. 2019 en 2020 zijn zichtbaar leeg, met de reden één keer.
3. Bij **5 jaar** verandert de grafiek niet.
4. Bij Ahold Delhaize verandert niets aan de pagina.
