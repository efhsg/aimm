# Verslag: koersen bijwerken vanuit Mijn aandelen

## Resultaat

Mijn aandelen werkt bij het openen, en na een andere beursnotering, elke koers bij die volgens de ophaalregel van Prijs aan de beurt is.
De opgeslagen koers staat er meteen en verandert ter plaatse. Onder de aandelen staat van welke dagen de slotkoersen zijn en wanneer de
oudste is opgehaald. Een koers die niet lukt, houdt haar oude waarde met een signaal onder de naam en de reden achter ⋮.

## Keuzes

- **Eén ophaalregel.** `_aan_de_beurt` in [app.py](../../../../../backend/aimm/app.py) beslist voor Prijs, voor het bijwerken en voor de telling.
  `GET …/standen` noemt per notering of een koersopvraag nodig is.
- **Eerst de koers, dan de rest.** `POST …/{id}/koers` haalt alleen de koers op, bewaart de uitkomst van Prijs en antwoordt. Daarna volgen
  splitsingen, dividend, wisselkoers en rente, en als laatste ESMA FIRDS in een eigen rij van twee. FIRDS was tijdens de proef onbereikbaar en
  kostte tot 42 seconden per bestand; koers en splitsingen wachten daar niet op.
- **Alleen vanuit Mijn aandelen.** Het bijwerken begint als de lijst zelf in beeld is, niet bij een aandeel of een vergelijking
  ([page.tsx](../../../../../frontend/app/page.tsx)).
- **De koersregel volgt de getoonde aandelen**, ook na zoeken of kiezen. De voetregel over het rendement blijft over de hele lijst gaan.
- **Hergebruik.** Is er niets nieuw en past de uitkomst bij het koersbestand, dan blijft zij staan. Anders volgt een berekening zonder opvraag.
- **De browser vraagt drie aandelen tegelijk** ([koersen.ts](../../../../../frontend/app/koersen.ts)), elke notering één keer per opening.
- **Geen sprong in Per sector.** “nog geen koers” is breder dan een koers en duwde op 1280 px de boekjaren naar een eigen regel. Elk vlak
  reserveert nu ruimte voor een gewone koers; een eerste koers houdt zolang de lijst openstaat de ruimte van die tekst.

## Herstel: alleen wat na de koers is opgevraagd, bevestigt haar

De aanname die niet houdt: nabijheid in tijd bewijst dat een splitsings- of dividendreeks bij het koersbestand hoort. Eerst was dat “dezelfde dag”,
daarna “hoogstens een uur verschil”, en ten slotte “de dag vóór het ophalen staat altijd vast”. Ook dat laatste klopt niet: een later koersbestand
kan een vertraagde of gecorrigeerde slotkoers van een eerdere handelsdag bevatten. De bevestiging gaat over het koersbestand, niet over een kalenderdag. Op
`main` bleef zij verborgen, omdat Prijs koers en reeksen altijd in dezelfde ronde opvroeg.

- **Bewijs.** `loopt_achter` in [prijs.py](../../../../../backend/aimm/normalisatie/prijs.py) vergelijkt alleen de volgorde. Is de reeks vóór de koers
  opgevraagd, dan bevestigt zij geen enkele dag en geeft normalisatie de reden mee. Koers / winst, het gemiddelde, beurswaarde en de verandering met
  dividend blijven dan open, in Prijs en in de vergelijking. De koers zelf blijft staan en splitsingen die de historie al noemt, blijven bekend.
- **Opnieuw ophalen.** Een reeks die achterloopt is bij de volgende gelegenheid aan de beurt, zonder wachttijd. Het uur geldt alleen nog voor een
  koers of wisselkoers waarin de nieuwste dag ontbreekt.
- **Volgorde.** `_haal_prijsbronnen` haalt eerst de koers en beslist daarna wat nog nodig is. Een gewone ronde bevestigt zichzelf dus altijd.
  Daarmee vervielen de tijdsmarge en de regel die splitsingen liet meeliften op een onvolledige koers.

`PRIJSVERSIE` is verhoogd, zodat opgeslagen uitkomsten opnieuw worden berekend.

## Bewijs

Eerste bouw, eigen testomgeving op 28 december 2026: Ahold Delhaize, Shell, Nike, Alphabet en Bank of America uit de broncache, met echte opvragen bij EODHD.
Ophaaltijden zijn in de testdatabase teruggezet. De bronfout is een noteringscode die EODHD niet kent.
Rijhoogten en teksten zijn per beeld in Chromium vastgelegd.

| Proef | Uitkomst |
|---|---|
| Lijst, 1280 px, alles aan de beurt | “Koersen bijwerken: 0 van 5.” tot “4 van 5.”, daarna “bijgewerkt vandaag om 18:41.” Alleen de twee rijen met een foutmelding werden hoger |
| Bronfout met oudere koers | Koers blijft; “Koers van 22 december niet bijgewerkt.”; achter ⋮ “Bijwerken mislukt: EODHD gaf HTTP 404.” |
| Bronfout zonder koers | “Koers ophalen mislukt.”; de koersregel eindigt met “2 koersen niet bijgewerkt.” |
| Herladen | Alleen de twee mislukte koersen tellen: “0 van 2.” |
| Eén koers van een halfuur oud | De telling loopt tot 4; de koersregel houdt het oudste tijdstip, 18:13 |
| Per sector op 1280 px en lijst op 390 px | Geen enkel vlak verandert van hoogte, ook niet bij een eerste koers |
| Uitkomst van Prijs ontbreekt, bestand van vandaag | De koers verschijnt zonder telling, met haar eigen ophaalmoment |
| Shell van Londen naar Amsterdam en terug | 45,81 EUR na “0 van 1.”; terug direct 38,36 GBP met hetzelfde ophaalmoment, zonder telling |
| Prijs van Alphabet | 292,91 USD, slotkoers 24 december 2026, gelijk aan de lijst |
| FIRDS onbereikbaar | Koersen en splitsingen binnen enkele seconden bewaard; koers / winst blijft staan bij Ahold, Alphabet en Shell |

Herhaling van de reviewproeven. Nike met echte bestanden, een nagebootste splitsing van 2 voor 1 en een gestuurde klok:

| Proef | Uitkomst |
|---|---|
| 1. Historie drie uur ouder, nieuwe koers, aanvulling mislukt | Koers 16,65 USD direct; koers / winst open: “De splitsingshistorie is ouder dan de koers en kan een splitsing missen.” Verandering met dividend open: “De dividendreeks is ouder dan de koers en kan een dividend missen.” |
| 1. Vijf minuten later opnieuw openen | Geen koersopvraag, wel splitsingen en dividend; “Het aandeel is gesplitst op 28 december 2026 (2 voor 1).” |
| 2. Koersopvraag mislukt, historie komt binnen | Koers van 24 december blijft, koers / winst blijft 15,9 |
| 2. Koers volgt na veertig minuten, aanvulling mislukt | Koers / winst open met dezelfde reden |
| 2. Twee uur later opnieuw openen | Splitsingen opnieuw gevraagd; de reden noemt de splitsing |
| 3. Als 2, maar de late koers is een gehalveerde slotkoers van de vorige handelsdag, 24 december | Koers 16,65 USD van 24 december; koers / winst en dividend open met dezelfde redenen, geen 7,96× |
| 3. Twee uur later opnieuw openen | “Het aandeel is gesplitst op 24 december 2026 (2 voor 1).” Dividend weer beschikbaar |
| Gewone ronde van Prijs | Koers / winst 15,852, gelijk aan de eerste bouw |

Uit de vorige herstelronde, ongewijzigde schermcode:

| Proef | Uitkomst |
|---|---|
| Vergelijkadres `/?vergelijk=1&met=3` | Geen koersopvraag. Terug in de lijst worden alle drie de koersen gevraagd |
| Zoeken op “alphabet”, terwijl Nike mislukte | Alleen de dag en het tijdstip van Alphabet, zonder Nikes melding; de rendementsvoetregel blijft gelijk |

`test_alleen_een_splitsingshistorie_van_na_de_koers_bevestigt_haar` bewaakt dit voor splitsingen en dividend: een mislukte koers, een koers veertig
minuten later die niet verder reikt dan de vorige handelsdag, met mislukte aanvulling, herstel een minuut daarna en een gewone ronde van Prijs. Een gemiste splitsing is op het scherm niet te zien.

## Grenzen

- Zolang de splitsingshistorie achterloopt, kan de koerslijn in Prijs veel korter zijn; in de proeven begon zij pas bij de laatste koers. Na een
  geslaagde aanvulling loopt zij weer vanaf 1989.
- Prijs vraagt de koers nu vóór de andere bronnen op en niet meer tegelijk. Dat kost één opvraag bij EODHD extra wachttijd.
- Meldt EODHD een splitsing nog niet in een historie van na de koers, dan ziet AIMM haar pas bij de volgende verversing, zoals vóór deze stap.
- De proef had vijf aandelen, niet de twaalf van de live lijst. Toevoegen via Zoeken is niet apart gespeeld; een notering zonder koers wel.
- Een nieuw aandeel krijgt koers / winst pas als FIRDS de soort van het effect heeft geleverd, zoals nu op Prijs.
- Wie de lijst tijdens het bijwerken herlaadt, kan een lopende koersopvraag herhalen. De nieuwste levering geldt.

<!-- promptmanager-loop-run-trace run=866 -->
## Runspoor AIMM #271

Dit runspoor vat het opgeslagen bewijs van AIMM #271 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #271
- Keten: `Implementation`
- Branch: `delivery/run-866-mijn-aandelen-koersen-bijwerken` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `6a78b3831665`, spec `dae170030cf7`

### Release

- Automatisch geaccepteerd op 2026-12-28 19:51:04 na een positieve acceptatieproef (item #14836) en het oordeel van de Supervisor (item #14837).
- Releasecommit: `a71f2103a885`
- Mergecommit: `753d46b858b8`
- Gedeployde commit: `753d46b858b8`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6a78b3831665`, spec `dae170030cf7`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6a78b3831665`, spec `dae170030cf7`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `6a78b3831665`, spec `dae170030cf7`
- Eerdere controlerondes: 3

### Hoofdbranch

- Hoofdbranch `8951604a2e28` samengevoegd vóór de review: merge `6a6da1e95df1`
- Controles op het samengevoegde resultaat (item #14813): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `78131c4caa90`, spec `dae170030cf7`, bevindingen: 3
  - hoog: Bij het bestaande vergelijkadres \[pad weggelaten\] is opLijst waar en start de nieuwe hook koersopvragen voor de hele lijst, zoals een geïsoleerde proef met drie noteringen bevestigde, waardoor de vergelijking opgeslagen uitkomsten kan wijzigen in strijd met de architectuurregel dat zij nooit gegeve…
  - hoog: De nieuwe route bewaart de volledige prijsanalyse voordat de splitsingshistorie is bijgewerkt, waardoor een belegger bij een splitsing van twee voor één met een eerder die dag opgehaalde historie in de vergelijking een koers-winstverhouding van 7,96 kan zien waar de onafhankelijke rekenproef met de…
  - middel: De koersregel gebruikt overzicht.alle in plaats van de getoonde rijen, waardoor bij zoeken naar bijvoorbeeld Alphabet een verborgen aandeel met een oudere ophaaltijd of mislukte koers de belegger ten onrechte kan laten denken dat de zichtbare koers achterloopt of niet is bijgewerkt.
  - Tegelijk met de controles (item #14805): controles green in 183 s, review in 100 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `48a9b4e15070`, spec `dae170030cf7`, bevindingen: 1
  - hoog: Als een koersopvraag mislukt maar de splitsingshistorie binnenkomt en de koers veertig minuten later alsnog een inmiddels gemelde splitsing van twee voor één verwerkt, geldt de oudere historie ten onrechte als bevestiging van de aandelenbasis en toont de vergelijking in mijn rekenproef 7,96 maal de…
  - Tegelijk met de controles (item #14813): controles green in 190 s, review in 73 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `22fe2ccb540f`, spec `dae170030cf7`, bevindingen: 1
  - hoog: De reparatie vertaalt een achterlopende historie nog steeds naar een bevestigde kalenderdag, waardoor bij een vertraagde of gecorrigeerde slotkoers van de vorige handelsdag na een mislukte aanvulling de vergelijking in mijn rekenproef 7,96 maal de jaarwinst toont terwijl de veertig minuten oudere h…
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `6a78b3831665`, spec `dae170030cf7`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `a71f2103a885`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
