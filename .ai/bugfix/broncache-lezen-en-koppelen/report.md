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
   Bij een bevestiging ontbreekt een eigen id in `bewijs` en kan de melding
   naar de hoofdlevering wijzen. Een OSError uit `Broncache.levering` kan bij
   [verzamel](../../../backend/aimm/app.py) als interne fout verschijnen.
   Ook `Jaarcijfers.levering` leest via de database rechtstreeks met `cache.lees`.
   Bij een beschadigd identificatiebestand noemt `Jaarcijfers.identificatie`
   daardoor wel het leveringsnummer maar niet de bron.
2. Geef naast de registervermelding met LEI in de lijsten een voorlopige vermelding
   voor hetzelfde ISIN mee, zonder expliciete opvolger. Laat de
   [opslagcontrole](../../../scripts/opslagcontrole.py) het register beoordelen.
   Zij maakt een Broncache zonder de functie van Normalisatie die een voorlopige
   sleutel herkent. Bij één sleutel blijft dit onzichtbaar. Bij twee volgt
   TypeError met ‘geef voorlopig mee’. Alleen die functie meegeven volstaat
   niet. Waar `beschikbaar` per ISIN kiest, groepeert `geregistreerd` per
   registersleutel. Zo kan een voorlopige registervermelding apart meetellen
   of bij twee opvolgers de alfabetisch eerste winnen.

## Gewenst gedrag

- Opslag controleert de bestanden en hun bevestiging op één manier, zowel bij
  controle als bij het samenstellen van een levering uit cache of database.
  Een ontbrekend, onleesbaar of beschadigd bestand stopt de betrokken opvraag
  met de oorzaak, de levering en de bron. Bij een bevestiging noemt de melding
  ook haar eigen verzoek en de hoofdlevering waarvoor zij is gelezen.
  `werk_bij` laat de opgeslagen cijfers en uitkomsten van die levering staan.
  Bij openen ziet de belegger in de bestaande melding welke levering niet
  kon worden bijgewerkt, met de bron en de oorzaak.
  Geen uitwijk naar een externe opvraag, geen onvolledige levering en geen
  verlies van bestaande context.
  Controle hoeft geen hele levering tegelijk in het geheugen te houden.
- Elke ingang die sleutels moet afwegen kan de keuze van Normalisatie gebruiken,
  ook bij meer dan één sleutel. Maak het moeilijk om die keuze bij een nieuwe
  aanroeper stilzwijgend te vergeten. Controleer verwante ingangen. Houd eenvoudige
  lezers die geen keuze maken eenvoudig. Voor de registerkeuze volgt de
  opslagcontrole dezelfde koppeling per ISIN als `Broncache.beschikbaar`.
  Ze mag een voorlopige levering apart toetsen, maar telt die naast een LEI
  zonder expliciete opvolging niet als tweede onderneming of gekozen levering.
  Bij strijdige bevestigde koppelingen meldt ze het ISIN en de betrokken
  sleutels zonder te kiezen. Voorrang, opvolging en de bewaarregels van
  opruimen blijven intact.
- Normalisatie kent de betekenis van sleutels. De applicatie en beheeropdrachten
  geven die kennis door. Opslag blijft onafhankelijk van Normalisatie. Geen eigen
  interpretatie van voorvoegsels, nieuw controlekader of uitzonderingen per bedrijf.
  Geen wijzigingen aan brongegevens, financiële regels of de bestaande selectie.

## Acceptatie

1. Herhaal de leesproef bij controle en hergebruik, ook met een OSError.
   Toon bij toevoegen of verversen één leesfout in een identificatiebestand
   via de database. Open ook Verdienkracht met een verouderde reeks en
   één beschadigd bronbestand. De opgeslagen cijfers en uitkomsten blijven
   staan en de belegger ziet waarom het bijwerken is mislukt.
   Belegger en beheerder zien oorzaak, levering en bron. Laat vervolgens
   alleen in de bevestiging een bestand ontbreken. Heeft Shell geen
   bevestiging, gebruik dan levering A met de bevestiging van B uit
   [de overgangsproef](../../../README.md#een-overgang-naspelen) bij `ververs-a`.
   Ook de aanwezigheidscontrole wijst de bevestiging aan als plek van de fout
   aan de hand van haar eigen ISIN en noteringscode, de hoofdlevering,
   de bron en de oorzaak.
   Gebruik bestaande proeven waar die volstaan.
2. Herhaal de sleutelproef via de echte opslagcontrole. Ook met de voorlopige
   vermelding in het register naast de LEI kiest zij voor hetzelfde ISIN
   alleen de LEI-levering, zoals `Broncache.beschikbaar`. Bij twee strijdige
   bevestigde sleutels stopt hergebruik en meldt de opslagcontrole het ISIN
   en beide sleutels zonder een levering te kiezen. De controle eindigt
   dan rood met een afsluitstatus ongelijk aan nul.
3. De bestaande opslagcontrole op de ongewijzigde cache en de architectuurcontrole
   slagen. Dezelfde bruikbare leveringen geven dezelfde uitkomsten. Benoem de
   geraakte aanroepers en het bewijs kort in dit rapport.
