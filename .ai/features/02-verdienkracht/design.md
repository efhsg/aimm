# Verdienkracht

## Scherm

Maak de bedrijfsnaam in [Mijn aandelen](../../../frontend/app/page.tsx) een link.
Gebruik de bestaande [huisstijl](../../../frontend/app/globals.css).
Voorbeeld met fictieve cijfers in de rapportagevaluta van het bedrijf.

```text
← Mijn aandelen

Verdienkracht
Voorbeeldbedrijf · VBL · AS

Operationele marge
 6% │                          ●
 5% │        ●              ╱
 4% │  ●───╱   ╲        ●
 3% │              ●──╱
    └─────────────────────────────
     2021  2022  2023  2024  2025

Bedragen in miljoenen USD
Boekjaar             2021    2022    2023    2024    2025
Omzet                 100     120     140     150     160
Bedrijfsresultaat       4       6     4,2       6     9,6
Marge                4,0%    5,0%    3,0%    4,0%    6,0%

EODHD · Opgehaald op 14 december 2026 om 18:12    [ Opnieuw ophalen ]
Niet getoetst aan het jaarverslag. Accijnzen en eenmalige posten
kunnen de vergelijking tussen jaren vertekenen.
```

Toon de jaren van oud naar nieuw. Zet bij wisselende valuta de code bij elk jaar.
Op een smal scherm krijgt elk jaar een eigen rij. Toon de reden voor een ontbrekende
marge in de tabel. Verbind geen punten over een gat heen.

Houd bij verversen de huidige cijfers in beeld. Gebruik de bestaande
[melding](../../../frontend/app/melding.tsx) voor een fout of lege levering.
Ook zonder eerdere cijfers kan Erwin opnieuw ophalen.

## Van bron naar scherm

De applicatie organiseert de [vijf stappen](../../../CLAUDE.md#architectuur).

1. **Halen** gebruikt de geregistreerde notering en bewaart de ongewijzigde
   [EODHD-levering](../../../backend/aimm/koppelingen/eodhd.py) met broncode en ophaaltijd.
2. **Normaliseren** bepaalt de toepasbaarheid via `General.GicGroup` (`Banks`, `Insurance`
   of ontbrekend). Lees uit `Financials.Income_Statement.yearly` per jaarregel
   `date`, `currency_symbol`, `totalRevenue` en `operatingIncome`. Het jaar van `date` is het
   jaarlabel. Markeer dubbele jaarlabels als onzeker en sluit toekomstige datums uit.
   Geef onzekerheid en ontbrekende rapportagevaluta door als reden voor een ontbrekende marge.
3. **Lokaal opslaan** koppelt de genormaliseerde reeks aan de registratie,
   de notering en de bronlevering.
4. **Analyseren** berekent per bruikbaar jaar de [marge](spec.md#berekening) uit de lokale reeks.
   Bewaar de uitkomst met de jaarbedragen, valuta, brondatums, herkomst en eventuele beperkingen.
5. **Rapporteren** selecteert uit die uitkomst maximaal vijf opeenvolgende jaren tot en met
   het nieuwste geleverde jaar. Grafiek en tabel delen die selectie. Rond pas bij weergave af.

Vervang bij een geslaagde verversing de levering, reeks en uitkomst samen.
Meng geen leveringen. Verwijder bij het wissen van een aandeel ook de bijbehorende cijfers.
