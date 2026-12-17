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

## Reparatie

De Next.js-rewrite stuurde elk verzoek door zonder te weten welke frontend
het antwoord zou lezen. Ook de toegangscontrole deed eigen fetch-aanroepen.
Alle schermen sturen nu op het bestaande verzoek dezelfde buildcode mee.
Bij verschil stopt de Next.js-proxy het verzoek vóór de API. Het tabblad
herlaadt de huidige URL en vraagt zo nodig opnieuw om bevestiging.

Alleen bij de wissel bewaart het tabblad tijdelijk de open aandelendialoog
met invoer, resultaten en keuze in sessionStorage. De sleutel en de
verzoekinhoud worden niet overgenomen. Verdienkracht gebruikt na herladen
de bestaande statusopvraag zonder verversopdracht. De financiële modules
zijn ongewijzigd.

Met Chromium, twee Next.js-productiebuilds en een lokale test-API wisselde
ik bij Opnieuw ophalen en opnieuw tijdens de statuscontrole. Ahold bleef
open en bereikte Gereed zonder lus. De test-API telde nul verversingen vóór
bevestiging en één erna. Een aparte proef met open_verdienkracht en
gesimuleerde opslag en taakuitvoering telde één taak bij dezelfde reeks.

Twee tabbladen hielden hun eigen zoektekst. Amsterdam en de tweede notering
bleven geselecteerd. Na bevestiging ontving de test-API één registratie.
Bij terugkeer bleef de dialoog dicht. Bij een wissel tijdens ontgrendelen
bleef het sleutelveld na herladen leeg en bereikte geen ontgrendelverzoek
de test-API. Bij gelijke builds zag ik alleen de bestaande API-aanroepen.

De automatische wissel werkt vanaf een tabblad dat de buildcode meestuurt.
Al eerder geladen JavaScript heeft daarvoor eenmalig handmatig herladen nodig.

### Herstel bij vervanging van de API en geblokkeerde tabbladopslag

De eerdere proef hield dezelfde API in gebruik. Bij procesverlies verdween
het verschil tussen nooit gestart, nog bezig en afgebroken. De applicatie
legt nu de opvraag en klikcodes in PostgreSQL vast vóór de taakstart.
De afronding en de opgeslagen cijfers delen één transactie. Bij het starten
van de enige API-worker krijgen onafgeronde opvragen de melding
‘Ophalen onderbroken’. Eerdere cijfers blijven zichtbaar. Alleen een nieuwe
bewuste klik kan die opvraag herstarten. Voor werk dat al vóór deze wijziging
uitsluitend in het geheugen stond, ontbreekt die registratie.

In een apart PostgreSQL-schema beëindigde ik het API-proces tijdens twee
gesimuleerde bronopvragen, één met en één zonder bestaande analyse.
Het vervangende proces meldde beide als mislukt. Statuscontroles en dezelfde
klik startten nul taken. Een nieuwe klik die tweemaal binnenkwam startte
één taak. Met gesimuleerde verwerking bleven ook een geslaagde afronding
en een latere bronfout na herstart herkenbaar.

Een mislukte herlaadactie gold eerder als een tijdelijke netwerkfout.
De frontend gebruikt nu de huidige geschiedenisvermelding van het tabblad
in plaats van sessionStorage en behandelt een definitieve weigering als
eindstatus. In Chromium met geblokkeerde sessionStorage bleven zoektekst,
beurs en notering behouden. Bij een gesimuleerd herhaald versieconflict
zag ik één herlaadactie, één waarschuwing en gedurende de volgende twee
controle-intervallen geen nieuwe statusvraag.

<!-- promptmanager-loop-run-trace run=611 -->
### Runspoor AIMM #16

Dit runspoor vat het opgeslagen bewijs van AIMM #16 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #16
- Keten: `Bugfix`
- Branch: `delivery/run-611-actuele-frontend` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `cd4748dc2254`, spec `effc5b20c858`

#### Release

- Releasecommit: `393e1f0000cf`
- Mergecommit: `95b286105a4f`
- Gedeployde commit: `95b286105a4f`
- Back-upverwijzing: `artifacts/backup-20261217T122346Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `cd4748dc2254`, spec `effc5b20c858`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `24b4475bd9db`, spec `effc5b20c858`, bevindingen: 2
  - hoog: Bij een deployment die ook de API vervangt verdwijnen de lopende taken en klikregistraties uit het geheugen, waardoor de statusopvraag na herladen zonder opgeslagen analyse een tweede verwerking kan starten of bij een bestaande analyse oude cijfers als Gereed kan tonen terwijl de verversing is afge…
  - middel: Als sessionStorage geblokkeerd is of de herlaadbeveiliging aanslaat, veroorzaakt iedere automatische statuspoging opnieuw een blokkerende waarschuwing en blijft het verouderde tabblad iedere twee seconden hetzelfde geweigerde verzoek doen, ook zonder invoer die bewaard moet worden.
  - Tegelijk met de controles (item #10334): controles green in 12 s, review in 30 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `cd4748dc2254`, spec `effc5b20c858`, bevindingen: 2
  - middel: Als PostgreSQL tijdelijk onbereikbaar is tijdens zowel de verwerking als het vastleggen van de fout, eindigt de taak terwijl de opgeslagen status op bezig blijft staan, waardoor de belegger ook na databaseherstel tot een API-herstart geen nieuwe cijfers kan ophalen.
  - middel: Bij een herhaald versieconflict tijdens de sessiecontrole is het bewaarde concept al uit de browsergeschiedenis verwijderd voordat de aandelendialoog wordt hersteld, waardoor de aangeboden herlaadactie de zoektekst, beurs en gekozen notering verliest.
  - Tegelijk met de controles (item #10341): controles green in 9 s, review in 25 s

#### Acceptatieproeven

- Versie `393e1f0000cf`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-17 13:23:41: release geaccepteerd
