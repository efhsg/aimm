# Broncache lezen en koppelen via dezelfde regels

## Symptoom

Bij een beschadigd bestand kan de beheerder niet altijd zien welke bron herstel
nodig heeft. Een geldige overgang van een voorlopige naar een bevestigde sleutel
kan de opslagcontrole stilleggen. De twee restpunten uit [#144](../.archive/rapportage-beslist-zelf/report.md)
en [#145](../.archive/regels-bij-hun-eigenaar/report.md) zijn gereproduceerd op
`8fe3a4f`. Er is geen fout in de financiële uitkomsten aangetoond.

## Oorzaak en reproductie

Twee aanroepers van dezelfde opslag kunnen nu onbedoeld verschillend gedrag
krijgen. De volgende proeven gebruiken het echte register met alleen in het
geheugen een afwijking. De gedeelde cache blijft alleen-lezen.

1. Laat bij Shell Amsterdam (levering `7012c9d6e20c`) het lezen van GLEIF
   een leesfout geven. [Broncache.levering en controleer](../../../backend/aimm/opslag.py)
   lopen ieder zelf over de bestanden. Bij een ValueError met ‘beschadigd’ noemt
   levering zowel de levering als GLEIF. Controleer noemt alleen de levering.
   Bij een fout in de bevestiging kan die melding zelfs de verkeerde levering noemen.
2. Geef naast de registervermelding met LEI in de lijsten een voorlopige vermelding
   voor hetzelfde ISIN mee, zonder expliciete opvolger. Laat de
   [opslagcontrole](../../../scripts/opslagcontrole.py) het register beoordelen.
   Zij maakt een Broncache zonder de functie van Normalisatie die een voorlopige
   sleutel herkent. Bij één sleutel blijft dit onzichtbaar. Bij twee volgt
   TypeError met ‘geef voorlopig mee’. Met de keuze van de applicatie leest
   dezelfde proef het register wel.

## Gewenst gedrag

- Opslag controleert de bestanden en hun bevestiging op één manier, zowel bij
  controle als bij het samenstellen van een levering. Een ontbrekend of beschadigd
  bestand stopt de opvraag met de oorzaak, de betrokken levering en de bron.
  Ook de belegger en beheerder kunnen de fout herleiden. Geen uitwijk naar een
  externe opvraag, geen onvolledige levering en geen verlies van bestaande context.
  Controle hoeft geen hele levering tegelijk in het geheugen te houden.
- Elke ingang die sleutels moet afwegen kan de keuze van Normalisatie gebruiken,
  ook bij meer dan één sleutel. Maak het moeilijk om die keuze bij een nieuwe
  aanroeper stilzwijgend te vergeten. Controleer verwante ingangen. Houd eenvoudige
  lezers die geen keuze maken eenvoudig. De bestaande voorrang, opvolging en
  afhandeling van strijdige bevestigde sleutels blijven intact.
- Normalisatie kent de betekenis van sleutels. De applicatie en beheeropdrachten
  geven die kennis door. Opslag blijft onafhankelijk van Normalisatie. Geen eigen
  interpretatie van voorvoegsels, nieuw controlekader of uitzonderingen per bedrijf.
  Geen wijzigingen aan brongegevens, financiële regels of de bestaande selectie.

## Acceptatie

1. Herhaal de twee proeven op dezelfde invoer. Toon bij de leesproef ook een
   ontbrekend bestand van de bevestiging en controleer dat de fout naar de juiste
   levering en bron wijst. Gebruik voor de routes van belegger en beheerder de
   bestaande proeven waar die volstaan.
2. Laat de echte ingang van de opslagcontrole met beide sleutelsoorten naast
   elkaar slagen en vergelijk de keuze met die van de applicatie. Toon ook dat
   een werkelijk onzekere koppeling bij hergebruik blijft stoppen.
3. De bestaande opslagcontrole op de ongewijzigde cache en de architectuurcontrole
   slagen. Dezelfde bruikbare leveringen geven dezelfde uitkomsten. Benoem de
   geraakte aanroepers en het bewijs kort in dit rapport.
