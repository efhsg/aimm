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

<!-- promptmanager-loop-run-trace run=614 -->
### Runspoor AIMM #19

Dit runspoor vat het opgeslagen bewijs van AIMM #19 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #19
- Keten: `Bugfix`
- Branch: `delivery/run-614-lichte-verversing` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d307db71913a`, spec `ea927d8130f2`

#### Release

- Releasecommit: `db2fc34c9a02`
- Mergecommit: `ab3d2411f703`
- Gedeployde commit: `ab3d2411f703`
- Back-upverwijzing: `artifacts/backup-20261217T130311Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d307db71913a`, spec `ea927d8130f2`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `d307db71913a`, spec `ea927d8130f2`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10371): controles green in 12 s, review in 19 s

#### Acceptatieproeven

- Versie `db2fc34c9a02`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-17 14:03:06: release geaccepteerd
