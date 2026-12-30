# Zonder rapportpakket toont AIMM een ander bedrag in plaats van een open bedrag

**Status:** klaar voor de bugfixlus · [roadmap](../../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
gevonden op 30 december 2026 bij de architectuuraudit op `9b27ec2`

## Symptoom

Bij een ESEF-jaarverslag horen twee bestanden: de feiten en het rapportpakket met de rekenrelaties en
verankeringen. Ontbreekt het pakket of is het onleesbaar, dan rekent AIMM door met de feiten alleen. Sommige
bedragen krijgen dan een andere waarde, zonder reden of voorbehoud bij dat bedrag.

Gemeten op de leveringen van de vaste lijst `loop-65`, met de pakketten weggelaten en met de pakketten
halverwege afgekapt. Beide gevallen geven dezelfde bedragen.

| Onderneming | Bedrag, miljoen | Boekjaar | Met pakket | Zonder pakket |
|---|---|---|---|---|
| Heineken | Omzet, EUR | 2020 | 19.715 | 23.770 |
| Heineken | Omzet, EUR | 2021 | 21.941 | 26.583 |
| Heineken | Omzet, EUR | 2022 | 28.719 | 34.676 |
| Heineken | Omzet, EUR | 2023 | 30.362 | 36.375 |
| Shell | Saldo rente en dividend, USD | 2025 | −2.148 | 1.956 |
| Ahold Delhaize | Saldo rente en dividend, EUR | 2023 | −44 | 182 |

Bij Heineken zit de accijns dan in de omzet, en de omloopsnelheid stijgt mee: over 2023 van 77,3 naar 92,6.
Bij Shell geldt het rentesaldo voor 2019 tot en met 2025, bij Ahold Delhaize voor 2020 tot en met 2023. De betaalde
rente valt weg en de ontvangsten blijven staan, waardoor het saldo van teken wisselt.

Wat de belegger erbij leest, klopt niet:

- **Pakket niet geleverd:** "Alleen uitkomsten die daarop rusten, blijven open"
  ([verslagmelding.tsx](../../../../frontend/app/verslagmelding.tsx)). De bedragen hierboven blijven niet open.
- **Pakket onleesbaar:** er staat geen melding. Wat wel openvalt, krijgt een reden die de publicatie de schuld geeft,
  zoals "De XBRL-relaties bevestigen de operationele indeling niet".

Het geval is nagebootst. Alle 105 ESEF-verslagen in de broncache hebben een leesbaar pakket. Het doet zich voor zodra de
bron een pakket niet of beschadigd levert.

## Oorzaak

De regel in [xbrl.py](../../../../backend/aimm/normalisatie/xbrl.py) (`_feiten`) luidt: "Het pakket onderbouwt afleidingen.
Directe feiten blijven zelfstandig bruikbaar." Zonder pakket gaan lege rekenrelaties en lege verankeringen door naar de
regels die een bedrag kiezen. Voor die regels is "er zijn geen relaties bekend" hetzelfde als "de publicatie heeft
geen relatie die dit bedrag tegenspreekt". De controle die accijns uit de omzet houdt (`_accijnsstructuur`) vindt dan niets, en een saldo telt
alleen de posten op die nog zijn ingedeeld.

Een onleesbaar pakket verdwijnt bovendien in `except ValueError: pass`. `onbereikbaar` noemt alleen bestanden die ontbreken.

De fout is dus niet de omzet van Heineken, maar een ontbrekend bewijsstuk dat als bewijs van afwezigheid telt.
De omzet en het rentesaldo zijn twee gevallen daarvan. De bouwer zoekt de overige bij de ondernemingen, banken en
verzekeraars die een pakket gebruiken.

## Gewenst gedrag

- **Een bedrag krijgt zonder rapportpakket nooit een andere waarde dan met het pakket.** Het is gelijk, of het staat
  open met een reden. Dat geldt ook voor elk bedrag dat ervan is afgeleid. Een periodetotaal over minder jaren noemt die jaren, zoals nu.
- **Staat zonder pakket niet vast dat een bedrag klopt, dan gaat openlaten voor tonen.** Bedragen waarvan de feiten
  zelf volstaan, blijven staan. De groepswinst, de operationele kasstroom en de winst per aandeel vallen
  daar in elk geval onder als zij nu ook zonder pakket gelijk blijven.
- **De reden bij een open bedrag noemt het ontbrekende of onleesbare rapportpakket en het boekjaar,** en schrijft het niet toe
  aan de publicatie.
- **Een onleesbaar pakket is voor de belegger even zichtbaar als een ontbrekend pakket.** De melding op de tabbladen zegt wat er aan
  de hand is en klopt met wat er openstaat.
- Normalisatie beslist welke bedragen op het pakket rusten. Analyse en Rapportage tonen de uitkomst.
- **Met alle pakketten aanwezig en leesbaar verandert er niets:** geen bedrag, status, reden of tekst.
- Buiten dit herstel: opnieuw ophalen van een mislukt pakket, de SEC-route en de omzetkeuze zelf.

## Acceptatie

Gebruik de leveringen van de vaste lijst in de gedeelde broncache. Laat pakketten alleen in de proef weg of kap ze daar af.

1. **Alles aanwezig.** Jaarcijfers en analyse van alle leveringen van de vaste lijst zijn gelijk aan de startversie
   (`main` bij de start van de bouw), afgezien van versienummers.
2. **Alle pakketten weg.** Vergelijk voor elke ESEF-onderneming van de lijst elk jaarbedrag en elke afgeleide uitkomst per
   boekjaar met de uitkomst mét pakket. Geen enkele waarde wijkt af: zij is gelijk of open met een reden die het
   pakket noemt. Bij Heineken geldt dat voor de omzet over 2020 tot en met 2023 en de omloopsnelheid, bij Shell en
   Ahold Delhaize voor het saldo van rente en dividend.
3. **Alle pakketten halverwege afgekapt.** Dezelfde uitkomst als in stap 2, en de belegger ziet dat het pakket onleesbaar is.
4. **Eén pakket weg.** Laat bij Heineken alleen het pakket over 2022 weg. De bedragen over 2022 zijn gelijk of open. Geen
   bedrag over een ander boekjaar krijgt een andere waarde.
5. **Niet te veel open.** Het bouwverslag noemt per onderneming welke bedragen in stap 2 openvallen die in de startversie zonder pakket
   nog de juiste waarde hadden, met de reden waarom de feiten alleen niet volstaan.

Hooguit één kleine regressietest is gerechtvaardigd: zij bewaakt dat ontbrekend bewijs geen ander bedrag oplevert.

## Reparatie

### Oorzaak

Zonder pakket kreeg elke beslisregel lege rekenrelaties en lege verankeringen. Dat is dezelfde invoer als bij een publicatie
die geen relaties meldt. Geen regel kon het verschil zien. Het gemis moet dus vanaf de plek waar het pakket wordt gelezen meegaan.

### Herstel

- **Eén kenmerk bij de lezing.** `_feiten` in `normalisatie/xbrl.py` geeft bij een ontbrekend of onleesbaar pakket een
  `GeenPakket` door: lege staten met de reden, zoals "Het rapportpakket bij het jaarverslag over 2022 ontbreekt" of
  "… is onleesbaar". Elke andere leesfout in een pakket, zoals een beschadigd bestand daarin, telt nu ook als onleesbaar.
- **Elke regel die op relaties of verankeringen rust, houdt zijn bedrag open met die reden.** Dat zijn de omzet, het bedrijfsresultaat,
  de kortlopende verplichtingen, de kasposten en de kasbrug, leases, afschrijvingen, dividend en inkoop, de rentelast, de
  geldmiddelen, de winstbrug, het resultaat van de aandeelhouders, de boekwaarde, en de inkomsten en kosten van banken.
- **Een verslag zonder pakket telt mee als melding.** Een ander verslag vult het bedrag niet stilzwijgend in.
- **Analyse neemt de reden over.** Het rentesaldo en de vrije kasstroom worden niet meer opgeteld uit de delen die overblijven.
- **De melding op de tabbladen** noemt ook onleesbare pakketten: "Wel opgehaald, maar onleesbaar: rapportpakket 2022 (NL)."
- De keuzeversie van Normalisatie gaat van 167 naar 168 en de analyseversie van 57 naar 58.

### Bewijs

Gemeten met de leveringen van `loop-65` en die uit het register: 42 leveringen, waarvan 16 verschillende met ESEF-pakketten.
De metingen onder Symptoom misten de nieuwere pakketten op `.xbri` (11 van de 141, vooral over 2024 en 2025). Deze proef haalt ze ook weg.

| Stap | Uitkomst |
|---|---|
| 1. Alles aanwezig | 42 van 42 leveringen gelijk aan de startversie `d95ec2e`, afgezien van versienummers |
| 2. Alle pakketten weg | Geen jaarbedrag en geen uitkomst per boekjaar heeft een andere waarde. Heineken houdt de omzet en omloopsnelheid open, Shell en Ahold Delhaize het saldo van rente en dividend |
| 3. Alles halverwege afgekapt | Bij alle 16 dezelfde bedragen als in stap 2, met "is onleesbaar" als reden en in de melding |
| 4. Eén pakket weg | Voor elke onderneming en elk boekjaar gedaan, dus ook Heineken 2022. Geen jaarbedrag krijgt een andere waarde |

Verder nagelopen, omdat dezelfde toestand ook zo kan ontstaan:

- **Een bitfout in elke rekenstaat, terwijl het zipbestand verder heel is** (Heineken, Ahold Delhaize,
  ABN AMRO, Shell, TotalEnergies, Nordea en Sampo): dezelfde bedragen als in stap 2.
- **Een register zonder verwijzing naar het pakket** (Heineken, Ahold Delhaize, ABN AMRO): geen ander bedrag, en de melding noemt de pakketten.
- **Meer indieningen van hetzelfde verslag, waarvan één zonder pakket** (Shell, TotalEnergies, Nordea, Sampo en Santander, elk pakket
  afzonderlijk): geen enkel bedrag krijgt een andere waarde.

De backendtests, de typecontrole en de architectuurcontrole slagen. Er is één regressietest bij, voor een ontbrekend en een onleesbaar pakket:
de omzet blijft open met de reden. In `test_verdienkracht.py` liet de testhulp het hele pakket weg waar "geen
rekenrelaties" bedoeld was. Zij maakt daar nu een leesbaar pakket zonder relaties; de verwachte bedragen zijn niet gewijzigd.
De melding is getoetst aan de tekst die de server levert, niet in de browser.

### Wat nu openvalt en in de startversie zonder pakket nog klopte

Alleen in stap 2. Uitkomsten die van deze bedragen zijn afgeleid, zoals de omloopsnelheid, marge en rentedekking, gaan mee open.

| Onderneming | Bedragen |
|---|---|
| Ahold Delhaize | Omzet, kostprijs en brutowinst 2020–2025; balans ultimo 2023–2025 |
| Airbus | Omzet 2022–2025; kostprijs en brutowinst 2023–2025; rentelast 2022–2025 |
| ASML | Omzet 2019–2024; kostprijs en brutowinst 2019–2022; saldo rente en dividend 2019–2025 |
| Heineken | Balans ultimo 2020–2022; rentelast 2020–2025 |
| Shell | Omzet 2019–2025; balans ultimo 2020–2025; rentelast 2019–2025 |
| Iberdrola | Omzet 2019–2025; balans ultimo 2022–2025; dividend 2019–2025 |
| LVMH | Omzet, kostprijs en brutowinst 2020–2024; saldo rente en dividend 2020–2024 |
| Sligro | Omzet, kostprijs, brutowinst en saldo rente en dividend 2019 en 2021–2024; dividend 2021 |
| TotalEnergies, Air Liquide, ABN AMRO, ING, NN, Nordea, Sampo, Santander | Geen |

Waarom de feiten alleen niet volstaan:

- **Omzet, kostprijs en brutowinst:** alleen de rekenrelaties tonen of accijns of andere baten in de omzet zitten. Bij Heineken is
  dat het geval, en aan het omzetfeit zelf is dat niet te zien. Kostprijs en brutowinst gelden alleen samen met die omzet.
- **Balans:** deze verslagen melden een verkoopgroep. Of die in het gemelde totaal van de kortlopende verplichtingen zit, staat in de rekenrelaties.
- **Rentelast:** er zijn meer rentefeiten. Welke samen de brutorente vormen, volgt uit de winststaat in het pakket.
- **Saldo rente en dividend:** een van de delen kan in een andere post zitten of buiten de operationele kasstroom vallen. Dezelfde optelling
  gaf bij Shell, Ahold Delhaize en Air Liquide een verkeerd saldo.
- **Dividend:** bij Iberdrola kan het totaal dividend aan minderheidsaandeelhouders bevatten. Bij Sligro over 2021 ontbreekt een
  dividendpost, en alleen de kasstroomstaat bewijst dan dat het dividend nul is.

De groepswinst, de operationele kasstroom en de winst per aandeel blijven overal staan.

### Grenzen

- Uitkomsten over meer jaren, zoals groei en periodetotalen, kunnen over andere jaren gaan als een jaar openvalt. Zij noemen die jaren.
- Mist één van meer indieningen van hetzelfde jaarverslag haar pakket, dan kunnen bedragen openvallen terwijl de andere
  indiening een leesbaar pakket heeft. Dat gebeurt vooral bij Shell en TotalEnergies. Het is voorzichtig: de indieningen kunnen verschillen.
- Ontbreken pakketten over meer jaren, dan herhaalt een reden de zin per boekjaar.
- Niet gedraaid: de bitfout bij Airbus, ASML, Iberdrola, LVMH, Sligro, Air Liquide, ING, NN en Santander, het register zonder
  verwijzing buiten de drie genoemde ondernemingen, en de melding in de browser.

### Aanvulling: R1-F1 en R1-F2

**R1-F1, een pakket dat stil onvolledig wordt gelezen.** De lezers kiezen bestanden op naam en slaan de rest over. Klopt een naam niet,
dan leek het rekenbestand niet te bestaan. Een pakket geldt nu alleen als gelezen wanneer vaststaat dat niets ontbreekt:

- `open_pakket` in `normalisatie/lezers/esef.py` opent het pakket voor alle lezers. Het aantal bestanden moet kloppen, en elke naam in de
  inhoudsopgave moet gelijk zijn aan de naam bij het bestand zelf.
- `berekeningen` eist elk bestand waarnaar het schema in het pakket verwijst, en minstens één rekenbestand.

Klopt dat niet, dan is het pakket onleesbaar en gelden de reden en de melding van hierboven.

**R1-F2, uitkomsten zonder de oorzaak.** Kaarten schreven zelf dat iets "ontbreekt", ook als Normalisatie de oorzaak al wist.

- Normalisatie legt de reden nu ook vast bij de begin- en eindstand, de kostprijs, de brutowinst en de rentelast.
- Eén functie, `pakketredenen` in `analyse/ontbrekend.py`, zet die reden achter elke uitkomst die eigen woorden gebruikte: de omzetgroei
  per jaar en over de periode, de groeikaart, kapitaalallocatie, kas tegenover winst, herinvestering en de bijdrage aan het rendement.
- De aangewende kapitaalstanden en de rekensom bij de rentedekking lezen dezelfde vastgelegde reden.
- Vermeldt een verslag geen kostprijs, dan blijft dat de reden. Dat volgt uit de feiten.

**Bewijs**

| Proef | Uitkomst |
|---|---|
| Heineken 2024, één bit in de naam van `_cal.xml` | Omzet 2023 open: "Het rapportpakket bij het jaarverslag over 2024 is onleesbaar". Met het hele pakket 30.362 miljoen |
| Hetzelfde pakket zonder `_cal.xml` | Zelfde uitkomst |
| Elke bit van de inhoudsopgave van dat pakket, 7.168 gevallen, alleen bij het openen | Nooit een andere bestandenlijst zonder leesfout |
| Alle 105 pakketten in de vaste lijst en het register | Alle openen, en bevatten elk bestand waarnaar hun schema verwijst |
| Alles aanwezig | 33 van 33 leveringen gelijk aan `main` van vóór de bouw (`1a6deff`), afgezien van versienummers |
| Alle pakketten weg en afgekapt, 17 leveringen | Geen ander jaarbedrag. Weg en afgekapt geven dezelfde bedragen, en er valt niet meer open dan vóór deze aanvulling |
| Elke reden die door het weglaten verandert | Noemt het pakket, op de gevallen hieronder na |

Drie soorten redenen noemen het pakket niet, omdat daar ook met pakket geen bedrag stond: LVMH 2019, waarover geen verslag is, een kostprijs die het
verslag niet meldt, en de afzonderlijke aankoop van materiële activa bij onder meer Airbus en Shell.

De backendtests, de typecontrole en de architectuurcontrole slagen. De bestaande regressietest heeft een derde geval gekregen: een pakket waarin het
rekenbestand een verkeerde naam heeft.

Niet gedraaid: losse pakketten en bitfouten bij andere ondernemingen, één boekjaar zonder pakket, en de tekst in de browser. Een periode-uitkomst herhaalt
de zin per ontbrekend pakket en kan daardoor lang worden.

### Aanvulling: R2-F1

**Oorzaak.** De vorige aanvulling toetste of de rekenbestanden er waren, maar niet of hun verwijzingen ergens uitkwamen. Zonder schema bleef een
eigen begrip, zoals de netto-omzet van Heineken, een onbekende naam. De lezer accepteerde dat, waardoor de omzet openviel zonder pakketreden.

**Herstel**, in `normalisatie/lezers/esef.py`. Een pakket is onleesbaar als het geen schema heeft, of als een relatie verwijst naar een eigen begrip dat
het schema in het pakket niet verklaart. Samen met de eerdere toetsen moet nu elke schakel er zijn: schema, rekenbestand en begrip. Een
verwijzing naar een externe taxonomie, zoals die van ESMA, blijft toegestaan.

| Proef | Uitkomst |
|---|---|
| Heineken 2024 zonder schema (R2-F1) | Omzet 2023 open: "Het rapportpakket bij het jaarverslag over 2024 is onleesbaar". De melding noemt "rapportpakket 2024 (NL)" |
| Hetzelfde pakket zonder `_cal.xml`, en met één bit anders in die naam (R1-F1) | Zelfde uitkomst |
| Eén eigen begrip uit het schema weg, 8 begrippen na elkaar, alleen de lezer | Alle 8 onleesbaar |
| Alle 105 pakketten in de vaste lijst en het register | Elk heeft één schema, en elke verwijzing daarnaar komt uit |
| Alles aanwezig | 33 van 33 leveringen gelijk aan `main` van vóór de bouw (`1a6deff`), afgezien van versienummers |

De backendtests, de typecontrole en de architectuurcontrole slagen. Er is geen test bij gekomen.

**Blijft staan.** R2-F2: een kaart met eigen woorden kiest zelf welke invoervelden zij aan `pakketredenen` doorgeeft. De reden staat bij de getoetste
uitkomsten. Een centrale afleiding vraagt een verbouwing van die kaarten en is hier niet gedaan. Een nieuwe kaart moet de functie dus zelf aanroepen.

Niet gedraaid: een ontbrekend schema bij andere ondernemingen, opnieuw alle pakketten weg of afgekapt, en de tekst in de browser.

<!-- promptmanager-loop-run-trace run=926 -->
### Runspoor AIMM #331

Dit runspoor vat het opgeslagen bewijs van AIMM #331 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #331
- Keten: `Bugfix`
- Branch: `delivery/run-926-bedragen-zonder-rapportpakket` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ab6a4c3d42cf`, spec `f0b8ae3bb2cb`

#### Release

- Releasecommit: `9f50acaa2a96`
- Mergecommit: `c57d6c996c6d`
- Gedeployde commit: `c57d6c996c6d`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ab6a4c3d42cf`, spec `f0b8ae3bb2cb`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ab6a4c3d42cf`, spec `f0b8ae3bb2cb`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ab6a4c3d42cf`, spec `f0b8ae3bb2cb`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `1a6deffc23df` samengevoegd vóór de review: merge `4bbf56a394f0`
- Controles op het samengevoegde resultaat (item #16041): uitkomst green
- Hoofdbranch `d375ec270c6f` samengevoegd vóór de review: merge `9f50acaa2a96`
- Controles op het samengevoegde resultaat (item #16056): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `d868730fdc5d`, spec `f0b8ae3bb2cb`, bevindingen: 3
  - hoog: Bij Heineken-publicatie 724500K5PTPSST86UQ23-2024-12-31-ESEF-NL-0 veranderde één bit in de extensie van het rekenbestand \_cal.xml in de centrale ZIP-directory, waardoor de lezer dat bestand stilzwijgend oversloeg en de omzet over 2023 zonder waarschuwing van 30.362 naar 36.375 miljoen EUR steeg, zo…
  - hoog: Zonder pakketten geeft de analyse bij Heineken, Ahold Delhaize en ASML voor de weggevallen omzetgroei alleen ‘Omzet 2022 en 2023 ontbreekt’, bij Ahold en ASML voor eerder bekende kostprijs en brutowinst alleen ‘ontbreekt’ en bij Ahold en Heineken voor weggevallen kapitaalstanden een algemene balans…
  - middel: Bij ABN AMRO-publicatie BFXS5XCH7N0Y05NIXW11-2025-12-31-ESEF-NL-0 voegt de kostenratio de identieke pakketreden voor inkomsten en kosten tweemaal achter elkaar toe, terwijl één vermelding hetzelfde verklaart.
  - Tegelijk met de controles (item #16041): controles green in 304 s, review in 342 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `9032e6c15031`, spec `f0b8ae3bb2cb`, bevindingen: 3
  - hoog: Bij Heineken-publicatie 724500K5PTPSST86UQ23-2024-12-31-ESEF-NL-0 liet ik uitsluitend het XSD-schema weg uit een kopie van het pakket, waarna de omzet over 2023 openviel zonder pakketreden en de lijst met onleesbare bestanden leeg bleef, doordat de lezer alleen verwijzingen vanuit aanwezige schema’…
  - middel: De getoetste Heineken-uitkomsten vermelden inmiddels de pakketreden, maar iedere kaart moet nog zelf kiezen welke invoervelden zij aan pakketredenen doorgeeft of de reden afzonderlijk overnemen, waardoor de door Erwin gevraagde centrale doorgifte onvolledig blijft en dezelfde onderhoudsfout bij een…
  - middel: Bij het verwerken van één publicatie openen de lezers voor rekenrelaties, labels en verslagtekst elk opnieuw alle ZIP-bestanden voor dezelfde naamcontrole, terwijl één gedeelde controle per onveranderlijk pakket dezelfde bescherming kan bieden met minder werk.
  - Tegelijk met de controles (item #16048): controles green in 244 s, review in 115 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `ab6a4c3d42cf`, spec `f0b8ae3bb2cb`, bevindingen: 1
  - hoog: Bij Heineken-publicatie 724500K5PTPSST86UQ23-2024-12-31-ESEF-NL-0 verwijderde ik uitsluitend targetNamespace uit het schema, waarna de lezer de eigen begrippen als onbekend accepteerde en de omzet over 2023 van 30.362 miljoen EUR naar open ging zonder pakketmelding, waardoor de belegger niet ziet d…
  - Tegelijk met de controles (item #16056): controles green in 272 s, review in 139 s

#### Acceptatieproeven

- Versie `9f50acaa2a96`: AFKEUREN

#### Eigenaarsbesluiten

- 2026-12-30 18:01:51: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
