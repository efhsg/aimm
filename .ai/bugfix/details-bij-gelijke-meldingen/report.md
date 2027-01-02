# Details openen bij samengevoegde meldingen

## Symptoom

[AIMM #386 R2-F1](../.archive/kostenverschil-direct-tonen/report.md)
opnieuw beproefd op `d56304af` met `regel` en `importeer` uit
`backend/tests/test_bronimport.py`. Importeer op 6 januari 2026 via DEGIRO
twee fictieve kopen Shell van 5 en 2 stuks tegen 31 EUR (o1 en o2),
elk met 2 EUR kosten. Wijzig beide kostenboekingen naar 1 EUR. Bij herimport
van alleen o1 toont het aandeel één juiste waarschuwing voor twee regels,
maar ‘Details openen’ ontbreekt. Alleen o2 geeft hetzelfde.

## Oorzaak

[Analyse](../../../backend/aimm/analyse/bronimport.py) bewaart in
`_per_tekst` alleen de eerste verwijzing. Een historische regel zonder
beschikbare details kan zo een aangeboden regel verdringen.
[Het scherm](../../../frontend/app/csvimport.tsx) toont de knop alleen
bij een verwijzing.

## Gewenst gedrag

Bij gelijke meldingen houdt Analyse voor beide brokers een verwijzing naar
een bijbehorende regel in de huidige import zodra die er is, ongeacht
volgorde of soort melding. ‘Details openen’ brengt mij bij die regel.
Behoud de gezamenlijke tekst en telling. Zonder bijbehorende regel in de
import blijft de knop weg.

## Acceptatie

1. Herhaal de proef met alleen o1 en daarna alleen o2. Steeds zie ik één
   waarschuwing voor twee regels en kan ik de aangeboden koop openen.
2. Bied alleen een derde koop van hetzelfde aandeel zonder kosten aan.
   De twee historische afwijkingen blijven samen zichtbaar zonder link
   naar de derde koop.
