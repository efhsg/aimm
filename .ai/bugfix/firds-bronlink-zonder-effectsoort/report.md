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

## Reparatie

**Besluit buiten het rapport:** de link toont nu alle aandelen en certificaten van de onderneming op alle
handelsplaatsen, niet alleen de eigen en eerdere ISIN's op deze beurs. Alleen het veld toevoegen haalt acceptatie 1 niet.

**Oorzaak.** De link stelde een eigen, smallere vraag dan AIMM zelf. [esef.py](../../../backend/aimm/ophalen/esef.py)
vraagt elk aandeel en certificaat bij de LEI op. De link filterde op de ISIN's die na de selectie overbleven en
meestal op één beurs. Wat AIMM uitsloot, stond dus nooit in het antwoord. In het opgeslagen antwoord van Shell staat
geen enkel certificaat op XAMS.

**Herstel.** Alleen `Beginbron` in [koersgrafiek.tsx](../../../frontend/app/koersgrafiek.tsx) is gewijzigd:

- De link stelt dezelfde vraag als Ophalen. Een koppeling binnen FIRDS (`{!join from=lei to=lei}`) vindt de LEI bij het
  ISIN, dus Normalisatie en de opgeslagen gegevens blijven gelijk. De keuze tussen één beurs en alle beurzen vervalt.
- `gnr_cfi_code` staat in de link en in de regel erboven, met de betekenis van ES, EP en ED.
- Het antwoord is op ISIN en beurs gesorteerd, met dezelfde bovengrens van 5000 regels als Ophalen.

**Bewijs van 27 december 2026.**

- `Beginbron` is vóór en na de wijziging gerenderd met de opgeslagen gegevens van alle noteringen in de app. De tekst
  boven de veldenregel is overal gelijk. De links uit die weergave zijn daarna bij ESMA geopend:

| Notering | Oude link, regels | Nieuwe link, regels |
|---|---|---|
| Shell Amsterdam | 0 | 40: 26 gewoon (ES), 14 certificaat (ED) |
| Ahold Delhaize | 1, zonder code | 36: 32 ES, 4 ED |
| TotalEnergies | 0 | 40: 31 ES, 9 ED |
| Alphabet | 34, zonder code | 61: 55 ES, 2 EP, 4 ED |
| Sligro, Netflix, Disney, Bank of America, Micron | 1 tot 18, zonder code | 15 tot 22, elke regel met code |

- De koppeling gaf dezelfde regels als de vraag op LEI bij Ahold Delhaize, Bank of America, Alphabet, Shell, Sligro en
  TotalEnergies. Bij Atos geven het oude en het nieuwe ISIN allebei dezelfde 64 regels, met 2 certificaten.
- FIRDS bevat geen aandeel of certificaat zonder LEI, dus de koppeling mist daardoor niets.
- `scripts/check.sh` (457 tests en TypeScript) en `scripts/architectuur.sh` zijn groen.

**Routes.** `Beginbron` is de enige plek met deze link en geldt voor elke soort begin, met en zonder wissel. De andere
FIRDS-link, bij de verhandelde eenheid in [prijstabel.tsx](../../../frontend/app/prijstabel.tsx), vroeg `gnr_cfi_code` al op.

**Grenzen.**

- Berekening, koerslijn en grafiektekst zijn niet aangeraakt. Ze zijn niet opnieuw in de browser vergeleken. Atos staat
  niet in de app en is alleen bij ESMA getoetst.
- ESMA vult zijn index nog. Shell gaf 40 regels, tegen 245 in de opgeslagen levering, en de regels op XAMS ontbreken nog.
  Dat valt onder [het open punt over Shell](../shell-lange-lijn-wacht-op-firds/report.md).
- Er is geen test toegevoegd: de link raakt geen cijfer en is met één klik te controleren.
