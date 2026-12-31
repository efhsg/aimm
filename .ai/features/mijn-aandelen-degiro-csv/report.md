# Verslag Mijn aandelen: CSV van DEGIRO

## Resultaat

De belegger kiest **Mijn aandelen → CSV importeren**, ook bij een leeg overzicht, en doorloopt Bestanden, Controleren en Bevestigen, op desktop en telefoon.
Vóór bevestiging staat per aandeel wat er op de rekening en bij alle brokers samen verandert. Daarna noemt **⋮ → Transacties** per boeking DEGIRO · CSV, de rekening, het overzicht, het bestand en de regel.
Wat de bron niet bewijst, blijft open en is later te hervatten.

## Keuzes

- **Normalisatie leest** ([degiro.py](../../../backend/aimm/normalisatie/lezers/degiro.py)). De kolommen bepalen het overzicht, niet de bestandsnaam. Alleen een Order ID of uitvoeringsplaats bewijst een uitgevoerde order.
- **Analyse beslist per regel** ([bronimport.py](../../../backend/aimm/analyse/bronimport.py)). Zij gebruikt voor standen dezelfde regels als handmatig boeken ([bezit.py](../../../backend/aimm/analyse/bezit.py)). Een bronregel is dezelfde als haar bronvelden gelijk zijn;
  gelijke regels binnen één bestand tellen elk mee.
- **Opslag bewaart** die bronregels, hun koppeling met boekingen en de open regels in één transactie met de boekingen. Een open mutatie in stukken maakt de stand onbekend, met de laatst bevestigde stand erbij.
- **Bevestigen geldt voor het getoonde voorstel.** Is er intussen iets gewijzigd, dan wordt er niets opgeslagen, staat het nieuwe voorstel er en vervallen de vinkjes.
- **Bestanden blijven in het tabblad** en gaan bij elke controle opnieuw mee. De server bewaart geen bestand, alleen de bronregels bij een boeking, koppeling of open punt. Bij herladen begint de import opnieuw.
- [design.md](../../../docs/ontwerp/design.md#mijn-aandelen) en de README zijn bijgewerkt.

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
- **F6.** Opslag levert de bronregels met hun koppeling. `open_punten` in [bezit.py](../../../backend/aimm/analyse/bezit.py) toetst die bij elke stand en elke correctie, ook in de voorvertoning. Klopt de boeking niet meer met de bron, dan is de stand onbekend met de reden. Herstelt de belegger zijn boeking, dan klopt de koppeling weer zonder nieuwe import.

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

- **Rode opslagcontrole.** De ene mislukte levering is Samsung (SSNLF.US): `KeyError('start')` bij een kasopgave zonder periode. Dat is de [afzonderlijke bugfix](../../bugfix/kasopgave-zonder-periode/report.md). Op aanwijzing is daar hier niets voor gewijzigd. De controle blijft op deze branch rood tot die reparatie via `main` binnenkomt.
- **Echte exports.** De telling van F5 is volgens de monitor met de echte bestanden correct. Nieuw is dat een afrekening en haar kosten dezelfde dag moeten noemen als de uitvoering. Dat is hier alleen met fictieve invoer beproefd. Wijkt de dag in een echte export af, dan blijft de regel open en wordt de stand onbekend.
- **Snelheid.** Duizend transacties met kosten in één aandeel vragen ongeveer tien seconden per controle. Dat was vóór dit herstel ook zo; de tijd zit in het invoegen op volgorde in `bezit.py`.
