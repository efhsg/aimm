# Een beschadigde XBRL-verwijzing mag geen leaseaflossing van nul bewijzen

## Symptoom

Restrisico uit [loop 165, ronde 5](../.archive/leasebewijs-us-gaap/report.md).
Op 85f0f02 geeft de ongewijzigde registerlevering van Netflix een afgeleide nul.
Vervang in een kopie van 0001065280-26-000034_pre.xml het fragment van de eerste
US GAAP-verwijzing door `us-gaap_FinanceLeaseLiability`. De aflossing over
2022–2025 blijft terecht open. Verwijder vervolgens alleen dat xlink:href
of maak het leeg. AIMM geeft weer nul en de kas verliest haar voorbehoud.
2021 blijft steeds nul. De beschadiging is nagebootst.

## Oorzaak

In de SEC-lezer verwart `gebruikte_begrippen` de aanwezigheid van leesbare
begrippen met volledigheid. `_uit_linkbase` laat de kapotte verwijzing weg.
Andere geldige verwijzingen maskeren het gat, ook in de rekenbijlage.

## Gewenst gedrag

Bewaar leesbare begrippen en datums én meld afzonderlijk of de verwijzingen
in de gebruikte presentatie- of rekenrelaties toereikend zijn. Een ontbrekende,
lege of onbruikbare doelverwijzing maakt het bewijs van afwezigheid onvolledig.
Behoud de bestaande geldige verwijzingen naar eigen begrippen en de bestaande
bronroutes. Begrens alleen de afhankelijke afleiding voor de getroffen jaren.
Rechtstreeks gemelde bedragen blijven voorgaan. Laat beide gebruikers van het
leasebewijs dezelfde vaststelling volgen, ook bij gebruikelijke herberekening.
Geen uitzonderingen per onderneming, nieuwe bronopvraag of algemene XML-validator.

## Acceptatie

Herhaal de tegenproef en controleer de gedeelde regel ook voor rekenrelaties.
Toon dat bruikbare informatie naast het gat behouden blijft en dat de kas
en de afgeleide oordelen in Verdienkracht en Prijs hun voorbehoud behouden.
Vergelijk met de intacte leveringen. Verklaar eventuele verschillen uit de bron.
Hergebruik bestaande controles en breid alleen de kleinste essentiële proef uit.
