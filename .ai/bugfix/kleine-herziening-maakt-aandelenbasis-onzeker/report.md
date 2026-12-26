# Kleine herziening van de winst per aandeel maakt de aandelenbasis onzeker

## Symptoom

Bij Bank of America (`BAC.US`) is op de kaart “Volgde de koers de winst?” uit
[07j](../../features/.archive/07j-volgde-de-koers-de-winst/spec.md) de leeszin
over 1 jaar open. De koers daalde 15,6%, maar de kaart zegt niet of dat uit
winst of uit koers / winst kwam. Koers / winst loopt pas vanaf 25 februari 2026.

De reden staat in het
[bouwverslag](../../features/.archive/07j-volgde-de-koers-de-winst/report.md):
het verslag over 2025 noemt voor 2024 een winst per aandeel van 3,19 USD, het
verslag over 2024 zelf 3,21 USD. Geen splitsing verklaart dat verschil. De
regel uit [07b](../../features/.archive/07b-prijs-in-perspectief/spec.md)
noemt de aandelenbasis van elk ouder verslag dan onzeker. Bij Ford gebeurt
hetzelfde over de oudere jaren.

Het verschil is 0,6%. Een splitsing of samenvoeging geeft een veel groter
verschil. De regel beschermt tegen een andere aandelenbasis, maar sluit hier
een gewone herziening van de winst uit. De belegger verliest daardoor een
vergelijking die wel te maken is.

## Reproductie en mogelijke oorzaak

Open Bank of America → Prijs en kies 1 jaar. De leeszin en de veranderingen
van winst en koers / winst zijn open met de reden over de aandelenbasis.
Vergelijk de winst per aandeel over 2024 in het verslag over 2024 en in dat
over 2025 via Herkomst.

De regel in `backend/aimm/normalisatie/historie.py` vergelijkt het bedrag van
een jaar in twee opeenvolgende verslagen. Elk verschil zonder verklarende
splitsing telt als onzekere basis. De precieze plek en een passende grens
zijn nog niet vastgesteld. Onderzoek eerst welke verschillen een splitsing
minstens geeft en of de afrondingsmarge uit
[afronding-winst-uit-eigen-verslag](../.archive/afronding-winst-uit-eigen-verslag/report.md)
hier al bij hoort. Maak geen uitzondering per onderneming.

## Acceptatietest eigenaar

Open Bank of America → Prijs, 1 jaar. De kaart toont de winst per aandeel van
2024 naar 2025 met haar verandering, koers / winst met begin en einde en een
leeszin. Bekijk bedragen noemt beide gemelde bedragen over 2024, 3,21 en
3,19 USD, en welk bedrag telt. Controleer bij Netflix dat de splitsing van
17 november 2025 nog steeds wordt omgerekend, en dat een verschil dat op een
splitsing kan wijzen de vergelijking open laat met de reden.
