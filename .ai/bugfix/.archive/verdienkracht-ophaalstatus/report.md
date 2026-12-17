# Verdienkracht meldt een mislukte opvraag terwijl de cijfers zijn opgeslagen

## Symptoom

Bij Ahold Delhaize (AD.AS) meldde de browser op 17 december 2026
‘Ophalen mislukt’. De server bewaarde de vijf boekjaren. Na heropening
verscheen de juiste marge. De bronopvragen duurden samen ruim 110 seconden.

## Oorzaak

Het scherm leidt succes en mislukking af uit één langdurig HTTP-verzoek.
Bij een verbroken verbinding kan het scherm de uitkomst niet meer vaststellen.
De precieze oorzaak van de onderbreking bij Ahold is onbekend.

## Gewenst gedrag

Laat de server een gestarte opvraag zelfstandig afronden. Toon bij de eerste
opvraag en bij **Opnieuw ophalen** de werkelijke status van die verwerking.

- **Bezig met ophalen** zolang de verwerking loopt. Eerdere cijfers blijven leesbaar.
- **Gereed** zodra de opgeslagen uitkomst beschikbaar is. Toon die meteen,
  ook als een financieel gegeven ontbreekt.
- **Mislukt** bij een echte fout. Toon de reden, behoud eerdere bruikbare
  cijfers en hun ophaaltijd en laat de belegger opnieuw proberen.

Na heropening of verbindingsherstel ziet de belegger vanzelf de actuele
status en uitkomst van hetzelfde aandeel, zonder een tweede opvraag te starten.
Als de status tijdelijk onbekend is, maak dat duidelijk. Houd de oplossing
klein en onafhankelijk van de bron en het financiële model. Behoud de
[vijf modules](../../../../CLAUDE.md#architectuur) en de bestaande toegangsbeveiliging.

## Acceptatie

1. Open Verdienkracht met een trage levering. Sluit het tabblad tijdens
   **Bezig met ophalen**. Open opnieuw tijdens en na verwerking. Zie je één
   opvraag en uiteindelijk **Gereed** met de juiste bedragen?
2. Kies **Opnieuw ophalen**, verbreek tijdelijk alleen de browserverbinding
   en herstel die. Verschijnen de nieuwe cijfers zonder handmatig herladen
   of een onterechte foutmelding?
3. Laat de bron echt falen. Zie je **Mislukt** met de reden en de eerdere
   cijfers en ophaaltijd? Slaagt een nieuwe poging nadat de bron hersteld is?

## Reparatie

Het scherm behandelde een weggevallen HTTP-antwoord als een bronfout.
De server voert de verwerking nu zelfstandig uit. Openen en verversen
delen per aandeel en notering dezelfde taak. De bestaande rijvergrendeling
voorkomt gelijktijdige starts. Een versienummer voorkomt een dubbele
verversing als de browser de klik na een verloren antwoord herhaalt.

Het scherm vraagt tijdens de verwerking elke twee seconden de status en
de opgeslagen analyse op via dezelfde beveiligde route. Bij verbindingsverlies
blijven de cijfers zichtbaar met een melding dat de status tijdelijk onbekend
is. De status volgt de taak, ook als in de analyse een bedrag ontbreekt.
De bestaande transacties en selectie van bruikbare cijfers zijn behouden.

In Chromium met geïsoleerd PostgreSQL en een vertraagde proefbron zag ik
na sluiten en heropenen eerst **Bezig met ophalen**, daarna **Gereed** met
vijf boekjaren. Ook na opnieuw openen telde het serverlog één bronopvraag.
Bij verversen liet ik het eerste antwoord wegvallen en hield ik de browser
offline tot na de verwerking. De status werd tijdelijk onbekend. Na herstel
verscheen de nieuwe ophaaltijd vanzelf, met één extra bronopvraag. De
opgeslagen kosten voor 2025 veranderden van 69.727 naar 69.728 miljoen USD.
Bij een bronfout bleef ook na heropening **Mislukt** met de reden zichtbaar,
naast de eerdere 61,65% en dezelfde ophaaltijd. Opnieuw proberen gaf
**Gereed** met 61,66%.

De taakstatus leeft in het enige API-proces. Een serverherstart wist die
status. De opgeslagen analyses blijven in PostgreSQL. De precieze oorzaak
van de onderbreking bij Ahold blijft onbekend.

### Nieuwe klik vanuit een eerder geopend tabblad

Het versienummer beschreef de laatst getoonde uitkomst. Na verversen in
een ander tabblad of een API-herstart kon de server daardoor een nieuwe
klik aanzien voor een herhaling en direct **Gereed** melden.

Elke klik krijgt nu een eigen kenmerk. Bij een verloren antwoord gebruikt
de browser hetzelfde kenmerk opnieuw. De server onthoudt per aandeel en
notering welke klikken al een taak startten of aansloten bij een lopende
taak. Een nieuwe klik na afloop start dus ook vanuit een ouder scherm
een opvraag. De kenmerken blijven net als de taakstatus in het API-proces.

In Chromium opende ik twee tabbladen met dezelfde ophaaltijd en ververste
ze na elkaar. Daarna herstartte ik de API en ververste ik vanuit het nog
openstaande eerste tabblad. Alle drie de klikken gaven **Bezig met ophalen**
en daarna **Gereed** met telkens een latere ophaaltijd. Bij de vierde klik
liet ik het antwoord wegvallen. Het scherm meldde tijdelijk een onbekende
status en toonde vanzelf de nieuwe ophaaltijd. Het serverlog liet voor
die klik twee HTTP-verzoeken met hetzelfde kenmerk en één bronopvraag zien.
In totaal telde de vertraagde proefbron vijf opvragen voor de eerste
levering en vier klikken.

<!-- promptmanager-loop-run-trace run=610 -->
### Runspoor AIMM #15

Dit runspoor vat het opgeslagen bewijs van AIMM #15 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #15
- Keten: `Bugfix`
- Branch: `delivery/run-610-verdienkracht-ophaalstatus` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ec5573017d21`, spec `bcb8340839ad`

#### Release

- Releasecommit: `e43b408d63df`
- Mergecommit: `d88562c4ad04`
- Gedeployde commit: `d88562c4ad04`
- Back-upverwijzing: `artifacts/backup-20261217T042427Z.dump`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-17 05:10:18: eigenaar wees af de release: Herstel R1-F1. De getoonde status moet altijd overeenkomen met de werkelijke verwerking van de ophaalopdracht.

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ec5573017d21`, spec `bcb8340839ad`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `ba2eae0bece2`, spec `bcb8340839ad`, bevindingen: 1
  - middel: Als een ander tabblad inmiddels heeft ververst of het API-proces opnieuw is gestart, verwerpt de server een nieuwe klik op ‘Opnieuw ophalen’ wegens het verouderde versienummer en toont het scherm zonder waarschuwing de bestaande uitkomst als ‘Gereed’, waardoor de belegger ten onrechte kan aannemen …
  - Tegelijk met de controles (item #10316): controles green in 14 s, review in 27 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `ec5573017d21`, spec `bcb8340839ad`, bevindingen: 1
  - middel: Bij een API-herstart tijdens verbindingsverlies verdwijnen taakstatus en klikherkenning, waardoor een mislukte verversing na herstel als ‘Gereed’ met oude cijfers kan verschijnen of dezelfde klik opnieuw een bronopvraag kan starten, zodat de belegger de actualiteit van de marge verkeerd kan beoorde…
  - Tegelijk met de controles (item #10324): controles green in 9 s, review in 18 s

#### Acceptatieproeven

- Versie `6f4ee275e1e3`: AKKOORD
- Versie `e43b408d63df`: ONVOLLEDIG

#### Eigenaarsbesluiten

- 2026-12-17 05:10:18: release afgewezen
- 2026-12-17 05:24:21: release geaccepteerd
