# Details openen bij samengevoegde meldingen

## Symptoom

[AIMM #386 R2-F1](../.archive/kostenverschil-direct-tonen/report.md)
opnieuw beproefd op `d56304af` met `regel` en `importeer` uit
`backend/tests/test_bronimport.py`. Importeer op 6 januari 2026 via DEGIRO
twee fictieve kopen Shell van 5 en 2 stuks tegen 31 EUR (o1 en o2),
elk met 2 EUR kosten. Wijzig beide kostenboekingen naar 1 EUR. Bij herimport
van alleen o1 toont het aandeel één juiste waarschuwing voor twee regels,
maar ‘Details openen’ ontbreekt. Alleen o2 geeft hetzelfde.

## Oorzaak

[Analyse](../../../backend/aimm/analyse/bronimport.py) bewaart in
`_per_tekst` alleen de eerste verwijzing. Een historische regel zonder
beschikbare details kan zo een aangeboden regel verdringen.
[Het scherm](../../../frontend/app/csvimport.tsx) toont de knop alleen
bij een verwijzing.

## Gewenst gedrag

Bij gelijke meldingen houdt Analyse voor beide brokers een verwijzing naar
een bijbehorende regel in de huidige import zodra die er is, ongeacht
volgorde of soort melding. ‘Details openen’ brengt mij bij die regel.
Behoud de gezamenlijke tekst en telling. Zonder bijbehorende regel in de
import blijft de knop weg.

## Acceptatie

1. Herhaal de proef met alleen o1 en daarna alleen o2. Steeds zie ik één
   waarschuwing voor twee regels en kan ik de aangeboden koop openen.
2. Bied alleen een derde koop van hetzelfde aandeel zonder kosten aan.
   De twee historische afwijkingen blijven samen zichtbaar zonder link
   naar de derde koop.

## Reparatie

**Foute aanname:** de eerste regel bij een melding is ook de regel die je kunt openen. Regels staan op datum en boekingen op
herkomst, dus een eerdere regel kon de aangeboden regel verdringen, met of zonder eigen details.

**Herstel:** in [bronimport.py](../../../backend/aimm/analyse/bronimport.py) kiest alleen `_te_openen` nog welke regel bij een
melding opengaat: een regel uit de aangeboden bestanden, anders een eerdere regel die in het voorstel staat, anders geen.
`_per_tekst` krijgt daarvoor alle bijbehorende regels in beeld. Tekst en telling blijven gelijk. Het scherm is niet gewijzigd.

**Bereik, voor DEGIRO en ING:**

- kostenverschillen, controlevragen en overige waarschuwingen, bij een aandeel en zonder aandeel, ook in de splitsing
  tussen nieuwe en eerdere waarschuwingen;
- de waarschuwing over een geldbedrag vóór de eerste boeking in stukken;
- de open punten van de eindcontrole.

**Bewust zo gelaten:**

- Een open regel uit een eerdere import staat zelf in het voorstel. Is er geen aangeboden regel, dan opent de knop die.
- De kaart van een naam zonder ISIN opent nog haar eerste regel. Die regel bepaalt ook voor welke regel je het aandeel kiest.
  (Achterhaald: zie Herstel van R1-F1.)

### Bewijs

Proef uit het symptoom via `importeer` en `regel`, en dezelfde bedragen via `ing`. Elke import gaf één kostenmelding voor twee regels.

| Aangeboden | Vóór | Na, DEGIRO en ING |
|---|---|---|
| Alleen de koop van 5 | Geen verwijzing | De koop van 5 |
| Alleen de koop van 2 | Geen verwijzing | De koop van 2 |
| Alleen een derde koop | Geen verwijzing | Geen verwijzing |

De derde koop had bij DEGIRO geen kosten en bij ING 2 EUR kosten.

Andere meldingen, met DEGIRO:

| Invoer | Vóór | Na |
|---|---|---|
| Open afrekening van 2 januari, nu een gelijke van 3 januari | De eerdere regel | De aangeboden regel |
| Dividend van 2 januari, nu dividend van 3 januari en een koop | De eerdere regel | Het aangeboden dividend |
| Alleen de eerdere open regel hoort erbij | Die regel | Die regel |

De drie gevallen uit de acceptatie staan als regressie in `test_kostenverschil_volgt_de_koppelingen_die_na_de_import_gelden`.

**Grens:** de verwijzing is getoetst in de uitkomst van Analyse. Dat de knop bij een verwijzing verschijnt en die regel opent,
volgt uit de ongewijzigde code van [het scherm](../../../frontend/app/csvimport.tsx); er is geen browserproef gedaan. De keuze
in de eindcontrole is alleen door de bestaande tests geraakt.

### Herstel van R1-F1

**Oorzaak:** de kaart van een naam zonder ISIN koos haar regel zelf, los van `_te_openen`. Het scherm gebruikt die regel voor
‘Details openen’ en voor ‘Aandeel kiezen’. Een eerdere open koop kreeg zo de keuze die de belegger voor de aangeboden koop maakte.
Dat de kaart haar eerste regel hield, was hierboven ten onrechte een bewuste keuze.

**Herstel:** de kaart gebruikt in [bronimport.py](../../../backend/aimm/analyse/bronimport.py) nu ook `_te_openen`. Details,
aandeelkeuze en de vraag op de kaart wijzen daardoor naar dezelfde regel. Het scherm is niet gewijzigd. Een eerdere open koop
met dezelfde naam blijft bij de aandeelkeuze als extra regel aan te vinken.

**Bewijs:** via `ing` een open koop van 1 Alphabet op 2 januari, daarna een aangeboden koop van 2 op 3 januari.

| Stap | Vóór | Na |
|---|---|---|
| Regel van de kaart, bij een vraag voor twee regels | De koop van 2 januari | De koop van 3 januari |
| Aandeel gekozen voor die regel | Boekt 1 stuk op 2 januari | Boekt 2 stuks op 3 januari; de eerdere koop blijft open |
| Geen nieuwe regel aangeboden | De eerdere koop | De eerdere koop |

De eerste en de laatste rij staan als regressie in `test_zonder_isin_beslist_alleen_de_belegger_bij_welk_aandeel_een_regel_hoort`.
Ook deze proef toetst de uitkomst van Analyse, zonder browser.
