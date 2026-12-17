# Een open tabblad blijft na deployment met de oude frontend werken

## Symptoom

Na de uitrol van de ophaalstatus op 17 december 2026 leek **Opnieuw ophalen**
bij Ahold niets te doen. De server ontving de klikken en bewaarde de cijfers.
Een nieuw tabblad toonde **Gereed**.

## Oorzaak

Het open tabblad bleef de oude JavaScript-code uitvoeren. Die verwachtte
meteen een eindresultaat en herkende de nieuwe voortgangsstatus niet.

## Gewenst gedrag

Laat een verouderd tabblad bij het eerstvolgende API-contact vanzelf de
actuele frontend laden op dezelfde plek. Herken het versieverschil centraal
vóór doorsturen van de actie. Gebruik het bestaande verkeer, zonder timer
of aparte versiedienst.

Behoud onvoltooide invoer en keuzes per tabblad. Bewaar geen toegangssleutel
om een herlaadactie te overbruggen. Stel herladen zo nodig kort uit tot de
invoer veilig is. Laat de belegger weten als een actie nog bevestiging vraagt.
Herhaal geen mutatie automatisch en volg al gestart werk zonder het opnieuw
te starten. Houd dit buiten de vijf financiële modules.

## Acceptatie

1. Laat een tabblad met Verdienkracht open bij een wissel van build A naar B.
   Kies **Opnieuw ophalen**. Verschijnt B vanzelf bij hetzelfde aandeel,
   zonder herlaadlus? Controleer aan de serverkant dat één bewuste opvraag
   hoogstens één verwerking start, ook bij een wissel tijdens de statuscontrole.
2. Doe dit ook tijdens toevoegen van een aandeel. Blijven zoektekst,
   beurs en gekozen notering behouden in het juiste tabblad? Kun je de
   registratie precies eenmaal afronden?
3. Controleer dat ontgrendelen veilig blijft en dat bij dezelfde build
   de normale bediening zonder extra verzoeken of herladen werkt.
