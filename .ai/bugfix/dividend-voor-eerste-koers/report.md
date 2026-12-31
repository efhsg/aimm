# Een vervallen dividend vóór de eerste koers blokkeert Prijs

## Symptoom

Op `daa05eba` blijft de verandering met dividend voor SLIGR.AS in alle vijf
perioden open. De koers van 30 december 2026 staat op € 9,44. Normalisatie
weigert de verversing wegens een ontbrekende betaling op 28 april 1994.

## Oorzaak

EODHD levert 41 in plaats van 45 betalingen. De vier verdwenen ex-datums
liggen vóór de eerste geleverde slotkoers van 19 juli 1994. De controle in
`normalisatie/prijs.py` vraagt ook voor die betalingen bewijs uit de koers.
Dat ontbreekt per definitie. De oude levering blijft staan en loopt achter
op de koers. De vergelijkbare grafiek begint door een onderbreking pas op
24 juli 2018.

Voor de proef volstaan de EODHD-bestanden tot 30 december 2026. Vul voor de
vorige levering de vier oude regels aan in EUR per aandeel.

| Ex-datum | value | unadjustedValue |
|---|---:|---:|
| 1990-05-23 | 0.00907 | 0.03628 |
| 1992-05-01 | 0.01195 | 0.0478 |
| 1993-05-03 | 0.01992 | 0.07968 |
| 1994-04-28 | 0.02479 | 0.09916 |

## Gewenst gedrag

Bij elke notering laat Normalisatie verdwenen betalingen van vóór de eerste
geleverde slotkoers buiten de controle op verlies van dividend. Behoud de
bestaande bescherming binnen de koershistorie en bij ontbrekende koersen.

## Acceptatie

Speel de verversing van SLIGR.AS in de testomgeving na. Prijs toont zonder
dividendfout over één jaar € 0,40 dividend en −2,57% inclusief dividend,
en vanaf 24 juli 2018 € 4,85 en −60,63%. Laat in dezelfde nieuwe levering
ook de betaling van 25 september 2026 weg. Dan blijft de oude reeks beschermd.
