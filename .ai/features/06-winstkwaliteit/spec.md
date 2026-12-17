# Stap 06 — Winstkwaliteit

**Status:** draft

## Resultaat

**Hoeveel van de groepswinst zie ik terug in kas en waardoor verandert dat?**

Bij een reguliere onderneming zie ik in **Verdienkracht** onder de bestaande
grafieken één tabel **Van winst naar kas**. De keuze voor vijf of tien jaar
geldt ook hier. Per boekjaar volg ik de groepswinst via de operationele kasstroom
naar de vrije kasstroom. Ik zie het verschil vóór investeringen, de afzonderlijke
betalingen die er nog afgaan en de aandelenbeloning als toelichting.

Ik kan de totalen van groepswinst en vrije kasstroom over dezelfde jaren vergelijken.
Ik zie welke jaren meetellen, waarom een bedrag ontbreekt en welke ontwikkeling
wel te beoordelen is. Via **Bekijk bedragen** vind ik de bronposten, publicatie,
periode en valuta terug. De tabel verklaart verschillen voor zover de cijfers
dat toelaten. Een daling door hogere investeringen krijgt geen automatisch oordeel.

## Afbakening

Volg de [historische kasstroomberekening](../../../docs/theorie/ondernemingen/doel-en-gegevens.md#historische-vrije-kasstroom)
en de [bestaande architectuur](../../../CLAUDE.md#architectuur). Gebruik de XBRL-publicaties
van de bestaande verversing. Normalisatie bepaalt de grondslag en welke betalingen
al verwerkt zijn. Analyse rekent met de opgeslagen jaarcijfers. De tabel gebruikt
de opgeslagen uitkomst. Ontbrekende kasgegevens laten de bestaande grafieken intact.

## Acceptatietest eigenaar

1. Open een reguliere onderneming. Volg één jaar van winst naar kas en reken de
   uitkomst na met de bronbedragen. Wissel tussen vijf en tien jaar en controleer
   de meegetelde jaren en totalen.
2. Vergelijk met dit fictieve voorbeeld in miljoenen euro’s. Alle jaren zijn
   vergelijkbaar. De laatste drie betalingen vallen buiten de operationele kasstroom.

   | Bedrag | 2023 | 2024 | 2025 |
   |---|---:|---:|---:|
   | Groepswinst | 100 | 115 | 130 |
   | Operationele kasstroom | 125 | 145 | 150 |
   | Bruto investeringen | 30 | 35 | 60 |
   | Resterende leasebetalingen | 10 | 10 | 12 |
   | Resterende betaalde leningrente | 5 | 5 | 8 |
   | Vrije kasstroom | 80 | 95 | 70 |

   Tegenover 345 winst staat 245 vrije kasstroom. In 2025 stijgt de winst,
   terwijl vooral de extra investeringen de vrije kasstroom drukken.
   Bij een operationele kasstroom van 142 waarin de 8 rente al zit, blijft
   de uitkomst 70. Een apart getoonde aandelenbeloning van 9 verandert dat bedrag niet.
3. Is de resterende rente in 2024 onbekend, dan blijft de vrije kasstroom voor
   dat jaar open. De winst van 115 blijft zichtbaar. Alleen 2023 en 2025 tellen
   mee voor beide totalen, samen 230 winst en 150 vrije kasstroom.
