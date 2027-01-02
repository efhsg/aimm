# Actuele afwijkingen direct tonen bij Portefeuille bijwerken

## Symptoom

Bij [AIMM #383, R2-F1](../../features/.archive/portefeuille-bijwerken/report.md)
verdween een nieuwe afwijking achter de eerdere waarschuwingen. Gereproduceerd op
`512627ba` in een aparte database met fictieve DEGIRO-gegevens. Importeer op
5 januari 2026 tien aandelen Barrick tegen 31 USD. Wijzig daarna onder Transacties
de koopprijs naar 310 USD. Bij **Portefeuille bijwerken** met dezelfde bestanden
blijven er tien stukken, nul nieuwe boekingen en één waarschuwing. Het aandeel is
ingeklapt. Ook als een nieuw dividend het aandeel zichtbaar maakt, moet ik de
waarschuwing zelf openklappen. Na herstel naar 31 USD verdwijnt zij terecht.

## Oorzaak

[Analyse](../../../backend/aimm/analyse/bronimport.py) vergelijkt de bestaande
boeking met de bron in `_al_verwerkt` en ziet het verschil. Voor de zichtbaarheid
kijkt `_Regel.nieuws` alleen of de import de bronregel of koppeling verandert.
Een bekende bronregel met dezelfde koppeling bewijst niet dat de waarschuwing
al bestond. Daardoor krijgt [het scherm](../../../frontend/app/csvimport.tsx)
de waarschuwing als eerdere waarschuwing en kan ook het hele aandeel dicht blijven.

## Gewenst gedrag

Bij **Portefeuille bijwerken** ziet de belegger in het voorstel direct het
aandeel en de waarschuwing voor elke actuele afwijking die AIMM bij de controle
van eerdere boekingen vaststelt. Dit geldt ook zonder nieuwe boeking of verandering
van de stand en wanneer een andere wijziging het aandeel al zichtbaar maakt.
Analyse beslist dit voor beide brokers op grond van het verschil zelf, onafhankelijk
van bedrijf, boekingssoort en veld. Een bestaand verschil mag zichtbaar blijven
zolang het bestaat. Na herstel vervalt de waarschuwing. Behoud het compacte
overzicht voor ongewijzigde aandelen zonder actuele afwijking en de bestaande
boekingen en importkeuzes. Het tonen van een waarschuwing boekt niets.

## Acceptatie

1. Herhaal de proef met 31 → 310 USD. Zowel met alleen de eerdere bestanden als
   met daarnaast een nieuw dividend zie ik de waarschuwing zonder iets uit te
   klappen. De koop blijft op 310 USD. Herstel de prijs naar 31 USD. Met alleen
   de eerdere bestanden verdwijnt de waarschuwing en blijft het aandeel ingeklapt.
2. Verwijder bij ING een eerder geïmporteerde dividendboeking en bied de eerdere
   exports opnieuw aan. Ik zie direct dat de boeking ontbreekt. De herimport
   brengt het dividend niet vanzelf terug.
