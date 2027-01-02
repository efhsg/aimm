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

## Reparatie

**Foute aanname:** het aantal tekens achter de punt is het aantal decimalen. Python schrijft 0,00000001 als `1E-8`, zonder punt.

**Herstel:**

- `gemeld` in [notatie.py](../../../backend/aimm/analyse/notatie.py) leest de decimalen uit de numerieke waarde.
- Twee bedragen gingen in dezelfde schrijfwijze naar het scherm: je eigen boeking naast een bronregel (`_vergelijk`) en
  het totaal onder ‘Nieuw’ (`_nieuw`), beide in [bronimport.py](../../../backend/aimm/analyse/bronimport.py). Die staan nu
  voluit. Een eigen boeking zonder bedrag geeft daar nu geen bedrag door in plaats van de tekst ‘None’.

**Bereik:** de melding op de aandeelkaart en in de regeldetails, voor DEGIRO en ING, met verschil, bronbedrag en geboekt
bedrag. Alle andere teksten die `gemeld` gebruiken, volgen dezelfde regel. Koppelingen, boekingen en wat Opslag bewaart,
veranderen niet.

### Bewijs

Proef uit het symptoom via `importeer` en `regel`, met door de import geboekte kosten van 2 EUR. Dezelfde bedragen via `ing`
voor een ING-koop met 2 EUR kosten.

| Geboekt | Melding bij het aandeel, DEGIRO en ING |
|---|---|
| 1,99999999 EUR | 0,00000001 EUR te weinig |
| 2,0000001 EUR | 0,0000001 EUR te veel |
| 2 EUR | Geen |
| 1,25 EUR | 0,75 EUR te weinig |

Bij DEGIRO geeft een boeking van 0,00000001 EUR dat bedrag en 1,99999999 EUR te weinig. De boekingen bleven in elke proef
gelijk. `gemeld` toont `1E+1` als 10,00 en 1234.5 als 1.234,50. `_vergelijk` en `_nieuw` geven 0.00000001 voluit door.

`test_kostenverschil_volgt_de_koppelingen_die_na_de_import_gelden` bewaakt nu ook een verschil van 1E-8.
`test_bronimport.py` slaagt. De volledige testreeks en een browserproef zijn in deze stap niet gedraaid.

### Open

- Noemt een export zelf een bedrag kleiner dan 0,000001, dan geeft Normalisatie het nog als `1E-8` door. De melding klopt dan,
  maar de bedragen van de bronregel zelf niet. Dit is uit de code afgeleid, niet beproefd. Herstel raakt de bewaarde
  bronregels en valt buiten deze bug.
- Een bedrag met meer dan 28 cijfers in totaal past niet in de gewone rekenprecisie. Dat was al zo.
