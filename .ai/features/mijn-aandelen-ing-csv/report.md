# Verslag Mijn aandelen: CSV van ING Nederland

## Resultaat

De belegger kiest **Mijn aandelen → CSV importeren → ING** en doorloopt dezelfde drie stappen als bij DEGIRO, op desktop en telefoon.
Bij een regel zonder ISIN kiest hij zelf het aandeel uit kandidaten met naam, ticker, beurs, valuta en ISIN. Laat hij de regel open, dan is de stand van elke kandidaat onzeker, met het bevestigde aantal ernaast.
Een verkeerde keuze herziet hij via **⋮ → Transacties → Ander aandeel kiezen**. Vooraf staan de gevolgen voor beide aandelen er.

## Keuzes

- **Normalisatie leest** ([ing.py](../../../backend/aimm/normalisatie/lezers/ing.py)): Beleggingen met 31 of 29 kolommen en Geld met 12. Wat zij met DEGIRO deelt, staat in [brokercsv.py](../../../backend/aimm/normalisatie/lezers/brokercsv.py).
- **Analyse beslist** ([bronimport.py](../../../backend/aimm/analyse/bronimport.py)): welke regels bij elkaar horen, wat een keuze raakt en of een verhuizing kan. Verhuizen is alles of niets. Een boeking houdt haar nummer en dus haar bronverwijzingen.
- **De keuze staat bij de bronregel**, niet in een aparte lijst. Een eerdere keuze bij dezelfde omschrijving is alleen een voorstel.
- **Geen stille notering.** Een gevolgd aandeel houdt zijn eigen notering. Bij een nieuw aandeel volgt de bestaande noteringkeuze.
- **Uitkering zonder inhouding** boekt AIMM pas als dividend na bevestiging door de belegger. Sluiten orderbedrag, inhouding en nota niet op elkaar aan, dan blijft het bruto bedrag open.
- [design.md](../../../docs/ontwerp/design.md#mijn-aandelen) en de README zijn bijgewerkt.

## Bewijs

Versie: `cd backend; sha256sum aimm/{analyse/{__init__,bezit,bronimport},app,normalisatie/{__init__,lezers/{brokercsv,degiro,ing}},opslag}.py | sha256sum`. De versie na het herstel hieronder begint met `35474338d813092f`.

### Echte exports, door de monitor (acceptatie 1)

De monitor beproefde een eerdere versie en herhaalde alles op `5580a083` (`95e74af4e01c93cc`), de versie vóór het herstel hieronder, in een eigen worktree met eigen PostgreSQL. Invoer: de zes gepseudonimiseerde exports en de standen uit drie historische overzichten, begin eind 2024.
Route: `controleer_import` en `bevestig_import` in een teruggedraaide transactie, met expliciet gekozen koppelingen.

| Proef | Uitkomst volgens de monitor |
|---|---|
| Beide jaareinden, vóór en na opslag, samen en per jaar | Alle bevestigde standen exact per ISIN. Bij bekende effecten zijn alleen posities met een onbewezen overdracht onzeker |
| Koop, verkoop, kosten, bruto dividend en inhouding | Exact per ISIN, datum, aantal, bedrag en valuta, elk met bron. Uitkeringsrechten voegen geen stukken toe |
| Annuleren | Geen boeking |
| Herimport omgekeerd, overlap en deelbestanden | Nul nieuwe boekingen |
| Tweede rekening | Overlap gemeld, bevestiging per bestand vereist |

**Begrenzing.** Dit bewijst de backend, niet de browser of de zoekfunctie. De proefnoteringen kregen de werkelijke ISIN's. Voor posities die niet te herleiden waren, is geen ISIN of tegenrekening ingevuld.

**Na deze proef gewijzigd:** het herstel hieronder, in `bezit.py`, `bronimport.py` en `app.py`. De lezers en `opslag.py` bleven gelijk. De echte exports zijn op de herstelde versie niet herhaald.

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

## Open

- **Namen uit de export.** De zoekfunctie vond bij “ALPHABET INC CL C” niets. De regel blijft dan open en de belegger zoekt op ISIN of bedrijfsnaam. Hoe vaak dit bij echte ING-namen gebeurt, is niet gemeten.
- **Perioden worden niet bewaard (R1-F6).** Een gat is alleen zichtbaar tussen bestanden die samen zijn aangeboden. De eenvoudigste oplossing is dat Opslag de bevestigde periode per rekening en overzicht bewaart en Analyse de dekking over alles bepaalt.
