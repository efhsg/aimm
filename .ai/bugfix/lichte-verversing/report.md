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

## Reparatie

De POST las de analyse vóór de klikcontrole. De browser behandelde iedere
POST als openen en haalde alleen na een gereedmelding via GET de analyse op.

Bij verversen geeft de POST nu hetzelfde statusantwoord als de GET.
Alleen voor een nieuwe taak controleert de start of er al een uitkomst is.
Ook de twee bestaanscontroles in de verwerking gebruiken die opslagfunctie.
De inhoudelijke vergelijking van analyses is ongewijzigd. De browser
vervangt cijfers en ophaaltijd alleen bij openen. Een gereedmelding bij
verversen of bij een statuscontrole leidt tot één keer openen.

Ik volgde drie klikken in Chromium met de routefuncties en PostgreSQL in
de worktree. Een tijdelijke proefserver stuurde de verzoeken door naar die
functies. Ik simuleerde de achtergrondtaak met testcijfers en telde de
ingeplande taken. Het SQL-spoor van de POST liet bij elke start alleen
een bestaanscontrole voor de analyse zien (`SELECT 1`). Alleen bij openen
verscheen `SELECT uitkomst`.

- Start en tussencontrole gaven elk alleen `{"status":"bezig"}`. De marge
  van 10,0% en de ophaaltijd bleven staan. Na gereed volgde één volledige
  analyse met 20,0% en een nieuwe ophaaltijd.
- Na verlies van het startantwoord gaf dezelfde klikcode direct gereed.
  Eén analyseverzoek bracht de marge op 30,0%.
- Bij mislukking verscheen ‘Bronfout’. De 30,0% en de ophaaltijd bleven
  staan zonder extra analyseverzoek. De drie klikken planden samen drie
  taken in.
