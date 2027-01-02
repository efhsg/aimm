# Verslag Portefeuille bijwerken

## Resultaat

Via **Mijn aandelen → Portefeuille bijwerken** verwerkt de belegger de zes CSV's van DEGIRO en ING in één keer, of die van één broker.
AIMM herkent elk bestand aan de inhoud, toont wat ontbreekt of dubbel is, stelt rekening en periode voor en geeft één voorstel met één laatste bevestiging.

## Keuzes

- **Eén transactie.** De boekingen van een aandeel gaan als hele reeks naar Opslag. Twee losse voorstellen voor hetzelfde aandeel zouden elkaars boekingen wissen.
  Daarom voert `_werk_portefeuille_bij` in [app.py](../../../../backend/aimm/app.py) de bestaande import per rekening na elkaar uit. De controle draait alles terug, bevestigen bewaart alles of niets.
- **Eén bevestiging per groep.** De server geeft elke groep een kenmerk van rekening, bestanden, periode en standdag. Wijzigt een daarvan, dan past de bevestiging niet meer.
- **Volledigheid en periode** beslist [bijwerken.py](../../../../backend/aimm/analyse/bijwerken.py). Lopen de boekingen over meer jaren, dan is het voorstel de eerste tot en met de laatste boekingsdag.
  Een periode die een boeking uitsluit, is eerst te herstellen. Geen van beide brokers noemt de exportperiode in het bestand, dus zij is nu altijd een aanname.
- **Boekingsdag bij ING** is de kolom Datum, waarop ING de export kiest. Een koop van eind december die ING in januari boekt, spreekt de periode dus niet tegen.
- **Compact voorstel.** Analyse geeft per aandeel wat nieuw is, wat aan bestaande boekingen wijzigt en welke waarschuwingen deze import brengt. Eerdere waarschuwingen zijn ingeklapt en geteld.

## Herstel na de eerste review

**Foute aanname:** zonder nieuwe boeking en met een gelijke stand is er niets nieuws. Die besliste op twee plaatsen: `bij_te_werken` in [bronimport.py](../../../../backend/aimm/analyse/bronimport.py), dat het aandeel inklapte, en `iets` in [bijwerken.tsx](../../../../frontend/app/bijwerken.tsx), dat de bevestigingstekst koos. Daarnaast bepaalde het scherm zelf de bestandsvereisten.

- **R1-F1.** Een waarschuwing is eerder als haar bronregel al verwerkt was en deze import niets aan die regel verandert. Anders is zij nieuw en staat het aandeel open. Dat geldt ook voor een koppeling of verhuizing van een bestaande boeking; het voorstel noemt die nu per aandeel.
- **R1-F2.** De beperkende bevestigingstekst is weg.
- **R1-F3.** `verwachte_bestanden` in Analyse geeft per export de status, ook zonder gekozen bestanden. De meldingen over ontbrekende en dubbele bestanden gebruiken dezelfde uitkomst. Het scherm houdt alleen de naam, de uitleg en het merk.
- **R1-F4.** Beleggingstransacties noemt nu aankopen, verkopen en dividend in geld met de inhouding.

Wijzigt de belegger een geïmporteerde boeking later zelf, dan is de waarschuwing daarover bij een volgende import ook "eerder": de export bracht haar niet. AIMM houdt niet bij welke waarschuwing is gelezen.

## Ook anders in CSV importeren

- Een DEGIRO-export met alleen de kopregel is nu leesbaar in plaats van een fout, zoals bij ING al gold.
- De periodecontrole bij ING gebruikt de boekingsdag in plaats van de transactiedag.

## Bewijs

### Na het herstel

Backendversie `64ba4cf005e9a69d`, met dezelfde telling als hieronder. Browser op 390 px met fictieve waarden. De vier keuzes per bronregel zijn in de proef aan de aanvraag toegevoegd in plaats van aangeklikt; antwoord, scherm en opslag zijn echt.

| Geval | Uitkomst |
|---|---|
| Nog niets gekozen | Zes verwachte bestanden: per broker twee "Nog niet gekozen" en één "Optioneel" |
| Transactieoverzicht dubbel, rekeningoverzicht weg | "Dubbel", "Ontbreekt" en "Optioneel" bij DEGIRO, met de bestandsnamen. ING blijft "Nog niet gekozen". Verder kan niet |
| Koopprijs 31 wordt 32 | Aandeel open, 10 stuks, met de waarschuwing dat de bronregel is gewijzigd |
| Export verklaart 20 van 50 verkochte stukken | Aandeel open, 50 stuks, met de koppeling en de waarschuwing dat een deel niet is verklaard |
| Koop en verkoop met kosten naar een ander aandeel | Beide aandelen open op 0 stuks, met "4 boekingen verhuizen" en het akkoord. Geen beperkende tekst |
| Bevestigd en herhaald | Geen wijzigingen. Alles ingeklapt, met "1 met een eerdere waarschuwing" |

De drie gevallen en hun herhaling staan in één test in [test_bronimport.py](../../../../backend/tests/test_bronimport.py). Die test, `test_bijwerken.py`, `test_isinwissel.py` en `test_bezit.py` slagen (35), net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.
De echte exports van hieronder zijn na het herstel niet opnieuw geproefd.

### Eerste versie

Backendversie `5288ce12b5ff860d`: `cd backend; sha256sum aimm/analyse/{__init__,bezit,bijwerken,bronimport}.py aimm/normalisatie/lezers/{brokercsv,degiro,ing}.py aimm/app.py | sha256sum`.

**Echte exports, door de monitor**, op zijn backendversie `ea361fafda62332b`, via de appfuncties in een eigen database. De zes gemaskeerde bestanden van 2026 waren hernoemd en gemengd.
Beide groepen zijn goed herkend, met tweemaal 2026 als periode en twee sluitende eindcontroles. Met overlap en met nieuwe boekingen werd precies het voorstel bewaard. Herhaling in omgekeerde volgorde wijzigde niets.
Een eerdere versie vergeleek tekstdatums met een datum en faalde op deze bestanden. Dat is hersteld en staat in de test.

**Browser, fictieve waarden**, in de eigen testomgeving:

| Proef | Uitkomst |
|---|---|
| 1. Zes hernoemde bestanden door elkaar | DEGIRO 3 → 5 stukken. ING vraagt het aandeel, met de eerdere keuze als voorstel, en toont daarna dividend en inhouding bij 4 ongewijzigde stukken. Beide controles sluiten aan |
| 1. Na bevestigen, en herhaald | Elke boeking staat er één keer op de juiste rekening. De herhaling heeft geen wijzigingen |
| 2. Op 390 px: ING Geld ontbreekt, tweede rekeningoverzicht en een onbekend bestand | Elk probleem staat er met de bestandsnaam of het soort. Verder kan niet |
| 2. Hersteld, twee ING-rekeningen, stand van 5 | De rekening is zelf te kiezen. Verschil −1 blijft zichtbaar. Na annuleren zijn de aantallen boekingen, bronregels en perioden gelijk |
| 3. Alleen DEGIRO, twee exports met alleen koppen | Beide ontvangen zonder boekingen, 1 januari tot en met 2 januari 2027 als aanname |
| 3. Dividend in juni 2026, daarna einddatum 30 juni | Voorstel 1 januari tot en met 31 december 2026. Na de correctie vervalt het vinkje. De ontbrekende controle staat er en het dividend is geboekt |
| CSV importeren met een eindcontrole | Werkt als voorheen |

De proef met ING Geld en de tweede rekening had geen nieuwe boekingen: proef 1 had ze al bewaard. Dat een onvolledige selectie bij nieuwe boekingen niets bewaart, toetst [test_bijwerken.py](../../../../backend/tests/test_bijwerken.py), samen met een verouderd voorstel en hetzelfde aandeel bij beide brokers.
Die test, `test_bronimport.py`, `test_isinwissel.py` en `test_bezit.py` slagen, net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.

## Open

- Het voorstel wordt bij elke keuze twee keer berekend, omdat beursberichten binnen moeten zijn vóór de proefboeking. Hoelang dat duurt bij een lange historie, is niet gemeten.
- In de testomgeving staan fictieve rekeningen "Privé" en "Tweede" en enkele proefaandelen.
