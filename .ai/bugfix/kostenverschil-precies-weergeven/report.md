# Een klein kostenverschil als bedrag tonen

## Symptoom

[AIMM #386, R2-F2](../.archive/kostenverschil-direct-tonen/report.md).
Op de versie van `d728225c` via `importeer` en `regel` uit
`backend/tests/test_bronimport.py` gereproduceerd met de twee Shell-kopen
uit #386, nu met de kosten door de import geboekt. Wijzig op de eerste koop
van 6 januari 2026 de 2 EUR naar 1,99999999 EUR. Het voorstel bij dezelfde
export meldt ‘0,00 EUR te weinig’. Bij 2,0000001 EUR staat ‘0,00 EUR te veel’.

## Oorzaak

[Analyse](../../../backend/aimm/analyse/bronimport.py) geeft het verschil
als tekst door aan [gemeld](../../../backend/aimm/analyse/notatie.py).
De schrijfstijl van een getal bepaalt daar het aantal decimalen. Voor 1E-8
ontbreekt een punt, zodat de waarschuwing op de aandeelkaart nul toont.

## Gewenst gedrag

Bij Portefeuille bijwerken zie ik voor beide brokers het exacte vastgestelde
kostenverschil met valuta en richting, ook als het bedrag of het verschil
kleiner is dan een cent. De numerieke waarde bepaalt de weergave, ongeacht
de schrijfwijze. Behoud de gewone geldnotatie en de bestaande beslissingen
over koppelingen en boekingen.

## Acceptatie

Herhaal de proef. Direct bij het aandeel staat 0,00000001 EUR te weinig
en bij de tweede wijziging 0,0000001 EUR te veel. Bij 2 EUR verdwijnt
de melding. Bij 1,25 EUR zie ik nog steeds 0,75 EUR te weinig.
