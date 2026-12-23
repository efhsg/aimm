# Bouwverslag 07h · Prijs van Europese banken

## Resultaat

Op **Prijs** staat bij vier Europese banken nu een ondergrens van het rendement op boekwaarde. Die was bij alle vier open.
Vergeleken met 07g (`9813d63`) op dezelfde opgeslagen levering, over 2025 in miljoen EUR:

| Bank | Winst voor gewone aandeelhouders | Boekwaarde | Rendement op boekwaarde |
| --- | --- | --- | --- |
| ABN AMRO | hoogstens 2.252 → **2.035** (2.252 − 217) | hoogstens 27.040, gelijk | open → **minstens 7,5%** |
| ING | hoogstens 6.327 → **6.327** | hoogstens 49.698, gelijk | open → **minstens 12,7%** |
| Nordea | hoogstens 4.814 → **4.814** | hoogstens 32.419, gelijk | open → **minstens 14,8%** |
| Santander | hoogstens 14.101 → **13.479** (14.101 − 622) | open → **hoogstens 103.170** (112.748 − 9.578) | open → **minstens 13,1%** |

**Afwijking van de spec bij ABN AMRO.** De referentie met de AT1-aftrek (hoogstens 23.807, minstens 8,5%) wordt niet gehaald. Die
aftrek is geschrapt op grond van Erwins bericht van 23 december 2026: de route mag bij twijfel geheel wegvallen. Die twijfel is niet weg te
nemen. De vermogenstabel noemt geen valuta, en de toelichting noemt ook AT1-bedragen zonder datum en zonder duidelijke betekenis. De
winst van 2.035 blijft precies. Minstens 7,5% klopt, maar is ruimer.

**Koers / boekwaarde en rendement op de koers blijven bij alle vier open.** Bij ING, Nordea en Santander is niet bewezen dat er
één soort aandelen uitstaat; die regel uit 07 is niet veranderd. De notering van ABN AMRO is een certificaat, waarvan de
verhouding tot het aandeel niet vaststaat. Koers / winst blijft op de verwaterde winst per aandeel: ING 12,8, Nordea 11,4,
Santander 11,7 en ABN AMRO open.

In **Bekijk bedragen → Herkomst** staan het verslag, de link, de regel en kolom, het gedrukte bedrag, de verklaring en
de aansluiting op de winst per aandeel in XBRL. ABN AMRO en Santander melden de winst als “tabelbedrag”; bij ING en Nordea blijft het
XBRL-bedrag de bron en bewijst de toelichting alleen dat dit de teller is.

## Waar wat wordt beslist

- `lezers/banktoelichting.py`: wat de bank zelf aanwijst. Drie vormen: een regel “Basic earnings” naast aantal en winst per aandeel, de
  winstregel die de verklaring noemt, of het subtotaal na precies de aanpassingen uit de verklaring. Niet leesbaar geeft een reden.
- `toelichtingsbewijs.py`: of dat aansluit op de XBRL-feiten, over alle tabellen en taalversies. De winst per aandeel controleert alleen.
- `boekwaarde.py`: welk bedrag of welke grens geldt. Een rechtstreeks XBRL-bedrag gaat voor, tenzij het een ander XBRL-bedrag of de
  toelichting tegenspreekt of hoger is dan de winst van alle aandeelhouders. Dat wordt over alle indieningen en taalversies samen
  beslist, vóór de keuze ertussen. De volgorde van de versies doet er daardoor niet toe.
- `boekwaarde.tsx`: toont het opgeslagen bewijs. Analyse is niet gewijzigd.
- `PUBLICATIEKEUZE` ging van 104 naar 106, zodat AIMM opgeslagen verslagen herberekent zonder ze opnieuw op te halen.

Bij Santander ontbreekt het eigen vermogen van de aandeelhouders als XBRL-bedrag. AIMM leidt het af uit twee XBRL-feiten, alleen als de
rekenrelaties van het verslag het belang van derden met gewicht 1 in het groepstotaal meetellen.

## Tegenspraak

Alleen een volledig gelezen tabel geeft een winstbedrag. Periode, eenheid, valuta en teken moeten vaststaan. Een andere tabel die dezelfde
winst noemt en afwijkt of niet volledig te lezen is, spreekt tegen. Een regel met een andere betekenis telt niet mee.

Bedragen in lopende tekst leest AIMM niet meer. Eerdere versies deden dat wel, en elke andere schrijfwijze van teken, valuta of periode
opende een lek, zoals “− €2,035 million” met een spatie na het minteken. Noemt een zin over winst een getal, dan geldt de grens van 07g.
Dat geldt ook voor een jaartal, want 2035 kan een jaar of een bedrag zijn. Alleen een nootverwijzing, de naam AT1 en het paragraafnummer
vóór de zin tellen niet als getal. Een tabelregel met 2036 zonder scheidingsteken spreekt om dezelfde reden tegen. In de vier banken en hun
eerdere jaren kost dat geen enkel precies bedrag.

In echte verslagen van 2025 is telkens één plek gewijzigd:

| Wijziging | Winst |
| --- | --- |
| ABN AMRO, tweede tabel met (2,035) of − 2,035 | hoogstens 2.252 |
| ABN AMRO, een zin met “− €2035 million”, “− €2,035 million”, “2036”, “EUR2036m” of een andere schrijfwijze | hoogstens 2.252 |
| ING, tabel “in CZK million” of “in millions of US dollars”; ABN AMRO, tweede tabel in US dollars | hoogstens 6.327 en 2.252 |
| ABN AMRO, 2.036 in een tweede tabel, met of zonder scheidingsteken, onder een tussenkopje, zonder jaar, of in een kolom “2025 (2024)” | hoogstens 2.252 |
| ABN AMRO, tweede tabel met 2.035, of met 2.186 over 2024 | blijft 2.035 |
| ING, tweede “Basic earnings” van 6.337 (geeft ook 2,12 per aandeel) of een verkeerde schaal | hoogstens 6.327 |
| ING, extra regel “Profit from continuing operations” van 6.337 | blijft 6.327 |
| Santander, rechtstreeks XBRL-bedrag van 13.400 of in USD in één taalversie, of 13.478 in alleen de Spaanse tekst | hoogstens 14.101 |
| Nordea, verklaring van de berekening weg of een andere valuta | hoogstens 4.814 |

De keuze is streng: ook een zin over winst die alleen een jaartal noemt of de juiste winst herhaalt, geeft de grens.

Andere jaren en vormen: ABN AMRO 2024, ING 2024, Nordea 2023 en Santander 2022 worden precies. ABN AMRO 2023 blijft een grens, omdat
die toelichting platte tekst zonder tabel is. ING 2021 blijft een grens, omdat het verslag een te hoog XBRL-bedrag meldt.

## Controles

- `scripts/check.sh`: 278 backendtests en de typecheck geslaagd. Twee nieuwe tests in `test_boekwaarde.py` bewaken de teller, met teken,
  valuta en getallen in een zin, en een strijdig bedrag in één indiening.
- `scripts/architectuur.sh`: geen schendingen. `scripts/opslagcontrole.sh`: geslaagd.
- `scripts/vergelijk.sh 9813d63` op `loop-65`, 20 ondernemingen: alleen bij de vier banken veranderen bedragen, uitsluitend winst en
  boekwaarde. Bij de andere zestien, ook NN, Sampo, Tryg en Bank of America, verandert alleen het versienummer.
- Browserproef in de testomgeving met de vier banken: tegels en Herkomst als hierboven, op 390 px geen horizontale overloop. De
  aansluiting toont de hele schaal: bij Santander 13.479 miljoen EUR ÷ 14.890.304.840 aandelen, tegenover 0,905 EUR in XBRL.

## Grenzen

- De lezer kent Engels, Zweeds en Spaans, zoals de vier banken schrijven. Een andere taal of tabelvorm houdt de grens van 07g, met de reden.
- Er is geen proef met een vijfde Europese bank. De verslagen van BNP Paribas, KBC, BBVA en Danske Bank zijn groter dan de 1 MB die de
  beschikbare ophaalroute toestaat. Dat andere banken herkend worden, is dus niet aangetoond.
- Een regel of zin die alleen van verlies spreekt in plaats van winst, herkent de lezer niet als dezelfde post.
- De boekwaarde blijft bij alle vier een bovengrens: een deel van het eigen vermogen is in de XBRL-relaties niet benoemd.

<!-- promptmanager-loop-run-trace run=734 -->
## Runspoor AIMM #139

Dit runspoor vat het opgeslagen bewijs van AIMM #139 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #139
- Keten: `Implementation`
- Branch: `delivery/run-734-07h-prijs-europese-banken` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `2dd287c58543`, spec `6d89834977ce`

### Release

- Releasecommit: `0a5bdd27573d`
- Mergecommit: `2e078c6b3ef6`
- Gedeployde commit: `2e078c6b3ef6`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2dd287c58543`, spec `6d89834977ce`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2dd287c58543`, spec `6d89834977ce`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `2dd287c58543`, spec `6d89834977ce`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `181b3aa63a65`, spec `6d89834977ce`, bevindingen: 4
  - hoog: Een strijdig rechtstreeks XBRL-bedrag kan bij samenvoeging van taalversies verdwijnen doordat \_samen alleen bedrag en begrip vergelijkt en de bewijsstatus negeert: bij twee versies met de ING-cijfers en één afwijkend rechtstreeks winstfeit van 6.100 miljoen gaf omkering van de volgorde afwisselend …
  - hoog: De controle op tegenspraak beperkt zich tot enkele herkende formuleringen en tabelvormen: bij de opgeslagen ABN AMRO-toelichting bleef de teller van 2.035 miljoen geldig met een tweede tabel die voor 2025 expliciet 2.036 miljoen aan gewone aandeelhouders toerekent of een zin met ‘EUR 2,036m’, en bl…
  - hoog: De vermogenstoets negeert de tabelvaluta en verwijdert de valuta uit de sleutel van de XBRL-standen, waardoor de ABN AMRO-tabel na wijziging van de kop naar ‘in USD millions’ nog steeds de aftrek van 3.233 miljoen EUR ondersteunt en een afwijkende rapportagevaluta of foutieve eenheidskop de ondergr…
  - middel: Herkomst toont bij Santander de gedrukte teller in miljoenen en het gewogen aantal in hele aandelen zonder hun verschillende schalen te vermelden, waardoor de Spaanse aansluiting ‘13.479 ÷ gewogen aantal 14.890.304.840’ op 0,905 EUR voor de belegger een factor miljoen tekortkomt, hoewel de opgeslag…
  - Tegelijk met de controles (item #12699): controles green in 70 s, review in 147 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `141570c9ef09`, spec `6d89834977ce`, bevindingen: 3
  - hoog: De controle negeert een hele AT1-verklaring zodra die ook een vergelijkingsjaar noemt, waardoor bij de opgeslagen ABN AMRO-noot een strijdige stand van EUR 2.000 miljoen op 31 december 2025 met de gebruikelijke toevoeging ‘(2024: EUR 2,000 million)’ toch minstens 8,5% rendement oplevert, terwijl de…
  - hoog: De controle accepteert beide tekens voor een genoemd winstbedrag, waardoor een tweede tabel met ‘Profit attributable to ordinary shareholders’ van (2,035) miljoen naast de positieve ABN AMRO-teller bij een achtergebleven verliesbedrag of tekenfout toch exact 2.035 miljoen winst en minstens 8,5% ren…
  - hoog: De valutacontrole behandelt een onbekende valuta als een ontbrekende valuta, waardoor de opgeslagen ABN AMRO-vermogenstabel met de expliciete kop ‘in millions of US dollars’ of ‘in CZK millions’ bij een afwijkende rapportagevaluta of foutieve eenheidskop nog steeds 3.233 miljoen EUR aftrek en minst…
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `5c785041d0c9`, spec `6d89834977ce`, bevindingen: 1
  - hoog: De vergelijking verliest nog steeds betekenis bij onvolledig gelezen bedragen: bij de opgeslagen ABN AMRO-noot behoudt de toevoeging ‘Basic earnings in 2025 were − €2,035 million’ exact 2.035 miljoen winst en minstens 7,5% rendement, terwijl dezelfde zin zonder spatie na het minteken terecht terugv…
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `d1cf5c276fd8`, spec `6d89834977ce`, bevindingen: 1
  - hoog: De nieuwe controle verwijdert bedragen tussen 1900 en 2099 zonder duizendtalscheiding als jaartallen, waardoor de opgeslagen ABN AMRO-noot met ‘Basic earnings in 2025 were − €2035 million’ bij een gangbare schrijfwijze van een strijdig verlies toch exact 2.035 miljoen winst en minstens 7,5% rendeme…
  - Tegelijk met de controles (item #12724): controles green in 65 s, review in 96 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `2dd287c58543`, spec `6d89834977ce`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #12731): controles green in 61 s, review in 127 s

### Acceptatieproeven

- Versie `0a5bdd27573d`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-23 19:15:30: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
