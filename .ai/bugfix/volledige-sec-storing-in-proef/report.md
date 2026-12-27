# De proef voor een volledige SEC-storing leest nog de oorspronkelijke bestanden

## Symptoom

De [review van 07l](../../features/.archive/07l-winst-voor-esef/implementation/report.md)
vond R5-F1. De automatische proef kan slagen terwijl de derde levering zelf nog
de koppeling bewijst. De afzonderlijke proef met echte leveringen slaagde.
Dit betreft de betrouwbaarheid van de testhulp.

## Reproductie en oorzaak

Controleer in `backend/tests/test_prijs.py` de drie leveringen in `ververst`.
De derde krijgt een nieuw attribuut `storing.bestanden`. De functie `reeks`
leest nog de oude verzameling uit haar omgeving. Controleer welke bestanden
de normalisatie werkelijk ontvangt voordat zij eerder bewijs gebruikt.

## Gewenst gedrag

De bestaande proef oefent een volledige SEC-storing. De derde levering
heeft zelf geen SEC-bewijs meer. Alleen samen bewijzen de eerste twee
leveringen de indieningsdag. Gebruik dezelfde testhulp voor alle varianten.

## Acceptatie

1. Toon vóór en na herstel welke bestanden de derde levering werkelijk leest.
   Zij bevat bij de storing alleen het ESEF-register en de SEC-zoekfout.
2. Toon dat de derde levering alleen de dag niet bewijst. Met beide eerdere
   leveringen blijft 11 maart 2023 bekend, ook na opruimen.
3. Behoud de proef met een onleesbaar koppelverslag en de tegenproef met
   afwijkende bedragen. Verander geen productgedrag voor een fout in de test.
