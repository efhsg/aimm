# Scheid de presentatiewijzen bij de normalisatie van kasstromen

## Symptoom

Een wijziging aan de uitleg van één kasstroomstaat kan de uitkomst voor
een andere verslaggevingsgrondslag veranderen. In
[kasposten.py](../../../backend/aimm/normalisatie/ondernemingen/kasposten.py)
vermengt `_kas` het vastleggen van bedragen, bewijs en grenzen met keuzes voor
IFRS en US GAAP bij rente, leases, ontvangsten en investeringen.
[kasstroom.py](../../../backend/aimm/normalisatie/ondernemingen/kasstroom.py)
kent ook interne details van die keuzes. Het gaat om onderhoudsrisico.
Er is geen onjuist bedrag aangetoond.

## Gewenst gedrag

Een wijziging die alleen één presentatiewijze raakt, kan bij die strategie
plaatsvinden. De gedeelde verwerking hoeft niet te weten welke bijzondere
regel bij een andere opstelling hoort. Gebruik het bestaande voorbeeld van
[bedrijfsresultaat](../../../backend/aimm/normalisatie/ondernemingen/bedrijfsresultaat.py)
waar dat helpt. Houd de ingang klein en laat de gegevens bepalen welke
strategie past. Een functie volstaat. Kies de eenvoudigste verdeling die
de verschillende beslissingen werkelijk scheidt.

- Eén eigenaar voor elke inhoudelijke keuze. Deel gelijk bewijs en gelijke
  bewerkingen. Voorkom dat dezelfde vertakking in een andere module, een
  verzameling vlaggen of dubbele strategieën terugkomt. Beperk de ingreep
  tot de kasstroomnormalisatie van ondernemingen en haar directe aanroepers.
- XBRL blijft leidend. De bestaande tabellen, relatiebewijzen, voorkeur voor
  rechtstreeks gerapporteerde bedragen en grenzen bij onzekerheid blijven
  gelden. Geen nieuwe financiële regels, bronnen, tekstblokroute,
  uitzonderingen per bedrijf, opslagwijziging of framework.
- De aanroepers van Normalisatie krijgen dezelfde gegevens, ook voor de
  prijsanalyse, schermen en de specialistopdracht uit D2.

## Bronproef en acceptatie

De opgeslagen leveringen van Shell Amsterdam en Alphabet tonen het
verschil. In 2025 is de leasebetaling bij Shell circa 5.261 miljoen USD,
bij Alphabet is de aflossing van financiële leases 1.988 miljoen USD.
Bij Sligro zijn de bruto investeringen in 2024 minstens 52 miljoen EUR.
Deze voorbeelden zijn controlegevallen en bepalen geen regel.

Vergelijk vóór en na op dezelfde opgeslagen invoer. Toon dat beide
presentatiewijzen, een ontbrekende post en de ondergrens hun bedragen,
namen, onzekerheid, periode, valuta en herkomst behouden. Gebruik
`vergelijk.sh` en bestaande proeven. Laat voor een Amerikaanse en Europese
onderneming ook zien dat het kasrendement en de uitkering in Prijs
gelijk blijven bij dezelfde opgeslagen koersgegevens. Gebruik daarvoor
beschikbare gegevens, zonder externe bronvraag. Laat kort zien waar een
wijziging voor één presentatie nu thuishoort en welke dubbele logica is
verdwenen. Houd de bestaande architectuurcontrole intact.
