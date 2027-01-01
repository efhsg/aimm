# Verslag Mijn aandelen: CSV van ING Nederland

## Resultaat

De belegger kiest **Mijn aandelen → CSV importeren → ING** en doorloopt dezelfde drie stappen als bij DEGIRO, op desktop en telefoon.
Bij een regel zonder ISIN kiest hij zelf het aandeel uit kandidaten met naam, ticker, beurs, valuta en ISIN. Laat hij de regel open, dan is de stand van elke kandidaat onzeker, met het bevestigde aantal ernaast.
Een verkeerde keuze herziet hij via **⋮ → Transacties → Ander aandeel kiezen**. Vooraf staan de gevolgen voor beide aandelen er.

## Keuzes

- **Normalisatie leest** ([ing.py](../../../../backend/aimm/normalisatie/lezers/ing.py)): Beleggingen met 31 of 29 kolommen en Geld met 12. Wat zij met DEGIRO deelt, staat in [brokercsv.py](../../../../backend/aimm/normalisatie/lezers/brokercsv.py).
- **Analyse beslist** ([bronimport.py](../../../../backend/aimm/analyse/bronimport.py)): welke regels bij elkaar horen, wat een keuze raakt en of een verhuizing kan. Verhuizen is alles of niets. Een boeking houdt haar nummer en dus haar bronverwijzingen.
- **De keuze staat bij de bronregel**, niet in een aparte lijst. Een eerdere keuze bij dezelfde omschrijving is alleen een voorstel.
- **Geen stille notering.** Een gevolgd aandeel houdt zijn eigen notering. Bij een nieuw aandeel volgt de bestaande noteringkeuze.
- **Uitkering zonder inhouding** boekt AIMM pas als dividend na bevestiging door de belegger. Sluiten orderbedrag, inhouding en nota niet op elkaar aan, dan blijft het bruto bedrag open.
- [design.md](../../../../docs/ontwerp/design.md#mijn-aandelen) en de README zijn bijgewerkt.

## Bewijs

Versie: `cd backend; sha256sum aimm/{analyse/{__init__,bezit,bronimport},app,normalisatie/{__init__,lezers/{brokercsv,degiro,ing}},opslag}.py | sha256sum`. De versie na de vier herstelrondes hieronder begint met `e41e1a3770d408d9`.

### Echte exports, door de monitor (acceptatie 1)

De monitor beproefde drie eerdere versies en herhaalde alles op `ded0127a9e053661`, de versie na het herstel van R3, in een eigen worktree met eigen PostgreSQL. Invoer: de zes gepseudonimiseerde exports en de standen uit drie historische overzichten, begin eind 2024.
Route: `controleer_import` en `bevestig_import` in een teruggedraaide transactie, met expliciet gekozen koppelingen.

| Proef | Uitkomst volgens de monitor |
|---|---|
| Beide jaareinden, vóór en na opslag, samen en per jaar | Alle bevestigde standen exact per ISIN. Bij bekende effecten zijn alleen posities met een onbewezen overdracht onzeker |
| Koop, verkoop, kosten, bruto dividend en inhouding | Exact per ISIN, datum, aantal, bedrag en valuta, elk met bron. Uitkeringsrechten voegen geen stukken toe |
| Annuleren | Geen boeking |
| Herimport omgekeerd, overlap en deelbestanden | Nul nieuwe boekingen |
| Tweede rekening | Overlap gemeld, bevestiging per bestand vereist |

**Begrenzing.** Dit bewijst de backend, niet de browser of de zoekfunctie. De proefnoteringen kregen de werkelijke ISIN's. Voor posities die niet te herleiden waren, is geen ISIN of tegenrekening ingevuld.

**Na deze proef gewijzigd:** `ing.py` en `bezit.py`, voor R4-F1 hieronder. De lezer geeft bij een geldregel ook de handelsrichting door; wat zij verder leest, is gelijk. Analyse gebruikt die richting alleen voor wat zeker blijft zolang een regel openstaat. De echte exports zijn in deze stap niet herhaald.

### Fictieve invoer

Eigen testomgeving, 1 januari 2027, op `5580a083`. A is via de functies van de applicatie met opslag in PostgreSQL, B in Chromium met de echte zoekfunctie.

| Proef | Uitkomst |
|---|---|
| Acceptatie 2, één regel naar A, één open (A, B) | Eén stuk A bevestigd, stand onbekend, melding met alle kandidaten, GOOG niet toegevoegd. Na zelf toevoegen zijn beide onzeker. Met een latere koop: 2 stuks A zeker, stand onzeker (A) |
| Acceptatie 2, C en A, herimport en deelbestand (A) | Elke klasse op 1. Het deelbestand laat alleen de koppeling open. Met twee nummers herkent AIMM elke regel, ook los en in de andere indeling |
| Acceptatie 2, herzien (A, B) | A: 1 → 0 en C: 1 → 2, gelijk na herimport (A). Koop, kosten en verkoop verhuizen samen; alleen de koop of alleen de verkoop wordt geweigerd zonder wijziging (A). In B verhuist één van twee stukken A naar het nieuwe aandeel C, met noteringkeuze: 1 en 1 |
| Acceptatie 3 (A, B) | Handmatige koop gekoppeld, ING 50 van 150. Na de verkoop blijft 100 bij DEGIRO. Herimport nul (A) |
| Geld zonder Beleggingen, daarna aangevuld (A) | Eerst geen stukken en een verzoek om de export Beleggingen. Daarna één transactie, geen dubbele kosten |
| Deponering, omzetting, verkoop zonder stukken (A) | Blijven open. Een overboeking is te koppelen. Andere aandelen blijven bruikbaar |
| Perioden (B) | Zonder grenzen “Dekking onbekend”. Met grenzen staat april 2026 als gat in stap 1 en 3 |
| Zoeken mislukt (B) | Melding en “Opnieuw zoeken”; daarna twee kandidaten. Zoeken op ISIN vindt ASML |
| Verkeerd bestand (A, B) | Betaalrekening, positieoverzicht en onbekende indeling geweigerd, met het bestand dat wel kan |

Op 390 px schuift geen van de drie stappen of de lijst zijwaarts. De uitvoer van de DEGIRO-lezer is op fictieve invoer gelijk aan die van vóór de splitsing.
`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (12), net als de typecontrole en de webbouw. De architectuurcontrole meldt geen schendingen. De volledige testreeks is in deze stap niet gedraaid.

Er kwamen twee tests bij voor fouten die stil een verkeerd aantal geven: alleen de belegger beslist zonder ISIN, en een herziene keuze verhuist alles of niets.

## Afwijkingen van de klikproef

- De kandidaten komen uit de zoekfunctie. Bij *Alphabet* zijn dat er vijf, ook een Canadees certificaat en twee andere effecten, in plaats van alleen klasse A en C.
- De beurs heet “Verenigde Staten”, zoals elders in AIMM, en niet Nasdaq.
- Andere regels met dezelfde omschrijving zijn bij de keuze aan te vinken. Standaard geldt de keuze voor één regel.

## Herstel van R1-F1 tot en met R1-F4

Vastgelegd vóór de codewijziging.

| Aanname die niet klopt | Waar zij besliste |
|---|---|
| **F1. Een open regel heeft een vaste plaats binnen haar dag.** | `_loop` en `_zet_open` in `bezit.py` trokken een mogelijke verkoop alleen aan het begin van de dag af. Wat er dan nog niet was, werd nul. Een regel zonder datum kreeg zelfs een plaats vóór alle boekingen. |
| **F2. Een antwoord hoort bij de regel, los van het aandeel.** | Alle antwoorden over eigen invoer: koppelen, apart opnemen, kosten, losmaken en opnieuw opnemen. Bij het herzien van een verwerkte regel werd de eigen invoer bij het nieuwe aandeel helemaal niet vergeleken (`_verhuis`). |
| **F3. Een sluitend bedrag is genoeg om twee regels te koppelen.** | `_koppel_geld` keek niet naar de gekozen aandelen. Na koppeling bleef de oude keuze bij de afrekening staan en kon zij later weer meetellen. Zo hield ook een kostenverschil de koop tegen (F5). |
| **F4. Het scherm weet wat het zoeken opleverde.** | Het scherm koos de bewezen kandidaten en hun notering, besliste of de zoekactie volledig was en hield eigen zoekresultaten voor zichzelf. Analyse kende daardoor een andere verzameling dan de belegger zag. |

### Wat er nu beslist

- **F1.** Een mogelijke verkoop gaat vóór en na elke boeking van haar dag van de bevestigde stukken af, samen nooit meer dan haar eigen aantal. Zonder datum geldt dat voor elke dag. Vastgelegde standen worden opnieuw bepaald.
- **F2.** Elk antwoord over eigen invoer noemt het aandeel waarbij de vraag is gesteld (`voor`). Analyse gebruikt het alleen bij dat aandeel. Ook een verhuizing vergelijkt nu met eigen invoer bij het nieuwe aandeel. Gaat het om dezelfde boeking, dan verwijdert de belegger eerst zijn eigen boeking; anders neemt hij deze apart op.
- **F3.** Koos de belegger bij een koop of verkoop en haar afrekening een ander aandeel, dan blijven beide open, met de reden en beide namen. Bij gelijke bedragen gaat de transactie met hetzelfde aandeel voor. Zijn zij het eens, dan volgt de afrekening haar transactie en houdt zij geen eigen aandeel meer. Daarmee vervalt ook R1-F5: een kostenverschil houdt de koop niet meer tegen.
- **F4.** De applicatie zoekt (`/api/v1/import/kandidaten`) en ondertekent per zoekterm de bevestigde aandelen en of elke notering een ISIN kreeg. Het scherm geeft dat ongewijzigd door, ook bij een eigen zoekterm. Analyse maakt er één verzameling van voor scherm, standen en rekeningmelding. Alleen zoeken op de omschrijving zelf maakt haar volledig.

### Bewijs van dit herstel

Fictieve invoer, 1 januari 2027. A is via de functies van de applicatie met opslag in PostgreSQL, B in Chromium met de echte zoekfunctie.

| Proef | Uitkomst |
|---|---|
| F1: koop van één A en open verkoop van één Alphabet op één dag, in beide regelvolgordes (A) | Nul zeker, stand onbekend |
| F1, varianten (A) | Verkoop een dag later: nul. Verkoop een dag eerder: één. Twee gekocht, of al één in bezit: één |
| F2: “apart” bij A, daarna C met een eigen koop (A, B) | De vraag komt opnieuw. Ook een koppeling bij A geldt niet bij C |
| F2: verwerkte koop van A naar C met een eigen koop (A) | Geweigerd met de reden, standen gelijk. Na “apart” A 1 en C 2 |
| F3: Geld met A, daarna de koop met C (A, B) | Beide open, A en C onbekend. Na dezelfde keuze C één stuk en niets open; herimport nul. De koop later naar A verplaatsen geeft geen valse melding |
| F3: twee gelijke kopen bij A en C met elk een afrekening (A) | Elk één, niets open |
| F5: afrekening € 3 kosten, uitvoering € 2 (A) | Eén stuk, stand bevestigd |
| F4: zoeken op naam mislukt, daarna op ISIN gevonden en opengelaten (A, B) | De melding noemt klasse C en de onvoltooide zoekactie. C krijgt “Positie onbekend”. Een gewijzigde zoekuitkomst wordt geweigerd (A) |
| Acceptatie 2 en 3 opnieuw (A) | Zelfde uitkomsten als hierboven; de proef met losse ING-nummers is niet herhaald |

Op 390 px schuift stap 2 niet zijwaarts. `test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen, net als de typecontrole en de webbouw. De architectuurcontrole meldt geen schendingen. De volledige testreeks is niet gedraaid.
Eén test kwam erbij, voor F1, F2 en F3: die fouten geven stil een verkeerd aantal.

## Herstel van R2-F1 tot en met R2-F3

Vastgelegd vóór de codewijziging. De gedeelde aanname: **wat op één plek is uitgerekend, bewijst bezit of volledigheid.** Zij besliste op vier plaatsen.

| Plek | Wat daar te smal keek |
|---|---|
| `kandidaten` in `bronimport.py` | Alleen de regel zelf. Het scherm toonde per omschrijving de kandidaten van de laatste regel; een andere regel met dezelfde naam kreeg er geen (F1). |
| Bewaren van een gekozen regel | Met de keuze verdwenen haar kandidaten, zodat een latere regel met dezelfde naam ze niet meer kende. |
| `_zet_open` in `bezit.py` | Een mogelijke verkoop verbruikte haar ruimte bij de eerste boeking van de dag, vóór een splitsing en in oude stukken (F2). |
| `dekking` in `bronimport.py` | Alleen de bestanden van nu (F3). |

### Wat er na R2 beslist

- **R2-F1.** Analyse bepaalt de kandidaten per omschrijving op de rekening, uit alle bewaarde regels, zoekuitkomsten en keuzes samen. Voorstel, bewaarde onzekerheid en standen gebruiken die ene verzameling. Regels die al openstonden, krijgen nieuwe kandidaten erbij. Na een keuze blijven de kandidaten bewaard.
- **R2-F2.** Een open verkoop gaat pas van het bewezen aantal af als haar dag voorbij is. Tot dan toont de stand het laagste aantal dat nog mogelijk is. Bij een splitsing geldt het hoogste van oude en nieuwe eenheid. Dit vervangt de regel onder F1 hierboven. Zonder datum blijft de verkoop altijd mogelijk, maar kost zij niet meer al het bewezen bezit. Vastgelegde standen worden opnieuw bepaald.
- **R2-F3.** Opslag bewaart bij een bevestigde import de opgegeven periode per rekening en overzicht. Bronregels kunnen dat niet vervangen: hun datums bewijzen geen dekking en een lege maand heeft er geen. Analyse zoekt de gaten over alle perioden, in het voorstel en voor de melding boven de lijst. Dit lost ook R1-F6 op.

### Bewijs na R2

Zelfde omgeving en betekenis van A en B als hierboven, met fictieve invoer.

| Proef | Uitkomst |
|---|---|
| R2-F1: eigen stuk C, open koop van 9 januari met A en C, daarna een open verkoop van 6 januari zonder nieuwe zoekactie (A) | Beide kandidaten in het voorstel, C nul zeker in voorstel en opslag. Ook als de koop al aan A was toegewezen |
| R2-F1, omgekeerd: de bewaarde verkoop had nog geen kandidaten (A) | Zij krijgt ze zodra de koop ze oplevert |
| R2-F2: splitsing en open verkoop van één stuk op dezelfde dag (A) | 10 stuks, tien naar één: nul. 1 stuk, één naar tien: nul. 100 stuks, tien naar één: negen |
| R2-F3: januari tot maart en mei tot december apart (A, B) | April ontbreekt, in het voorstel en boven de lijst |
| R2-F3: aanvullen | Een lege export van april heft het gat op (A, B). April van Geld vult Beleggingen niet, en april met een regel uit januari telt niet (A) |
| Bewezen bezit elders (A) | Open verkoop van 50 Shell bij ING: de 100 bij DEGIRO blijven zeker |
| Acceptatie 2 geheel, ook met losse nummers, acceptatie 3 en de proeven van R1 (A) | Geslaagd |

Op 390 px schuift de lijst met de nieuwe melding niet zijwaarts. `test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (14), net als de typecontrole en de webbouw. De architectuurcontrole meldt geen schendingen. De volledige testreeks is niet gedraaid. Eén test kwam erbij, voor R2-F1 en R2-F2.

## Herstel van R3-F1

Vastgelegd vóór de codewijziging. De gedeelde aanname: **na het eerste open punt op een rekening hoeft een later open punt alleen nog mee te tellen als het bijzonder is.** Het eerste punt volstaat voor de melding, maar zegt niets over wat latere regels nog van de rekening af kunnen halen. Zij besliste in `bezit.py` op twee plaatsen.

| Plek | Wat daar misging |
|---|---|
| Keuze van de punten in `_Reeks` | Alleen het eerste punt, een strijdige koppeling en een regel zonder ISIN met een bekend aantal telden. Een latere verkoop zonder aantal viel weg, net als een latere open regel met een ISIN. |
| `_zet_open` naast `_zet_mogelijk` | Twee manieren om een afname te verwerken. Een afrekening van een koop kostte als eerste punt al het bewezen bezit en als later punt niets. |

### Wat er na R3 beslist

- Elk open punt telt mee voor wat zeker is. Het eerste bepaalt alleen nog de melding.
- Er is één manier om een afname te verwerken, zonder onderscheid per broker. Een regel zonder aandeel haalt er hoogstens haar eigen aantal af. Noemt zij geen aantal, dan kan zij alles betreffen wat er tot en met haar dag was. Een koop haalt niets weg.
- Een open regel bij een bekend aandeel kan ook de eigen boekingen tegenspreken. Daarom blijft er tot en met haar dag niets zeker, ook als zij niet de eerste is. Dat kan het zekere aantal verlagen waar een rekening meer van zulke regels heeft.
- Wat na die dag is gekocht of op een andere rekening staat, blijft zeker. Vastgelegde standen worden opnieuw bepaald.

### Bewijs na R3

Zelfde omgeving en fictieve invoer. Steeds één eigen stuk Alphabet C van 2 januari bij ING, met A en C als kandidaten.

| Proef | C zeker, in voorstel en opslag |
|---|---|
| Reviewproef: open koop van 5 januari, daarna apart een Geld-afrekening van een verkoop op 8 januari (A) | 0. Op het scherm (B) “Positie onbekend” en niet onder **In portefeuille** |
| Dezelfde twee in omgekeerde volgorde aangeleverd (A) | 0 |
| Alleen de open koop, alleen een Geld-afrekening van een koop, of beide (A) | 1 |
| Reviewproef met drie stuks C bij DEGIRO (A) | 3 |
| Reviewproef met een eigen koop van één stuk op 9 januari (test) | 1 |
| De proeven van R1 en R2, acceptatie 2 en 3 opnieuw (A) | Geslaagd |

`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (14) en de architectuurcontrole meldt geen schendingen. De bestaande test voor R2-F1 en R2-F2 dekt nu ook R3-F1. Een open regel met een ISIN als tweede punt is niet apart beproefd. De volledige testreeks is niet gedraaid.

## Herstel van R4-F1

Vastgelegd vóór de codewijziging. De gedeelde aanname: **het teken van een bedrag zegt of stukken erbij kwamen of eraf gingen.** Een bedrag is netto. Bij de verkoop van een kleine restpositie kunnen de kosten hoger zijn dan de opbrengst, en dan wordt er geld afgeschreven.

| Plek | Wat daar misging |
|---|---|
| `_hoogstens_eraf` in `bezit.py` | Een negatieve afrekening gold als koop en haalde dus niets weg. Dit is de enige plek waar Analyse uit een bedrag een handelsrichting afleidde. |
| `_geld` in `ing.py` | De lezer herkende koop en verkoop in de omschrijving, maar gaf die richting niet als eigen gegeven door. |

### Wat er na R4 beslist

- Normalisatie geeft bij een geldregel de richting door zoals de bron die noemt: koop of verkoop (`richting`). Een koop waarvoor geld binnenkomt, kan een tegenboeking zijn en krijgt geen richting.
- Analyse leidt geen richting meer af uit een bedrag. Zonder aandeel en zonder aantal haalt alleen een regel met richting koop niets weg. Een verkoop of een onbekende richting kan alles betreffen, bij elke broker. Dit vervangt de regel over betaalde afrekeningen uit het herstel van R3. Vastgelegde standen worden opnieuw bepaald.

### Bewijs na R4

Zelfde omgeving, route (A) en beginsituatie als bij R3: één eigen stuk C van 2 januari bij ING. Eerst op de oude code gedraaid: daar bleef in de reviewproef één stuk zeker.

| Proef | C zeker, in voorstel en opslag |
|---|---|
| Reviewproef: open koop van 5 januari, daarna een Geld-verkoop van 8 januari met € 1 afschrijving en € 2 kosten | 0 |
| Dezelfde twee omgekeerd aangeleverd, of alleen die verkoop | 0 |
| Geld-verkoop met € 90 opbrengst, in beide volgordes (R3-F1) | 0 |
| Geld-koop waarvoor € 90 binnenkomt | 0 |
| Open koop, Geld-koop met € 90 afschrijving, of beide | 1 |
| Reviewproef met drie stuks C bij DEGIRO | 3 |
| De proeven van R1 en R2, acceptatie 2 en 3 opnieuw | Geslaagd |

`test_bronimport.py` en `test_bezit.py` slagen (11) en de architectuurcontrole meldt geen schendingen. De bestaande test voor R2 en R3 leest nu fictieve geldregels via de ING-lezer en dekt ook R4-F1. Het scherm is niet gewijzigd en niet opnieuw bekeken; bij R3 stond C met nul zekere stukken niet onder **In portefeuille**. De volledige testreeks is niet gedraaid.

## Open

- **Namen uit de export.** De zoekfunctie vond bij “ALPHABET INC CL C” niets. De regel blijft dan open en de belegger zoekt op ISIN of bedrijfsnaam. Hoe vaak dit bij echte ING-namen gebeurt, is niet gemeten.
- **Een verkeerd opgegeven periode** is na bevestiging niet in te trekken. Een te ruime periode kan zo een gat verbergen. AIMM weigert alleen wat aantoonbaar niet klopt: regels buiten de periode, een einde vóór het begin of een einde na vandaag.
- **De dag van een splitsing** komt uit de eigen boeking. Wijkt die af van de dag waarop ING haar verwerkte, dan rekent AIMM een open verkoop daartussen in de verkeerde eenheid.
- **Nog nooit gevonden kandidaten** blijven buiten beeld. Is er bij een naam niets gezocht of gevonden, dan blijft bezit met een andere naam zeker en meldt de rekening alleen de open regel.
