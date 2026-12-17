# Verdienkracht leest en verstuurt de hele analyse bij elke statuscontrole

## Symptoom

Bij Bank of America op 17 december volgden op één verversing drie
verzoeken van elk circa 2,2 kB aan respons. Ook tijdens het wachten
ontving de browser steeds de jaarcijfers die al op het scherm stonden.

## Oorzaak

De statuscontrole gebruikt dezelfde POST als openen en verversen.
Die vergrendelt de aandelenrij en leest de analyse uit de database.

## Gewenst gedrag

Laat de browser tijdens het wachten uitsluitend de actuele status opvragen
via een kleine, alleen-lezen GET. Eén eenvoudige lezing van de bestaande
opvraagstatus volstaat. Geen analyse laden, rij vergrendelen of werk starten.
Bij een lopende opvraag volstaat `{"status":"bezig"}`.

Houd de getoonde cijfers zichtbaar. Haal de nieuwe analyse bij gereed
eenmaal op. Behoud bij mislukking de eerdere cijfers en toon de reden.
Behoud de bestaande toegangsbeveiliging en gebruik de huidige infrastructuur.

## Acceptatie

Volg één trage verversing in de browser en op de server. Controleer dat
de tussentijdse antwoorden alleen de status bevatten, zonder analyselezing
of tweede verwerking. Verschijnen de nieuwe cijfers vanzelf en stopt het
controleren? Blijven bij een fout de oude cijfers en de reden zichtbaar?

## Reparatie

De timer herhaalde de POST voor openen. Daardoor vergrendelde de server
elke twee seconden de aandelenrij en las en verstuurde hij de analyse.

Tijdens het wachten gebruikt de browser nu een beveiligde GET op
`/api/v1/aandelen/{id}/verdienkracht/status`. GET en POST bepalen de status
op dezelfde manier. De GET leest alleen `bezig` en `fout` uit `opvragen`.
Bij gereed opent de browser de analyse eenmaal zonder verversopdracht.
Bij mislukking toont hij de reden naast de bestaande cijfers.

In Chromium met de eigen API en PostgreSQL heb ik twee verversingen van
BAC.US gevolgd met proefcijfers en een nagebootste verwerking van vijf
seconden. Per klik startte één taak. Beide keren gaven twee GET's alleen
`{"status":"bezig"}` terug. Het SQL-spoor toonde per GET één SELECT zonder
rijvergrendeling of analyselezing. Zonder sessie gaf de GET HTTP 401.

De eerste keer bleef 53,00% zichtbaar tot na `gereed` één POST automatisch
61,00% ophaalde. De tweede keer bleef 61,00% staan met de reden
‘Proeffout’, zonder extra POST. In beide gevallen stopten de controles.
