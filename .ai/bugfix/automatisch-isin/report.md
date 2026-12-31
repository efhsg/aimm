# Een aandeel toevoegen als EODHD het ISIN leeg laat

## Symptoom

Op `b4186399` geeft **Aandeel toevoegen** bij ‘Microsoft’ en beurs ‘Verenigde Staten’ één
primaire treffer in USD. Naast MSFT staat ‘ISIN ontbreekt’. De belegger moet zelf het
nummer achterhalen voordat hij Microsoft kan toevoegen. Dit gebeurt ook met de ticker.

## Oorzaak

EODHD Search geeft voor MSFT.US letterlijk `ISIN: null`, ook bij zoeken op het juiste ISIN.
Fundamentals laat het veld eveneens leeg. De [eerdere reparatie](../.archive/zoeken-zonder-isin/report.md)
benut een koppeling die in de andere richting wel werkt. Bij de live proef gaf EODHD
ID Mapping voor US5949181045 precies de juiste Amerikaanse notering en hield
`noteringen.normaliseer` geen ontbrekende velden over. Maar `app.bewijs_isin` gebruikt
deze mogelijkheid alleen als de belegger het volledige nummer invoert. De zoekroute
geeft anders geen bewijs voor de keuze en Mijn aandelen laat de knop Toevoegen weg.

[Deutsche Börse](https://live.deutsche-boerse.com/equity/microsoft-corp) bevestigt het nummer.
[BlackRock](https://www.ishares.com/uk/individual/en/products/251882/ishares-msci-world-ucits-etf-acc-?siteEntryPassthrough=true&switchLocale=y)
toont MSFT en US5949181045 samen. Bij de bronproef gaf de Britse download van
`latest-holdings.csv` HTTP 400 en ontbrak in het Amerikaanse ITOT-bestand de ISIN-kolom.
De bouwer kiest een betrouwbaar bereikbare bron en vermeldt haar dekking en grenzen.

## Gewenst gedrag

Als EODHD bij zoeken op naam of ticker geen ISIN geeft, zoekt AIMM het zelf op bij een
andere betrouwbare bron. De belegger kan vanuit dezelfde zoekactie het aandeel toevoegen
zodra het geldige ISIN eenduidig bij de specifieke notering en aandelenklasse hoort.
De bestaande servercontrole blijft gelden. Alleen een gelijkende naam of ticker volstaat
niet. Geen uitzonderingen per bedrijf.

Bij ontbrekend bewijs, tegenspraak of uitval blijft de onzekere keuze dicht met bruikbare
uitleg. Bevestigde treffers en de bestaande zoekroute op volledig ISIN blijven werken.
Dit herstel betreft de keuze van een notering in Mijn aandelen.

## Acceptatie

Zoek in de testomgeving met echte bronnen op ‘Microsoft’ en beurs ‘Verenigde Staten’.
Kan ik zonder zelf het ISIN in te voeren MSFT.US in USD kiezen en toevoegen en zie ik
na herladen Microsoft met US5949181045?

Zoek ook op ‘GOOG’ in de VS. EODHD geeft zowel GOOG als GOOGL zonder ISIN.
Blijven klasse C (GOOG, US02079K1079) en klasse A (GOOGL, US02079K3059) gescheiden,
ook als voor een van de twee het bewijs wegvalt?
