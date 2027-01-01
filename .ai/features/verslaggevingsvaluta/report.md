# Bouwverslag: verslaggevingsvaluta

## Resultaat

Meldt een jaarverslag dezelfde jaarcijfers in twee valuta's, dan kiest Normalisatie per verslag en boekjaar
eenmaal de verslaggevingsvaluta. Jaarbedragen, balansen en winst per aandeel volgen dezelfde keuze. Samsung staat
daardoor voor 2020–2025 in KRW, waar eerst alles open bleef.

| Samsung (SSNLF.US) | Uitkomst |
|---|---|
| Omzet 2025 | 333.605.938 mln KRW |
| Operationele kasstroom 2025 | 85.315.148 mln KRW |
| Omzet 2022 | 302.231.360 mln KRW, zonder melding van een herziening |
| Verwaterde winst per aandeel 2025 | 6.603 KRW |
| Prijs | koers 65,21 USD, winst per aandeel in KRW |

Elk bedrag verwijst naar het XBRL-feit in het ESEF-verslag. De bronuitleg noemt beide valuta's en het bewijs voor de keuze,
bij Verdienkracht en bij de winst per aandeel in Prijs.

## Hoe de keuze valt

De regel staat in `backend/aimm/normalisatie/verslagvaluta.py`. Zij geldt als een verslag minstens twee kernposten van hetzelfde
boekjaar in meer dan één valuta meldt (omzet, winst vóór belasting, balanstotaal, eigen vermogen van de aandeelhouders, operationele
kasstroom). Elk rapportpakket krijgt per boekjaar zijn eigen keuze.

1. Een afzonderlijk XBRL-feit met de presentatievaluta over dat boekjaar beslist.
2. Anders zijn minstens twee kernposten nodig die in precies één valuta gelijk zijn aan de bedragen van EODHD, of ongewijzigd
   terugkomen in het verslag over een ander jaar. Dezelfde posten moeten ook in de andere valuta aan beide kanten staan en daar
   méér verschillen dan de afronding. Het valutalabel van EODHD telt niet.
3. Anders blijft het boekjaar open, met de reden. Een ouder verslag of een ander pakket vult het niet stil aan.

Is een pakket aantoonbaar vervangen door een later pakket over hetzelfde jaar, dan laat `xbrl.esef` het bij het inlezen weg. Alle
jaarbedragen, balansen, uitkeringen, aandelenaantallen en winsten komen dus uit het geldende pakket. Van het vervangen pakket blijven
twee dingen over: de dag waarop het boekjaar bekend werd, en per gelijk herhaalde winst per aandeel de dag waarop die al bekend was
(`eerder_bekend`). Is de valuta van een geldend pakket onbeslist, of staan geldende pakketten in verschillende valuta's, dan blijft het
jaar open met de reden (`publicaties.geldend`).

Ontbreekt een post in de gekozen valuta, dan blijft alleen die post open.

**Volgorde van verslagen (ook voor andere ondernemingen).** Alle Samsung-verslagen zijn ongedateerd, waardoor een herziening onzichtbaar
bleef. Een pakket dat al vóór het einde van een later boekjaar was geregistreerd, geldt nu als eerder dan het verslag over
dat jaar, ook als dat latere verslag geen datum heeft (`publicaties.py`). Daarom is een verwachting in `test_esef.py` aangepast en
registreert de testopzet in `test_verdienkracht.py` beide pakketten nu pas na het laatste boekjaar.

## Herstel na de review

| Bevinding | Aanname die niet klopte | Waar zij besliste | Herstel |
|---|---|---|---|
| R1-F1 | versie 173 was nog vrij | elke al opgeslagen reeks bij openen | `PUBLICATIEKEUZE` is verhoogd, nu 178 |
| R1-F2 | pakketten met dezelfde einddatum zijn één verslag | samenvoegen vóór de valutakeuze; winst per aandeel woog ook een vervangen pakket | keuze per pakket en boekjaar, daarna de publicatievolgorde |
| R2-F1 | wie de actuele winst kiest, kiest ook de reeksen | `per_aandeel.esef` gaf elk pakket door aan de jaarreeks, de prijshistorie en de wisselcontrole; `aandeelhouders` nam juist het eerst bekende pakket | één keuze per verslagjaar in `publicaties.geldend`, gebruikt door beide |
| R3-F1 | een vervangen pakket mag bron blijven zolang één bedrag eruit gelijk is herhaald | `per_aandeel` hield de gelijke winst per aandeel uit het oude pakket; `historie` koos dat als eerst bekende bron; `aandeelhouders` las bij die bron ook de andere, wel gecorrigeerde bedragen | vervangen pakketten vallen weg bij het inlezen, voor elke gebruiker; de eerdere dag staat apart bij het geldende pakket; een vervangen pakket bewijst ook geen valuta meer voor een ander verslag |
| R4-F1 | is één bedrag gelijk al eerder bekend, dan staat de hele indiening op de aandelenbasis van die dag | `historie._volgens_datums`, en daarmee de reeksen van Verdienkracht en Prijs | de oorspronkelijke datumregel geldt weer: alleen de dag van de indiening zelf en de vergelijking met andere verslagjaren bepalen de basis; `eerder_bekend` zegt alleen nog sinds wanneer een bedrag bekend is |
| R5-F1 | een verslag met een publicatiedatum van na een splitsing bevat die splitsing | alleen nog de actuele koers/winst (`analyse/prijs.py`), en wat daaruit volgt: de vereiste groei en bij banken en verzekeraars het omgekeerde op de koers. De lijn, de tabel per jaar, het gemiddelde en twaalf maanden volgden al de basis uit Normalisatie | de actuele koers/winst volgt dezelfde vastgestelde basis (`nu` uit `historie`): open als die niet vaststaat of een splitsing mist. De uitzondering voor een gelijke jaarwinst is weer vervallen |
| R6-F1 | alleen een onzekerheid over een splitsing raakt de actuele koers/winst | alleen `_aandelenbasis` in `analyse/prijs.py`; de lijn, de tabel per jaar, het gemiddelde en twaalf maanden namen al elke onzekerheid over | de keuze op soort is weg: elke onzekerheid die Normalisatie over de aandelenbasis meldt, laat de koers/winst open, met de bestaande uitleg van `andere_basis` |
| A1-F1 | rekent de koerskaart een winst om, dan is ook de laatste winst omgerekend | alleen `bijzin.in_koersvaluta` in `frontend/app/koerscijfers.ts`, gebruikt door de kaart, haar samenvatting en het gesprek | de valuta komt van de slotkoers, die er in elke periode is |
| R1-F3 | een ontbrekend bedrag is een verschillend bedrag | vergelijking met een ander verslag, vergelijking met EODHD en een vergelijkingsjaar waarvan de posten over de valuta's verdeeld zijn | alleen aantoonbaar verschillende bedragen van dezelfde posten tellen |

## Bewijs

Invoer: de Samsung-levering in de gedeelde broncache, zonder nieuwe opvraag. Route: `normalisatie.normaliseer` en
`analyse.analyseer`.

**Openen van een oude reeks.** Een wegwerpdatabase kreeg de Samsung-reeks en analyse zoals main ze met versie 173 maakt. Na
`open_verdienkracht` stond er versie 174 (nu 178), met omzet 2025 333.605.938 mln KRW, kasstroom 85.315.148 mln KRW en omzet 2022
302.231.360 mln KRW. Dezelfde proef met versienummer 173 laat alles open.

| Nagebootste variant | Uitkomst |
|---|---|
| Omzet 2022 in beide pakketten over 2023 naar 250.000.000 mln KRW | “was 302.231.360 miljoen KRW, nu 250.000.000 miljoen KRW” |
| Diezelfde herziening in slechts één van die twee ongedateerde pakketten | omzet 2022 open: twee versies spreken elkaar tegen |
| XBRL-feit noemt USD voor 2025 | omzet 2025 234.622.273 duizend USD, winst per aandeel 4,64 USD; 2024 blijft KRW |
| R1-F2: later pakket over 2025 noemt USD, eerder pakket is KRW | 234.622.273 duizend USD en 4,64 USD per aandeel (vóór herstel KRW) |
| R2-F1: hetzelfde, in de reeksen | jaarreeks en prijshistorie 4,64 USD, bekend sinds 20 maart; het boekjaar zelf sinds 10 maart (vóór herstel een conflict) |
| R2-F1: later pakket met onbekende valuta, in de reeksen | groei, prijshistorie, gemiddelde winst en aandeelhouderswinst over 2025 open met reden (vóór herstel 6.603 KRW) |
| R3-F1: eerste pakket noemt de aandeelhouderswinst 1.000 keer te klein, het latere corrigeert dat | 44.260.956.000.000 KRW in Verdienkracht en Prijs (vóór herstel 44.260.956.000); 6.603 KRW per aandeel blijft bekend sinds 10 maart |
| R3-F1: hetzelfde met alle geldbedragen over 2025, behalve de winst per aandeel | alle bedragen gelijk aan die bij twee foutloze pakketten, ook de bekendheidsdag van 10 maart (vóór herstel 20 maart) |
| R4-F1: splitsing 2 voor 1 tussen twee pakketten, zie hieronder | de splitsing telt hoogstens eenmaal mee |
| Later pakket met dezelfde bedragen | 6.603 KRW, bekend sinds de eerste indiening |
| Later pakket met 7.000 KRW per aandeel | 7.000 KRW in de actuele winst en alle reeksen |
| Gecorrigeerd pakket over 2024 in USD | 2024 is 3,63 USD, 2025 blijft 6.603 KRW |
| KRW- en USD-pakket over 2025 zonder datum | winst per aandeel en aandeelhouderswinst open: de volgorde staat niet vast |
| Zelfde pakketten in omgekeerde volgorde / zonder datum | KRW / 2025 open met reden |
| Later pakket noemt een onbekende valuta | 2025 open met reden, ook de winst per aandeel |
| R1-F3: 2024 herhaald met omzet en kasstroom alleen in KRW, zonder EODHD 2024 | 2024 open met reden (vóór herstel KRW) |
| USD in het latere verslag alleen anders afgerond, zonder EODHD 2024 | 2024 open met reden (vóór herstel KRW) |
| EODHD zonder 2024 / zonder 2025 | 2024 in KRW op beide verslagen / 2025 open met reden |
| Alle EODHD-labels USD | gelijk aan de gewone uitkomst |

**Splitsing rond een indiening (R4-F1, R5-F1).** Nagebootst: koers 100 en na de splitsing van 16 maart 2026 (2 voor 1) 50 USD, eerste
pakket over 2025 van 10 maart met 4,00 USD, later pakket van 20 maart. Route: `per_aandeel.esef`, `normaliseer_prijs`, `analyse.prijs`.

| Geldend pakket: 2025 / 2024 (eerder gemeld over 2024) | Winstreeks 2025 op de huidige basis | Actuele koers/winst |
|---|---|---|
| R5-F1: 4,10 / 3,00 (3,00) | 2,05, en in de lijn 24,4 | open: gesplitst (vóór herstel 12,2) |
| 4,10 / 0,00 (0,00) | open: niet vast te stellen of de splitsing erin zit | open, zelfde reden (vóór herstel 12,2) |
| 2,00 / 0,00 (0,00) of 2,00 / 0,01 (0,01) | open (vóór herstel van R4-F1 1,00) | open, zelfde reden (vóór herstel 25) |
| 2,00 / 1,50 (3,00) | 2,00: de halvering van 2024 bewijst de nieuwe basis | 25 |
| 4,00 / 3,00 (3,00) | 2,00: het gelijke bedrag van 2024 sluit de halvering uit | open: gesplitst |
| 4,00 / 0,00 (0,00) | open | open, zelfde reden |
| Alleen het pakket van 10 maart | 2,00 | open: gesplitst |
| Alleen een pakket van 20 maart: 4,00 / 3,00 (3,00) | 2,00 | open: gesplitst (vóór herstel 12,5) |
| Alleen een pakket van 20 maart: 2,00 / 1,50 (3,00) | 2,00 | 25 |
| Alleen een pakket van 20 maart: 2,00 / 0,00 (0,00) | open | open, zelfde reden (vóór herstel 25) |

**Handelsonderbreking (R6-F1).** Dezelfde proef, zonder koersen van 11 maart (of 25 maart) tot 1 juni 2026. Normalisatie meldt dan dat de
aandelen vervangen kunnen zijn; zonder later jaarverslag weerlegt niets dat.

| Geldend pakket: 2025 / 2024 (eerder gemeld over 2024) | Actuele koers/winst | Vóór herstel |
|---|---|---|
| 4,00 / 3,00 (3,00) | open: niet vast te stellen of koers en winst op dezelfde aandelenbasis staan | 12,5 |
| 4,10 / 3,00 (3,00) | open, zelfde reden | 12,2 |
| 2,00 / 1,50 (3,00) | open, zelfde reden: de splitsing is verwerkt, maar een vervanging daarna is niet uitgesloten | 25 |

Zonder onderbreking blijven de uitkomsten uit de tabel hierboven gelijk.

**Prijs in de browser (A1-F1).** Met een bewaarde USD/KRW-koers staat de winst over 2024 in KRW en die over 2025 in USD. Alleen de eerste heeft dan een
omgerekend bedrag. Het scherm zocht de valuta bij de tweede en viel uit (“This page couldn’t load”). Proef: kopie van de database van de
testomgeving met de bewaarde koers- en wisselkoersbestanden, in een afgesloten netwerk zonder bronnen; eerst het scherm van vóór het herstel, dan dat erna.

| Samsung-variant | Vóór herstel | Na herstel, 1 jaar |
|---|---|---|
| 2025 in USD | tabblad valt uit | 4.950,00 KRW → 4,64 USD, +34,8% in USD; koers/winst 18,9 → 14,1 |
| 2024 in USD, 2025 in KRW | werkt | gelijk: 3,63 USD → 6.603,00 KRW, +36,2% in USD |
| De echte levering, alles in KRW | werkt | gelijk: 4.950,00 → 6.603,00 KRW, +43,7% in USD |

Na herstel werken ook de periode Alles, alle uitklapbare delen en een scherm van 360 pixels breed, zonder fout in de browser. Bij de USD-variant
opent ook het cijferpakket. De verandering in de gemelde valuta blijft open met de reden dat beide jaren in een andere valuta staan.

**Andere ondernemingen.** Alle 40 andere leveringen in de broncache zijn op main en op deze versie doorgerekend. In 21 verandert niets.
In 19 werkt de volgorderegel door, meestal alleen in de bronverwijzing of een reden. Omzet, bedrijfsresultaat en meldingen over
herzieningen van gewone ondernemingen zijn gelijk. Dit verslag noemde eerder alleen Iberdrola en Sligro; een scherpere vergelijking
vond ook vier financiële instellingen. De cijfers wijzigen in zes leveringen:

- **Iberdrola, 2023.** Beide verslagen melden voor 2023 dezelfde bedragen: materiële aankopen 7.336 mln, immateriële 541 mln en operationele
  kasstroom 12.130 mln EUR. De ondergrens voor investeringen is dus 7.877 mln. Het verslag over 2023 was al op 23 april 2024
  geregistreerd, zodat het verslag over 2024 zeker later is. 2023 telt nu mee: kas per winst wordt hoogstens 59,0% over tien jaar
  (was 54,7%) en 61,4% over vijf jaar (was 56,3%). “Minder kas dan winst” blijft.
- **Sligro, 2021.** Het verslag over 2021 noemt in de rekenrelaties van de investeringskasstroom twee posten zonder bedrag. Het verslag over
  2022 meldt beide voor 2021 uitdrukkelijk als 0 (overnames, en belangen in en leningen aan deelnemingen). De staat sluit dan:
  −21 + 7 − 23 + 2 = −35 mln EUR. Daardoor staan de investeringen vast op 44 mln. De 0 bij ontvangen rente en overige ontvangsten is geen
  gemeld bedrag, maar de bestaande afleiding dat een sluitende staat er geen afzonderlijke post voor toont. Dat staat bij de bron,
  net als bij Sligro over 2022–2024. Kas per winst wordt 51,7% (was 58,0%), omdat 2021 meetelt.
- **ASR, NN, Sampo en Nordea, 2022.** Het verslag over 2022 en dat over 2023 melden andere bedragen. Main liet die open. Nu geldt het
  aantoonbaar latere verslag over 2023. Winst vóór belasting in mln EUR: ASR −2.323 (eerst gemeld 929), NN 1.747 (1.660),
  Sampo 2.744 (1.863) en Nordea 4.762 (4.768).

De herstellen van R2-F1, R3-F1, R4-F1, R5-F1 en R6-F1 zijn elk met alle 41 leveringen vergeleken met de versie ervoor: elke uitkomst is gelijk. In de
broncache staat nog geen pakket dat aantoonbaar door een later pakket over hetzelfde jaar is vervangen; dat gedrag is alleen met
nagebootste varianten bewezen.

Voor R5-F1 en R6-F1 is daarbij ook Prijs vergeleken, voor de vijftien noteringen met bewaarde koersbestanden: alles is gelijk.

**Tests.** De twee tests over parallelle valuta's dekken bewijs via EODHD, een genoemde valuta, een open jaar, een keuze per pakket, een
ontbrekende tegenhanger en een afrondingsverschil. Een derde test dekt de vervanging in de actuele winst en de reeksen, met de
bekendheidsdatums en het geldende pakket als bron. Zij bewaakt ook dat een gelijk vergelijkend bedrag geen
aandelenbasis bewijst. Een vierde test dekt dat de actuele koers/winst de bewezen aandelenbasis volgt; op de vorige versie faalt die.
Alle 546 backendtests slagen, met database. De architectuurcontrole is schoon.
Prijs is in de eerste bouwronde berekend met de bewaarde koersbestanden. Het tabblad Prijs is daarna in de browser bekeken (A1-F1); dat herstel raakt alleen het scherm.

## Resterende risico's

- **Kleine herziening.** Het bestaande kwaliteitskader meldt een herziening pas vanaf 1% en als zij minstens de helft van de verandering
  verklaart. Bij 300.000.000 mln KRW voor 2022 (−0,7%) toont AIMM het nieuwe bedrag zonder melding. Het oude blijft wel bij de
  opgaven bewaard.
- **Koers/winst van Samsung.** Er is nog geen wisselkoers USD/KRW bewaard; tot die er is, blijft koers/winst open met die reden. Met een
  nagebootste of eerder bewaarde koers berekent AIMM haar wel. De echte opvraag is niet beproefd.
- **Beurswaarde van Samsung.** Zij blijft open, omdat het aantal aandelen niet is na te rekenen. Ook sommige kasposten blijven om
  bestaande redenen open.
- **Bewijs uit de praktijk.** Van de 111 ESEF-verslagen in de broncache hebben alleen die van Samsung parallelle valuta's. Een onbekende
  schrijfwijze van een presentatievaluta laat het jaar open.
- **Herziene cijfers bij banken en verzekeraars.** Bij ASR, NN, Sampo en Nordea verschijnt over 2022 het nieuwste bedrag zonder melding dat het
  eerder anders was.
- **Tekst uit het jaarverslag.** De passages over klanten en concurrenten voor Duiding kiezen hun pakket nog zelf (`verslagtekst.py`). Bij een
  vervangen pakket kan de tekst uit de oude versie komen. Er rust geen bedrag of oordeel op.
- **Verslag rond een splitsing.** Alleen een vergelijkend bedrag dat aansluit op het verslag over een ander jaar en dat de splitsing uitsluit of
  aantoont, bewijst de aandelenbasis van een ESEF-verslag. Ontbreekt zo'n bedrag, of is het 0,00 of bijna nul, dan blijven de winstreeks en
  de actuele koers/winst over dat jaar open, ook als de jaarwinst zelf wel was aangepast.
- **Lange onderbreking van de koers.** Ligt er na het laatste boekjaar een onderbreking van meer dan zestig dagen, dan blijft de actuele
  koers/winst open tot een volgend jaarverslag de aandelenbasis bevestigt. Dat geldt ook als er niets is vervangen: de bronnen tonen het verschil niet.
