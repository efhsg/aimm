# Bouwverslag 09f · Van bruto kasinvesteringen naar vrije kasstroom

Startcommit `e8e79b3` (spec SHA-256 `327af1e0…`). Werkmap `delivery/run-657-09f-bruto-kasinvesteringen`.
Dit verslag beschrijft alleen wat deze bouwstap deed en mat.

## Uitkomst in het kort

- `sh scripts/check.sh`: geslaagd (52 backendtests, frontend-typecontrole).
- `sh scripts/architectuur.sh`: A1–A5 0, "geen schendingen".
- `normalisatie.PUBLICATIEKEUZE` is 70 (was 66) en `analyse.ANALYSEVERSIE` is 12 (was 11). Bestaande reeksen en analyses worden bij openen
  opnieuw berekend uit de opgeslagen leveringen.
- De diff raakt onder `backend/aimm` alleen `normalisatie`. Analyse en rapportage tonen het herstelde
  bedrag zonder wijziging; de tussenstand voor alleen materiële aankopen bestond al.

## Oorzaak

In `normalisatie/ondernemingen/kasposten.py` blokkeerde elke niet-ingedeelde post in de
investeringsstaat het totaal ("De overige investeringskasstromen zijn niet uitgesplitst").
Bij Ahold betrof dat in alle zes jaren drie soorten posten, met de echte publicaties nagegaan:

| Post | Gewicht | Waarom het geen aankoop van bedrijfsmiddelen is |
|---|---:|---|
| `ifrs-full:OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities` | +1 | Algemeen overig saldo (−61 in 2025). |
| `aholddelhaize:LeasePaymentsReceivedOnLeaseReceivables` | +1 | Volgens de ESEF-verankering smaller dan het algemene overige saldo. |
| `ifrs-full:CashFlowsFromUsedInDecreaseIncreaseInShorttermDepositsAndInvestments` | +1 | Mutatie in kortlopende deposito's en beleggingen (2020–2024). |

## Wijziging

Eén plek, `_investeringen` in `kasposten.py`, plus één tabelregel:

1. Het algemene overige saldo telt niet mee en blokkeert niet, onder IFRS
   (`overig_investeringssaldo`) net als al onder US GAAP (`overige_investeringen`).
   De aparte blokkade op een niet-uitgesplitst IFRS-saldo vervalt. De bestaande uitleg
   "Overige investeringskasstromen zijn niet meegeteld." verschijnt nu ook onder IFRS.
2. Een extensiebegrip dat volgens de verankering **alleen** onder dat algemene saldo valt,
   zelf geen delen heeft **en per saldo kas ontvangt** (gewicht × waarde ≥ 0), hoort bij dat saldo.
   Geen naamregel. Een uitgaande betaling onder het algemene saldo kan een aankoop zijn en blijft
   onzeker (herstel R1-F1).
3. `ifrs.json` → `kasposten.overige_aankopen` krijgt
   `ifrs-full:CashFlowsFromUsedInDecreaseIncreaseInShorttermDepositsAndInvestments`
   (financiële beleggingen, geen bedrijfsmiddelen; taxonomiedefinitie).
4. Wat het totaal wél onzeker maakt, blijft onzeker: een onverankerd eigen begrip in de
   investeringsstaat (zoals Alphabets gemengde post van 1.592), een eigen begrip dat ook aan een
   aankoopbegrip is verankerd, en een afzonderlijk gemelde, verankerde betaling die niet aantoonbaar
   in het totaal zit (de softwarebetaling van 364). De redentekst luidt nu
   "Een andere investeringskasstroom kan aankopen van bedrijfsmiddelen bevatten".

## Tests

In `test_bruto_investeringen_onder_een_kassaldo` vervallen de verwachtingen die alleen op een
algemeen restsaldo berustten (een niet-gekoppelde post naast een ongesplitst saldo, en het geval
2.564 met −61). Dat laatste geval is nu een positieve proef met de Ahold-opbouw: 4.425 vrij en
2.220 na leases en rente. Een variant met extra verankering aan de aankoop blijft open.
Het risico van de softwarebetaling en het eigen saldo blijft getoetst; alleen de vaste redentekst
in de hulpcontrole is losgelaten.

## Herstelronde 2 (R1-F1)

De uitzondering uit punt 2 negeerde ook een afzonderlijke **uitgaande** betaling die alleen onder het
algemene saldo was verankerd. Daardoor gaf de proef met 2.200 aan materiële aankopen en een betaling
van 364 een volledige vrije kasstroom van 4.789. Nu geldt de uitzondering alleen voor een ontvangst.
De nieuwe regressieproef in `test_bruto_investeringen_onder_een_kassaldo` gaat uit van 2.200 aan aankopen,
`ext:Betaling` 364 met gewicht −1 en verankering (algemeen saldo, betaling). De verwachte uitkomst is
een tussenstand na materiële aankopen van 4.789, investeringen open met reden en tussenstanduitleg, en
geen vrije kasstroom. Op de vorige versie faalt deze proef (`KeyError: 'na_materieel'`), nu slaagt ze.
Met de opgeslagen leveringen opnieuw doorgerekend (versie 68) zijn de uitkomsten voor Ahold
(alle jaarbedragen, totalen 19.099/9.244 en 22.783/11.195, f-317) en Alphabet (tussenstand 73.266)
ongewijzigd. Ahold's `LeasePaymentsReceivedOnLeaseReceivables` is een ontvangst en telt dus niet als blokkade.

## Herstelronde 3 (R2-F1)

De tussenstand van 4.789 was terecht, maar de betaling van 364 die haar verklaart, was nergens te
vinden. Nu legt `_investeringen` de posten vast die het totaal onzeker maken. Bij een open totaal
staan ze samen met de aankopen in `bronnen.investeringen`. `normalisatie/herkomst.py` geeft bij elk
open kasbedrag de bekende posten als feiten met teken 0 ("Telt niet mee"), met link en bewijs
(anker of rekenrelatie). `analyse/kasstroom.py` overschreef de feiten van een open bedrag met een
lege lijst en behoudt ze nu. Niets wordt afgetrokken. De aard van de betaling blijft open.

De herstelproef in `test_bruto_investeringen_onder_een_kassaldo` toetst nu ook de bronnen
`{materieel: 2200, ext:Betaling: 364}` en de feiten in Herkomst (teken 0, waarde 364, anker
algemeen saldo → betaling). Ahold is ongewijzigd (alle jaren, totalen, f-317 met teken 1).
Bij Alphabet 2025 toont Herkomst van de open bruto investeringen nu in de browser de
gemengde post `goog:AcquisitionsNetOfCashAcquiredAndPurchasesOfIntangibleAndOtherAssets` (1.592),
de materiële aankoop en de twee posten voor verhandelbare effecten. Al deze posten staan er met
"Telt niet mee". De tussenstand blijft 73.266.

## Herstelronde 4 (R3-F1)

Herstelronde 3 maakte van de tweede uitkomst van `_investeringen` een lijst. Vier afwijspaden
gaven nog `False` terug. Bij een negatief gerapporteerde aankoop met rekengewicht +1 brak
`set(onverklaard)` daardoor de hele normalisatie af met een `TypeError`. Nu geven alle paden
hetzelfde soort uitkomst: `(aankopen of None, onverklaarde posten)`, met `None, []` bij een
niet-eenduidige indeling. De docstring legt dat vast. Het investeringstotaal blijft dan open met
"Niet alle investeringsuitgaven zijn eenduidig ingedeeld", net als vóór 09f, en de aankooppost blijft
in de bronnen vindbaar.

De herstelproef in `test_bruto_investeringen_onder_een_kassaldo` dekt nu ook dit geval: materieel −2.200
met gewicht +1. Operationeel (6.989) en het verschil (4.725) blijven staan, er is geen totaal,
de reden noemt de indeling en de bron is `{materieel: −2200}`. Op de vorige versie faalt deze proef
met `TypeError: 'bool' object is not iterable`, nu slaagt ze. De proef met 4.789 en 364 slaagt
ongewijzigd. Ahold en Alphabet, opnieuw doorgerekend uit de opgeslagen leveringen, zijn na
serialisatie identiek aan de opgeslagen uitkomst van versie 69. Er is geen versieverhoging nodig,
want alleen een eerder crashend pad verandert.

## Herstelronde 5 (R4-F1)

De afwijspaden van ronde 4 stopten de lus bij de eerste niet-eenduidige aankooppost. Een
onverklaarde betaling die later in de rekenrelaties stond, verdween daardoor uit de bronnen en uit
Herkomst. Het bewaren van betalingen hing zo af van de beslissing over het totaal en van de volgorde.
Nu beoordeelt `_investeringen` altijd elke post. Een afwijzing zet alleen `eenduidig = False`, en
pas aan het eind bepaalt dat of er een totaal komt. De onverklaarde posten komen dus altijd terug.
In `_kas` gaat de reden "Niet alle investeringsuitgaven zijn eenduidig ingedeeld" bij een afwijzing
voor op de reden voor onverklaarde posten, zoals vóór deze ronde.
`PUBLICATIEKEUZE` gaat naar 70, omdat de bronnen in zulke gevallen veranderen.

De herstelproef bevat nu de gecombineerde opgave: materieel −2.200 met gewicht +1 en `ext:Betaling` 364
(gewicht −1, verankerd onder het algemene saldo), in beide volgorden van de rekenrelaties. Operationeel
6.989 en het verschil 4.725 blijven staan. Er is geen totaal, de reden noemt de indeling, en de bronnen en
Herkomst-feiten (teken 0) bevatten zowel −2.200 als 364. Op de vorige versie faalt de proef, omdat de 364
ontbreekt. De tussenstand van 4.789 en de eerdere proeven slagen ongewijzigd. Ahold en Alphabet zijn
identiek aan de opgeslagen uitkomst van versie 69 en na `werk_bij` op versie 70 opgeslagen
(19.099/9.244, 22.783/11.195, f-317, Alphabet-tussenstand 73.266).

## Bronproef in de eigen worktree

Ahold Delhaize (`AD.AS`, levering 1) en Alphabet (`GOOG.US`, levering 2) opgehaald via AIMM zelf.
Browserproef via `metBrowser` op **Verdienkracht → Van winst naar kas**:

| Proef | Uitkomst |
|---|---|
| Ahold 5 jaar | Operationeel 31.257 tegenover 10.694 (292,3%). Vrij 19.099, na leases en rente 9.244 (2021–2025). |
| Ahold 10 jaar | Zes jaren 2020–2025. Vrij 22.783, na leases en rente 11.195 tegenover 12.091. |
| Ahold 2025 herkomst | Bruto investeringen 2.564 uit f-317, `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`; 6.989 − 2.564 = 4.425; 4.425 − 1.944 − 261 = 2.220. |
| Ahold jaarbedragen | Gelijk aan de tabel *Jaarbedragen Ahold* in de bronproef. |
| Alphabet 2025 | Tussenstand: 164.713 − 91.447 = 73.266. Bruto investeringen open met de tussenstanduitleg. |

## Onzeker

- Alleen Ahold en Alphabet zijn opnieuw genormaliseerd. Bij andere IFRS-ondernemingen kan een
  open totaal nu een bedrag worden als alleen het algemene overige saldo, een daaronder verankerd
  eigen begrip of de depositomutatie het blokkeerde. Overige onbekende standaardbegrippen blokkeren
  zoals voorheen.
- De onderzoeksnotitie verwijst nog naar regelnummers in de oude test.
- Bij Alphabet staan ook de effectenposten tussen de onzekere posten. Ze blokkeren al sinds vóór 09f
  omdat ze niet in de koppeltabel staan. De reden noemt mogelijke aankopen, ook bij de ontvangst
  uit effecten.

<!-- promptmanager-loop-run-trace run=657 -->
## Runspoor AIMM #62

Dit runspoor vat het opgeslagen bewijs van AIMM #62 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #62
- Keten: `Implementation`
- Branch: `delivery/run-657-09f-bruto-kasinvesteringen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `8805af2ba4fa`, spec `327af1e0c40d`

### Release

- Releasecommit: `dfb3f66163ea`
- Mergecommit: `7e351354f1e8`
- Gedeployde commit: `7e351354f1e8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8805af2ba4fa`, spec `327af1e0c40d`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8805af2ba4fa`, spec `327af1e0c40d`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `735e9f5eb104`, spec `327af1e0c40d`, bevindingen: 1
  - hoog: De nieuwe uitzondering voor extensies onder het algemene saldo negeert ook afzonderlijke uitgaande betalingen waarvan de aard onzeker is, waardoor een gereproduceerde ESEF-proef met 2.200 aan materiële aankopen en een afzonderlijke betaling van 364 ten onrechte 4.789 als volledige vrije kasstroom t…
  - Tegelijk met de controles (item #11309): controles green in 20 s, review in 29 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `0d4c25a636a3`, spec `327af1e0c40d`, bevindingen: 1
  - middel: De herstelproef toont terecht 4.789 als tussenstand, maar de afzonderlijke betaling van 364 die het totaal onzeker maakt ontbreekt volledig in de analyse en Herkomst, waardoor de belegger deze betaling niet kan terugvinden of haar mogelijke invloed beoordelen.
  - Tegelijk met de controles (item #11316): controles green in 20 s, review in 33 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `b73bd3c004c2`, spec `327af1e0c40d`, bevindingen: 1
  - hoog: Vier afwijspaden van \_investeringen leveren nog False op, waardoor set(onverklaard) bij een gereproduceerde ESEF-opgave met een negatief gerapporteerde materiële aankoop en rekengewicht +1 de volledige normalisatie afbreekt met een TypeError en de belegger ook de betrouwbare jaarcijfers verliest.
  - Tegelijk met de controles (item #11323): controles green in 20 s, review in 33 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `8d36fe781a52`, spec `327af1e0c40d`, bevindingen: 1
  - middel: De vier herstelde afwijspaden wissen ook de onverklaarde betalingen, waardoor bij een gereproduceerde combinatie van een materiële aankoop van −2.200 met rekengewicht +1 en een afzonderlijke betaling van 364 die laatste betaling ondanks het open investeringstotaal volledig uit Herkomst verdwijnt.
  - Tegelijk met de controles (item #11330): controles green in 25 s, review in 37 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `8805af2ba4fa`, spec `327af1e0c40d`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11337): controles green in 25 s, review in 33 s

### Acceptatieproeven

- Versie `dfb3f66163ea`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-20 18:38:20: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
