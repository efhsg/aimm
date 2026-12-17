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
