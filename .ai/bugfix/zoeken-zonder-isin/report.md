# Nike en Genuine Parts zijn niet te kiezen in Mijn aandelen

## Symptoom en bronproef

Op 25 december 2026 geven naam, ticker en volledig ISIN in de live zoekdialoog
voor Nike en Genuine Parts wel de juiste Amerikaanse treffer, met “ISIN ontbreekt”.
Toevoegen is onmogelijk. AIMM ontvangt bij beide letterlijk `ISIN: null`.
De [Search API](https://eodhd.com/financial-apis/search-api-for-stocks-etfs-mutual-funds)
levert het veld alleen indien beschikbaar. AAPL en MSFT geven ook null,
AD.AS geeft NL0011794037. Bij beide probleemgevallen is General.ISIN ook
leeg in Fundamentals, zowel actueel als in de levering van 20 december.

De [ID Mapping API](https://eodhd.com/financial-apis/id-mapping-api-cusip-isin-figi-lei-cik-%E2%86%94-symbol)
geeft op symbool wel FIGI en CIK maar ook een leeg ISIN. De omgekeerde
opvraag met volledig ISIN vindt de notering wel, naast andere beurzen.
De reden bij de leverancier is onbekend. AIMM maakt de keuze nu volledig
afhankelijk van het teruggegeven veld, ook als de identiteit te bewijzen is.

## Gewenst gedrag

Laat de belegger vanuit Zoeken de juiste notering toevoegen als de koppeling
tussen het volledige ISIN en de specifieke notering ondubbelzinnig vaststaat.
Gebruik bestaande betrouwbare gegevens waar mogelijk. Laat de belegger zo nodig
een volledig ISIN aanleveren en toets dat onafhankelijk. Een zoekterm, een
gelijkende naam, een CIK of alleen een ticker bewijst de koppeling niet.
Geen uitzonderingen per aandeel. Laat bij gebrek aan bewijs of tegenspraak de
keuze dicht en geef een bruikbare uitleg. Behoud de servercontrole op de keuze.

## Acceptatie

Zoek via de gewone UI op ticker of naam en op volledig ISIN. Kan ik bij
een leeg ISIN-veld de juiste Amerikaanse notering kiezen, toevoegen en na
herladen Verdienkracht openen? Toets in de eigen werkmap met de echte bron
en de gedeelde cache, zonder de aandelen vooraf in de lijst te zetten.

| Aandeel | Notering | ISIN | Controle |
|---|---|---|---|
| Nike | NKE.US | US6541061031 | USD, CIK 320187, loop-65 nr. 16 |
| Genuine Parts | GPC.US | US3724601055 | USD, CIK 40987, loop-65 nr. 20 |

Controleer ook dat een onjuist of onvolledig ISIN, een andere notering of
een bronstoring geen onbewezen koppeling oplevert. Houd een volledige treffer
zoals AD.AS bruikbaar en controleer de gedeelde zoekroute bij beurswijziging.
