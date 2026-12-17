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

<!-- promptmanager-loop-run-trace run=612 -->
### Runspoor AIMM #17

Dit runspoor vat het opgeslagen bewijs van AIMM #17 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #17
- Keten: `Bugfix`
- Branch: `delivery/run-612-invoer-bij-herladen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `84cab0aa4173`, spec `914af98db20b`

#### Release

- Releasecommit: `69042c55b2d5`
- Mergecommit: `1391fff2931a`
- Gedeployde commit: `1391fff2931a`
- Back-upverwijzing: `artifacts/backup-20261217T123457Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `84cab0aa4173`, spec `914af98db20b`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `84cab0aa4173`, spec `914af98db20b`, bevindingen: 1
  - middel: Door het concept bij overname ook uit het geheugen te verwijderen, verdwijnt de herstelde invoer wanneer bijvoorbeeld het ophalen van de beurzen een 401 geeft en Toegang de dialoog tijdelijk ontkoppelt, terwijl vóór deze wijziging de oorspronkelijke selectie na ontgrendeling terugkwam en de belegge…
  - Tegelijk met de controles (item #10351): controles green in 17 s, review in 21 s

#### Acceptatieproeven

- Versie `69042c55b2d5`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-17 13:34:52: release geaccepteerd
