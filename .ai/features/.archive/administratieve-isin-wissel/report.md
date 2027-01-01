# Verslag: administratieve ISIN-wissel

## Wat de belegger krijgt

Bij CSV importeren herkent AIMM een administratieve ISIN-wissel zonder tegenboeking. Het overzicht toont dag, oud en nieuw
ISIN, het beursbericht en de twee bronregels. Na de bevestiging staat het bezit met de oorspronkelijke aankoop bij de
opvolger en loopt de bezitsperiode door. Vandaar leidt een link naar het oude aandeel, zijn beslissing en zijn lijsten.

## Hoe het werkt

- **Bron.** Per dag met een stukmutatie zonder order leest AIMM de openbare Eurex-index en elk bericht van die dag. De opvraag
  noemt alleen de kalenderdag. Opslag bewaart de pagina's; zij gelden een dag. Lukt ophalen niet, dan geldt het vorige
  bestand. Het bericht van 9 mei 2025 ligt als terugval bij de app. Het is op 1 januari 2027 opgehaald.
- **Administratief.** Een bericht telt alleen als zijn hele tekst uit bekende administratieve zinnen bestaat en de tabel één oud
  en één nieuw ISIN van het onderliggende aandeel noemt. Elke andere zin houdt de wissel open.
- **Bewijs in de rekening.** Nodig zijn één afboeking, één even grote bijboeking, beide van een bewezen soort en zonder geld, een overzicht van ervoor en een van erna. De
  import wordt proefgerekend alsof de wissel geldt. Alle overzichten moeten dan aansluiten en geen andere regel mag nog twijfel geven.
- **Opslag.** Er komt geen boeking bij. De bestaande boekingen van alleen deze rekening verhuizen met hetzelfde nummer.
- **Geen uitzonderingen.** Geen bedrijfsnaam, ticker of ISIN staat in de verwerking. Eén regel geldt voor ING en DEGIRO.

## Herstel na de review

Vier aannames bleken onjuist. Per aanname staat waar zij besliste en wat er nu geldt.

- **R1-F1: “elke regel met een aantal en zonder order kan een wissel zijn”.** De ING-lezer gaf een onbekende soort door zonder
  haar bedrag. Analyse nam daarna elke mutatie in stukken als bewijs, en het scherm had geen bedrag om te tonen. Nu bewaart
  Normalisatie de soort en elk bedrag van de regel. Analyse aanvaardt alleen een bewezen soort per kant, zonder geld dat per
  saldo overblijft en zonder losse geldregel van die dag die het aandeel noemt. Het detail toont de bedragen.
- **R1-F2: “een gekozen ISIN past als het een van de twee is”.** Analyse nam de keuzes van beide regels samen. Nu telt elke
  keuze voor haar eigen kant. Een omgekeerde keuze houdt de wissel open en de reden noemt regel en ISIN.
- **R1-F3: “een bericht spreekt zichzelf niet tegen”.** De lezer bewaarde alleen welke ISIN's voorkwamen. Nu geeft hij elke
  uitgesproken relatie door, uit de tekst en uit elk paar ISIN-kolommen. Analyse eist dat alle relaties bij de wissel passen.
- **R1-F4: “het oude of nieuwe ISIN van de wissel stond in de export”.** Analyse vulde het bron-ISIN met de koppeling en
  Rapportage leidde de status af. Nu levert Analyse het werkelijke bron-ISIN, het gekoppelde ISIN van die dag en het ISIN na de
  wissel apart, met status en tekst. Rapportage toont die, ook bij de controledagen en in Transacties.

### Tweede ronde

De regels uit de eerste ronde klopten, maar rustten op drie aannames die elders nog golden.

- **R2-F1: “het tegenbewijs ligt in dezelfde import”.** Het importplan sloeg elke algemene geldregel over. Een latere import woog de
  wissel zonder die regel. Ook telde alleen een geldregel op de transactiedag, en na een verwerkte wissel telde zij nergens. Nu
  bewaart Opslag de geldregels uit een bevestigde import. Analyse zoekt op transactie-, boek- en valutadag. Komt het geld pas na de
  wissel binnen, dan blijft die geldregel “Te controleren”. Een onleesbaar bedrag of een onleesbare dag telt als mogelijk tegenbewijs.
- **R2-F2: “het eerste gevulde bedrag staat voor de hele regel”.** Nu geeft Normalisatie waarde, nota, order, rente, kosten en
  belasting elk door, met de aantekening of ING het bedrag zonder teken schrijft. Analyse vraagt dat elk bedrag aan beide kanten
  wegvalt en dat een nota of order in de valuta van de waarde even groot is. Het detail toont ze alle.
- **R2-F3: “het gekozen aandeel is ook het aandeel van toen”.** De koppeling van toen ontstond alleen bij bronregels met een ISIN.
  Eén functie legt nu bij elke gekozen, opnieuw aangeboden, vervangen of verhuisde regel vast hoe het aandeel op haar eigen dag heette.

### Derde ronde

Eén aanname zat achter beide bevindingen: “wat AIMM weglaat of niet herkent, kan geen tegenbewijs zijn”. Zij besliste op deze plekken.

- **R3-F1, herkenning in Analyse.** Een naam telde alleen tussen spaties en een ISIN alleen in een eigen veld. Nu vergelijkt één functie
  de volledige naam woord voor woord, los van leestekens, hoofdletters en accenten, en zoekt zij beide ISIN's in de hele tekst. Die
  functie geldt voor gezamenlijke en gespreide import en voor geld dat na een verwerkte wissel komt.
- **R3-F1, DEGIRO-lezer.** Bij een algemene geldregel viel het ISIN uit de eigen kolom weg. Het gaat nu mee als verwijzing.
- **R3-F2, ING-lezer.** Nul werd hetzelfde als leeg. Nu gaat een expliciete nul mee en blijft alleen een lege cel weg. Kosten en belasting
  bij een losse geldregel vielen ook weg en gaan nu mee. De DEGIRO-lezer geeft nul eveneens door.
- **R3-F2, toets in Analyse.** Noemen beide kanten een nota of order, dan moeten die gelijk zijn. Een bedrag dat niet nul is, moet ook
  gelijk zijn aan de waarde in dezelfde valuta. Noemt één kant een nota of order, dan moet die bij de waarde van haar eigen regel passen.

### Vierde ronde

- **R4-F1: “een geldregel heeft maar één dag”.** De DEGIRO-lezer gaf bij een losse geldregel alleen de boekdatum door. Analyse vergeleek al
  twee datums, maar kreeg de valutadatum niet. Zij gaat nu mee. De controle van alle geldregels gaf nog één plek: bij een ING-regel uit
  Beleggingen zonder aantal las de lezer de boekdatum wel, maar liet Analyse haar weg. Ook die telt nu mee.

| Regel | Datums die de toets bereiken, ook na opslag |
|---|---|
| DEGIRO, losse geldregel en onbekende omschrijving | Boekdatum en valutadatum |
| ING Geld | Datum (boekdatum) en waarderingsdatum |
| ING Beleggingen, onbekende soort zonder aantal | Transactiedatum, valutadatum en boekdatum |
| De wisselregels zelf | ING: transactiedatum, valutadatum en boekdatum. DEGIRO noemt er maar één |

### Vijfde ronde

- **R5-F1: “wat na een onleesbaar veld komt, doet er niet toe”.** De lezers stopten bij het eerste ontbrekende veld. Bij ING gingen zo de
  valutadatum (zonder transactiedatum) en beide datums (zonder naam) verloren, terwijl de boekdatum wel doorging. Analyse zag dan alleen
  een latere dag. Bij DEGIRO vielen door een fout in ISIN, boekdatum of tijd beide datums weg. Nu lezen beide lezers elke datum apart,
  vóór de controles. DEGIRO bewaart zo ook tijd, valuta en bedrag van een onbekende geldregel. De foutmelding en de status
  “Te controleren” blijven. De toets in Analyse en de herkenning zijn niet gewijzigd.

**Wat de bron bewijst.** Een geldregel hoort bij de wissel als zij op een transactie-, boek- of valutadag van de wissel valt en de volledige
naam uit de export of het overzicht, of een van beide ISIN's, noemt. Een afgekorte of anders gespelde naam bewijst dat verband niet.

## Bewijs

| Proef | Invoer en route | Uitkomst |
|---|---|---|
| ING, acceptatietest 1 | Nagemaakte exports via controle en bevestiging, met database en echt bericht | Beginstand 10, wissel, verkoop in augustus. Eén periode van 31-12-2024 tot 12-8-2025. Herhaling wijzigt niets. Het overzicht van eind 2024 sluit later los nog aan bij het oude ISIN |
| ING, acceptatietest 2 | Aankoop uit 2023 bij het oude aandeel, 3 stuks op een tweede rekening | 10 bij de opvolger met dezelfde boeking, 3 blijven staan. Zonder bijboeking, met 9 stuks of zonder een van de overzichten blijft alles open |
| DEGIRO, acceptatietest 3 | Volledige historie, wissel zonder Order ID | Eén positie van 10. Zonder het eerste of het laatste overzicht open. Met DE000A3CQWS0 als bijboeking blijven beide regels open |
| Scherm | Draaiende app, echte Eurex-opvraag en noteringkeuze, 1200 en 360 px | Wissel, bronregels, bevestiging en link naar oude analyse, beslissing en lijst werken. Geen horizontale overloop in het importoverzicht |
| Lezer | 28 echte berichten | Barrick, Douglas, Exxon Mobil, Fresenius en Sysco administratief. Splitsingen, overnames en kapitaalwijzigingen niet |
| Onafhankelijk (monitor) | Zes gemaskeerde echte ING-exports en vier historische overzichten, backendversie 8eff8779c9f93147 | Eén juiste wissel, alle controles sluiten aan, ook los na bewaren. Herhaling geeft nul nieuwe boekingen |

Op de herstelde versie (575 backendtests, typecontrole en architectuurcontrole zonder fouten):

| Proef | Invoer | Uitkomst |
|---|---|---|
| R1-F1 | Echt bericht van 9 mei 2025, ING-bijboeking “Ruil met bijbetaling” met EUR −50, en een gewone deponering met EUR −50 | Beide regels open. Het detail toont “Waarde in de export” met het bedrag, ook op 360 px |
| R1-F1, geldregel | Losse ING-geldregel “Ruil met bijbetaling Barrick Mining” op die dag | Open met die omschrijving als reden. Een algemene overschrijving houdt niets tegen |
| R1-F2 | Eerst omgekeerd gekoppeld en bewaard, daarna beide overzichten | Open; de reden noemt het juiste ISIN. Na herstel van de keuzes is de wissel bewezen |
| R1-F3 | Toegestane zin noemt DE000A3CQWS0, de tabel CA06849F1080 | Open: “Het bericht spreekt zichzelf tegen” |
| R1-F4 | ING en DEGIRO | ING: export “Niet genoemd”, gekoppeld en nieuw ISIN apart. DEGIRO: het echte bron-ISIN. Status uit Analyse |
| Bestaande proeven | ING en DEGIRO, met controle van eind 2024 na opslag en herhaalde import | Alles sluit aan, geen nieuwe boekingen |
| Relaties | Echte berichten over Barrick, Douglas, Exxon Mobil, Fresenius en Sysco | Alle vijf administratief en zonder tegenspraak |

Na de tweede ronde (579 backendtests en architectuurcontrole zonder fouten). De nieuwe proeven falen op de versie ervoor:

| Proef | Invoer | Uitkomst |
|---|---|---|
| R2-F1 | Geldregel “Ruil met bijbetaling Barrick Mining” EUR −50, samen met de stukken bevestigd, daarna de overzichten. Ook met het geld als eerste import | Beide wisselregels blijven open en noemen de geldregel |
| R2-F1, geld als laatste | Dezelfde geldregel na een verwerkte wissel | De geldregel staat open en verwijst naar de wissel. De wissel zelf wordt niet teruggedraaid |
| R2-F1, dagen | Geld op boekdag of valutadag, en zes weken later | Open bij de eerste twee; zes weken later houdt niets tegen |
| R2-F2 | Waarde EUR −200 en 200, nota 200 en 250. Ook nota 250 aan beide kanten, en alleen nota's van 200 en 250 | Open; de reden noemt de nota en het detail krijgt elk bedrag. Gelijke nota's van 200 houden niets tegen |
| R2-F3 | Aankoop van 1-12-2024, gekozen CA0679011084, samen met de wissel | Gekoppeld CA0679011084, na de wissel CA06849F1080. Ook bij herhaalde import en zolang de opvolger op een notering wacht |
| Herhaling | Alle bestanden met een gewone overschrijving nogmaals, omgekeerd | Geen wijziging |

Na de derde ronde (582 backendtests, typecontrole en architectuurcontrole zonder fouten). De nieuwe proeven falen op de versie ervoor:

| Proef | Invoer | Uitkomst |
|---|---|---|
| R3-F1 | EUR −50 met “(Barrick Mining)” en met CA06849F1080 in de omschrijving: alles samen, in stappen, geld eerst en geld na een verwerkte wissel | Open op elke route, met de geldregel als reden |
| R3-F1, schrijfwijzen | “Barrick-Mining/EUR”, “BÁRRICK GOLD” met leestekens, een ISIN in groepen of tegen een woord aan, en een DEGIRO-regel met alleen het ISIN | Open |
| R3-F1, geen verband | “Rente Barrick”, een ander ISIN, een geldregel van nul zonder kosten | De geldige wissel blijft werken. Een geldregel van nul met EUR 5 kosten houdt haar open |
| R3-F2 | Waarde EUR −200 en 200, nota 200 en 0. Ook nul tegenover een lege cel | Open; reden en detail noemen de nul |
| R3-F2, geldige wissel | Nota 0 aan beide kanten, nota 200 aan beide kanten, en elke bedragkolom “0,00” met of zonder valuta | Wissel bewezen |
| Eerder | Bijbetaling in de regel zelf, nota 250, en de drie acceptatieproeven met hun negatieve varianten | Ongewijzigde uitkomst |

Na de vierde ronde (586 backendtests en architectuurcontrole zonder fouten). De twee nieuwe proeven falen op de versie ervoor:

| Proef | Invoer | Uitkomst |
|---|---|---|
| R4-F1 | DEGIRO, EUR −50 “Bijbetaling CA06849F1080”, geboekt 12 mei met valutadatum 9 mei, samen en in stappen | Wissel open met de geldregel als reden, stand onbekend, controle van eind mei sluit niet aan |
| R4-F1, na de wissel | Dezelfde regel na een verwerkte wissel | De geldregel staat “Te controleren” |
| R4-F1, ING | Onbekende soort zonder aantal, alleen de boekdatum op 9 mei. Daarna met boekdatum 20 juni | Open op 9 mei; op 20 juni blijft de wissel geldig |
| Eerder | Bijbetaling, nota en nul, en de drie acceptatieproeven met hun negatieve varianten | Ongewijzigde uitkomst |

Na de vijfde ronde (588 backendtests en architectuurcontrole zonder fouten). De nieuwe proef faalt op beide routes op de versie ervoor:

| Proef | Invoer | Uitkomst |
|---|---|---|
| R5-F1 | ING “Bijbetaling” EUR −50 zonder transactiedatum, geboekt 12 mei, valutadatum 9 mei, samen en in stappen | Beide wisselregels en de geldregel open. Melding “De transactiedatum ontbreekt.” blijft. Stand onbekend, controle sluit niet aan |
| R5-F1, ING zonder naam | ISIN in het type, alleen transactie- of valutadatum op 9 mei | Open |
| R5-F1, DEGIRO | Tijd, ISIN of een van beide datums onleesbaar, andere datum op 9 mei | Open |
| Grens | Alle leesbare datums op 20 juni, bij beide brokers | De geldregel staat open, de wissel blijft geldig |
| Eerder | Datumproeven en de drie acceptatieproeven met hun negatieve varianten | Ongewijzigde uitkomst |

In de tweede tot en met vijfde ronde is het scherm niet opnieuw in een browser geopend. Alleen een gegevenstype in de schermcode wijzigde, omdat een
nul zonder valuta kan voorkomen. De velden zijn in het antwoord van de app getoetst.

De nagemaakte ING-exports gebruikten eerst de soorten “Lichting” en “Deponering”, die niet in de bronproef staan. Zij zijn vervangen
door de bewezen soorten “Overboeking effecten buiten ING” en “Deponering effecten”.

De monitor herhaalde de proef met de gemaskeerde echte ING-exports na de eerste ronde (backendversie 6f7840c28fabeb7c): één juiste
wissel, alle vier de controles juist na opslag en nul nieuwe boekingen. Na de vierde
ronde (backendversie 4495b3ffef0459c3) bevestigde de monitor met de gemaskeerde echte exports van beide brokers opnieuw alle ING-controles,
ook de historische, en de DEGIRO-eindstanden van 2025 en 2026, voor en na opslag. Alleen ING bevat de echte wissel. Het herstel van de
vijfde ronde is van daarna.
In de proef van de monitor kregen twee andere namen zonder ISIN een testnotering; hun identiteit is daarmee niet bewezen.

Ook los beproefd, niet als test bewaard: alle volgorden van de bestanden, open regels van een eerdere import die later bewijs krijgen,
een opvolger zonder notering, een splitsing op twee rekeningen, een opvolger met eigen oudere historie (blijft open), een open
verkoop onder de oude naam (blijft open) en een onbereikbare bron (blijft open).

## Grenzen

- Noemt ING bij een echte wissel een nota of order die niet wegvalt, dan blijft de wissel open en noemt de reden het bedrag.
- Geldregels uit een import van vóór deze versie zijn niet bewaard. Alleen opnieuw toevoegen van die geldexport maakt ze tegenbewijs.
- Een geldregel telt alleen met de volledige naam of een van beide ISIN's. Een bijbetaling met een afgekorte naam, of zonder naam, is niet
  te herkennen. Een naam van één gewoon woord kan een wissel onnodig openhouden.
- Vallen alle datums van een geldregel buiten de dagen van de wissel, dan telt zij niet als tegenbewijs, ook als zij het aandeel noemt.
  Een bijbetaling van 12 mei met valutadatum 12 mei houdt een wissel van 9 mei dus niet tegen.
- Een onleesbare regel met een aantal telt zelf niet als geldregel. Staat zij zonder naam in de export, met het ISIN alleen in de omschrijving
  of met een onjuist ISIN, dan blijft zij open en is de eindstand onzeker, maar houdt zij de wissel niet tegen. Dat geldt bij ING ook voor een
  regel zonder naam met te weinig kolommen.
- Is één van twee datums op een geldregel ingevuld maar onleesbaar, dan telt alleen de leesbare.
- Een open mutatie uit een eerdere AIMM-versie mist soort en bedrag. De reden vraagt dan de export opnieuw toe te voegen.
- Alleen wissels die Eurex meldt, zijn te herkennen. Andere blijven ter beoordeling.
- Noemt een verder administratief bericht ook iets anders, zoals een wijziging in een mandje (Schaeffler), dan blijft de wissel open.
- Is bij het oude aandeel een overboeking tussen rekeningen geboekt, of heeft het nieuwe ISIN al eigen historie van vóór de wissel, dan
  voegt AIMM niets samen en zegt het waarom.
- Staat een aankoop onder de oude naam nog zonder aandeel open, dan kiest de belegger eerst dat aandeel. Het oude ISIN staat dan als
  kandidaat klaar, ook zonder notering.
- De teksten van de adviezen S5 en S6 waren voor de bouwer niet te vinden. Verwerkt is wat de aanwijzing noemt: ontbrekend bewijs
  wordt benoemd en een peildatum vóór de wissel klopt ook na opslag.
