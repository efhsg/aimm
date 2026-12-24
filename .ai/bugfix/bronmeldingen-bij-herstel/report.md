# Eén ophaaltijd en herkenbare herstelplekken bij bronmeldingen

## Symptoom

Bij openen kan de belegger een achterhaalde mislukking zien. De beheerder
mist bij twee toegangsproblemen soms de afzonderlijke bevestiging. Beide
restpunten uit [#149](../.archive/bronmeldingen-en-toegang/report.md)
zijn op ca905ca gereproduceerd met fouten in het geheugen.

## Oorzaak en proef

1. [De applicatie](../../../backend/aimm/app.py) beoordeelt actualiteit en
   geldigheid van een opvraagfout met verschillende tijden. De gekozen reeks
   is van 2 december. Een opvraag mislukt op 4 december. Levering 3 van
   5 december heeft door een leesfout nog geen reeks. Opslag kent haar tijd.
   Toch toont `melding` naast de nieuwe leesfout de oude opvraagfout.
2. Geef bij `Broncache.gebreken` de GLEIF-post uit registerlevering
   7012c9d6e20c en als nagebootste bevestiging het identificatiebewijs uit
   ABN.AS van loop-65. Weiger in de proef toegang tot beide. `bronmeldingen`
   groepeert op hoofdlevering en oorzaak. Het eigen verzoek en de bron
   van de bevestiging verdwijnen achter een aantal andere bestanden.
   [Opslag](../../../backend/aimm/opslag.py) herkent herhaling bovendien
   door in een oude foutzin te zoeken.

## Gewenst gedrag

- Eén afweging van de beschikbare ophaaltijd per levering voor beide vragen.
  Een aantoonbaar latere levering laat de oude opvraagfout vervallen, ook
  zonder reeks. Een gelijke, eerdere of onbekende tijd bewijst dat niet.
  De actuele leesfout blijft zichtbaar. De gegevensbasis verandert niet.
- Houd hoofdlevering en bevestiging herkenbaar, ook met dezelfde oorzaak
  of in andere volgorde. Ontbreken bestanden op beide plekken of is de
  toegang tot beide geweigerd, toon dan beide plekken meteen bij openen,
  ook als de onleesbare levering niet is gekozen.
  Behoud bron, betrokken levering en bij bevestiging
  het eigen verzoek. Vat alleen werkelijk gelijke informatie samen.
  De betekenis van een fout volgt uit de beschikbare gegevens en niet uit
  de formulering van een zin. Behandel al opgeslagen vrije tekst als historie.
  Houd tijd, herkomst en presentatie bij hun eigenaar. Vereenvoudig wat kan,
  zonder nieuw meldingssysteem, extra bronvraag of nieuwe financiële regel.
- Behoud de bruikbare cijfers en het onderscheid uit #149 tussen opmerking,
  voorbehoud en fout. Dezelfde informatie blijft via beide tabbladen en
  het cijferpakket beschikbaar. Laat de specialistkeuze van D2 ongemoeid.

## Acceptatie

Herhaal beide proeven. Varieer bij de eerste de tijd aan weerszijden van
de opvraag. Voer de tweede uit voor de gekozen levering en voor levering 3
zonder reeks uit proef 1. Bij openen zijn beide plekken herkenbaar.
Herstel afwisselend één van beide. Bij opnieuw openen blijft alleen de
melding voor de nog geweigerde plek over. Een losse oude
leesfout maakt volledige actuele cijfers niet mislukt. De melding bij een
gewijzigde oorzaak blijft juist. Toon het resultaat via de bestaande route.
Gebruik bewijs van dezelfde versie en versober de bestaande meldingstest
tot de informatie die bij een regressie ongemerkt verloren kan gaan.
De precieze zinsbouw is vrij.
