# Behoud relevante bronmeldingen en onderscheid afwezigheid van leesfouten

## Symptoom

Na [#147](../.archive/broncache-lezen-en-koppelen/report.md) kan een belegger bij een
fout in een oude levering het voorbehoud bij de getoonde cijfers verliezen.
Een beheerder kan bij geweigerde toegang ten onrechte lezen dat een bestand
ontbreekt. Beide fouten zijn op `bcccb67` gereproduceerd met nagebootste fouten.

## Oorzaak en bronproef

- [melding](../../../backend/aimm/app.py) kiest met `or` tussen onafhankelijke
  redenen. Geef een oudere en een gekozen nieuwere reeks mee. De gekozen reeks
  meldt onder `onbereikbaar` het jaarverslag 2025. Zonder leesfout zie je het jaar
  en dat alleen afhankelijke uitkomsten openblijven. Met een GLEIF-leesfout
  bij de oudere levering verdwijnt die hele toelichting. Ook een nog geldige
  opvraagfout en de aanwezigheidscontrole kunnen andere informatie verdringen.
- Laat alleen in een proef de bestandscontrole (`os.stat`) van GLEIF bij
  Shell Amsterdam, levering `7012c9d6e20c`, falen met PermissionError.
  [Broncache](../../../backend/aimm/opslag.py) meldt bij controle van de levering
  ‘1 bestanden ontbreken’. De gebruikte ja/nee-vraag aan het bestandssysteem
  verliest de oorzaak. Ook bij het kiezen tussen een eigen en gedeelde cache
  kan een leesfout zo voor afwezigheid doorgaan.

## Gewenst gedrag

De belegger begrijpt welke cijfers bruikbaar blijven, welke beperking erop rust
en wat er misging. De beheerder kan de juiste bron herstellen.

- Normalisatie blijft de gegevensbasis op dezelfde manier kiezen. Behoud de
  betekenis van elk voorbehoud. Maak bij de getoonde cijfers duidelijk wat
  ontbreekt en welke uitkomsten daardoor openblijven. Is de nieuwste levering
  niet gekozen, vermeld dan ook waarom.
- Geef geldige meldingen samen door, elk bij de juiste levering of opvraag.
  Vermijd herhaling van dezelfde oorzaak via meerdere routes. Een mislukking
  elders maakt bruikbare cijfers niet ongeldig. Behoud de bestaande
  geldigheidsregels. Maak onderscheid tussen de oorzaak van een mislukte
  opvraag en wat nu nog onleesbaar is.
- Opslag onderscheidt bij het zoeken, controleren en lezen van bronbestanden
  bevestigd ontbreken van onvoldoende toegang of andere leesfouten. Houd de
  werkelijke oorzaak en beschikbare broncontext vast, ook voor een bevestiging.
  Alleen vastgestelde afwezigheid rechtvaardigt de bestaande terugval.
  Onzekerheid leidt niet tot stil overslaan, een nieuwe bronvraag of overschrijven.
  Opgeslagen cijfers blijven beschikbaar als bijwerken niet lukt.
- Los dit op bij de bestaande eigenaren. Volg het gedrag ook door de aanroepers
  die deze informatie doorgeven, tot en met de schermen en het cijferpakket.
  Geen wijziging van financiële regels, sleutelkeuze of bewaarbeleid.
  Geen extra controlelaag of nieuw meldingssysteem.

## Acceptatie

1. Herhaal de combinatieproef bij openen. Controleer het voorbehoud en de
   leesfout apart, samen en na herstel van elk van beide. Toon op de bestaande
   gebruikersroute ook het volgende zonder dubbeltelling of tegenspraak.
   - In de getoonde levering ontbreekt alleen jaarverslag 2025, in de nieuwere
     ook 2024. Het is duidelijk waarom de nieuwere afvalt, dat 2024 bruikbaar
     blijft en dat alleen uitkomsten die van 2025 afhangen openblijven.
   - Laat een verversing stranden op een leesfout. Herstel de toegang en open
     zonder nieuwe levering. De mislukte verversing en haar oorzaak blijven
     zichtbaar, zonder te suggereren dat de bron nog onleesbaar is. Controleer
     dat de opvraagfout verdwijnt zodra er een levering is opgehaald na het
     begin van die opvraag.
2. Vergelijk op dezelfde invoer aanwezig, werkelijk afwezig en geweigerde toegang.
   Controleer bij een leesfout ook de terugval tussen caches, de bevestiging
   en de route via de database. Ook met geweigerde toegang tot dat bestand
   start de app en toont ze de opgeslagen cijfers.
   De melding benoemt oorzaak, levering en bron waar bekend. Geen interne
   fout of ongewenste bronvraag. Laat de echte gedeelde cache ongemoeid.
3. Vergelijk de geraakte routes vóór en na met de bestaande proeven. Controleer
   dat bij normale invoer dezelfde leveringen en analyses beschikbaar zijn.
   Rapporteer wat de tegenproeven aantonen en welke risico’s overblijven.
   Hergebruik bestaande tests volgens [CLAUDE.md](../../../CLAUDE.md).
