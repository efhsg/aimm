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

## Reparatie

`leesUpdate()` wiste het concept vóór de sessiecontrole. Bij hetzelfde
versiedoel vond **Opnieuw proberen** daardoor geen concept meer. Bij een
nieuw doel schreef `verzoek()` een lege geschiedenisregel voor het formulier
omdat de dialoog nog niet luisterde.

De frontend bewaart het concept voor dezelfde URL in de geschiedenis van
het tabblad en geeft het bij een volgend conflict door. Zodra de dialoog
zelf de actuele invoer kan doorgeven, wist de frontend het bewaarde concept.

In Chromium met gesimuleerde API-antwoorden gaf de eerste toevoegpoging
een versieconflict en de volgende sessiecontrole opnieuw. Zowel na
**Opnieuw proberen** bij hetzelfde doel als na automatisch herladen bij
een nieuw doel bleven zoektekst, beurs en de tweede van twee noteringen
geselecteerd. Er was geen herlaadlus. Het concept bevatte alleen de
formuliervelden en zoekresultaten, zonder toegangssleutel. Na herstel
volgde pas bij bevestiging één registratieverzoek en bij annuleren geen.
Na beide handelingen bleef het formulier bij herladen dicht. Opslag in
de database is in deze proef niet getest.
