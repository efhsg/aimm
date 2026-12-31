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
Het verschil zit alleen in `bronimport.py`: beide kanten van een splitsing zijn na een open regel te koppelen, en een dubbele zin in een reden vervalt. De bronproef is op de eindversie niet herhaald.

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
| 1.000 transactieregels (A) | Voorstel in ongeveer één seconde |

Op 390 px schuift geen stap zijwaarts. `test_bezit.py`, `test_aandelen.py` en de nieuwe `test_bronimport.py` slagen, de webbouw met typecontrole slaagt en de architectuurcontrole meldt geen schendingen. De volledige testreeks is in deze stap niet gedraaid.

`test_bronimport.py` bevat twee tests voor fouten die stil een verkeerd aantal geven: gelijke uitvoeringen en eigen invoer tellen één keer, en stukken zonder order worden geen handel.

## Afwijkingen van de klikproef

- Bedragen staan als “31,00 EUR”, zoals in Transacties. Ingehouden belasting staat positief en een tegenboeking negatief.
- “Nieuwe boekingen” telt kosten apart, omdat Transacties ze ook apart toont. De klikproef komt op 4 en AIMM op 5.
- “CSV importeren” staat als link onder “+ Aandeel”, zodat de bovenrand op één regel past.
