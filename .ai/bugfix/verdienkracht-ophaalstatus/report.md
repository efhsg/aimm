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
[vijf modules](../../../CLAUDE.md#architectuur) en de bestaande toegangsbeveiliging.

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
