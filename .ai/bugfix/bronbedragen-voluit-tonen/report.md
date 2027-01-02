# Bronbedragen voluit tonen in de transactiedetails

## Symptoom

[AIMM #390 R1-F1](../.archive/kostenverschil-precies-weergeven/report.md)
opnieuw beproefd op `d56304af`. Met `regel` en `importeer` uit
`backend/tests/test_bronimport.py` geeft een fictieve DEGIRO-koop van 5
aandelen Shell op 6 januari 2026 tegen 31 EUR met kostenveld
`-0,00000001` de kosten door als `1E-8`. De schermfunctie `geldTekst` geeft
daarvoor ‘1E8,00 EUR’. De waarschuwing bij het aandeel toont het bedrag wel goed.

## Oorzaak

[Rapportage](../../../frontend/app/bezit.tsx) behandelt een bedrag al vóór
de opmaak als een getal met vaste komma. [naarVeld](../../../frontend/app/waardering/model.ts)
ziet het minteken in de exponent aan voor een voorteken. Ook een decimaal
bedrag met exponent komt daardoor verkeerd in de details.

## Gewenst gedrag

In de transactiedetails van DEGIRO en ING lees ik elk geldbedrag in de
gewone Nederlandse geldnotatie met de juiste waarde, het juiste teken,
minstens twee decimalen en de oorspronkelijke valuta. Behoud alle
betekenisvolle decimalen, ook als het bedrag in exponentnotatie binnenkomt.
Dit geldt ook bij eerder ingelezen gegevens. Laat brongegevens, koppelingen
en importbeslissingen ongemoeid.

## Acceptatie

1. Bij de Shell-koop zie ik in de details 0,00000001 EUR kosten, ook bij
   herimport. Het bedrag sluit aan op de kostenmelding.
2. Controleer dezelfde weergave met `-1.23E-8`, `1E+3` en `1234.5` in EUR.
   Ik lees respectievelijk −0,0000000123 EUR, 1.000,00 EUR en 1.234,50 EUR.
