# Het precieze kostenverschil direct bij het aandeel

## Symptoom

[AIMM #385, R2-F1](../.archive/gekoppelde-boeking-vergelijken/report.md)
gereproduceerd op `8789cd85` met `importeer` en `regel` uit
`backend/tests/test_bronimport.py`. Twee fictieve DEGIRO-kopen Shell op
6 januari 2026 van 5 en 2 stuks tegen 31 EUR (orders o1 en o2) hebben
2 en 3 EUR kosten. Koppel beide kostenposten aan één eigen boeking van
5 EUR op die dag. Verlaag die naar 4 EUR en verwijder alleen de eerste koop.
Herimporteer beide regels, nu zonder de eerste kosten, en kies ‘Dezelfde
boeking, nu gewijzigd’. Alleen de algemene wijzigingsmelding blijft zichtbaar.
De gekoppelde kosten blijven samen 5 EUR. Zelfs bij de oorspronkelijke
export meldt het aandeel wel een afwijking maar geen bedragen.

## Oorzaak

In [Analyse](../../../backend/aimm/analyse/bronimport.py) gaat
`_toets_koppelingen` uit van de vervangende regel, ook als het opslagplan
die zonder resterende koppelingen overslaat en de eerdere regel bewaart.
Bovendien sluit de toets vervangingen uit van de verschilwaarschuwing.
De [aandeelkaart](../../../frontend/app/csvimport.tsx) toont de meegegeven
waarschuwingen. Alleen de details bevatten soms een bronbedrag.

## Gewenst gedrag

Bij Portefeuille bijwerken zie ik vóór bevestiging direct bij het aandeel
de kosten volgens de gekoppelde bronregels, mijn geboekte kosten en hoeveel
ik te weinig of te veel heb geboekt, met valuta, zodra dat verschil vaststaat.
Analyse beoordeelt voor beide brokers de koppelingen die na bevestiging
werkelijk gelden, ook bij gedeeltelijke vervanging en een eigen boeking voor
meerdere regels. De melding klopt ook bij herimport. Behoud de bestaande
importkeuzes en boekingen. Verzin geen verschil bij onvolledig bewijs of
onvergelijkbare valuta. Een hersteld verschil verdwijnt.

## Acceptatie

1. Herhaal de proef. Zonder uitklappen zie ik 5 EUR gekoppeld, 4 EUR geboekt,
   1 EUR te weinig. De koop blijft weg. Bij herhaling blijft dit kloppen.
   Herstel de eigen kosten naar 5 EUR en de kostenafwijking verdwijnt.
2. Vertrek opnieuw van de verlaagde boeking, maar vervang de eerste 2 EUR
   door 3 EUR. De vervanging wordt nu wel bewaard. Direct en bij herimport
   zie ik 6 EUR gekoppeld, 4 EUR geboekt en 2 EUR te weinig. Er komt geen
   extra kostenboeking bij.
