# Een beschadigde XBRL-verwijzing mag geen leaseaflossing van nul bewijzen

## Symptoom

Restrisico uit [loop 165, ronde 5](../leasebewijs-us-gaap/report.md).
Op 85f0f02 geeft de ongewijzigde registerlevering van Netflix een afgeleide nul.
Vervang in een kopie van 0001065280-26-000034_pre.xml het fragment van de eerste
US GAAP-verwijzing door `us-gaap_FinanceLeaseLiability`. De aflossing over
2022–2025 blijft terecht open. Verwijder vervolgens alleen dat xlink:href
of maak het leeg. AIMM geeft weer nul en de kas verliest haar voorbehoud.
2021 blijft steeds nul. De beschadiging is nagebootst.

## Oorzaak

In de SEC-lezer verwart `gebruikte_begrippen` de aanwezigheid van leesbare
begrippen met volledigheid. `_uit_linkbase` laat de kapotte verwijzing weg.
Andere geldige verwijzingen maskeren het gat, ook in de rekenbijlage.

## Gewenst gedrag

Bewaar leesbare begrippen en datums én meld afzonderlijk of de verwijzingen
in de gebruikte presentatie- of rekenrelaties toereikend zijn. Een ontbrekende,
lege of onbruikbare doelverwijzing maakt het bewijs van afwezigheid onvolledig.
Behoud de bestaande geldige verwijzingen naar eigen begrippen en de bestaande
bronroutes. Begrens alleen de afhankelijke afleiding voor de getroffen jaren.
Rechtstreeks gemelde bedragen blijven voorgaan. Laat beide gebruikers van het
leasebewijs dezelfde vaststelling volgen, ook bij gebruikelijke herberekening.
Geen uitzonderingen per onderneming, nieuwe bronopvraag of algemene XML-validator.

## Acceptatie

Herhaal de tegenproef en controleer de gedeelde regel ook voor rekenrelaties.
Toon dat bruikbare informatie naast het gat behouden blijft en dat de kas
en de afgeleide oordelen in Verdienkracht en Prijs hun voorbehoud behouden.
Vergelijk met de intacte leveringen. Verklaar eventuele verschillen uit de bron.
Hergebruik bestaande controles en breid alleen de kleinste essentiële proef uit.

## Reparatie

**Oorzaak.** `_uit_linkbase` gaf alleen de leesbare begrippen terug. Een verwijzing zonder doel verdween daardoor, en één
geldige verwijzing elders in de bijlage was genoeg om de bijlage volledig te noemen.

**Herstel.** De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) geeft per bijlage nu twee dingen terug: de
leesbare US GAAP-begrippen, en of elke verwijzing een begrip aanwijst. Een gat is:

- een `loc` zonder `xlink:href`, met een lege, of zonder begripsnaam achter `#`;
- een `us-gaap`-naam buiten het schema van FASB, want dan staat het begrip niet vast;
- een relatie waarvan de `loc` zelf ontbreekt.

Een verwijzing naar een eigen begrip of een ander schema blijft geldig. Voor presentatie en rekenrelaties geldt dezelfde
regel, ook als zij in het `.xsd` staan. De beslissing over de jaren blijft in
[leasetoelichting](../../../../backend/aimm/normalisatie/ondernemingen/leasetoelichting.py), die de bestaande melding van een
gat al volgt. De aflossing en de jaarlast op gebruiksrechten gebruiken samen die ene vaststelling. De reden bij een open
jaar luidt nu dat de bijlagen “niet volledig aanwezig en leesbaar” zijn, omdat “onleesbaar” voor dit geval niet klopt.
`PUBLICATIEKEUZE` gaat van 159 naar 160, zodat opgeslagen jaarcijfers volgens de nieuwe regel worden herberekend.

### Bewijs

Invoer: de registerlevering van Netflix (CIK 1065280) uit de broncache. In het geheugen is steeds één bijlage gewijzigd.
“Voor” is `346f24a`. 2019–2021 blijft in deze tabel overal nul.

| Eerste US GAAP-verwijzing in 0001065280-26-000034 | Presentatie voor | Presentatie na | Rekenbijlage voor | Rekenbijlage na |
|---|---|---|---|---|
| Ongewijzigd | 2022–2025 nul | 2022–2025 nul | 2022–2025 nul | 2022–2025 nul |
| Wijst naar `FinanceLeaseLiability` | open | open | open | open |
| `xlink:href` verwijderd | nul | open | 2022 nul, 2023–2025 open | open |
| `xlink:href` leeg | nul | open | nul | open |
| Geen begrip achter `#` | nul | open | nul | open |
| Hele `loc` verwijderd | nul | open | 2022 nul, 2023–2025 open | open |
| `us-gaap`-naam in het eigen schema | nul | open | nul | open |

- **Leesbare rest.** Staat naast het gat een leesbare verwijzing naar `FinanceLeaseLiability`, dan blijven de jaren open
  om dat begrip, zoals zonder gat.
- **Andere verslagen.** In elk ander Netflix-verslag met bijlagen is om de beurt één verwijzing verwijderd, in de
  presentatie en in de rekenbijlage. Bij de verslagen over 2019–2024 gaan alleen de jaren open die het verslag meldt.
  Bij oudere verslagen verandert geen nul.
- **Verdienkracht en Prijs.** Na de beschadiging noemt de kas van 2025 weer “vóór aflossing van financiële leases”, ook in
  de meerjarige winstkwaliteit en in de kasmaat die Prijs overneemt. De vereiste groei is met de echte rekenregel
  doorgerekend, op een gekozen beurswaarde van 200 miljard USD en een gekozen rente van 4,5%. Waar zij onder de rente
  ligt, staat nu “niet uitgesloten”; vóór het herstel stond daar niets.
- **Geen bijwerking.** Voor en na verschillen bij drie beschadigingen alleen de aflossing en wat daaruit volgt.
- **Intacte leveringen.** Alle 17 leveringen met SEC-bijlagen uit de vaste lijst en het register geven dezelfde
  jaarcijfers en analyse. Alleen de tekst van de reden wijzigt, bij Netflix, Apple, UnitedHealth en Nike. In de 191
  presentatie- en 189 rekenbijlagen heeft elke verwijzing een begrip en elke relatie een `loc`. Een `us-gaap`-naam buiten
  het FASB-schema komt alleen voor bij het oude adres `taxonomies.xbrl.us`.
- **Regressieproef.** De bestaande proef kreeg drie gevallen: geen `href` in de presentatie, een lege `href` in de
  rekenbijlage, en een geldige verwijzing naar een eigen begrip die de nul laat staan. De twee gevallen
  met een gat falen op `346f24a`. Nu slagen ze, samen met de proef voor afschrijvingen (18 tests). De architectuurcontrole meldt geen schendingen.

### Grenzen

- Ontbreekt een `xlink:href`, dan laat de lezer van de staten zoals voorheen alle relaties van die bijlage weg. Daardoor
  kunnen ook andere bedragen uit dat verslag openblijven. Dat gedrag is strenger dan nodig, maar geeft geen onterechte
  zekerheid en is niet gewijzigd.
- Een verkeerd gespelde maar volledige begripsnaam herkent AIMM niet als gat. Daarvoor is de taxonomie zelf nodig.
- Een beschadigd lid of een beschadigde as in de XBRL-instantie valt buiten deze opdracht en is niet onderzocht.
- De beschadigingen zijn nagebootst. De schermen zelf zijn niet bekeken.

### Aanvulling: de vorm van de verwijzing (R1-F1)

**Oorzaak.** De regel hierboven somde op wat stuk was en nam elke niet-lege naam aan. Zo gold `#us-gaap_#` als begrip, en
`#us-gaap_Foo Bar` ook. Wie alleen foute vormen uitsluit, mist steeds de volgende.

**Herstel.** De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) toetst nu wat goed is. Achter `#` hoort het
id van een begrip: een XML-naam van voorvoegsel, liggend streepje en begripsnaam. Alles wat daar niet volledig aan
voldoet, is een gat. Dit vervangt de toets op een lege naam. Eén patroon geldt voor `us-gaap` en eigen begrippen, in de
presentatie en de rekenbijlage. `PUBLICATIEKEUZE` blijft 160.

**Bewijs**, met de eerste US GAAP-verwijzing in 0001065280-26-000034, in beide bijlagen apart:

| Fragment | Gat voor (`8a1f713`) | Gat na |
|---|---|---|
| `us-gaap_#`, `us-gaap_Foo Bar` | nee | ja |
| `us-gaap_%20`, `us-gaap_2`, `us-gaap__`, `us-gaap_Finance/Lease` | nee | ja |
| `us-gaap_`, `us-gaap`, `FinanceLeaseLiability` | ja | ja |
| `us-gaap_FinanceLeaseLiability` | nee, begrip gelezen | nee, begrip gelezen |

- **Hele keten.** Bij `us-gaap_#` en `us-gaap_Foo Bar` staat de aflossing over 2022–2025 open en die over 2019–2021 op nul.
  De kas van 2025, die Prijs overneemt, en de winstkwaliteit over vijf jaar noemen weer “vóór aflossing van financiële
  leases”. Intact blijft alles nul, zonder voorbehoud.
- **Andere publicaties.** Alle 381 verschillende presentatie-, reken- en schemabestanden in de SEC-leveringen van de
  vaste lijst en het register geven dezelfde begrippen en dezelfde volledigheid als voor deze aanvulling. Geen enkele
  echte verwijzing, ook niet naar een eigen begrip, wordt dus alsnog een gat.
- **Regressieproef.** Eén geval erbij, met een spatie in de naam. De proeven voor leases en afschrijvingen slagen (19), en
  de architectuurcontrole meldt geen schendingen.

De grens blijft een welgevormde naam die niet bestaat, zoals `us-gaap_FinanceLeaseLiabilit`: die is zonder taxonomie niet
te herkennen.

### Aanvulling: XML bepaalt wat een geldige naam is (R2-F1)

**Oorzaak.** Beide eerdere versies beschreven zelf wat een naam is. Het patroon uit R1-F1 gebruikte `\w`, en dat omvat ook
tekens die XML in een naam verbiedt, zoals `²`. Van de eerste 129.000 Unicode-tekens nam het er 121 ten onrechte aan.

**Herstel.** De [SEC-lezer](../../../../backend/aimm/normalisatie/lezers/sec.py) heeft geen eigen patroon meer. De XML-lezer
die ook de bijlagen leest, beslist of het voorvoegsel en de begripsnaam geldige XML-namen zijn. Een schema kan een begrip
alleen zo noemen. De rest van de regel en `PUBLICATIEKEUZE` (160) zijn gelijk.

**Bewijs**, met de eerste US GAAP-verwijzing in 0001065280-26-000034, in beide bijlagen apart:

| Fragment | Gat voor (`2ba71c8`) | Gat na |
|---|---|---|
| `us-gaap_²`, `us-gaap_Foo²`, `us²gaap_Foo` | nee | ja |
| `us-gaap_#`, `us-gaap_Foo Bar`, `us-gaap_%20`, `us-gaap_2`, `us-gaap_a:b`, `us-gaap_Foo b='c'` | ja | ja |
| Geen `xlink:href`, niets achter `#`, `us-gaap_` | ja | ja |
| `us-gaap_FinanceLeaseLiability` | nee, begrip gelezen | nee, begrip gelezen |
| `us-gaap__` | ja | nee |

- **Hele keten.** Bij `us-gaap_²` en `us-gaap_#` staat de aflossing over 2022–2025 in beide bijlagen open en die over
  2019–2021 op nul. De kas van 2025, die Prijs overneemt, en de winstkwaliteit over vijf jaar noemen “vóór aflossing van
  financiële leases”. Zonder `xlink:href` staan dezelfde jaren open. Intact blijft alles nul, zonder voorbehoud.
- **Hele klasse.** Voor elk van die 129.000 tekens is de uitkomst vergeleken met de tekenlijst van XML 1.0, als eerste en
  als later teken van een naam. Geen enkel verboden teken wordt nog aangenomen. Binnen ASCII is de uitkomst gelijk.
- **Andere publicaties.** Alle 381 presentatie-, reken- en schemabestanden geven dezelfde begrippen en dezelfde
  volledigheid als voor deze aanvulling. De toets kost gemiddeld ongeveer 0,01 seconde per bestand.
- **Regressieproef.** Het geval met een spatie is vervangen door `us-gaap_²`, dat het vorige patroon doorliet. De proeven
  voor leases en afschrijvingen slagen (19), en de architectuurcontrole meldt geen schendingen.

**Grens.** Een geldige XML-naam die in de taxonomie niet bestaat, geldt niet als gat. Dat is een typefout als
`us-gaap_FinanceLeaseLiabilit`, en ook `us-gaap__`, want een los streepje is in XML een geldige naam. Het vorige patroon
weigerde die laatste. Een extra regel daarvoor zou weer een eigen tekenuitzondering zijn.

<!-- promptmanager-loop-run-trace run=855 -->
### Runspoor AIMM #260

Dit runspoor vat het opgeslagen bewijs van AIMM #260 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #260
- Keten: `Bugfix`
- Branch: `delivery/run-855-onvolledige-leaseverwijzing` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: ‘Koppeling niet aantoonbaar’

#### Release

- Automatisch geaccepteerd op 2026-12-28 12:22:37 na een positieve acceptatieproef (item #14683).
- Releasecommit: `65471bf95ca6`
- Mergecommit: `8a70011bc74b`
- Gedeployde commit: `8a70011bc74b`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Controles bij de geaccepteerde release: ‘Koppeling niet aantoonbaar’
- Vastgelegde controlerondes in deze run: 5

#### Hoofdbranch

- Hoofdbranch `13c70567b2d3` samengevoegd na de acceptatie: merge `9716886bbfc0`
- Controles op het samengevoegde resultaat (item #14690): uitkomst green
- Hoofdbranch `300e75c2e775` samengevoegd na de acceptatie: merge `65471bf95ca6`
- Controles op het samengevoegde resultaat (item #14694): uitkomst green; deze controles gaven de geaccepteerde release vrij

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `51ce80586fdf`, spec `38cc0db3e774`, bevindingen: 1
  - hoog: Bij de Netflix-registerlevering 0001065280-26-000034 accepteert de lezer zowel in de presentatie als in de rekenbijlage het nagebootste fragment '#us-gaap\_#' als geldig begrip doordat elke niet-lege naam volstaat, waardoor de aflossing over 2022–2025 opnieuw nul wordt en de belegger het kasvoorbeho…
  - Tegelijk met de controles (item #14664): controles green in 182 s, review in 141 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `5863e2d5d7ae`, spec `38cc0db3e774`, bevindingen: 1
  - hoog: De reguliere expressie accepteert '#us-gaap\_²' ondanks de ongeldige XML-naam, waardoor bij deze nagebootste beschadiging van de eerste US GAAP-verwijzing in beide Netflix-bijlagen van 0001065280-26-000034 het gat onopgemerkt blijft en bij de rekenbijlage de aflossing over 2022–2025 aantoonbaar weer…
  - Tegelijk met de controles (item #14671): controles green in 177 s, review in 128 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 10, gecontroleerde versie inhoud `477d22223301`, spec `38cc0db3e774`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14678): controles green in 197 s, review in 129 s

#### Acceptatieproeven

- Versie `b8a9373dea5f`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
