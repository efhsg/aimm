# Stap 3b — Verdienkracht van Europese banken via ESEF

**Status:** concept

## Resultaat

Hoeveel van elke 100 aan inkomsten kost de bedrijfsvoering van een Europese bank?
In **Verdienkracht** ziet de belegger de [kostenratio](../../../docs/theorie/banken/rekenkader.md)
over maximaal vijf opeenvolgende boekjaren. Per jaar kan hij de inkomsten en
bedrijfskosten herleiden tot het vermelde ESEF-verslag. Bij onvoldoende gegevens
blijven de bruikbare bedragen zichtbaar en staat er waarom de ratio ontbreekt.

## Van bron naar jaarcijfers

Alleen **ophalen** en **normaliseren** wijzigen. De bestaande
[architectuur](../../../CLAUDE.md#architectuur) en de publieke interfaces blijven
intact. Applicatie, opslag, analyse en rapportage blijven ongewijzigd.

**Ophalen** gebruikt de [bestaande ESEF-koppeling](../../../backend/aimm/koppelingen/esef.py)
om de onderneming achter de notering te identificeren en haar gestructureerde
jaarverslagen op te halen. Een Europese bank heeft hiervoor geen Amerikaanse
SEC-identificatie nodig.

**Normaliseren** bepaalt uit de lokaal bewaarde leveringen welke posten voldoen
aan de [financiële definities en bronkeuze](../../../docs/theorie/banken/doel-en-gegevens.md).
Gebruik per boekjaar de meest recente beschikbare geconsolideerde publicatie
die dat jaar rapporteert, inclusief herzieningen. Houd bedragen uit dezelfde
publicatie, periode en valuta bij elkaar.

Gebruik rechtstreeks gerapporteerde bedragen of eenvoudige optellingen en
aftrekkingen van eenduidige posten. De betekenis van de posten bepaalt de
afleiding. Vermijd uitzonderingen per bank of boekjaar. De twee totalen
volstaan, ook als de uitsplitsing van de baten ontbreekt.

Deze stap beperkt zich tot gestructureerde ESEF-cijfers. Het uitlezen van
ongestructureerde tabellen en het reconstrueren van aangepaste bankratio’s
vallen erbuiten.

## Acceptatietest eigenaar

1. Open ING en kies **Opnieuw ophalen** als er al een uitkomst staat. Kun je
   voor 2025 de **54,63%** narekenen uit 12.583 miljoen euro bedrijfskosten
   en 23.035 miljoen euro inkomsten? Zie je welke publicatie is gebruikt?
2. Open Santander. Geeft dezelfde berekening voor 2025 **42,12%** op basis
   van 24.711 en 58.670 miljoen euro? Dit is de ratio op gerapporteerde cijfers.
3. Open een Europese bank zonder bruikbare ESEF-cijfers. Is duidelijk wat
   ontbreekt? Blijven bij een mislukte verversing de eerdere cijfers en het
   oorspronkelijke ophaalmoment behouden?
4. Open Bank of America en Ahold. Zijn de bestaande kostenratio en operationele
   marge nog beschikbaar?
