# Stap 3c — Verdienkracht van Europese banken met afgeleide bedragen

**Status:** accepted

## Resultaat

De belegger kan in **Verdienkracht** ook de kostenratio beoordelen als
een passend standaardtotaal ontbreekt maar één onderbouwde optelling of
aftrekking volstaat. Hij kan de berekening narekenen in het vermelde verslag.
Bij twijfel blijft het ontbrekende bedrag open met de reden.

## Afbakening

**Eigenaarsbesluit.** Ook na 03b wijzigen voor deze stap alleen
[ophalen en normaliseren](../../../../CLAUDE.md#architectuur).
De publieke interfaces, applicatie, opslag, analyse en rapportage blijven intact.

Normalisatie gebruikt de expliciete relaties in dezelfde lokaal bewaarde
ESEF/XBRL-publicatie. Ook een eigen post van de bank kan meetellen als de
opbouw van de resultatenrekening de [financiële betekenis](../../../../docs/theorie/banken/doel-en-gegevens.md)
en de afleiding eenduidig onderbouwt. Een aansluiting op de winst alleen
volstaat niet. De bestaande keuze van publicatie en periode uit 03b blijft gelden.

## Acceptatietest eigenaar

Open **Verdienkracht** voor ING, Santander, ABN AMRO en Nordea. Kies bij een
bewaarde uitkomst eerst **Opnieuw ophalen**. Controleer na afloop in
**Bekijk bedragen** het geconsolideerde verslag, de periode en de bedragen
voor 2025. Bij een herziening geldt de nieuwste publicatie.

- Kloppen bij ING en Santander de bedrijfskosten en de kostenratio met de
  onderbouwde afleiding uit dat verslag? Blijven bij onvoldoende bewijs de
  kosten en de ratio open met de reden?
- Blijven bij ABN AMRO en Nordea de rechtstreeks gerapporteerde bedragen
  en de ratio’s uit 03b bij dezelfde publicatie gelijk?
- Laat in een gecontroleerde levering de onderbouwing voor de samenstelling
  van de lasten weg. Blijven bij een eerste analyse de inkomsten zichtbaar
  en de onzekere kosten en ratio open?

**Vaste rekenproef** — Gebruik deze bedragen in miljoenen euro, ook bij een
herziening. Deze proef bewijst op zichzelf geen ESEF-dekking.

1. **ING** — het verslag rekent de kredietlast mee in de totale lasten.
   Geven 13.887 − 1.304 = 12.583 bedrijfskosten op 23.035 inkomsten **54,63%**?
2. **Santander** — geven 21.533 beheerskosten plus 3.178 afschrijvingen
   op 58.670 inkomsten **42,12%** op gerapporteerde basis?

## Onderbouwing door de bouwer

Controleer voor ING en Santander in de gebruikte lokale ESEF-publicatie
welke XBRL-feiten de bronbedragen leveren en hoe de expliciete relaties
in de resultatenrekening de afleiding onderbouwen. Controleer daarbij of
eigen begrippen in die relaties aansluiten op de geleverde feiten.
Vermeld bij onvoldoende bewijs welke afleiding voor welke bank onbewezen
blijft en waarom.

Breid de normalisatieproef uit 03b uit met de onderbouwde afleiding.
