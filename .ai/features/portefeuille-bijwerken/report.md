# Verslag Portefeuille bijwerken

## Resultaat

Via **Mijn aandelen → Portefeuille bijwerken** verwerkt de belegger de zes CSV's van DEGIRO en ING in één keer, of die van één broker.
AIMM herkent elk bestand aan de inhoud, toont wat ontbreekt of dubbel is, stelt rekening en periode voor en geeft één voorstel met één laatste bevestiging.

## Keuzes

- **Eén transactie.** De boekingen van een aandeel gaan als hele reeks naar Opslag. Twee losse voorstellen voor hetzelfde aandeel zouden elkaars boekingen wissen.
  Daarom voert `_werk_portefeuille_bij` in [app.py](../../../backend/aimm/app.py) de bestaande import per rekening na elkaar uit. De controle draait alles terug, bevestigen bewaart alles of niets.
- **Eén bevestiging per groep.** De server geeft elke groep een kenmerk van rekening, bestanden, periode en standdag. Wijzigt een daarvan, dan past de bevestiging niet meer.
- **Volledigheid en periode** beslist [bijwerken.py](../../../backend/aimm/analyse/bijwerken.py). Lopen de boekingen over meer jaren, dan is het voorstel de eerste tot en met de laatste boekingsdag.
  Een periode die een boeking uitsluit, is eerst te herstellen. Geen van beide brokers noemt de exportperiode in het bestand, dus zij is nu altijd een aanname.
- **Boekingsdag bij ING** is de kolom Datum, waarop ING de export kiest. Een koop van eind december die ING in januari boekt, spreekt de periode dus niet tegen.
- **Compact voorstel.** Analyse geeft per aandeel wat nieuw is en of de stand wijzigt. Een waarschuwing bij alleen oude boekingen blijft ingeklapt en geteld.

## Ook anders in CSV importeren

- Een DEGIRO-export met alleen de kopregel is nu leesbaar in plaats van een fout, zoals bij ING al gold.
- De periodecontrole bij ING gebruikt de boekingsdag in plaats van de transactiedag.

## Bewijs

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

De proef met ING Geld en de tweede rekening had geen nieuwe boekingen: proef 1 had ze al bewaard. Dat een onvolledige selectie bij nieuwe boekingen niets bewaart, toetst [test_bijwerken.py](../../../backend/tests/test_bijwerken.py), samen met een verouderd voorstel en hetzelfde aandeel bij beide brokers.
Die test, `test_bronimport.py`, `test_isinwissel.py` en `test_bezit.py` slagen, net als de typecontrole en de architectuurcontrole. De volledige testreeks is niet gedraaid.

## Open

- Het voorstel wordt bij elke keuze twee keer berekend, omdat beursberichten binnen moeten zijn vóór de proefboeking. Hoelang dat duurt bij een lange historie, is niet gemeten.
- In de testomgeving staan fictieve rekeningen "Privé" en "Tweede".
