# De FIRDS-bronlink bij een ISIN-wissel toont de effectsoort niet

## Symptoom en bronproef

Sinds [07k](../../features/.archive/07k-koers-over-een-isin-wissel/spec.md) beslist AIMM met ESMA FIRDS welke eerdere ISIN's
bij een wissel horen. Onder **Bekijk bedragen** op de kaart “Volgde de koers de winst?” staat de link naar die
opvraag, met de velden `isin`, `mic`, `gnr_full_name`, `mrkt_trdng_start_date` en `mrkt_trdng_trmination_date`.

AIMM telt alleen effecten van dezelfde soort mee, op het veld `gnr_cfi_code`
([koersreeks.py](../../../backend/aimm/normalisatie/koersreeks.py)). Dat veld staat niet in de link. De opgeslagen
levering van Shell bevat rond 31 januari 2022 ook 17 regels van twee Amerikaanse certificaten. AIMM sluit ze terecht
uit, maar de belegger ziet in het antwoord niet waarom. De reviewer van AIMM #232 meldde dit als R4-F1.

Geen getal of koerslijn verandert hierdoor. Het gaat alleen om de herleidbaarheid van de selectie.

## Gewenst gedrag

De link vraagt ook `gnr_cfi_code` op en de regel erboven noemt dat veld. De belegger kan dan in het antwoord zien
welke regels een gewoon aandeel zijn en welke een certificaat.

## Acceptatie

1. Open **Prijs** bij Shell Amsterdam en daarna **Bekijk bedragen**. De link naar ESMA FIRDS bevat `gnr_cfi_code`.
   In het antwoord hebben de Amerikaanse certificaten een andere code dan de gewone aandelen.
2. De koerslijn, de tekst onder de grafiek en elk getal bij Shell, Atos en Ahold Delhaize zijn gelijk gebleven.
