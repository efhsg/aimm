# Tegenboekingen bij een aandeel afhandelen

## Symptoom

Op `56664c4f` blijven bij **Mijn aandelen → CSV importeren → DEGIRO** twee regels
‘Kapitaalsuitkering’ ter controle staan. Ook zonder bestanden geeft de importcontrole
voor de bestaande rekening twee open regels en nul nieuwe boekingen.
De [bronproef](../../../../docs/onderzoek/degiro-csv-bronproef.md) liet hun betekenis nog open.

De monitor heeft de oorspronkelijke export en de bewaarde regels vergeleken.
Op 11 juli 2025 is de bijschrijving van 07:22 om 07:42 volledig teruggenomen.
Beide hebben dezelfde omschrijving, rekening, ISIN, valuta en valutadatum 10 juli,
zonder order. Per ADS gaat het om +0,95 en −0,95 USD. Daarnaast staan het dividend
van 1,05 USD en het bijzondere dividend van 0,95 USD al afzonderlijk geboekt.
Dit klopt met [Alibaba's uitkeringsbericht](https://www.sec.gov/Archives/edgar/data/1577552/000110465925053851/tm2516193d1_ex99-1.htm).
De twee belastingregels en kosten zijn eveneens al verwerkt. Nogmaals boeken zou
de historie vervalsen. Gebruik fictieve aantallen in de proefomgeving.

## Oorzaak

De [DEGIRO-lezer](../../../../backend/aimm/normalisatie/lezers/degiro.py) bewaart de
kenmerken en het getekende bedrag. [Analyse](../../../../backend/aimm/analyse/bronimport.py)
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

## Reparatie

**Oorzaak.** Analyse beoordeelde elke onbekende geldregel los. Er was geen stap die naar een tweede regel keek
die haar opheft, en ook geen manier om zo'n regel zonder boeking als verklaard te bewaren.

**Herstel.** Alleen [Analyse](../../../../backend/aimm/analyse/bronimport.py) is gewijzigd.

- `_streep_weg` beoordeelt alle onbekende geldregels met een ISIN op de gekozen rekening, aangeboden en bewaard
  samen, volgens de regel uit Gewenst gedrag. Een regel met een onleesbaar veld telt mee als mogelijke partner.
  Zij maakt een paar dus onzeker, maar wordt zelf nooit weggestreept.
- Beide regels worden bewaard als verklaard, zonder boeking. De reden noemt de vindplaats en het bedrag van de andere
  regel. Zij volgt uit de bewaarde regels en staat bij elke controle onder **Transacties → Al verwerkt**, ook zonder bestanden.
- Het oordeel wordt elke keer opnieuw gemaakt. Meldt een latere export een derde mogelijke partner, dan gaan
  alle drie de regels open. Zo hangt de uitkomst niet af van de volgorde van importeren.
- Een eerder afgehandeld paar dat niet opnieuw is aangeboden, bepaalt geen peildatum en voegt geen aandeel aan het
  overzicht toe. Een tegenboeking alleen vraagt ook niet om een notering.
- Kiest de belegger bij een onbekende regel ‘Dezelfde boeking, nu gewijzigd’, dan vervangt zij de oude versie ook als
  de nieuwe open blijft. Anders zou het oude paar bij het volgende bezoek terugkomen.

**Bereik.** Nieuwe import, hervatten zonder bestanden, herimport, de telling van open regels bij Mijn aandelen en de
bevestiging gebruiken dezelfde uitkomst. De lezer, Opslag, het scherm en de bevestigingsgrens zijn ongewijzigd.

**Bewijs.** Fictieve export met +9,50 en −9,50 USD ‘Kapitaalsuitkering’ op 11 juli 2025 (07:22 en 07:42, valutadag
10 juli) en een dividend van 9,50 USD, via de functies voor controle en bevestiging op PostgreSQL:

| Stap | Uitkomst |
|---|---|
| Import met de herkenning uitgeschakeld | Twee open regels, dividend eenmaal geboekt |
| Controle en bevestiging zonder bestanden | Nul open, beide regels verklaard, boekingen gelijk |
| Opnieuw zonder bestanden, en het bestand in omgekeerde volgorde | Niets te wijzigen |
| Ander, niet gevolgd aandeel met ‘Iets anders’ (−3,00 en +3,00) | Afgehandeld zonder boeking |
| ‘Derde’ met +4,00 en −3,99 in hetzelfde bestand | Beide blijven open |
| Gewijzigde versie van één regel (9,60), door de belegger gekozen | Nieuwe versie en vroegere partner open, daarna stabiel |

`test_alleen_een_eenduidige_tegenboeking_vervalt` bewaakt de nieuwe import, de bewaarde regels, de herimport, de derde
partner en het verschil van een cent. `scripts/check.sh` (589 tests en de types) en `scripts/architectuur.sh` slagen.

**Grenzen.**

- De oorspronkelijke export en de echte rekening zijn in deze stap niet gebruikt, en het scherm is niet in een browser bekeken.
- Ontbreekt de valutadag of staan er twee gelijke paren op dezelfde dag, dan blijven de regels open.
- Regels zonder ISIN in de bron, zoals bij ING, vallen buiten deze herkenning.
- Boekte de belegger een van beide regels eerder zelf, dan blijft die eigen boeking staan. AIMM meldt dat niet.

<!-- promptmanager-loop-run-trace run=974 -->
### Runspoor AIMM #379

Dit runspoor vat het opgeslagen bewijs van AIMM #379 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #379
- Keten: `Bugfix`
- Branch: `delivery/run-974-tegenboekingen-herkennen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6f5f37b79440`, spec `8637d23e809b`

#### Release

- Automatisch geaccepteerd op 2027-01-02 00:35:30 na een positieve acceptatieproef (item #17027).
- Releasecommit: `a12a1d780416`
- Mergecommit: `e8d2c732b614`
- Gedeployde commit: `e8d2c732b614`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6f5f37b79440`, spec `8637d23e809b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6f5f37b79440`, spec `8637d23e809b`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6f5f37b79440`, spec `8637d23e809b`
- Eerdere controlerondes: 0

#### Hoofdbranch

- Hoofdbranch `9ba13626ef65` samengevoegd vóór de review: merge `a12a1d780416`
- Controles op het samengevoegde resultaat (item #17020): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `6f5f37b79440`, spec `8637d23e809b`, bevindingen: 1
  - hoog: Een fictieve DEGIRO-import met twee tegengestelde bedragen en lege omschrijvingen verklaarde beide regels automatisch, omdat de omschrijving alleen als groepssleutel dient en ontbrekende tekst geen gebrek oplevert, waardoor de belegger ondanks onvoldoende bewijs twee mogelijk verschillende mutaties…
  - Tegelijk met de controles (item #17020): controles green in 166 s, review in 60 s

#### Acceptatieproeven

- Versie `a12a1d780416`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
