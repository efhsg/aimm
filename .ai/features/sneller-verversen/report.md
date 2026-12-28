# Sneller verversen

## Resultaat

Na **Opnieuw ophalen** staat bij het resultaat of er een nieuw of gewijzigd jaarverslag is, of waarom dat niet vaststaat. Zijn alle verslagen,
cijferberichten en rekenregels gelijk, dan neemt AIMM de uitkomst over. Bij Shell duurt de verwerking na de laatste bronopvraag dan ongeveer
3 seconden in plaats van 25. Bestanden uit het ESEF-register komen met hoogstens drie tegelijk binnen.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Wat over te nemen is, en wat altijd nieuw is | [overname.py](../../../backend/aimm/normalisatie/overname.py) |
| Of er een nieuw of gewijzigd jaarverslag is | [verslagnieuws.py](../../../backend/aimm/normalisatie/verslagnieuws.py) |
| Eerdere uitkomsten aanreiken en de zin bewaren | `werk_bij` en `verzamel` in [app.py](../../../backend/aimm/app.py) |
| Hoogstens drie verzoeken tegelijk | [esef.py](../../../backend/aimm/ophalen/esef.py) |

- **Het bewijs is één SHA-256 over alle invoer.** Elk verslag en cijferbericht telt met zijn eigen SHA-256. Van bestanden die ook zonder nieuwe
  cijfers wijzigen, tellen alleen de gegevens die de regels gebruiken: de identiteit, de opgaven in het register, de SEC-kandidaten en de
  indieningen die op vorm of nummer meetellen. Zo houdt een extra formulier 4 of een 6-K zonder XBRL de overname niet tegen.
- **Bij elk verschil volgt volledige verwerking**, ook bij een onleesbaar bestand of een publicatiedatum van na de ophaaldag.
- **Altijd nieuw** zijn het aantal aandelen uit EODHD, de ophaaldatums en de zoekdatum bij de SEC.
- **De rekenregels** zijn gelijk bij hetzelfde versienummer (`PUBLICATIEKEUZE`), zoals bij elke opgeslagen uitkomst. Dat nummer gaat naar 157. AIMM
  rekent daardoor na de eerste start alle leveringen eenmalig op de achtergrond opnieuw uit. Daarna kan een verversing overnemen.
- **Nog twee zinnen.** Noemt de bron een nieuw verslag zonder de cijfers te leveren, of kan AIMM het niet verwerken, dan zegt het scherm dat.
  “Verwerkt” zou daar onjuist zijn.
- In Opslag is de vormcontrole van een SHA-256 sneller gemaakt. Zij las elk teken apart, tienduizenden keren per verversing.

## Bewijs

Gedeelde broncache, 28 december 2026. “Volledig” is volledige verwerking van dezelfde levering.

**Overname tegenover volledig.** De eerdere levering had dezelfde verslagen met oudere datums en, waar de cache die heeft, de oudere
identificatie. Jaarcijfers en analyse zijn exact gelijk, met alle zoek- en ophaaldatums.

| Onderneming | Overgenomen | Vernieuwd |
|---|---|---|
| Shell | Alle 7 boekjaren en de rest van de uitkomst | Ophaal- en zoekdatums, aantal aandelen 5.602.185.325 → 5.600.424.448 |
| TotalEnergies | Alle 6 boekjaren en de rest | Ophaal- en zoekdatums |
| Ahold Delhaize | Alle 6 boekjaren en de rest | Ophaal- en zoekdatums |
| Bank of America | Alle 19 boekjaren en de rest | Ophaaldatums |
| Alphabet | Alle 13 boekjaren en de rest | Ophaal- en zoekdatums |

Dezelfde proef op alle 32 ondernemingen in de cache gaf nergens een verschil. Bij 30 nam AIMM over. Tryg heeft geen jaarcijfers. Bij Micron lag een
publicatie door de verschoven proefdatum na de ophaaldag; daar volgde terecht volledige verwerking. Volledige verwerking geeft bij alle 42
leveringen dezelfde jaarcijfers en analyse als de code vóór deze stap.

**Shell in de testomgeving**, met de hele route van opvraag tot opgeslagen uitkomst en de bronantwoorden nagespeeld uit de cache:

| Verversing | Na de laatste bronopvraag |
|---|---|
| Nieuwe identificatie | 3,4 en 3,7 s |
| Ook register en SEC-lijsten opnieuw, met één extra 6-K zonder XBRL | 2,8 tot 3,4 s |
| Dezelfde levering volledig verwerkt | 24,7 en 25,5 s |

Met een browser ernaast, of met tien of meer proefleveringen die een testomgeving niet opruimt, was het 3,9 tot 4,3 s.

**Varianten**, telkens gelijk aan volledige verwerking:

| Verschil met de eerdere levering | Verwerking | Zin |
|---|---|---|
| Walmart zonder nieuwste 10-Q | Volledig; periode sinds het jaarverslag loopt nu tot 31 oktober in plaats van 31 juli 2026 | Geen nieuw of gewijzigd jaarverslag. |
| Shell zonder jaarverslag 2025 | Volledig; 2025 verschijnt | Nieuw of gewijzigd jaarverslag verwerkt. |
| Apple zonder 10-K over 2026 | Volledig; 2026 verschijnt | Nieuw of gewijzigd jaarverslag verwerkt. |
| Shell, jaarverslag 2025 onbereikbaar | Volledig | AIMM kan niet vaststellen … jaarverslag 2025 (GB). |

**Tegelijk ophalen.** Een nagebootst register met dubbele indieningen en onbereikbare bestanden levert bij twee gelijktijdige ophaalbeurten elk
precies de verwachte bestanden, met hoogstens drie open verzoeken.

**Scherm.** Onder “Opnieuw opgehaald: uitkomsten ongewijzigd” staat “Geen nieuw of gewijzigd jaarverslag.”, met de nieuwe ophaaldatum.
**Prijs** rekent daarna met het nieuwe aantal: 38,36 GBP × 5.600.424.448 aandelen is 214.832 miljoen GBP.

Twee nieuwe tests bewaken wat ongemerkt fout kan gaan: een verouderde uitkomst overnemen, en bestanden missen bij tegelijk ophalen.

## Wat onzeker blijft

- **Geen proef met het echte ESEF-register.** Het was op 28 december onbereikbaar. Een echte verversing van Shell stopte daarom met die reden, met
  de oude cijfers in beeld. De tijdwinst bij een eerste Europees aandeel is dus niet gemeten.
- **Bij jaarcijfers uit ESEF gaat de zin over het ESEF-register.** Een nieuwer jaarverslag dat alleen bij de SEC staat, noemt zij niet.
- **De grens van drie geldt per proces.** De beheeropdracht op de host telt apart van de app.
