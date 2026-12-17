# Invoer verdwijnt bij een tweede versieconflict

## Symptoom

Tijdens het toevoegen van een aandeel herlaadt AIMM na een deployment.
Volgt tijdens de sessiecontrole opnieuw een versieconflict, dan kan de
belegger na herladen of **Opnieuw proberen** zijn invoer kwijt zijn.

## Oorzaak

In de tweede review van AIMM #16 bleek dat `leesUpdate()` het concept al
uit de browsergeschiedenis verwijdert voordat het formulier de invoer
heeft overgenomen. In die tussentijd kan het formulier niets teruggeven.

## Gewenst gedrag

Behoud het concept in hetzelfde tabblad tot de dialoog het heeft overgenomen.
Hergebruik de bestaande frontendoplossing. Beperk het herstel tot dit
invoerverlies. Laat infrastructuur, API en database ongemoeid.

## Acceptatie

Zoek een aandeel, kies een beurs en een notering. Laat het tabblad
herladen door een versieconflict en herhaal het conflict tijdens de
sessiecontrole. Na herstel, zo nodig via **Opnieuw proberen**, staan
zoektekst, beurs en notering nog klaar zonder herlaadlus. Pas na bevestiging
wordt één aandeel geregistreerd. Na afronden of sluiten en opnieuw laden
blijft het formulier dicht. De toegangssleutel blijft buiten het concept.
