# Verslag Mijn aandelen: CSV van DEGIRO

## Resultaat

De belegger kiest **Mijn aandelen → CSV importeren**, ook bij een leeg overzicht, en doorloopt Bestanden, Controleren en Bevestigen, op desktop en telefoon.
Vóór bevestiging staat per aandeel wat er op de rekening en bij alle brokers samen verandert. Daarna noemt **⋮ → Transacties** per boeking DEGIRO · CSV, de rekening, het overzicht, het bestand en de regel.
Wat de bron niet bewijst, blijft open en is later te hervatten.

## Keuzes

- **Normalisatie leest** ([degiro.py](../../../../backend/aimm/normalisatie/lezers/degiro.py)). De kolommen bepalen het overzicht, niet de bestandsnaam. Alleen een Order ID of uitvoeringsplaats bewijst een uitgevoerde order.
- **Analyse beslist per regel** ([bronimport.py](../../../../backend/aimm/analyse/bronimport.py)). Zij gebruikt voor standen dezelfde regels als handmatig boeken ([bezit.py](../../../../backend/aimm/analyse/bezit.py)). Een bronregel is dezelfde als haar bronvelden gelijk zijn;
  gelijke regels binnen één bestand tellen elk mee.
- **Opslag bewaart** die bronregels, hun koppeling met boekingen en de open regels in één transactie met de boekingen. Een open mutatie in stukken maakt de stand onbekend, met de laatst bevestigde stand erbij.
- **Bevestigen geldt voor het getoonde voorstel.** Is er intussen iets gewijzigd, dan wordt er niets opgeslagen, staat het nieuwe voorstel er en vervallen de vinkjes.
- **Bestanden blijven in het tabblad** en gaan bij elke controle opnieuw mee. De server bewaart geen bestand, alleen de bronregels bij een boeking, koppeling of open punt. Bij herladen begint de import opnieuw.
- [design.md](../../../../docs/ontwerp/design.md#mijn-aandelen) en de README zijn bijgewerkt.

## Bewijs

### Echte exports, door de monitor

De monitor beproefde de vier echte CSV's en drie portefeuillebestanden buiten deze werkmap, via de controle- en bevestigingsfuncties van de backend, met teruggedraaide transacties. De orderreferenties waren vaste fictieve waarden en de ISIN's waren vooraf geregistreerd.
Dat bewijst de backend, niet de browser of het kiezen van een notering.

| Proef | Uitkomst |
|---|---|
| Beide jaareinden, voorstel en opgeslagen stand | Per ISIN exact, nul verschillen. Annuleren wijzigde niets |
| Daarna het jaarpaar, en alles in omgekeerde volgorde | Nul nieuwe boekingen |
| Koop, verkoop, kosten met AutoFX, dividend, belasting en tegenboeking | Exact gelijk aan de bronregels. Elke boeking heeft een bron. De belasting is samen nul |
| Tweede rekening | Overlap gemeld, bevestiging per bestand nodig |
| Eén uitvoering vooraf zelf geboekt en gekoppeld | Geen extra uitvoering, beide jaarstanden exact |
| Open gebleven | Alleen “Kapitaalsuitkering” |

Versie: `cd backend; sha256sum aimm/{analyse/{__init__,bezit,bronimport},app,normalisatie/{__init__,lezers/degiro},opslag}.py | sha256sum` begint met `3581f70f6603320d`. De eindversie begint met `357e73ed0db55a2d`.
Het verschil zit alleen in `bronimport.py`: beide kanten van een splitsing zijn na een open regel te koppelen, en een dubbele zin in een reden vervalt. De monitor herhaalde de bronproef daarop met dezelfde uitkomsten.

### Fictieve invoer

Eigen testomgeving, 31 december 2026. A is via de routes van de applicatie, B in Chromium.

| Proef | Uitkomst |
|---|---|
| Acceptatie 3 (A, B) | Eén verkoop gekoppeld, één nieuw: DEGIRO 50 → 0, samen 100 → 50. Herhaling nul. Handmatige verkoop van 100 verklaart beide, ook omgekeerd. 101 verkopen: 1 stuk tekort, standen intact |
| Acceptatie 4 (A) | Alleen de afboeking van 213: oude positie onbekend, laatst bevestigd 213. Met beide kanten en ASML: alleen 2 ASML erbij. Beginpositie 213 op het nieuwe ISIN geldt alleen daar |
| Mogelijke wissel (B) | Beide kanten met ISIN, aantal en regel. Na gedeeltelijke import staan de open regels boven de lijst en zijn ze te hervatten |
| Acceptatie 5 (A, B) | Splitsing 10:1 geboekt, beide regels gekoppeld: Al verwerkt, stand 10. Herimport gelijk (A) |
| Rekeningproef (B) | Tweede rekening: 3 van 3 en 3 van 4 regels staan al op Privé. Eén bestand bevestigd, terug naar Privé: nul vinkjes. Daarna nul nieuwe boekingen |
| Tussentijdse wijziging (B) | Geweigerd, nieuw voorstel zichtbaar, vinkjes vervallen |
| Nieuw aandeel (B, 390 px) | Leeg overzicht, notering van ASML via de zoekfunctie gekozen, beginpositie 5 en verkoop 3 geven 2 stuks |
| Gewijzigde regel, verwijderde boeking, strijdige bestanden (A) | Verschil getoond, boeking blijft weg tot opnieuw opnemen, strijdige regels blijven open |
| 1.000 transactieregels (A) | Voorstel in ongeveer één seconde; langzamer als alles één aandeel betreft, zie Open |

Op 390 px schuift geen stap zijwaarts. `test_bezit.py`, `test_aandelen.py` en de nieuwe `test_bronimport.py` slagen, de webbouw met typecontrole slaagt en de architectuurcontrole meldt geen schendingen. De volledige testreeks is in deze stap niet gedraaid.

`test_bronimport.py` bevat twee tests voor fouten die stil een verkeerd aantal geven: gelijke uitvoeringen en eigen invoer tellen één keer, en stukken zonder order worden geen handel.

## Afwijkingen van de klikproef

- Bedragen staan als “31,00 EUR”, zoals in Transacties. Ingehouden belasting staat positief en een tegenboeking negatief.
- “Nieuwe boekingen” telt kosten apart, omdat Transacties ze ook apart toont. De klikproef komt op 4 en AIMM op 5.
- “CSV importeren” staat als link onder “+ Aandeel”, zodat de bovenrand op één regel past.

## Herstel van R1-F1 tot en met R1-F6

De zes bevindingen volgen uit drie aannames die niet kloppen. Vastgelegd vóór de codewijziging.

| Aanname | Waar zij besliste |
|---|---|
| **1. Wat eenmaal is beoordeeld, blijft beoordeeld.** | Een open bewaarde regel werd bij hervatten niet meer met eerdere versies vergeleken (`_gewijzigd`, F1). Een koppeling met een splitsing of overboeking gold zolang de boeking bestond, ook na een correctie (`Bezit.alle`, `wijzig_bezit`, `open_rekeningen`, F6). Een afrekening die een uitvoering al verklaarde, werd niet bewaard, zodat een tweede bij hervatten dezelfde uitvoering kon gebruiken. |
| **2. Gelijkenis bewijst een paar.** | `_dekt` gebruikte één uitvoering of kostenpost voor meer regels en keek niet naar de valuta (F2). Eigen kosten van dezelfde dag werden zonder keuze gekoppeld (F4). Een afrekening zonder transactieregel kon een boeking gebruiken die al bij een andere order hoorde. |
| **3. De eerste post spreekt voor de hele regel.** | Terugkeer na verwijderen (`_al_verwerkt`), de vraag naar eigen invoer (`_vraag_eigen`), de status en de telling (`_boek`, `importvoorstel`) en het label “Alleen koppelen” in stap 3 (F3, F5). |

### Wat er nu beslist

- **F1.** Een open bewaarde regel wordt bij elke controle opnieuw vergeleken met eerdere versies en met andere open regels. Alleen de keuze van de belegger neemt de twijfel weg. Twee regels gelden als aparte uitvoeringen als zij ooit samen in één export stonden; Opslag bewaart dat bij de regel (`naast`).
- **F2.** Elke uitvoering en elke kostenpost verklaart één regel uit het rekeningoverzicht, binnen dezelfde order, dag en valuta. Alleen een rest die samen precies even groot is, hoort ook bij elkaar. Wat overblijft, staat onder Te controleren en maakt bij een afrekening de stand onbekend. Verklaarde afrekeningen en kosten worden bewaard, zodat dit bij hervatten zo blijft.
- **F3.** Elke post houdt haar eigen koppeling. “Opnieuw opnemen” voegt alleen toe wat ontbreekt en is er ook als alleen de kosten weg zijn.
- **F4.** Eigen kosten worden nooit vanzelf gekoppeld. Stap 2 toont beide bedragen en vraagt “Aan deze kosten koppelen” of “Kosten apart opnemen”.
- **F5.** Analyse geeft per post het gevolg: nieuw, gekoppeld of ongewijzigd. De telling en stap 3 volgen daaruit. Een gekoppelde transactie met nieuwe kosten staat onder Nieuw. “Gekoppeld” telt nu per boeking in plaats van per regel.
- **F6.** Opslag levert de bronregels met hun koppeling. `open_punten` in [bezit.py](../../../../backend/aimm/analyse/bezit.py) toetst die bij elke stand en elke correctie, ook in de voorvertoning. Klopt de boeking niet meer met de bron, dan is de stand onbekend met de reden. Herstelt de belegger zijn boeking, dan klopt de koppeling weer zonder nieuwe import.

### Bewijs van dit herstel

Fictieve invoer via de routes van de applicatie, 31 december 2026. Bij elke bevestiging zijn ook het getelde aantal boekingen en de getoonde stand vergeleken met wat daarna was opgeslagen: steeds gelijk.

| Proef | Uitkomst |
|---|---|
| F1: koop van 2 tegen € 31, daarna dezelfde order tegen € 32 | Blijft open, ook na hervatten. “Gewijzigd” geeft 2 stuks, “apart” 4. Twee strijdige bestanden blijven na hervatten allebei open. Twee koersen binnen één export zijn twee uitvoeringen |
| F2: één koop, twee afrekeningen | Eén verklaard, één open, stand onbekend, ook na hervatten. Met de ontbrekende koop erbij: 4 stuks, niets open. Een afrekening op een andere dag blijft open |
| F2: kosten | Eén keer verklaard. Een tweede gelijke post en een bedrag in USD blijven open. € 1 en € 2 verklaren samen € 3 |
| F3: koop, kosten of beide verwijderd en teruggezet | Steeds één koop en één kostenboeking. Herimport nul |
| F4: eigen kosten van € 5, bron € 3 | Vraag gesteld, ook als alleen de kosten zelf waren geboekt |
| F5: eigen koop zonder kosten gekoppeld | 1 nieuw en 1 gekoppeld, gelijk aan de opslag |
| F6: splitsing 10:1 naar 5:1, naar een andere dag of verwijderd, andere beginpositie, eerdere koop erbij geïmporteerd | Stand onbekend en twee regels open. De voorvertoning zegt dit vooraf. Terug naar 10:1 geeft weer 10 |
| Acceptatie 3 en de afboeking met bijboeking uit 4 | Ongewijzigd: 50 gekoppeld en 50 nieuw geeft 0, 100 verklaart beide, 101 komt 1 tekort, de wissel blijft open |
| Browser, F4 en F5 op 1280 en 390 px | Vraag, keuze, voorstel en bevestiging kloppen. Niets schuift zijwaarts |

`test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen (10 tests), de webbouw met typecontrole slaagt en de architectuurcontrole meldt geen schendingen. De volledige testreeks is niet gedraaid.
Er zijn twee tests bij en één is uitgebreid, voor fouten die stil een verkeerd aantal of dubbele kosten geven. De versie begint met `73722401b9cbf6ea`, met het commando hierboven.

### Open

- **Echte exports.** De monitor herhaalde de bronproef op `73722401b9cbf6ea`: exact, ook de telling, zonder extra open regels door de dagvergelijking. Op `ce881e02eb937af2`, met de koersvergelijking uit het herstel van R2, waren de uitkomsten gelijk.
- **Snelheid.** Duizend transacties met kosten in één aandeel vragen ongeveer tien seconden per controle. Dat was vóór dit herstel ook zo; de tijd zit in het invoegen op volgorde in `bezit.py`.

## Herstel van R2-F1 tot en met R2-F4

Dezelfde aannames besloten nog op andere plaatsen. Vastgelegd vóór de codewijziging.

| Aanname | Waar zij nog besliste |
|---|---|
| **Gelijkenis bewijst een paar.** | `_afrekening` nam zelf een eigen boeking van dezelfde dag en hetzelfde aantal (F1). Ook binnen één order vergeleek `_duid` afrekening en uitvoering alleen op dag en aantal, niet op koers. |
| **Eén antwoord geldt voor alles op de regel.** | “Als aparte boeking opnemen” over de uitvoering sloeg de vraag over de kosten over (F2). Hetzelfde antwoord bij een gewijzigde bronregel sloeg de vraag over eigen invoer over. |
| **Eén open regel zegt genoeg over de rekening.** | `_Reeks.punten` bewaarde per rekening alleen het eerste open punt, zodat een latere tegenspraak de laatst bevestigde stand niet raakte (F3). |
| **Een verdwenen koppeling is een gewone open regel.** | Opslag besliste dat zelf in `_OPEN`, voor de stand, de import en de telling. Analyse zag daardoor vóór en na bewaren andere feiten (F4). |

### Wat er nu beslist

- **F1.** AIMM koppelt een afrekening niet meer aan een eigen boeking; die afleiding is geschrapt. Alleen een transactieregel van dezelfde order, dag, valuta, koers en hetzelfde aantal verklaart haar. Anders blijft zij open en is de stand onbekend.
- **F2.** Elke vraag heeft een eigen antwoord: is dit een gewijzigde regel, is dit je eigen boeking, en per kostenpost, zijn dit je eigen kosten.
- **F3.** Elke tegenspraak op een rekening telt mee en staat bij de redenen. Zolang er één is, noemt Transacties geen laatst bevestigde stand.
- **F4.** Opslag levert de lege koppeling als feit; `_OPEN` is weg. Analyse beslist met dezelfde `open_punten` over de voorvertoning, de opgeslagen stand, de import en de telling.

Gevolg van F1: wie zijn aankopen zelf boekt en alleen het rekeningoverzicht aanbiedt, ziet die positie als onbekend tot ook het transactieoverzicht is aangeboden.

### Bewijs van dit tweede herstel

Fictieve invoer via de routes van de applicatie, met dezelfde vergelijking van voorstel en opslag als hierboven.

| Proef | Uitkomst |
|---|---|
| F1: uitvoering van 3, eigen koop van 2 tegen € 31, afrekeningen van 3 en van 2 tegen € 32 | Laatste afrekening open, stand onbekend, ook na hervatten. Met de ontbrekende transactie, gekoppeld aan de eigen koop: 5 stuks, niets open |
| F1: zelfde order, dag en aantal, andere koers | Blijft open |
| F2: eigen koop en € 3 eigen kosten, tweede koop apart | Vraag over de kosten volgt. Na koppelen één kostenboeking van € 3 en 4 stuks. Herimport nul |
| F2: “Een andere boeking” bij een gewijzigde regel, met een eigen koop | Vraag over de eigen koop volgt |
| F3: eerdere open mutatie, splitsing 10:1 gekoppeld en naar 5:1 gewijzigd | Vóór de wijziging laatst bevestigd 10, erna geen. Beide redenen zichtbaar |
| F4: gekoppelde splitsing verwijderd | Voorvertoning en opgeslagen toestand gelijk: geen laatst bevestigde stand. Een nieuwe splitsing 10:1 koppelen geeft weer 10. Is het aandeel zelf weg, dan blijven de twee regels geteld |
| Alle proeven van R1 en acceptatie 3 | Zelfde uitkomsten |
| Browser, F2 op 390 px | Apart opnemen, kostenvraag, koppelen, ongedaan maken en bevestigen werken. Niets schuift zijwaarts |

De tien tests in `test_bronimport.py`, `test_bezit.py` en `test_aandelen.py` slagen; drie bestaande tests zijn met deze gevallen uitgebreid. De webbouw met typecontrole slaagt en de architectuurcontrole meldt geen schendingen. De volledige testreeks is niet gedraaid. De versie begint met `ce881e02eb937af2`, met hetzelfde commando.

## Herstel van R3-F1 en R3-F2

Vastgelegd vóór de codewijziging.

| Aanname | Waar zij besliste |
|---|---|
| **De dag van de bronregel bepaalt of een tegenspraak telt.** Ook de gekoppelde boeking kan na de beginpositie tellen. | Het filter op open punten in `_Reeks`, de ingangsdag in `_loop` en `stand_op_dag`. `tegenspraak` keurde bovendien een overboeking goed waarvan de bronregel in de beginpositie zit en de boeking erna nog eens telt. |
| **Een koppeling die niet klopt, is geen koppeling.** | `_mutatie` en `importvoorstel` bewaarden een mislukte keuze als gewone open regel. Daarna wist Analyse niet meer bij welke boeking zij hoorde. |
| **De eerste transactieregel van een order is de vindplaats.** | `_verdeel` onthield alleen dat een afrekening of kostenpost verklaard was, niet waardoor (F2). |

### Wat er nu beslist

- **F1.** `open_punten` geeft elke tegenspraak de eerste dag mee waarop de bronregel of haar boeking de stand kan raken, dus na de beginpositie. Het voorstel, de voorvertoning, de stand op de peildag en de perioden gebruiken die ene dag. Valt de beginpositie tussen de regel en de boeking, dan is de stand onbekend, ook als de aantallen gelijk zijn.
- **Koppelen aan een boeking die niet past** bewaart de koppeling. Analyse houdt haar open tot de boeking klopt of de belegger haar losmaakt.
- **F2.** Een afrekening of kostenregel noemt de transacties die haar verklaren. Zijn er gelijke, of verklaren meer transacties haar samen, dan staan ze er alle. Vanaf vier staat er alleen het aantal.

### Bewijs van dit derde herstel

Fictieve invoer via de routes van de applicatie, met dezelfde vergelijking van voorstel en opslag als hierboven.

| Proef | Uitkomst |
|---|---|
| F1: beginpositie 10 en gekoppelde splitsing 10:1 op 6 januari, splitsing naar 7 januari | Stand onbekend in plaats van 100, geen laatst bevestigde stand, voorvertoning gelijk. Naar 5 of terug naar 6 januari geeft weer 10 |
| F1: splitsing stond al op 7 januari en wordt dan pas gekoppeld | Op de peildag 6 januari 10, daarna onbekend |
| F1: overboeking van 5 op 7 januari, bronregel op 6 januari in de beginpositie | Onbekend bij DEGIRO. Met de bronregel op 7 januari 5 |
| F2: uitvoeringen tegen € 31 en € 32 met eigen kosten, in omgekeerde volgorde | Elke afrekening en kostenregel noemt haar eigen transactie |
| F2: twee gelijke uitvoeringen, en één afrekening voor beide samen | Beide vindplaatsen genoemd |
| De proeven van R1-F1, F2 en F6, van R2 en acceptatie 3 | Zelfde standen en tellingen |

De tien gerichte tests slagen; één is met F1 uitgebreid. De architectuurcontrole meldt geen schendingen. Het scherm is niet gewijzigd en de volledige testreeks is niet gedraaid. De versie begint met `63c708cd010c44b8`, met hetzelfde commando.

Maakt de belegger de bronregels zelf los en laat hij de splitsing na de beginpositie staan, dan telt zijn boeking: 100 stuks, met twee open regels in de melding.

## Herstel van R4-F1 en R4-F2

Vastgelegd vóór de codewijziging.

| Aanname | Waar zij besliste |
|---|---|
| **Een open punt telt pas na alle boekingen van zijn dag.** De volgorde binnen die dag is juist onbekend. | `_loop`: de stand na elke boeking van die dag, het bewijs voor een overboeking en de gevolgen in de voorvertoning (F1). |
| **De plaats van de bronregel bepaalt wat erop wacht.** Een betwiste koppeling raakt de stand vanaf haar ingangsdag. | `_stukken` begon na de beginpositie zonder blokkering en keek alleen naar regels die open stonden. Een gekoppelde regel die pas door deze import tegenspraak kreeg, hield niets tegen. `_mutatie` telde alleen de regels aan dezelfde kant van de beginpositie (F2). |

### Wat er nu beslist

`open_punten` in `bezit.py` geeft één dag, `vanaf`, waarop een tegengesproken koppeling de zekerheid wegneemt. De eindstand gebruikte die dag al. De historie en het vervolgvoorstel doen dat nu ook.

- **F1.** `_loop` laat een open punt gelden vóór en na elke boeking van zijn dag. Geen boeking van die dag bevestigt nog een stand of bewijst een overboeking. Dit geldt voor elke open bronregel, zonder uitzondering. De regelversie gaat naar 8, zodat bewaarde uitkomsten opnieuw worden bepaald.
- **F2.** `_stukken` vraagt vóór een uitvoering aan `open_punten` welke gekoppelde regels hun boeking tegenspreken. Vanaf `vanaf` wacht elke uitvoering, aan welke kant van de beginpositie de bronregel ook staat. De regel waarop zij wacht, komt in beeld, ook als de tegenspraak pas door deze import ontstaat.
- Voorstel en koppeling tellen dezelfde bronregels: alle regels bij die boeking, niet alleen die aan één kant van de beginpositie.

### Bewijs van dit vierde herstel

Fictieve invoer via de routes van de applicatie, met dezelfde vergelijking van voorstel en opslag als hierboven.

| Proef | Uitkomst |
|---|---|
| F1: beginpositie 10 en gekoppelde splitsing 10:1 op 6 januari, splitsing naar 7 januari | Voorvertoning en eindstand onbekend. Bij de splitsing staat “Stand daarna Onbekend”, ook gezien in de browser op 390 px |
| F2: daarna een export met een verkoop van 50 op 8 januari | Geen nieuwe boeking. De verkoop wacht op de splitsingsregel, in de browser 3 te controleren en 0 nieuw. Hetzelfde als de export ook de splitsingsregels bevat |
| Verkoop van 5 op 6, 7 of 8 januari | Wacht in alle drie de gevallen |
| Splitsing terug naar 6 januari, import hervat | De verkoop van 5 wordt geboekt, stand 5. Een verkoop van 50 blijft open: 40 stuks tekort |
| Een koop van vóór de splitsing maakt de koppeling pas in deze import strijdig | De koop wordt geboekt, de verkoop erna wacht op de splitsingsregels |
| Kloppende splitsing, met koop en verkoop erna, ook alles in één import | Geboekt zoals voorheen |
| De proeven van R1-F1, F2, F3, F4, F5 en F6, van R2 en van R3 | Zelfde standen en tellingen |

De tien gerichte tests slagen; één is met beide bevindingen uitgebreid. De architectuurcontrole meldt geen schendingen. De schermcode is niet gewijzigd en de volledige testreeks is niet gedraaid. De versie begint met `45bc77716a42eb93`, met hetzelfde commando.

Een gewone aankoop op de dag van een open bronregel toont nu ook “Stand daarna Onbekend”, omdat de volgorde binnen die dag niet vaststaat.
