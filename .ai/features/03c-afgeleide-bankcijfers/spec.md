# Stap 3c — Verdienkracht van Europese banken met afgeleide bedragen

**Status:** concept

## Resultaat

De belegger ziet in **Verdienkracht** ook een kostenratio als een benodigd
totaal ontbreekt en de opbouw van de geconsolideerde resultatenrekening
één eenvoudige optelling of aftrekking onderbouwt. Hij kan de berekening
narekenen in het vermelde verslag.

## Afbakening

**Eigenaarsbesluit.** Ook na 03b wijzigen voor deze stap alleen
[ophalen en normaliseren](../../../CLAUDE.md#architectuur).
De publieke interfaces, applicatie, opslag, analyse en rapportage blijven intact.

Normalisatie gebruikt de expliciete relaties in dezelfde ESEF-publicatie
om een ontbrekend bedrag volgens de [financiële definities](../../../docs/theorie/banken/doel-en-gegevens.md)
te bepalen. Een rekensom die toevallig aansluit op de winst bewijst de
samenstelling van een post niet. De afleiding geldt voor elke bank met
dezelfde financiële opbouw. Aangepaste bankratio’s vallen buiten deze stap.

## Acceptatietest eigenaar

Controleer in **Bekijk bedragen** de volgende voorbeelden uit de geconsolideerde
verslagen van 2025, in miljoenen euro. Bij een herziening geldt de nieuwste publicatie.

1. **ING** — het verslag rekent de kredietlast mee in de totale lasten.
   Geven 13.887 − 1.304 = 12.583 bedrijfskosten op 23.035 inkomsten **54,63%**?
2. **Santander** — geven 21.533 beheerskosten plus 3.178 afschrijvingen
   op 58.670 inkomsten **42,12%** op gerapporteerde basis?
3. **ABN AMRO en Nordea** — blijven de rechtstreeks gerapporteerde bedragen
   en ratio’s uit 03b gelijk?
4. Laat in een gecontroleerde levering de onderbouwing voor de samenstelling
   van de lasten weg. Blijven bij een eerste analyse de inkomsten zichtbaar
   en de onzekere kosten en ratio open?

Breid de normalisatieproef uit 03b uit met de onderbouwde afleiding.
