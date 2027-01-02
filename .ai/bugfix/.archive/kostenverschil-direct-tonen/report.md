# Het precieze kostenverschil direct bij het aandeel

## Symptoom

[AIMM #385, R2-F1](../gekoppelde-boeking-vergelijken/report.md)
gereproduceerd op `8789cd85` met `importeer` en `regel` uit
`backend/tests/test_bronimport.py`. Twee fictieve DEGIRO-kopen Shell op
6 januari 2026 van 5 en 2 stuks tegen 31 EUR (orders o1 en o2) hebben
2 en 3 EUR kosten. Koppel beide kostenposten aan één eigen boeking van
5 EUR op die dag. Verlaag die naar 4 EUR en verwijder alleen de eerste koop.
Herimporteer beide regels, nu zonder de eerste kosten, en kies ‘Dezelfde
boeking, nu gewijzigd’. Alleen de algemene wijzigingsmelding blijft zichtbaar.
De gekoppelde kosten blijven samen 5 EUR. Zelfs bij de oorspronkelijke
export meldt het aandeel wel een afwijking maar geen bedragen.

## Oorzaak

In [Analyse](../../../../backend/aimm/analyse/bronimport.py) gaat
`_toets_koppelingen` uit van de vervangende regel, ook als het opslagplan
die zonder resterende koppelingen overslaat en de eerdere regel bewaart.
Bovendien sluit de toets vervangingen uit van de verschilwaarschuwing.
De [aandeelkaart](../../../../frontend/app/csvimport.tsx) toont de meegegeven
waarschuwingen. Alleen de details bevatten soms een bronbedrag.

## Gewenst gedrag

Bij Portefeuille bijwerken zie ik vóór bevestiging direct bij het aandeel
de kosten volgens de gekoppelde bronregels, mijn geboekte kosten en hoeveel
ik te weinig of te veel heb geboekt, met valuta, zodra dat verschil vaststaat.
Analyse beoordeelt voor beide brokers de koppelingen die na bevestiging
werkelijk gelden, ook bij gedeeltelijke vervanging en een eigen boeking voor
meerdere regels. De melding klopt ook bij herimport. Behoud de bestaande
importkeuzes en boekingen. Verzin geen verschil bij onvolledig bewijs of
onvergelijkbare valuta. Een hersteld verschil verdwijnt.

## Acceptatie

1. Herhaal de proef. Zonder uitklappen zie ik 5 EUR gekoppeld, 4 EUR geboekt,
   1 EUR te weinig. De koop blijft weg. Bij herhaling blijft dit kloppen.
   Herstel de eigen kosten naar 5 EUR en de kostenafwijking verdwijnt.
2. Vertrek opnieuw van de verlaagde boeking, maar vervang de eerste 2 EUR
   door 3 EUR. De vervanging wordt nu wel bewaard. Direct en bij herimport
   zie ik 6 EUR gekoppeld, 4 EUR geboekt en 2 EUR te weinig. Er komt geen
   extra kostenboeking bij.

## Reparatie

**Foute aanname:** een gewijzigde bronregel vervangt altijd de vorige. Nam zij geen boeking over, dan bewaart het plan voor
Opslag haar niet en blijven de eerdere koppelingen gelden. De toets telde die niet mee.

**Herstel** in [bronimport.py](../../../../backend/aimm/analyse/bronimport.py):

- `_Regel.geldt` wijst de regel aan waarvan de koppelingen na de import gelden. `_toets_koppelingen` beoordeelt die,
  ook bij een vervanging.
- `_kostenverschil` telt de gekoppelde kosten per boeking op en noemt som, geboekt bedrag en verschil met valuta. Het scherm
  toont die waarschuwing al buiten de inklapper en is niet gewijzigd. Eén boeking geeft één melding, ook bij meer regels.
- De algemene melding ‘Je boeking wijkt af van de bron’ blijft alleen als ook iets anders afwijkt, zoals de dag.
- Is een eigen boeking groter dan haar gekoppelde kosten, dan noemt AIMM het bedrag maar niet ‘te veel’: een andere
  bronregel kan de rest verklaren. Dit vervangt bij kosten de melding zonder bedragen dat een deel nog niet is verklaard,
  en is nu ook bij herimport zichtbaar. Bij een geïmporteerde kostenboeking staat ‘te veel’ wel vast.

**Bereik:** Portefeuille bijwerken en CSV importeren, DEGIRO en ING, op de aandeelkaart en in de regeldetails. Importkeuzes,
boekingen en wat Opslag bewaart, veranderen niet.

### Bewijs

Proef uit Acceptatie met fictieve exports via de API-functies van Portefeuille bijwerken en Transacties, op een eigen
PostgreSQL-schema. Vooraf staat één aandeel als beginpositie, omdat Transacties geen losse kosten zonder begin toelaat.

| Stap | Geval 1: kosten vervallen | Geval 2: 2 wordt 3 EUR |
|---|---|---|
| Oorspronkelijke export, boeking 4 EUR, koop weg | 5,00 gekoppeld, 4,00 geboekt, 1,00 EUR te weinig | Gelijk |
| ‘Dezelfde boeking, nu gewijzigd’ | 5,00, 4,00, 1,00 EUR te weinig | 6,00, 4,00, 2,00 EUR te weinig |
| Herimport | Gelijk | Gelijk |
| Eigen kosten hersteld | Kostenmelding weg | Kostenmelding weg (bij 6 EUR) |

De koop blijft weg en er komt geen boeking bij.

Losse proeven op Analyse: een geïmporteerde post van 2 EUR gaf bij 3 EUR ‘1,00 EUR te veel’ en bij 1,25 EUR ‘0,75 EUR te
weinig’. In USD, zonder bedrag of als dividend kwam alleen de algemene melding. Een eigen boeking van 6 EUR bij 5 EUR
gekoppeld gaf ‘1,00 EUR meer’ met het voorbehoud. Het verschil klopte ook als alleen de eerste regel was aangeboden en als
bij een blijvende koop alleen de kosten vervielen. ING gaf bij 1, 2 en 5 EUR tegen 2 EUR in de bron: te weinig, niets, te veel.

`test_kostenverschil_volgt_de_koppelingen_die_na_de_import_gelden` bewaakt beide acceptatiegevallen.
`test_bronimport.py`, `test_bijwerken.py`, `test_bezit.py`, `test_isinwissel.py` en de architectuurcontrole slagen. De volledige
testreeks en een browserproef zijn niet gedraaid.

### Open

- In geval 1 stelt AIMM bij een volgende import de vraag over de gewijzigde regel opnieuw, zoals voorheen. Het
  kostenverschil staat er ook zonder antwoord.
- Staat de kostenboeking op een andere rekening of in een andere valuta dan de bron, dan noemt AIMM geen verschil. De algemene
  melding blijft dan.
- Is van een boeking alleen een gewijzigde regel aangeboden en die vraag nog onbeantwoord, dan verschijnt het verschil pas na
  het antwoord.
- Vervalt een geïmporteerde kostenpost terwijl de koop blijft, dan hangt haar boeking aan geen bronregel meer en volgt geen
  bedrag.

### Herstel van R1-F1

**Gevolg:** bleven beide kopen staan en verving de belegger alleen de eerste regel door een versie zonder kosten, dan hing zijn
kostenboeking alleen nog aan de tweede, niet aangeboden regel. Het tekort van 1 EUR op 3 EUR bleef dan onzichtbaar.

**Foute aanname:** een kostenverschil hoort bij een aangeboden bronregel. Het hoort bij de boeking en dus bij het aandeel.

**Herstel:** `_toets_koppelingen` legt elk kostenverschil vast per aandeel, ook als geen van de gekoppelde regels nu is
aangeboden. De aandeelkaart krijgt het via dezelfde waarschuwingen. ‘Details openen’ staat erbij als een gekoppelde regel in beeld
is. De melding noemt nu de dag van de boeking, zodat zij ook zonder regel terug te vinden is.

**Bereik:** elk aandeel dat in de import voorkomt, bij beide brokers en beide importroutes. Ook een ouder kostenverschil bij dat
aandeel verschijnt nu, met bij eigen invoer het voorbehoud uit Reparatie. Dit vervangt het derde punt onder Open:
het verschil staat er ook vóór het antwoord op de vraag over een gewijzigde regel.

**Bewijs:** de proef uit de bevinding via de API-functies van Portefeuille bijwerken en Transacties, op een eigen
PostgreSQL-schema. Alleen de eerste regel is aangeboden, zonder kosten; de eigen boeking is 2 EUR.

| Stap | Kosten bij het aandeel |
|---|---|
| Vraag nog open | 5,00 gekoppeld, 2,00 geboekt, 3,00 EUR te weinig |
| ‘Dezelfde boeking, nu gewijzigd’ | 3,00 gekoppeld, 2,00 geboekt, 1,00 EUR te weinig |
| Herimport van de eerste regel | Gelijk |
| Herimport van beide regels | Gelijk, met ‘Details openen’ |
| Eigen kosten naar 3 EUR | Geen melding, aandeel ingeklapt |

Er komt geen boeking bij. Losse proeven op Analyse: een verschil blijft zichtbaar als alleen een andere transactie van het aandeel
is aangeboden, ook bij ING. Kloppende kosten geven niets. Twee boekingen met hetzelfde verschil op één dag geven één melding
voor 2 regels. De test bewaakt nu ook deze proef, met herimport en herstel naar 3 EUR, naast beide acceptatiegevallen. De
vier testbestanden uit Bewijs en de architectuurcontrole slagen. De volledige testreeks en een browserproef zijn niet gedraaid.

**Open:** de algemene melding, zoals bij een andere valuta of rekening, verschijnt nog steeds alleen als een gekoppelde regel is
aangeboden. Een aandeel dat in de import niet voorkomt, krijgt geen melding.

<!-- promptmanager-loop-run-trace run=981 -->
### Runspoor AIMM #386

Dit runspoor vat het opgeslagen bewijs van AIMM #386 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #386
- Keten: `Bugfix`
- Branch: `delivery/run-981-kostenverschil-direct-tonen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `d402eaee3df0`, spec `d8933390d1be`

#### Release

- Automatisch geaccepteerd op 2027-01-02 16:54:44 na een positieve acceptatieproef (item #17197).
- Releasecommit: `af868fcbfd25`
- Mergecommit: `d728225ca738`
- Gedeployde commit: `d728225ca738`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d402eaee3df0`, spec `d8933390d1be`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d402eaee3df0`, spec `d8933390d1be`
- Opdracht `sh scripts/opslagcontrole.sh --bij-wijziging`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `d402eaee3df0`, spec `d8933390d1be`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `a25060fb425a` samengevoegd vóór de review: merge `9889f280ccbc`
- Controles op het samengevoegde resultaat (item #17179): uitkomst green
- Hoofdbranch `8d0e72206df9` samengevoegd vóór de review: merge `461b262b4e5d`
- Controles op het samengevoegde resultaat (item #17190): uitkomst green
- Hoofdbranch `881f04537f7f` samengevoegd na de acceptatie: merge `af868fcbfd25`
- Controles op het samengevoegde resultaat (item #17199): overgenomen van item #17190, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `3d14f008eb5f`, spec `d8933390d1be`, bevindingen: 1
  - hoog: In een aanvullende proef met de twee Shell-kopen uit het dossier, beide kopen behouden en de eigen kosten verlaagd naar 2 EUR, verdwijnt bij vervanging van alleen de eerste regel zonder kosten de waarschuwing doordat de resterende koppeling uitsluitend bij een niet-aangeboden regel staat en 'not ge…
  - Tegelijk met de controles (item #17179): controles green in 167 s, review in 345 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `d402eaee3df0`, spec `d8933390d1be`, bevindingen: 2
  - middel: Bij twee Shell-kopen op dezelfde dag met elk 2 EUR bronkosten en 1 EUR geboekt geeft herimport van alleen de eerste koop één juiste melding voor twee regels, maar doordat '\_per\_tekst' de lege sleutel van de niet-aangeboden regel bewaart, ontbreekt ‘Details openen’ ook voor de aangeboden regel en mo…
  - middel: Bij 2 EUR bronkosten en 1,99999999 EUR geboekt toont de aandeelkaart ‘0,00 EUR te weinig’ doordat 'gemeld' de exponentnotatie van het verschil als een bedrag zonder decimalen verwerkt, waardoor de melding zichzelf tegenspreekt bij een financieel verwaarloosbaar verschil.
  - Tegelijk met de controles (item #17190): controles green in 193 s, review in 54 s

#### Acceptatieproeven

- Versie `461b262b4e5d`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
