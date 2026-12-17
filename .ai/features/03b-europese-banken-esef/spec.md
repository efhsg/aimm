# Stap 3b — Verdienkracht van Europese banken via ESEF

**Status:** accepted

## Resultaat

Hoeveel van elke 100 aan inkomsten kost de bedrijfsvoering van een Europese bank?
In **Verdienkracht** ziet de belegger de [kostenratio](../../../docs/theorie/banken/rekenkader.md)
voor het laatst gerapporteerde boekjaar en maximaal vier direct voorafgaande
boekjaren. Ontbrekende tussenjaren tellen mee en blijven zichtbaar. Per jaar
kan hij de inkomsten en bedrijfskosten herleiden tot het vermelde ESEF-verslag.
Bij onvoldoende gegevens blijven de bruikbare bedragen zichtbaar en staat er
waarom de ratio ontbreekt.

## Van bron naar jaarcijfers

**Eigenaarsbesluit.** Deze stap toetst de vervangbaarheid van de modules.
Alleen **ophalen** en **normaliseren** wijzigen. De bestaande
[architectuur](../../../CLAUDE.md#architectuur) en de publieke interfaces blijven
intact. Applicatie, opslag, analyse en rapportage blijven ongewijzigd.

**Ophalen** gebruikt de [bestaande ESEF-koppeling](../../../backend/aimm/koppelingen/esef.py)
om de onderneming achter de notering te identificeren en haar gestructureerde
jaarverslagen op te halen. Een Europese bank heeft hiervoor geen Amerikaanse
SEC-identificatie nodig.

Een verslag dat alleen boekjaren buiten de reeks bestrijkt, mag de verversing
niet blokkeren. Meld de verversing als mislukt als de benodigde publicaties
voor de reeks niet betrouwbaar te bepalen zijn of ook maar één noodzakelijk
verslag niet kan worden opgehaald of gelezen. Behoud dan de eerdere reeks en
het oorspronkelijke ophaalmoment,
ook als uit andere verslagen nog ratio’s te berekenen zijn.

**Normaliseren** bepaalt uit de lokaal bewaarde leveringen welke posten voldoen
aan de [financiële definities en bronkeuze](../../../docs/theorie/banken/doel-en-gegevens.md).
Beperk de genormaliseerde reeks tot de periode onder **Resultaat**.
Gebruik per boekjaar de meest recente beschikbare geconsolideerde publicatie
die dat jaar rapporteert, inclusief herzieningen. Houd bedragen uit dezelfde
publicatie, periode en valuta bij elkaar. Behandel ontbrekende of onduidelijke
posten in een geldig verslag als ontbrekend. Vul niets aan uit een
oudere publicatie voor hetzelfde jaar. De bestaande bescherming bij verversen
blijft gelden. Bevat de eerdere reeks een berekenbare ratio en de nieuwe
reeks geen enkele, dan blijven de eerdere cijfers en het ophaalmoment staan.

Gebruik rechtstreeks gerapporteerde bedragen of eenvoudige optellingen en
aftrekkingen van eenduidige posten. De betekenis van de posten bepaalt de
afleiding. Vermijd uitzonderingen per bank of boekjaar. De twee totalen
volstaan, ook als de uitsplitsing van de baten ontbreekt. De belegger controleert
de afleiding in het vermelde verslag. Een nieuwe uitsplitsing op het scherm
valt buiten deze stap.

Deze stap beperkt zich tot gestructureerde ESEF-cijfers. Het uitlezen van
ongestructureerde tabellen en het reconstrueren van aangepaste bankratio’s
vallen erbuiten.

## Acceptatietest eigenaar

Open ING en Santander en kies **Opnieuw ophalen** als er al een uitkomst staat.
Controleer per bank de publicatie, de bedragen en de deling voor 2025.
Deze voorbeelden gelden voor de genoemde geconsolideerde jaarverslagen
(bedragen in miljoenen euro). Bij een latere publicatie die 2025 rapporteert,
zijn de bedragen daarin leidend.

1. **ING Groep** ([AFM A2510-03620](https://www.afm.nl/nl-nl/sector/registers/meldingenregisters/financiele-verslaggeving/details?id=A2510-03620)).
   Kun je de bedrijfskosten in het verslag reconstrueren uit 13.887 totale
   lasten min 1.304 kredietlast? Geven 12.583 bedrijfskosten en 23.035 totale
   inkomsten **54,63%**?
2. **Banco Santander** ([CNMV 20875](https://www.cnmv.es/Portal/Consultas/IFA/ListadoIFA?id=0&lang=es&nif=A39000013)).
   Geven 24.711 aan beheerskosten en afschrijvingen op 58.670 totale inkomsten
   **42,12%** op gerapporteerde basis?
3. Komen voor ING over 2024 beide bedragen uit de nieuwste publicatie die
   dit jaar vermeldt, ook als vergelijkingsjaar in een later verslag?
4. Open een Europese bank zonder bruikbare ESEF-cijfers. Is duidelijk wat
   ontbreekt?
5. Gebruik zo nodig een gecontroleerde bronlevering. Open **Bekijk bedragen**
   voor een vergelijkingsjaar waarvoor de nieuwste
   publicatie duidelijke inkomsten maar onduidelijke bedrijfskosten vermeldt.
   Een oudere publicatie bevat beide bedragen. Zie je de nieuwste publicatie,
   de inkomsten en de reden waarom de ratio ontbreekt? Blijven de
   bedrijfskosten als ontbrekend gemarkeerd?
6. Ververs in de geïsoleerde omgeving een opgeslagen bruikbare reeks met
   voorspelbare bronleveringen. Probeer beide situaties afzonderlijk.
   - Alleen het nieuwste noodzakelijke verslag valt uit. Oudere verslagen
     leveren nog ratio’s binnen de reeks op.
   - Na een geldige herziening is alleen buiten de laatste vijf boekjaren
     nog een ratio berekenbaar.

   Zie je in beide gevallen de fout? Blijven alle eerdere cijfers en het
   oorspronkelijke ophaalmoment behouden, ook na heropenen van het aandeel?
7. Open Bank of America en Ahold. Zijn de bestaande kostenratio en operationele
   marge nog beschikbaar?
