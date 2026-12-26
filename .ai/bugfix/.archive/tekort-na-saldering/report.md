# Weerbaarheid mist een zeker tekort na saldering

## Symptoom

Bij 50 miljoen kas en een kortlopende schuld van 100 miljoen min 40 miljoen verrekenbare activa
toont **Verdienkracht → Kan het bedrijf een klap aan?** een onzekere dekking van minstens 0,83 keer.
Zelfs na de volledige aftrek resteert 60 miljoen schuld. Er ontbreekt dus zeker 10 miljoen.

Dit is het open punt R6-F1 uit AIMM #191, na het [herstel van R5](../../../features/.archive/10-weerbaarheid/report.md#herstel-van-r5).
Het gaat om een gereproduceerd rekenvoorbeeld. Van de 182 onderzochte boekjaren bij 22 ondernemingen
is geen verkeerd oordeel door deze fout bekend.

## Reproductie

Op de uitgebrachte versie van 25 december 2026 geeft het bestaande voorbeeld
`test_een_saldo_telt_nooit_voor_meer_dan_zijn_uitkomst` in
[de bronproef voor saldering](../../../../backend/tests/test_weerbaarheid.py) de invoer.

1. Neem het brede anker `ifrs-full:CurrentFinancialLiabilities`. Het eigen subtotaal is de enige verplichting.
   De rekenrelaties bewijzen 100 kortlopende leningen met gewicht +1 en 40 financiële activa met gewicht −1.
2. Bepaal de grenzen voor kort en totaal. Beide geven nu alleen een maximum van 60.
3. Vergelijk met 50 kas in plaats van 80. De analyse geeft ‘onzeker’. Bij 80 geeft zij terecht ‘overschot’.

## Oorzaak

De [verdeling van verplichtingen](../../../../backend/aimm/normalisatie/ondernemingen/verplichtingen.py)
behoudt bij een onbekende samenstelling met een aftrekpost alleen het saldo als maximum.
Daardoor gaat ook het deel verloren dat zelfs na volledige aftrek zeker financiering blijft.

## Gewenst gedrag en controle

- Bij deze sluitende uitsplitsing zijn kort en totaal beide 60. Bij 50 kas is de dekking 0,83 keer met een tekort van 10.
  Bij 60 is de dekking precies 1 en bij 80 is er een overschot. Herkomst maakt de aftrek controleerbaar.
- Bewaar onzekerheid waar de samenstelling ook na de aftrek ruimte laat voor meerdere uitkomsten.
  Een gemengd saldo bewijst op zichzelf geen financiering.
- Vergelijk met de opgeslagen leveringen, in het bijzonder Netflix. Onderbouw een veranderd oordeel met de bronposten.

## Reparatie

**Keuze buiten het rapport.** Kan een aftrek ook een handelsschuld of andere uitgesloten post verkleinen, dan loopt de band van
‘alles gaat van de zekere financiering af’ tot ‘eerst gaat af wat geen financiering is’. Een uitgesloten post telt ook in een saldo niet mee.

### Oorzaak en herstel

De verdeling gooide bij een aftrek de onderdelen weg en hield één bedrag over. Nu blijven alle onderdelen en de aftrek staan,
met de post waarin zij zijn gesaldeerd. Eén functie, `_grenzen` in
[verplichtingen.py](../../../../backend/aimm/normalisatie/ondernemingen/verplichtingen.py), bepaalt daaruit per saldo:

- minstens = zekere financiering − aftrek, nooit onder nul;
- hoogstens = zekere en mogelijke financiering, en nooit meer dan het saldo.

De herkomst toont de onderdelen, de post waar zij in zitten en onder een eigen kop de aftrek. `PUBLICATIEKEUZE` is met één verhoogd,
zodat bewaarde jaarcijfers opnieuw worden bepaald.

### Routes naar dezelfde regel

Nagespeeld met de code van vóór en na het herstel, voor kort en totaal. ‘Open’ is geen ondergrens.

| Route | Eerst | Nu |
|---|---|---|
| Voorbeeld uit dit rapport, met breder of smaller anker | open–60 | 60–60; kas 50 tekort, 60 genoeg, 80 overschot |
| Dezelfde aftrek alleen in de rekenrelaties van de toelichting | open–60 | 60–60 |
| Kortlopend totaal zelf: 100 lening + 500 handelsschuld − 40 | open–560 | 60–100 |
| Tussentotaal binnen het saldo | open–60 | 60–60 |
| Afgetrokken post is zelf een saldo (40 − 30), op de balans | open–90 | 60–90 |
| Lease van 50 in een saldo van 100 overig − 40 | 50–60, onterecht tekort bij 40 kas | 10–60 |
| Lease van 30 afgetrokken van een lening, maar aanwezig in een andere post | 30–170 | 100–170 |
| Alleen handelsschuld − activa | open–60 | 0 |
| Lease die in geen post kan zitten, naast 100 lening zonder leases − 40 | 30–60 | minstens 60, bovengrens open met reden |

Een uitsplitsing in de toelichting die niet sluit, of waarvan de aftrek zelf een saldo is, bewijst niets: de band blijft open tot het saldo.

### Opgeslagen leveringen

Vergeleken met de startversie: alle 29 ondernemingen van `proef-09k` en de vier noteringen die alleen in het register staan
(Netflix, Micron, Sligro en Shell Amsterdam), samen 282 boekjaren. Geen oordeel over kas of rente verandert.
In geen enkel jaar bevat een verplichting een aftrek die de zekere financiering verkleint.

Eén band verandert: **Netflix 2011, totaal**, van open–2.426,4 naar 200,0–2.190,6 miljoen dollar.

- Zeker: `SeniorLongTermNotes` 200,0.
- Telt niet mee: `DeferredRevenueCurrent` 148,8 en `AccountsPayableCurrent` 87,0. Samen het verschil in de bovengrens.
- Mogelijk: onder meer `RelatedPartyTransactionDueFromToRelatedParty`. Het verslag meldt −200,0 met gewicht −1; dat verhoogt de
  verplichtingen met 200,0. Het begrip bewijst geen financiering en telt dus alleen in hoogstens.

Kort 2011 van Netflix blijft hoogstens 989,3 tegenover 797,8 kas: onzeker.

### Controle

De bestaande proef voor saldering is vervangen door `test_een_aftrek_laat_alleen_het_zekere_deel_over`: dezelfde invoer, plus een
saldo met handelsschuld en een met een te kleine lening, op de balans en in de toelichting. `check.sh` (403 tests en de types),
`architectuur.sh` en `opslagcontrole.sh` (36 van 36 leveringen) zijn groen.

### Blijft open

- Een negatief gemelde verplichting met gewicht +1 buiten een saldo laat de grenzen open met de bestaande reden, net als een saldo
  met eigen vermogen erin. Dat komt in de 282 boekjaren niet voor en is niet verruimd.
- Een saldo binnen een saldo wordt als één geheel gerekend. De band kan daardoor ruimer zijn dan nodig, niet te smal.
- De nieuwe kop in de herkomst is op types gecontroleerd en niet in de browser bekeken. Geen opgeslagen verslag toont hem.

### Herstel van R1

**Keuze die de fout mogelijk maakte (R1-F1).** `_post` in
[weerbaarheid.py](../../../../backend/aimm/normalisatie/ondernemingen/weerbaarheid.py) gaf elk bedrag dat van het gemelde feit afwijkt de uitleg
voor een negatief gemelde rentelast. Een balanspost kan ook afwijken door haar gewicht. De uitleg volgt nu uit teken en gewicht samen:

| Gemeld | Uitleg |
|---|---|
| Rentelast, negatief | ongewijzigd: gerekend zonder minteken |
| Balanspost, negatief en afgetrokken | aftrekken van een negatief bedrag verhoogt de verplichtingen, dus AIMM telt het bedrag op |
| Balanspost, negatief en opgeteld binnen een saldo | dat verlaagt de verplichtingen, dus AIMM trekt het bedrag af |

Ook het label bij het feit zegt nu ‘Negatief gemeld en afgetrokken: verhoogt de verplichtingen’ in plaats van alleen ‘Afgetrokken’.
Zo klopt het ook bij een post die uit meerdere feiten bestaat.

**Ook hersteld, in `_grenzen`.**

- R1-F2: de aftrek van een uitgesloten post telt alleen binnen een saldo. Lening 100 en losse handelsschuld −40 geeft weer 100–100.
- R1-F4: een lease uit de toelichting kreeg één vaste plaats, de grootste post. Nu telt elk saldo waarin zij kan zitten: wat daar van de
  aftrek overblijft, gaat in minstens van de lease af. Saldi 100 − 10 en 90 − 80 met een lease van 70 geven open–100 in plaats van
  een ondergrens van 60. Hetzelfde geldt als de lease over twee saldi gespreid kan zijn (twee keer 100 − 40: open–120).
  Wijst het verslag de lease aan een losse post toe, dan blijft zij volledig zeker (70–110).

**Bewijs.** Achttien nagespeelde vormen, waaronder alle routes hierboven, geven voor kort en totaal de verwachte grenzen.
Over 33 leveringen en 282 boekjaren wijkt alleen Netflix 2011, totaal, af van de startversie, met dezelfde 200,0–2.190,6 als hierboven.
R1-F2 staat als één regel in de bestaande proef. `check.sh` (405 tests en de types), `architectuur.sh` en `opslagcontrole.sh`
(36 van 36) zijn groen.

De herkomst is in de browser bekeken op een klaargezette Netflix. Het scherm toont de laatste tien boekjaren en dus niet 2011. Voor de
proef is de uitkomst van 2011 uit de broncache daarom in het antwoord aan de browser gezet. De post toont 200 miljoen met de nieuwe
uitleg, daaronder het gemelde feit van −200 miljoen. De kop voor een aftrek is niet bekeken; geen opgeslagen verslag heeft er een.

### Herstel van R2

**Gedeelde aanname.** De berekening koos één antwoord waar het verslag er meer toelaat: de som van de onderdelen boven het gemelde
saldo (R2-F1) en de grootste post als plaats van een lease (R2-F2). Beide keuzes zijn vervallen.
Wat het verslag niet beslist, blijft als onzekerheid in de grenzen en in de herkomst staan.

**Keuze.** Wijkt een gemeld totaal binnen de afrondingsmarge af van onderdelen met een aftrek, dan lopen de grenzen van de laagste
tot de hoogste van beide. De marge zelf verruimt niets: sluit de optelling precies, dan blijft de band 60–60.

| Gemeld, bij 100 lening − 40 en marge 0,5 | Eerst | Nu | Oordeel bij gelijke kas |
|---|---|---|---|
| 59 | 60–60, tekort | 59–60 | 59 kas: onzeker |
| 60 | 60–60 | 60–60 | 60 kas: precies genoeg |
| 61 | 60–60, overschot | 60–61 | 61 kas: precies genoeg |

Bij 50 kas blijft het een tekort, bij 80 een overschot. Voor kort en totaal gelijk nagespeeld op elke route: de aftrek op de balans of in de toelichting,
direct in het kortlopende totaal, met een saldo dat het verslag niet zelf meldt, en met alleen een afwijkend kortlopend totaal.

**Leases.** Een lease uit de toelichting onthoudt nu alle posten waarin zij kan zitten. Alle leases samen moeten in die posten passen, hoe zij ook
zijn verdeeld. De herkomst noemt alleen een balanspost als er één overblijft, en zegt anders ‘Kan in meer dan één balanspost zitten’.
Dit kwam echt voor: bij **Alphabet 2019–2022** stond de financiële lease stellig in “Accrued Liabilities, Current”.
De grenzen van die jaren zijn gelijk gebleven.

**Bewijs.**

- 32 nagespeelde vormen, waaronder de routes en leases van eerdere rondes, geven de verwachte grenzen.
- In 120.000 willekeurige berekeningen (83.229 met een aftrek, ook met meerdere leases en afrondingsverschillen) ligt minstens nooit boven hoogstens.
- 33 leveringen, 282 boekjaren tegenover de startversie: alleen de band van Netflix 2011, totaal, verandert, zoals hierboven.
  Geen opgeslagen verslag heeft een afrondingsverschil bij een aftrek.
- De gevallen 59 en 61 staan als twee regels in de bestaande proef. `check.sh` (413 tests en de types), `architectuur.sh` en
  `opslagcontrole.sh` (36 van 36) zijn groen.
- In de browser bekeken: Alphabet 2022 met de echte gegevens. De koppen voor een aftrek en een verschil zijn bekeken met een in de
  browser ingevoegd voorbeeld van 59–60. Daarmee vervalt het open punt over de niet bekeken kop.

**Blijft open.** Een gewone optelling zonder aftrek volgt bij een afrondingsverschil nog steeds de direct gemelde onderdelen, zoals in de
startversie. Daar meldt het verslag de lening zelf; dit herstel gaat over saldi.

### Herstel van R3

**R3-F1.** De analyse gebruikt ‘genoeg’ voor precies genoeg of meer: de hoogste verplichting is gelijk aan de kas. De samenvatting in
[weerbaarheid.tsx](../../../../frontend/app/verdienkracht/weerbaarheid.tsx) maakte daar altijd ‘precies genoeg’ van. Zij zegt dat nu alleen
als beide grenzen gelijk zijn, en anders ‘minstens genoeg’. De fout gold voor elke band, ook zonder afrondingsverschil,
zoals 60 kas bij hoogstens 60. In de tabel onder ‘Herstel van R2’ lees je bij 61 dus ‘minstens genoeg’. De andere teksten bij de kas
zeggen alleen ‘genoeg’ en kloppen al.

| Kas en verplichting | Samenvatting in de browser |
|---|---|
| 61 bij 60–61 | minstens genoeg: 1,00 tot 1,02 keer |
| 60 bij 60–60 | precies genoeg: 1,00 keer |
| 1 bij hoogstens 1 | minstens genoeg: minstens 1,00 keer |

**R3-F2.** Een uitkomst van nul gold als bewijs dat er niets is. Een verschil met het gemelde saldo telt nu mee zodra het saldo
financiering kan bevatten. Hetzelfde gold omgekeerd: bij een gemeld saldo van nul werd niet naar de onderdelen gekeken.
Nagespeeld met marge 0,5, voor kort en totaal, op de balans en in de toelichting:

| Onderdelen | Gemeld | Eerst | Nu |
|---|---|---|---|
| 40 lening − 40 activa | 1 | 0–0 | hoogstens 1 |
| 41 lening − 40 activa | 0 | 0–0 | hoogstens 1 |
| 40 lening − 40 activa | 0 | 0–0 | 0–0 |
| 100 handelsschuld − 40 activa | 61 | 0–0 | 0–0, want er zit geen financiering in |

**Bewijs.**

- De proeven met 59, 60 en 61 geven dezelfde grenzen als in de vorige ronde.
- In 90.000 nieuwe willekeurige berekeningen, ook rond nul, ligt minstens nooit boven hoogstens.
- 33 leveringen en 282 boekjaren geven dezelfde gegevens als de vorige ronde. Geen getoond jaar heeft nu het oordeel ‘genoeg’.
- De zinnen zijn in de browser bekeken op de kaart van Alphabet, met de bedragen uit de tabel in de browser ingevoegd.
- Eén regel in de bestaande proef bewaakt het saldo rond nul. `check.sh` (417 tests en de types), `architectuur.sh` en
  `opslagcontrole.sh` (36 van 36) zijn groen.

<!-- promptmanager-loop-run-trace run=807 -->
### Runspoor AIMM #212

Dit runspoor vat het opgeslagen bewijs van AIMM #212 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #212
- Keten: `Bugfix`
- Branch: `delivery/run-807-tekort-na-saldering` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `8091be730300`, spec `2dceb3dedf33`

#### Release

- Releasecommit: `b5d9cff444e1`
- Mergecommit: `13ca0dfdab2e`
- Gedeployde commit: `13ca0dfdab2e`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8091be730300`, spec `2dceb3dedf33`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8091be730300`, spec `2dceb3dedf33`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8091be730300`, spec `2dceb3dedf33`
- Eerdere controlerondes: 3

#### Hoofdbranch

- Hoofdbranch `53c919a324d0` samengevoegd vóór de review: merge `b1b9b4ca63cd`
- Controles op het samengevoegde resultaat (item #13880): uitkomst green
- Hoofdbranch `1d0ef8799044` samengevoegd vóór de review: merge `38417eabdc05`
- Controles op het samengevoegde resultaat (item #13916): uitkomst green
- Hoofdbranch `d695dbb03e00` samengevoegd na de acceptatie: merge `b5d9cff444e1`
- Controles op het samengevoegde resultaat (item #13942): overgenomen van item #13935, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `bb2efe1ef8d7`, spec `2dceb3dedf33`, bevindingen: 4
  - hoog: Bij Netflix 2011 bevestigt het SEC-verslag van 1 februari 2013 dat RelatedPartyTransactionDueFromToRelatedParty met −200 miljoen USD en gewicht −1 de verplichtingen verhoogt, maar de nieuwe herkomst noemt dit een negatieve last waarvan AIMM het minteken weglaat, waardoor de belegger een balansbedra…
  - middel: Bij een lening van 100 en een afzonderlijke uitgesloten handelsschuld van −40 met gewicht +1 geeft de nieuwe berekening voor kort en totaal minstens 100 en hoogstens 60, waardoor bij 80 kas tegelijk een tekort en een minimale dekking van 1,33 verschijnen terwijl de startversie de uitgesloten post b…
  - middel: Bij een gerapporteerd saldo van 59, een lening van 100 en een aftrek van 40 met elk 0,5 afrondingsmarge accepteert de balanscontrole de uitsplitsing maar maakt de nieuwe berekening beide grenzen 60, zodat 59 kas een tekort oplevert ondanks het rechtstreeks gemelde saldo van 59.
  - middel: Bij twee mogelijke saldi van 100 − 10 en 90 − 80 en een lease van 70 zonder verwijzing kiest de code uitsluitend de grootste brutopost, waardoor minstens 60 financiering resteert en 50 kas een tekort geeft hoewel de lease ook volledig door de tweede aftrek kan worden verkleind.
  - Tegelijk met de controles (item #13880): controles green in 183 s, review in 116 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `9ee8083e0b99`, spec `2dceb3dedf33`, bevindingen: 2
  - hoog: De expliciet gevraagde proef uit stuurbericht #142 geeft bij gemeld saldo 59 of 61 en marges van 0,5 nog steeds voor kort en totaal 60–60, zowel via de balans als de toelichting, waardoor gelijke kas respectievelijk een tekort of overschot oplevert en de eerdere triagegrond niet meer volstaat omdat…
  - middel: Bij de twee saldi 100 − 10 en 90 − 80 met een lease van 70 houdt de berekening terecht beide plaatsen open, maar de herkomst vermeldt nog steeds stellig dat de lease in de grootste brutopost zit, waardoor de belegger een onbewezen toewijzing als bronfeit leest en de selectie van de grootste post on…
  - Tegelijk met de controles (item #13899): controles green in 116 s, review in 77 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `a7963676e8ea`, spec `2dceb3dedf33`, bevindingen: 2
  - hoog: Bij de expliciete proef uit stuurbericht #142 met 61 kas en 61 gemeld saldo geeft de berekening terecht 60–61 verplichtingen, maar de samenvatting zegt ‘precies genoeg’ terwijl ook een overschot van 1 mogelijk blijft en alleen voldoende dekking vaststaat.
  - middel: Bij 40 lening min 40 activa, een rechtstreeks gemeld saldo van 1 en marges van 0,5 geven zowel balans als toelichting voor kort en totaal 0–0 doordat een bovengrens van nul het positieve verschil onderdrukt, zodat de belegger ten onrechte leest dat er niets vervalt.
  - Tegelijk met de controles (item #13916): controles green in 121 s, review in 102 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `8091be730300`, spec `2dceb3dedf33`, bevindingen: 1
  - laag: Bij 41 lening min 40 activa en gemeld saldo 0 vervangt de proef door 'or' de gemelde nul door 1, waardoor deze proef het omgekeerde afrondingsgeval uit het herstelverslag niet betrouwbaar kan toetsen, hoewel de productiecode bij onafhankelijke controle wel de juiste bovengrens van 1 geeft.
  - Tegelijk met de controles (item #13935): controles green in 95 s, review in 58 s

#### Acceptatieproeven

- Versie `23b75ee8557e`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 04:57:06: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
