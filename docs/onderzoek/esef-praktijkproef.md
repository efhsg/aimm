# Eerste verwerking van twintig Europese ESEF-dossiers

Praktijkproef op 19 december 2026 met `65a8010` als uitgangspunt. De selectie is dezelfde als bij de Europese ROCE-proef.

## Wat veranderde

De applicatie hield alle ontvangen bestanden vast terwijl de opslag dezelfde levering opnieuw in het geheugen las. Bij een groot dossier kostte die tweede kopie honderden MiB. De koppeling geeft de bestanden nu één voor één door. De applicatie laat de opslag elk bestand meteen vastleggen en verzamelt de verwijzingen. De definitieve levering en haar koppeling worden samen in één transactie zichtbaar. Een onderbroken aanvraag kan al opgeslagen inhoud achterlaten. Bij een volgende levering hergebruikt de opslag die inhoud op basis van de SHA-256-controlesom.

De opslag opent ZIP-bestanden vanaf 1 MiB via een [alleen-lezen geheugenvenster](https://docs.python.org/3/library/mmap.html). De bestaande opslag publiceert complete bestanden op een onveranderlijk pad per inhoud. Na verificatie van de volledige inhoud geeft de opslag de gelezen pagina’s vrij met `MADV_DONTNEED`. De ZIP-lezers hebben elk een eigen leespositie en laden alleen de onderdelen die nodig zijn. JSON en XML blijven gewone bytes. Een proef met vensters voor alle grote bestanden leverde bij tekstbestanden extra kopieën op.

De [bestaande tabelcontrole](esef-eerste-verwerking.md) blijft beschikbaar. Als een controle de volledige rapporttekst vraagt, kan het geheugengebruik alsnog oplopen. De code wijzigt geen financiële regels of keuzes tussen publicaties.

## Meetwijze

- Per onderneming drie metingen per versie in een nieuw Python-proces in de Docker-omgeving, met lege tabelcache, lege bronmap en tijdelijke leveringstabellen. Dezelfde ongewijzigde antwoorden zijn lokaal opnieuw aangeboden, met de oorspronkelijke ophaaltijden. De downloadtijd, processtart en weergave vallen buiten de meting. De bestandscache van Linux is niet gewist.
- De tijd loopt vanaf het lokaal lezen van de antwoorden via opslag, herlezing en verificatie tot en met normalisatie en analyse. De piek is de hoogste residentiële geheugengrootte van het proces inclusief de Python-werkers, gemeten met [ru_maxrss](https://docs.python.org/3/library/resource.html#resource.getrusage). Database en overige processen vallen erbuiten. De tabel toont per kolom de mediaan van drie metingen. De machine werd gedeeld.
- Per levering zijn bestandsnamen, tijdstippen en controlesommen vergeleken. Van de volledige genormaliseerde reeks en de analyse is afzonderlijk de SHA-256 van JSON met gesorteerde sleutels vergeleken. Dit omvat lege waarden, toelichtingen en bronverwijzingen. De vergelijking controleert behoud van de bestaande uitkomsten. De financiële juistheid van elk individueel bedrag is hierbij niet opnieuw beoordeeld.

## Uitkomsten

Alle twintig dossiers hadden een lagere geheugenpiek. De mediaan over de ondernemingen daalde van 442,5 naar 167,4 MiB (62%). De mediane verwerkingstijd daalde van 1,399 naar 1,330 seconde (5%). Vijftien ondernemingen waren sneller. De som van de twintig mediane tijden daalde van 49,38 naar 44,36 seconden.

| Onderneming | Pakketten | Bronnen (MiB) | Jaren | Tijd oud (s) | Tijd nieuw (s) | Piek oud (MiB) | Piek nieuw (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AB InBev | 9 | 401,9 | 6 | 4,268 | 3,184 | 924,3 | 271,5 |
| Ahold Delhaize | 5 | 348,7 | 6 | 9,315 | 10,905 | 951,0 | 621,0 |
| Air Liquide | 4 | 296,7 | 5 | 1,829 | 1,639 | 706,6 | 204,9 |
| Airbus | 5 | 46,1 | 6 | 0,620 | 0,555 | 177,3 | 121,5 |
| ASML | 5 | 204,9 | 7 | 1,474 | 1,399 | 499,7 | 157,2 |
| Danone | 4 | 67,1 | 5 | 5,773 | 4,069 | 322,0 | 267,9 |
| Vinci | 4 | 174,5 | 5 | 1,324 | 1,372 | 437,7 | 177,6 |
| Heineken | 5 | 196,1 | 6 | 1,571 | 1,288 | 482,3 | 149,8 |
| Iberdrola | 6 | 329,0 | 7 | 4,421 | 2,902 | 842,3 | 308,7 |
| Inditex | 11 | 604,2 | 7 | 3,466 | 3,087 | 1297,2 | 202,5 |
| KPN | 5 | 83,6 | 6 | 0,688 | 0,760 | 244,0 | 128,0 |
| LVMH | 4 | 31,8 | 6 | 0,455 | 0,383 | 149,4 | 111,7 |
| Novo Nordisk | 24 | 131,6 | 8 | 1,189 | 1,082 | 344,1 | 123,1 |
| L’Oréal | 5 | 140,9 | 7 | 1,068 | 0,892 | 377,5 | 137,5 |
| Philips | 6 | 103,9 | 8 | 1,012 | 1,287 | 313,8 | 184,5 |
| Sanofi | 6 | 124,3 | 8 | 1,179 | 1,238 | 359,8 | 156,6 |
| Shell | 10 | 501,2 | 7 | 3,365 | 3,176 | 1107,4 | 213,8 |
| Schneider Electric | 6 | 183,7 | 7 | 1,273 | 1,063 | 447,3 | 129,2 |
| TotalEnergies | 8 | 396,8 | 6 | 4,158 | 3,373 | 950,4 | 365,0 |
| Wolters Kluwer | 6 | 107,1 | 6 | 0,928 | 0,706 | 296,5 | 120,9 |

Bij vier van de vijf langzamere dossiers draaide het verschil in een aparte herhaling van drie metingen om (KPN, Philips, Sanofi en Vinci). Bij Ahold bleef de nieuwe versie in de herhaling trager (13,33 tegenover 12,11 seconden). In een aanvullende proef waarin beide versies elkaar afwisselden binnen dezelfde container was de mediaan over vier metingen per versie 12,32 seconden nieuw tegenover 12,82 seconden oud. De spreiding is te groot om voor Ahold een vaste tijdwinst te concluderen. Ahold en Danone vroegen extra tabelbewijs uit respectievelijk vijf en vier pakketten.

## Behoud van de gegevens

De 138 pakketten en hun feitenbestanden zijn gecontroleerd tegen het register. Ook tussentijdse publicaties tellen mee bij het aantal pakketten. Bij Inditex en Novo Nordisk zijn elk twee ontbrekende publicaties voor de proef opnieuw opgehaald. De netwerkafhandeling is ongewijzigd.

Alle 120 metingen gaven per onderneming gelijke brongegevens, jaarcijfers en analyses over samen 129 jaren. Ook de 38 aanvullende metingen kwamen inhoudelijk overeen. Dezelfde opslagcode gaf voor de SEC-dossiers van Apple en Alphabet dezelfde genormaliseerde reeksen en analyses als voorheen. Een afzonderlijke proef met ASML doorliep de aanvraag inclusief de koppeling aan het aandeel en de opgeslagen uitkomst. Eén gewijzigde byte in een tijdelijke kopie van het grootste archief werd bij het inlezen gedetecteerd.

De eerste lokale API-aanvraag van Ahold met de nieuwe versie kostte 7,16 seconden. Bij de tweede aanvraag was de opgeslagen analyse in 0,048 seconde beschikbaar. Beide antwoorden hadden dezelfde analyse als de uitgangsversie.
