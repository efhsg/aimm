# Opnieuw ophalen leest en verstuurt de oude analyse

## Symptoom

Bij **Opnieuw ophalen** ontvangt de browser de volledige analyse die al
op het scherm staat. De volgende statuscontroles zijn wel licht.

## Oorzaak

Dezelfde POST opent Verdienkracht en start een verversing. Beide laden
de opgeslagen uitkomst. De browser vervangt ook bij de start de cijfers.

## Gewenst gedrag

Hergebruik voor de verversopdracht het bestaande statusantwoord.
Lees of verstuur bij de start geen analyse. Als de verwerking moet
weten of een eerdere uitkomst bestaat, volstaat een bestaanscontrole.
Laat het openen van Verdienkracht en de financiële verwerking intact.

Houd de cijfers en hun ophaaltijd zichtbaar. Haal de nieuwe analyse
eenmaal op zodra de status gereed is, ook als die status al volgt op
een herhaalde klikcode na een verloren antwoord. Bij mislukking blijven
de eerdere cijfers staan met de reden. Gebruik de bestaande routes.

## Acceptatie

Volg een trage verversing in de browser en het SQL-spoor. Start en
tussencontroles geven alleen `{"status":"bezig"}` zolang het werk loopt.
Pas na gereed volgt één volledige analyse. Controleer ook een verloren
startantwoord en een mislukte verversing. Eén klik start hoogstens één
verwerking. Bij mislukking volgt geen extra analyseverzoek.
