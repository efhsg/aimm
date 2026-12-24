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

Deze voorbeelden zijn controlegevallen en bepalen geen regel.

- Bij Shell Amsterdam blijft de leaseaflossing in de kasstroomstaat voor
  2025 open. De aanvulling uit de toelichting blijft 5.261 miljoen USD
  (7.127 aan leasebetalingen min 1.866 aan rentelast op leases), met de
  markeringen ‘afgeleid uit toelichting’ en ‘geschat’.
- Bij Alphabet is de aflossing van financiële leases in 2025 1.988 miljoen USD.
- Bij Sligro zijn de bruto investeringen in 2024 minstens 52 miljoen EUR.
  De kas na leases en rente blijft open omdat een niet ingedeelde post
  ook ontvangen rente kan bevatten.

Vergelijk vóór en na op dezelfde opgeslagen invoer. Toon dat beide
presentatiewijzen, een ontbrekende post en de ondergrens hun bedragen,
namen, onzekerheid, periode, valuta en herkomst behouden. Gebruik
`vergelijk.sh` en bestaande proeven. Neem ook de opgeslagen levering van
Sligro via Opslag mee in de vergelijking. De standaardlijst `loop-65`
bevat Sligro niet. Laat voor een Amerikaanse en Europese
onderneming ook zien dat het kasrendement en de uitkering in Prijs
gelijk blijven bij dezelfde opgeslagen koersgegevens. Gebruik daarvoor
beschikbare gegevens, zonder externe bronvraag. Laat kort zien waar een
wijziging voor één presentatie nu thuishoort en welke dubbele logica is
verdwenen. Houd de bestaande architectuurcontrole intact.
