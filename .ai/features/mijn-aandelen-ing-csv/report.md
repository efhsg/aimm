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

Versie: `cd backend; sha256sum aimm/{analyse/{bezit,bronimport},app,normalisatie/{__init__,lezers/{brokercsv,degiro,ing}},opslag}.py | sha256sum`. De eindversie begint met `c6ece13bd72e17c9`.

### Echte exports, door de monitor (acceptatie 1)

De monitor beproefde versie `5e9de43ac4037915` in een eigen worktree met eigen PostgreSQL. Invoer: de zes gepseudonimiseerde exports en de standen uit drie historische overzichten, begin eind 2024.
Route: `controleer_import` en `bevestig_import` in een teruggedraaide transactie, met expliciet gekozen koppelingen.

| Proef | Uitkomst volgens de monitor |
|---|---|
| Beide jaareinden, vóór en na opslag, samen en per jaar | Alle bevestigde standen exact per ISIN. Bij bekende effecten zijn alleen posities met een onbewezen overdracht onzeker |
| Koop, verkoop, kosten, bruto dividend en inhouding | Exact per ISIN, datum, aantal, bedrag en valuta, elk met bron. Uitkeringsrechten voegen geen stukken toe |
| Annuleren | Geen boeking |
| Herimport omgekeerd, overlap en deelbestanden | Nul nieuwe boekingen |
| Tweede rekening | Overlap gemeld, bevestiging per bestand vereist |

**Begrenzing.** Dit bewijst de backend, niet de browser of de zoekfunctie. De proefnoteringen kregen de werkelijke ISIN's. Voor posities die niet te herleiden waren, is geen ISIN of tegenrekening ingevuld.

**Na deze proef gewijzigd:** de ISIN's van kandidaten kregen een eigen kolom, Analyse stelt de kandidatenmelding samen, een gevolgde kandidaat heet naar zijn eigen notering en herzien naar een nieuw aandeel vraagt eerst een notering.
De lezers en `bezit.py` bleven gelijk. De fictieve backendproeven gaven daarna dezelfde uitkomst; de echte exports zijn op de eindversie niet herhaald.

### Fictieve invoer

Eigen testomgeving, 1 januari 2027. A is via de functies van de applicatie met opslag in PostgreSQL, B in Chromium met de echte zoekfunctie.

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

## Open

- **Namen uit de export.** De zoekfunctie vond bij “ALPHABET INC CL C” niets. De regel blijft dan open en de belegger zoekt op ISIN of bedrijfsnaam. Hoe vaak dit bij echte ING-namen gebeurt, is niet gemeten.
- **Perioden worden niet bewaard.** Een gat is alleen zichtbaar tussen bestanden die samen zijn aangeboden.
