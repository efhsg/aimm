# 07l · Winst vóór ESEF · verslag

## Resultaat

Op **Prijs → Volgde de koers de winst?** telt de jaarwinst uit een IFRS/XBRL-jaarverslag bij de SEC mee vanaf de eigen indieningsdag.
Shell Amsterdam gaat bij 5 jaar van −2,78 naar 3,00 USD: "van verlies naar winst", zonder percentage. Koers / winst gaat van niet zinvol naar 16,3.
Het kwaliteitsoordeel verandert niet.

## Hoe het werkt

- `normalisatie/voor_esef.py` beslist welk SEC-jaarverslag telt. Het moet IFRS-winst per aandeel melden. Elke gedeelde winst moet gelijk zijn
  aan die in het eerste ESEF-verslag. Elk ouder verslag sluit daarna aan op het volgende.
- Een SEC-jaar vervangt nooit een ESEF-jaar. `sec_kandidaat.py` deelt de zoekstap met de tussentijdse winst.
- Per indiening staat vast wat zij meldt, of waarom zij niets meldt: ontbrekend, zonder XBRL of US GAAP. `weeg` beslist over al dat bewijs samen.
  Ontbreekt een bestand, dan vult `sec_bewijs` het bewijs aan uit een eerdere levering. Het oordeel volgt daarna opnieuw uit het ESEF-verslag van nu.
- Sluit één versie van een boekjaar aan, dan gaan ook de andere versies naar de bestaande versiecontrole (`historie`). Die beslist over een correctie.
- De centrale bronlevering vraagt eerst het nieuwste oudere verslag op, en de rest alleen als dat verslag IFRS-winst meldt. Zij gaat niet verder
  terug dan het laatste verslag dat op de eerste koersdag was ingediend.

## Herstel na review (R4)

**De bevinding klopt en is via de normale route bereikbaar.** Een levering met een SEC-storing wordt de gekozen levering: `gegevensbasis` weegt ontbrekende
ESEF-pakketten en de ophaaltijd, niet de SEC. Dat hoort zo, want de storing raakt de jaarcijfers niet. De fout zat in het aanvullen daarna.

**Aanname die niet klopte:** een andere levering is pas bewijs als zij in haar eentje de onderneming bewijst en het verslag heeft gelezen.
Dat een verslag is ingediend, wat het meldt en van welke onderneming het is, kan uit verschillende leveringen komen. Zij besliste in `sec_bewijs`:

| Plaats | Gevolg | Herstel |
|---|---|---|
| Voorwaarde dat de andere levering de onderneming zelf bewijst | De levering met de nieuwe indieningsdag viel af | Vervallen. `weeg` toetst het samengevoegde bewijs aan het ESEF-verslag van nu |
| Voorwaarde dat het verslag daar is gelezen | Een indiening die alleen in de lijst stond, viel af | Per indiening telt de nieuwste levering die haar las, en anders de nieuwste die haar noemt |

`prijsreeks` en `opruimen` gebruiken allebei deze functie. Hergebruik en bewaren volgen dus vanzelf dezelfde regel; aan `opruimen.py` en `gegevensbasis` is niets gewijzigd.

**Proef** met Shells bestanden in een aparte database, langs `werk_bij`, `prijsreeks`, opslag, heropenen en `ruim_op`. Koersen vanaf 2 januari 2023.
De eerste levering bewijst de koppeling, zonder het 20-F over 2022 in de lijst. De tweede noemt dat verslag (9 maart 2023), zonder koppelverslag.
De derde is de echte storingslevering van Shell, waarin de zoekopdracht bij de SEC mislukte.

| Stap | Gekozen | Vóór dit herstel, 9 tot en met 13 maart 2023 | Nu |
|---|---|---|---|
| Na de tweede | tweede | open | open |
| Na de storing | derde | winst over 2021, koers / winst 11,5 tot 11,9 | open |
| Na opruimen | derde | winst over 2021 | open |

Op 8 maart geldt 11,9 en vanaf 14 maart 5,3, in alle gevallen. Elke uitkomst is gelijk heropend. Shell met de volledige koershistorie is ongewijzigd:
5 jaar −2,78 → 3,00 USD, 1 jaar 2,53 → 3,00, 3 jaar 5,71 → 3,00, koerslijn vanaf 20 juli 2005.

Bewijsgrens: in deze proef bleven beide eerdere leveringen ook vóór het herstel bewaard, omdat zij oudere SEC-jaren noemen. Dat opruimen precies bewaart wat
het gezamenlijke bewijs nodig heeft, volgt uit de regressietest in `test_prijs.py`: met alleen de leveringen uit `sec_bewijs` is de uitkomst gelijk.
Die test faalt op de vorige versie en dekt ook een onleesbaar koppelverslag en een koppeling die ESEF nu tegenspreekt.

## Herstel na review (R3)

**Aanname die niet klopte:** een SEC-verslag uit een ESEF-jaar kan geen ontbrekend bewijs zijn, omdat ESEF dat jaar al levert.
Datzelfde verslag bewijst sinds R2 ook van welke onderneming de indieningsdagen zijn. Zij besliste op drie plaatsen:

| Plaats | Gevolg | Herstel |
|---|---|---|
| `sec_bewijs`, begin | Zonder ontbrekend ouder jaar werd er nooit aangevuld | Ook aanvullen als de koppeling in de actuele levering niet te bewijzen is |
| `sec_bewijs`, wat al bekend is | Een onleesbaar koppelverslag gold als gelezen | Alleen een verslag waarvan de inhoud of de reden van afwijzing vaststaat, geldt als gelezen |
| `voor_esef`, wegen van oudere jaren | Een aangevuld verslag uit een ESEF-jaar kon als ouder jaar meewegen | Alleen verslagen van vóór ESEF wegen daar mee |

Het eerdere oordeel komt niet terug. Alleen het bewijs wordt aangevuld en opnieuw vergeleken met het ESEF-verslag van nu.

**Proef** met Shells echte gegevens in aparte databases, die daarna zijn verwijderd. Koersen vanaf 2 januari 2023. In de eerdere levering staat de koppeling vast
en is het 20-F over 2022 uit de indieningenlijst gehaald. De latere levering noemt dat verslag wel (ingediend 9 maart 2023), maar het koppelverslag is weg of onleesbaar.

| Geval | Uitkomst |
|---|---|
| Koppelverslag ontbreekt, en koppelverslag onleesbaar | De nieuwe levering bewijst de koppeling zelf niet; het verslag komt uit de eerdere. Tot en met 8 maart 2023 telt 2021 (koers / winst 11,9). Van 9 tot en met 13 maart open. Vanaf 14 maart telt 2022 uit ESEF (5,3). Heropend gelijk |
| Gewone koershistorie met de eerdere SEC-storing | Ongewijzigd: 5 jaar −2,78 → 3,00 USD, 1 jaar 2,53 → 3,00, 3 jaar 5,71 → 3,00, koerslijn vanaf 20 juli 2005. Heropend gelijk |

In Shells bestanden is het 20-F over 2025 het koppelverslag; de proef uit de bevinding gebruikt dat over 2021. De regressietest in `test_prijs.py` dekt 2021,
ontbrekend en onleesbaar, en ook dat een koppeling die ESEF nu tegenspreekt niet meer telt.

## Herstel na review (R2)

**F1, aanname die niet klopte:** de onderneming staat pas vast als een SEC-verslag van vóór ESEF telt. Daardoor bepaalde de begrensde opvraag ook
of de bekende indieningsdagen meetelden. Dat gold in `voor_esef` bij elke uitkomst zonder tellend ouder verslag. Nu volstaat ook een SEC-jaarverslag
waarvan elk gedeeld winstbedrag gelijk is aan het ESEF-verslag over hetzelfde boekjaar. Is geen ouder jaar nodig, dan vraagt de opvraag alleen het SEC-verslag
over het laatste ESEF-boekjaar. Wijkt de winst af, dan staat de onderneming niet vast en telt alleen de dag uit ESEF.

**F2, aanname die niet klopte:** `sec_bewijs` geeft twee waarden. Alleen `opruimen.py` rekende daar nog op; `prijsreeks` was al aangepast.

| Proef met Shells echte gegevens | Uitkomst |
|---|---|
| Koersen vanaf 2 januari 2023, gewone verversing zonder eerdere leveringen | Tot en met 8 maart 2023 telt 2021 (koers / winst 11,9). Van 9 tot en met 13 maart open. Vanaf 14 maart telt 2022 uit ESEF (5,3). Heropend gelijk |
| Opgevraagd bij de SEC in die proef | Alleen de indieningenlijst. Het 20-F over 2025 en één tussentijds bericht kwamen uit de cache; geen ouder verslag |
| Levering met de originele 20-F, daarna een levering zonder; opruimen op een kopie van Shells bestanden | Opruimen slaagt en bewaart beide. De 20-F blijft leesbaar. Na heropenen 5 jaar −2,78 → 3,00 USD, 1 en 3 jaar ongewijzigd, koerslijn vanaf 20 juli 2005 |

De namenlijst van de SEC kwam in de eerste proef uit de cache, omdat www.sec.gov zonder contactadres weigert. Een regressietest dekt de begrensde opvraag met
een passende en een afwijkende winst; de bestaande opruimtest dekt nu ook een ontbrekend SEC-bestand.

## Herstel na review (R1)

**Aanname die niet klopte:** een oordeel over een SEC-verslag is los te bewaren en later samen te voegen. Zij besliste op vier plaatsen:

| Plaats | Gevolg | Herstel |
|---|---|---|
| `voor_esef`, geen enkel verslag aanvaard | De afwijzing verdween (F1) | Bewijs en reden blijven altijd per indiening staan |
| `sec_bewijs` en `prijsreeks` | Een eerder oordeel kwam terug naast een nieuw ESEF-verslag (F1) | Alleen bewijs wordt aangevuld en daarna opnieuw gewogen |
| `voor_esef`, versies van één boekjaar | Een correctie met een andere winst viel weg vóór de versiecontrole (F2) | Alle versies van een aangesloten jaar gaan mee |
| `wissel` | Zou door de vorige regel een strijdige winstcorrectie als bewijs over de aandelenruil lezen | Alleen de versie die zelf aansluit, telt daar, zoals in 07k |

F3: Opslag geeft de eerste koersdag van alle noteringen van de onderneming. Is de koers van dit aandeel nog niet bekend, dan haalt de applicatie die
eerst op; Prijs gebruikt daarna hetzelfde bestand. Is een begin onbekend, of loopt de opvraag via de beheeropdracht voor de gedeelde cache, dan geldt geen grens.

**Proef** op Shells oorspronkelijke bestanden, via Opslag in aparte databases die daarna zijn verwijderd. Levering 1 bevat de originele 20-F over 2020.
Levering 2 is de latere verversing. Elke uitkomst is berekend, bewaard en gelijk heropend.

| Geval | 2020 | Koerslijn vanaf | 1 en 3 jaar |
|---|---|---|---|
| Zuivere bronstoring (SEC gaf 403) | −2,78 → 3,00 USD, "niet zinvol" → 16,3 | 20 juli 2005 | 2,53 → 3,00 en 5,71 → 3,00 |
| ESEF-winst over 2020 gewijzigd naar −20.534 mln, oudere bestanden ontbreken | Open: "meldt een andere winst dan het verslag over 2021" | 31 januari 2022 | gelijk |
| 20-F/A met −2,65, ESEF meldt −2,77, daarna storing | Open: "Twee versies … melden −2,78 USD en −2,65 USD" | 20 juli 2005 | gelijk |

In het tweede geval begint de koerslijn later, omdat hetzelfde verslag ook de aandelenruil moest bewijzen. Dat is de bestaande regel van 07k.

Begrenzing, door de echte opvraag met Shells indieningenlijst van de SEC:

| Koersen vanaf | Oudere jaarverslagen |
|---|---|
| 1986 | 2017 tot en met 2020 |
| 3 juni 2019 | 2018, 2019 en 2020; 2020 kwam uit de cache. De lijst met oudere indieningen is niet opgevraagd |
| 2 januari 2023 | geen; zie R2 voor de indieningsdagen |

De regressietests in `test_prijs.py` dekken de keten, het onleesbare jaar, de begrensde opvraag en beide conflicten na verversen.

## Eerder hersteld

| Aanname die niet klopte | Waar zij besliste | Herstel |
|---|---|---|
| Elke bron die Normalisatie noemt, kent Ophalen | `haal_aanvulling` kende `SEC-lijsten` niet. De zoekfout ving dit stil op, dus ondernemingen met vervolglijsten (Shell, ING, Santander) kregen nooit oudere jaren | Bron aangesloten |
| Eén onleesbaar SEC-bestand zegt iets over alle jaren | `voor_esef` opende dan ook het bewezen 2020 | Alleen dat jaar blijft open, met reden |
| Winst per aandeel staat in één valuta | TotalEnergies meldt USD en omgerekend EUR | De valuta van de winst in de jaarrekening wijst het bedrag aan |

## Hoe de verversing is getoetst

Deze proef en de dekking hieronder komen uit de vorige versie. Het lezen van de bestanden en de aansluiting op ESEF zijn sindsdien niet gewijzigd;
alleen Shell is opnieuw gedraaid.

**Er is geen verversing gedaan met de oorspronkelijke SEC-bestanden.** www.sec.gov weigert verzoeken zonder contactadres (HTTP 403).
De testomgeving heeft een adres, maar dat is niet verstuurd: daarvoor is Erwins uitdrukkelijke akkoord nodig.

De proef liep door de echte opvraag, opslag en analyse in een aparte database, die daarna is verwijderd. EODHD, ESEF, GLEIF en de
indieningenlijsten van de SEC kwamen live binnen. De namenlijst kwam uit de cache. De oudere XBRL-instanties zijn nagebouwd uit
SEC Companyfacts, met per indieningsnummer de echte bedragen. Dat bewijst de verwerking en de bedragen, niet het lezen van die originele
bestanden. Alleen de 20-F van Shell over 2020 is als origineel gelezen.

## Dekking per onderneming

| Onderneming | Telt | Open, en waarom |
|---|---|---|
| Shell | 2017 1,56 · 2018 2,80 · 2019 1,95 · 2020 −2,78 USD | 2005–2016: bij de SEC zonder XBRL |
| TotalEnergies | 2017 3,34 · 2018 4,24 · 2019 4,17 · 2020 −2,90 · 2021 5,92 USD | 2015 en 2016: zonder XBRL |
| Santander (bank) | 2017–2019 sluiten aan op ESEF | Bedrag toch open: onbekend of de koers de splitsing van 16 november 2020 (24 voor 23) al bevat. 2016 en ouder: zonder XBRL |
| ING (bank) | geen | 20-F meldt over 2020 2.250 mln EUR winst, ESEF 2.485 mln. Gelijke grondslag niet bewezen |
| Aegon (verzekeraar) | geen | 20-F meldt over 2020 −146 mln EUR, ESEF 45 mln. Ook de winst per aandeel over 2021 en 2022 uit ESEF is al open |
| ASML | geen | 20-F volgt US GAAP |
| Ahold Delhaize | geen | Volgens de bewaarde namenlijst geen SEC-onderneming met deze naam. Niet opnieuw ververst |
| Deutsche Bank | geen | Geen jaarcijfers uit ESEF, dus geen aansluiting mogelijk |

Shell over 2017 (ingediend 15 maart 2018), 2018 (14 maart 2019) en 2019 (12 maart 2020): in levering 105 ontbreken deze bestanden.
De kaart noemt dat en vraagt om de jaarcijfers opnieuw op te halen. Daarna horen de bedragen uit de tabel te tellen.

## Per acceptatiecriterium

1. **Shell, 5 jaar: geslaagd.** 19,438 → 45,805 EUR, +135,6%. De bedragentabel verwijst naar de 20-F en noemt 11 maart 2021.
   Het cijferpakket geeft dezelfde uitkomst.
2. **Publicatiegrenzen: geslaagd, met de beperking van de nagebouwde bestanden.** Op 10 maart 2021 geldt nog 2019 (koers / winst 11,3) en vanaf
   11 maart 2020 (niet zinvol). Van 10 tot en met 14 maart 2022 zijn winst en koers / winst open. Vanaf 15 maart telt 2021 (2,57).
   Het begin op 27 december 2016 is open: het verslag over 2015 heeft geen XBRL. 10 jaar en Alles zijn ook na verversen bekeken.
3. **Nulmeting en storingen: geslaagd.**
   - Oude en nieuwe code zijn vergeleken op dezelfde levering van tien aandelen. Het kwaliteitsoordeel is overal gelijk.
   - Bij Shell, TotalEnergies, Sligro, Netflix en Bank of America is ook Prijs volledig vergeleken. Buiten de winst en koers / winst van 5 jaar,
     10 jaar en Alles, de winststrook en de versiegegevens verschilt niets.
   - Eén jaar ontbrekend, onleesbaar of met strijdige winst: alleen dat jaar wordt open.
   - Een afwijkend bedrag per aandeel tussen twee boekjaarverslagen geldt als latere herziening. Het bedrag van toen blijft staan.
   - Twee versies van hetzelfde jaarverslag die elkaar tegenspreken, laten het jaar open als het volgende verslag geen van beide bevestigt.
   - SEC onbereikbaar bij verversen: de oudere jaren van Shell en Santander blijven gelijk, ook na heropenen.
4. **Eigenschappen.**
   - *Permanent*: bewijs blijft bij storing en opruimen behouden.
   - *Generiek*: geen namen, ISIN's of jaartallen van ondernemingen in de code.
   - *Robuust*: twijfel opent alleen het betrokken jaar.
   - *Voldoende*: ja voor Shell en TotalEnergies. Bij geen van de getoetste banken en verzekeraars levert het nu een bruikbare winst van vóór ESEF op.

Backendtests: 473 geslaagd. Architectuurcontrole: geen schendingen.

## Risico's en open punten

- Het lezen van de originele oudere SEC-bestanden is te bewijzen door Shell en TotalEnergies te verversen in de app met een contactadres.
- Bij een SEC-storing vervalt de winst over de laatste twaalf maanden van Shell tot de volgende geslaagde zoekopdracht. Dat gedrag bestond al en is niet gewijzigd.
