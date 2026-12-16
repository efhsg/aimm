# Verdienkracht

## Scherm

Maak de bedrijfsnaam in [Mijn aandelen](../../../../frontend/app/page.tsx) een link.
Gebruik de bestaande [huisstijl](../../../../frontend/app/globals.css).
Voorbeeld met fictieve cijfers in de rapportagevaluta van het bedrijf.

```text
← Mijn aandelen

Verdienkracht
Voorbeeldbedrijf · VBL · AS

Operationele marge volgens EODHD
 6% │                          ●
 5% │        ●              ╱
 4% │  ●───╱   ╲        ●
 3% │              ●──╱
    └─────────────────────────────
     2021  2022  2023  2024  2025

Ook een volledige reeks kan de omgekeerde trend tonen. AIMM controleert niet
of EODHD jaar- en kwartaalbedragen mengt of de omzet per jaar anders bepaalt
(bijvoorbeeld met of zonder accijnzen). Ook eenmalige posten kunnen de trend vertekenen.

Bedragen in miljoenen USD
Boekjaar             2021    2022    2023    2024    2025
Omzet                 100     120     140     150     160
Bedrijfsresultaat       4       6     4,2       6     9,6
Marge                4,0%    5,0%    3,0%    4,0%    6,0%

EODHD · Opgehaald op 14 december 2026 om 18:12    [ Opnieuw ophalen ]
Niet getoetst aan het jaarverslag.
```

Toon de jaren van oud naar nieuw. Zet bij wisselende valuta de code bij elk jaar.
Op een smal scherm krijgt elk jaar een eigen rij. Toon de reden voor een ontbrekende
marge in de tabel. Verbind geen punten over een gat heen.

Houd bij verversen de huidige cijfers in beeld. Gebruik de bestaande
[melding](../../../../frontend/app/melding.tsx) voor een fout of lege levering.
Ook zonder eerdere cijfers kan Erwin opnieuw ophalen.

## Van bron naar scherm

De applicatie organiseert de [vijf stappen](../../../../CLAUDE.md#architectuur).

1. **Halen** gebruikt de geregistreerde notering en bewaart de ongewijzigde
   [EODHD-levering](../../../../backend/aimm/koppelingen/eodhd.py) met broncode en ophaaltijd.
2. **Normaliseren** bepaalt de toepasbaarheid via `General.GicGroup` (`Banks`, `Insurance`
   of ontbrekend). Lees uit `Financials.Income_Statement.yearly` per jaarregel
   `date`, `currency_symbol`, `totalRevenue` en `operatingIncome`. Het jaar van `date` is het
   jaarlabel. Verwijder eerst regels met ontbrekende, ongeldige of toekomstige datums.
   Geef dubbele jaarlabels en ontbrekende rapportagevaluta door als reden voor een gat.
   Voor [vervanging](spec.md#gebruik) volstaat één jaarlabel dat precies één keer
   voorkomt, ook als bedragen of valuta ontbreken.
   Geef bij een onbekende bedrijfsgroep de onzekerheid ook in de foutmelding door
   als er geen eenduidig jaar is.
3. **Lokaal opslaan** koppelt de genormaliseerde reeks aan de registratie,
   de notering en de bronlevering. Gebruik bij lezen en vervangen steeds de
   registratie-ID en de broncode waarmee de ophaling begon. Een laat antwoord
   voor de vorige notering mag de huidige weergave of uitkomst niet wijzigen.
4. **Analyseren** berekent per bruikbaar jaar de [marge](spec.md#berekening) uit de lokale reeks.
   Bewaar de uitkomst met de jaarbedragen, valuta, brondatums, herkomst en eventuele beperkingen.
5. **Rapporteren** selecteert uit die uitkomst maximaal vijf opeenvolgende jaren tot en met
   het nieuwste overgebleven jaarlabel. Grafiek en tabel delen die selectie. Rond pas bij weergave af.

Vervang bij een geslaagde verversing de levering, reeks en uitkomst samen.
Meng geen leveringen. Verwijder bij het wissen van een aandeel ook de bijbehorende cijfers.
