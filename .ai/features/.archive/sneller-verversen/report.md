# Sneller verversen

## Resultaat

Na **Opnieuw ophalen** staat bij het resultaat of er een nieuw of gewijzigd jaarverslag is, of waarom dat niet vaststaat. Zijn alle verslagen,
cijferberichten en rekenregels gelijk, dan neemt AIMM de uitkomst over. Bij Shell duurt de verwerking na de laatste bronopvraag dan ongeveer
3 seconden in plaats van 25. Bij een Europese onderneming telt ook wat alleen bij de SEC staat, zoals een
20-F/A. Bestanden uit het ESEF-register komen met hoogstens drie tegelijk binnen, over de app, de beheeropdracht en de testomgevingen samen.

## Waar elke beslissing staat

| Beslissing | Plek |
|---|---|
| Wat over te nemen is, en wat altijd nieuw is | [overname.py](../../../../backend/aimm/normalisatie/overname.py) |
| Of er een nieuw of gewijzigd jaarverslag is | [verslagnieuws.py](../../../../backend/aimm/normalisatie/verslagnieuws.py) |
| Eerdere uitkomsten aanreiken en de zin bewaren | `werk_bij` en `verzamel` in [app.py](../../../../backend/aimm/app.py) |
| Hoogstens drie verzoeken tegelijk | [esef.py](../../../../backend/aimm/ophalen/esef.py) |
| Waarop alle ophaalprocessen samen hun beurt vinden | `verzoeksloten` in [opslag.py](../../../../backend/aimm/opslag.py) |

- **Het bewijs is één SHA-256 over alle invoer.** Elk verslag en cijferbericht telt met zijn eigen SHA-256. Van bestanden die ook zonder nieuwe
  cijfers wijzigen, tellen alleen de gegevens die de regels gebruiken: de identiteit, de opgaven in het register, de SEC-kandidaten en de
  indieningen die op vorm of nummer meetellen. Zo houdt een extra formulier 4 of een 6-K zonder XBRL de overname niet tegen.
- **Bij elk verschil volgt volledige verwerking**, ook bij een onleesbaar bestand of een publicatiedatum van na de ophaaldag.
- **Altijd nieuw** zijn het aantal aandelen uit EODHD, de ophaaldatums en de zoekdatum bij de SEC.
- **De rekenregels** zijn gelijk bij hetzelfde versienummer (`PUBLICATIEKEUZE`), zoals bij elke opgeslagen uitkomst. Dat nummer gaat naar 159. AIMM
  rekent daardoor na de eerste start alle leveringen eenmalig op de achtergrond opnieuw uit. Daarna kan een verversing overnemen.
- **Nog twee zinnen.** Noemt de bron een nieuw verslag zonder de cijfers te leveren, of kan AIMM het niet verwerken, dan zegt het scherm dat.
  “Verwerkt” zou daar onjuist zijn.
- In Opslag is de vormcontrole van een SHA-256 sneller gemaakt. Zij las elk teken apart, tienduizenden keren per verversing.

## Herstel: drie aannames die niet klopten

| Aanname | Waar zij besliste |
|---|---|
| Eén bron noemt alle jaarverslagen van een onderneming: de bron van de jaarcijfers | `verslagnieuws.stukken` koos tussen het ESEF-register en de SEC. Daardoor woog ook `bericht` een nieuw 20-F, een aanvulling of een mislukte zoekopdracht bij de SEC niet mee |
| De bronnen die nu gevonden zijn, zijn alle bronnen | `verslagnieuws.bericht` doorliep alleen de bronnen van de nieuwe levering. Verdween een bewezen SEC-lijst, bijvoorbeeld door een andere naam bij de SEC, dan telde zij niet meer mee. Bij elke volgende verversing gold hetzelfde, want de vorige levering miste de lijst dan ook. Opruimen mocht de laatste levering die haar noemde verwijderen |
| Alle ophaalbeurten draaien in één proces | De semafoor in `esef.py`. Zij gold voor het register zelf en voor elk bestand, maar niet voor de beheeropdracht op de host en de testomgevingen naast de app |

**Jaarverslagen.** AIMM vergelijkt nu bron voor bron: het ESEF-register en elke SEC-lijst waarmee zij de onderneming zocht. De jaarcijfers
blijven uit ESEF komen. Een SEC-lijst telt als bewijs bij een bevestigd SEC-nummer, of als haar jaarverslagen op ESEF aansluiten. Staat er een nieuw
verslag onder alleen dezelfde naam, mislukte de zoekopdracht of had de vorige levering die lijst niet, dan zegt AIMM dat zij het niet kan vaststellen.

**Verdwenen bron.** Noemde een eerdere levering een bewezen bron die nu ontbreekt, en is er geen ander nieuw jaarverslag bewezen, dan zegt AIMM dat
zij het niet kan vaststellen en waarom. `vervallen_bronnen` in [Normalisatie](../../../../backend/aimm/normalisatie/__init__.py) kijkt daarvoor naar alle
eerdere leveringen. [Opruimen](../../../../backend/aimm/opruimen.py) bewaart de laatste die de bron noemt. De naamherkenning is niet verruimd.

**Grens van drie.** Elk registerverzoek wacht op een van drie sloten op de gedeelde broncache. Een slot vervalt vanzelf met zijn proces en vraagt
alleen leesrecht. Daarom werkt het ook in een testomgeving en hoeft niemand iets in te richten. Wie klaar is, laat eerst een ander proces voorgaan.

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
| Ook register en SEC-lijsten opnieuw, ongewijzigd | 3,3 s |
| Dezelfde met één extra 6-K zonder XBRL | 3,0 s |
| Dezelfde levering volledig verwerkt | 24,8 s |

Een eerdere meting met een browser ernaast, of met tien of meer proefleveringen, gaf 3,9 tot 4,3 s. Met zeven zware rekenprocessen ernaast liep het op
tot 5,1 s.

**Varianten**, telkens gelijk aan volledige verwerking:

| Verschil met de eerdere levering | Verwerking | Zin |
|---|---|---|
| Walmart zonder nieuwste 10-Q | Volledig; periode sinds het jaarverslag loopt nu tot 31 oktober in plaats van 31 juli 2026 | Geen nieuw of gewijzigd jaarverslag. |
| Shell zonder jaarverslag 2025 | Volledig; 2025 verschijnt | Nieuw of gewijzigd jaarverslag verwerkt. |
| Apple zonder 10-K over 2026 | Volledig; 2026 verschijnt | Nieuw of gewijzigd jaarverslag verwerkt. |
| Shell, eerdere SEC-lijst zonder de twee 20-F/A van 2 juli 2025 | Volledig | Nieuw of gewijzigd jaarverslag verwerkt. |
| TotalEnergies met een extra 20-F/A | Volledig | Nieuw of gewijzigd jaarverslag verwerkt. |
| Shell met een extra 6-K | Overgenomen | Geen nieuw of gewijzigd jaarverslag. |
| Shell met een 20-F over 2026 vóór het ESEF-verslag | Volledig | Er is een nieuw … jaarverslag, maar de bron levert de cijfers ervan nog niet. |
| Shell, onderneming bij de SEC niet bewezen, nieuwe 20-F/A | Volledig | AIMM kan niet vaststellen … onder dezelfde naam … |
| Shell onder een andere naam bij de SEC, met de twee nieuwe 20-F/A (R2-F1) | Volledig | AIMM kan niet vaststellen … AIMM vindt een eerder gebruikte bron met jaarverslagen van deze onderneming niet terug, bijvoorbeeld door een naamswijziging bij de SEC. |
| Dezelfde Shell-levering, nog een keer ververst | Volledig | Dezelfde melding |
| Shell, zoekopdracht bij de SEC mislukt | Volledig | AIMM kan niet vaststellen … |
| Sligro, alleen in het ESEF-register | Overgenomen | Geen nieuw of gewijzigd jaarverslag. |
| Shell, jaarverslag 2025 onbereikbaar | Volledig | AIMM kan niet vaststellen … jaarverslag 2025 (GB). |

De Shell-proef met de twee 20-F/A-indieningen gaf in de testomgeving, over de hele route van opvraag tot opgeslagen zin, dezelfde uitkomst.

**Tegelijk ophalen**, tegen een nagebootst register:

| Proef | Meeste open verzoeken samen |
|---|---|
| Twee processen met elk twee ophaalbeurten, code van vóór dit herstel | 6 |
| Dezelfde proef met dit herstel | 3 |
| De testomgeving in haar container, met alleen leesrecht, naast een proces op de host | 3, met elk 125 verzoeken in de gedeelde 9 seconden |

Elke beurt kreeg precies de verwachte bestanden.

**Scherm.** Onder “Opnieuw opgehaald: uitkomsten ongewijzigd” staat “Geen nieuw of gewijzigd jaarverslag.”, met de nieuwe ophaaldatum.
**Prijs** rekent daarna met het nieuwe aantal: 38,36 GBP × 5.600.424.448 aandelen is 214.832 miljoen GBP.

Drie nieuwe tests bewaken wat ongemerkt fout kan gaan: een verouderde uitkomst overnemen, een aanvulling missen die alleen bij de SEC staat, en bij
twee processen bestanden missen of het register te zwaar belasten.

## Wat onzeker blijft

- **Een verdwenen SEC-bron blijft gemeld** tot AIMM haar terugvindt, ook als de onderneming haar notering bij de SEC beëindigde. AIMM kan die twee
  gevallen niet onderscheiden. De melding noemt daarom geen vaste oorzaak.
- **Geen proef met het echte ESEF-register.** Het was op 28 december onbereikbaar. Een echte verversing van Shell stopte daarom met die reden, met
  de oude cijfers in beeld. De tijdwinst bij een eerste Europees aandeel is dus niet gemeten.
- **De eerste verversing na deze stap kan open blijven.** Heeft de vorige levering nog geen SEC-lijst en staat de onderneming wel bij de SEC, dan valt
  er niets te vergelijken. AIMM zegt dat. De verversing daarna vergelijkt wel.
- **De grens geldt voor code met dit herstel.** Een omgeving met oudere code telt niet mee tot zij is bijgewerkt.
