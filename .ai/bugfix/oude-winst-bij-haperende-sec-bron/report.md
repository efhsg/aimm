# Oude jaarwinst telt door als twee SEC-bronnen tegelijk haperen

## Symptoom

De kaart “Volgde de koers de winst?” uit
[07j](../../features/.archive/07j-volgde-de-koers-de-winst/spec.md) laat de winst van
het vorige boekjaar doortellen in één nagebootst geval. De SEC-lijst met
indieningen noemde het nieuwe jaarverslag al, maar ontbreekt bij een volgende
verversing, terwijl de jaarfeiten in Companyfacts nog achterlopen. De kaart
rekent dan met de oude winst en schrijft een koersstijging aan winst toe.
Volgens de spec hoort het nieuwe boekjaar vanaf de indieningsdag een open vak
te krijgen.

Geen echte levering in de gedeelde broncache toont dit. De review van
[AIMM #227](../../features/.archive/07j-volgde-de-koers-de-winst/report.md) vond het
met een nagebootste proef (R4-F1, eerder R3-F1). De tegel koers / winst toont
in dat geval dezelfde oude winst, dus de pagina spreekt zichzelf niet tegen.
Na een volgende geslaagde verversing herstelt het vanzelf.

## Reproductie en mogelijke oorzaak

Neem de levering van Netflix (`NFLX.US`). Bootst na dat de indiening van het
jaarverslag op 23 januari 2026 al in een eerdere levering stond. Laat bij de
volgende verversing de SEC-lijst ontbreken en Companyfacts de jaarfeiten over
2025 nog niet bevatten. Een koers van 80 naar 100 USD geeft dan 50,4 keer de
oude winst en een leeszin over winstgroei, in plaats van een open vergelijking.

Het bouwverslag van 07j noemt twee plekken. `prijsreeks` weegt alleen nieuwere
leveringen mee, waardoor een eerder bewezen indiening verdwijnt. En
`beoordeel` in Opruimen bewaart op `main` een oudere levering niet om dit
bewijs. De tegel koers / winst volgt de regels van 07 en kan in hetzelfde
geval nog de vorige jaarwinst tonen terwijl de kaart open is. Een oudere 10-K
zonder XBRL die de meegeleverde SEC-lijst niet meer noemt, blijft om dezelfde
reden onbekend.

## Gewenst gedrag

Een jaarverslag dat een eerdere levering aantoonbaar noemde, blijft bekend, ook
als de SEC-lijst bij een volgende verversing ontbreekt en Companyfacts nog
achterloopt. Vanaf de indieningsdag telt de winst van het vorige boekjaar niet
meer door. Staat de nieuwe winst nog niet vast, dan toont de strook een open vak
met de reden, is koers / winst onderbroken en is de leeszin open. De koerslijn
en haar verandering blijven staan.

## Acceptatie

- Herhaal de nagebootste proef met Netflix. Vanaf 23 januari 2026 toont de
  strook een open vak voor 2025 met de reden.
- Koers / winst is over die dagen onderbroken en de leeszin is open.
- De koerslijn en haar verandering blijven staan.
- Met de echte leveringen van Netflix en TotalEnergies zijn de uitkomsten uit
  het bouwverslag van 07j gelijk gebleven.
