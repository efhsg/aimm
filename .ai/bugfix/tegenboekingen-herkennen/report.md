# Tegenboekingen bij een aandeel afhandelen

## Symptoom

Op `56664c4f` blijven bij **Mijn aandelen → CSV importeren → DEGIRO** twee regels
‘Kapitaalsuitkering’ ter controle staan. Ook zonder bestanden geeft de importcontrole
voor de bestaande rekening twee open regels en nul nieuwe boekingen.
De [bronproef](../../../docs/onderzoek/degiro-csv-bronproef.md) liet hun betekenis nog open.

De monitor heeft de oorspronkelijke export en de bewaarde regels vergeleken.
Op 11 juli 2025 is de bijschrijving van 07:22 om 07:42 volledig teruggenomen.
Beide hebben dezelfde omschrijving, rekening, ISIN, valuta en valutadatum 10 juli,
zonder order. Per ADS gaat het om +0,95 en −0,95 USD. Daarnaast staan het dividend
van 1,05 USD en het bijzondere dividend van 0,95 USD al afzonderlijk geboekt.
Dit klopt met [Alibaba's uitkeringsbericht](https://www.sec.gov/Archives/edgar/data/1577552/000110465925053851/tm2516193d1_ex99-1.htm).
De twee belastingregels en kosten zijn eveneens al verwerkt. Nogmaals boeken zou
de historie vervalsen. Gebruik fictieve aantallen in de proefomgeving.

## Oorzaak

De [DEGIRO-lezer](../../../backend/aimm/normalisatie/lezers/degiro.py) bewaart de
kenmerken en het getekende bedrag. [Analyse](../../../backend/aimm/analyse/bronimport.py)
zet elke onbekende mutatie afzonderlijk op controleren, ook als het paar samen
volledig verklaard is. Opslag bewaart de open vraag en het importscherm toont haar
bij elk volgend bezoek.

## Gewenst gedrag

Analyse herkent een eenduidige tegenboeking bij verder onbekende geldregels van
een aandeel, onafhankelijk van onderneming en omschrijving. Beoordeel op dezelfde
brokerrekening twee verschillende, leesbare regels met dezelfde ISIN, omschrijving,
boekdag, valutadag en munt, zonder order of stukken, met exact tegengestelde
bedragen ongelijk aan nul. Bij onvoldoende bewijs of meerdere mogelijke partners
blijft de vraag open. Bestaande verwerking van bekende posten blijft intact.

Bij import zijn zulke paren automatisch afgehandeld zonder extra boeking.
Beide regels en de reden blijven terug te vinden. Dit werkt ook bij al bewaarde
open regels via de gewone controle en bevestiging zonder de bestanden opnieuw te
kiezen. Behoud de bevestigingsgrens en de bestaande bescherming tegen dubbeltelling.

## Acceptatie

Gebruik het genoemde patroon met fictieve bedragen en het afzonderlijke dividend
van hetzelfde bedrag. Controleer de nieuwe import en dezelfde twee eerder open
regels zonder bestanden. Na bevestiging geen open vraag over het paar, beide
bronregels verklaard, dividend eenmaal, geen verdere wijziging van de boekingen.
Opnieuw aanbieden in omgekeerde volgorde voegt niets toe.

Herhaal met een ander aandeel en een andere onbekende omschrijving. Laat daarna
één bedrag een cent afwijken. Alleen het sluitende paar wordt afgehandeld.
