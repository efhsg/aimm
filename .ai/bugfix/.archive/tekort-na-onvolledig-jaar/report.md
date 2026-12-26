# Waardering mist aantoonbaar tekort na een onvolledig jaar

## Symptoom en belang

AIMM #204, R3-F1, bevestigd op een kopie van 81666e3. Bij een onvolledige
investeringsreeks zegt het scherm "Nog open". Een definitieve waardering blijft
terecht uit. De belegger ziet echter niet dat de financiering al tekortschiet,
ongeacht de nog in te vullen investering.

## Reproductie

Gebruik de Ahold-proef van stap 14 via Opslag met AD.AS, 92.352 miljoen EUR omzet,
3.605 miljoen startkas en elk jaar 3.605 miljoen buffer. Laat in de basis
alleen de investering van jaar 4 open. Geef bij investeringen in procenten
2,8;2,8;2,8;;2,8 en bij tussentijdse kasbehoefte 0;0;0;0;3800.
De overige jaren en de uitkering van alle kas boven de buffer blijven gelijk.

Analyse.waardeer geeft financiering.stand open, getoetst_tot 3 en
tussentijds_open [5]. De berekening stopt na de eerste onvolledige periode.
De uitkering begrenst de eindkas van jaar 4 op 3.605 miljoen. Als het pad
dat jaar doorkomt, ontbreekt binnen jaar 5 dus minstens 195 miljoen.

## Verwacht en te toetsen

Meld de ondergrens van het tekort met jaar en oorzaak, zonder een exacte
openingskas te verzinnen. Behoud de reden voor het ontbrekende jaarbedrag.
Gebruik dezelfde grens bij de omgekeerde toets en laat andere paden staan.
Bij een bekende buffer in jaar 4 van 4.000 bewijst dezelfde behoefte op zichzelf
geen tekort. Ontbreekt ook die buffer, trek dan geen conclusie uit een buffer
van een ander jaar. Met alle investeringen op 2,8% blijft het exacte tekort
van 195 miljoen zichtbaar. Behoud de vier waarden van de ongewijzigde proef.

## Reparatie

**Besluit buiten de letter van het rapport:** dezelfde grens geldt ook voor het jaareinde en voor een tekort aan buffer, niet alleen voor
de kasbehoefte binnen een later jaar. Anders bleef bijvoorbeeld een uitgave van 9.000 in jaar 5 na hetzelfde gat "Nog open".

### Oorzaak

`_jaren` stopt terecht bij het eerste onvolledige jaar. `_financiering` toetste daarna alleen nog de kas aan het begin van dat jaar.
Voor latere jaren gold "geen exacte kas" als "niets bekend", terwijl het uitkeringsbeleid de kas wel van boven begrenst.

### Herstel

- `_kasgrenzen` in `backend/aimm/analyse/waardering.py` rekent per jaar de hoogst mogelijke kas uit. De eindkas is hoogstens de bekende buffer
  van dat jaar, en hoogstens de kas vóór uitkering bij de gunstigste invulling. Ontbreekt een post die alleen geld kost (investeringen,
  leases, belasting, rente, aflossing, inkoop), dan telt nul. Ontbreekt iets anders, zoals marge of groei, dan volgt alleen iets uit de buffer.
- Alleen een moment dat zelfs dan onder nul of onder de buffer ligt, komt in de financiering, met `hoogstens`. Een exact getoetst moment gaat voor.
- De jaarbrug staat nu eenmaal in `_brug`; het exacte pad en de grens gebruiken haar allebei.
- De reden noemt jaar, minstens-bedrag en oorzaak. `ontbreekt` blijft ernaast staan. Zegt de invoer zelf iets onmogelijks,
  zoals een te hoge aflossing in een berekend jaar, dan blijft die reden staan zonder grens.
- `prijsgrenzen.py` blokkeert vanzelf mee. Omdat een blokkade daar de reden voor het onvolledige pad verving, staat het ontbrekende
  bedrag nu onder "Daarnaast staat nog open".
- Het scherm zet "hoogstens" bij kas en ruimte. `docs/ontwerp/design.md` legt dat vast.

### Bewijs

In de app van de worktree, met de levering van AD.AS uit de broncache via Opslag en de invoer van stap 14:

| Basispad | Uitkomst |
|---|---|
| Investering jaar 4 leeg, behoefte 3.800 in jaar 5 | "Ongedekt tekort", binnen jaar 5 minstens 195,00; "Investeringen vanaf jaar 4 ontbreekt" blijft |
| Hetzelfde, omgekeerde toets | open: "Ook bij 10,00% marge" minstens 195,00 |
| Hetzelfde, prijsgrenzen | geblokkeerd, met het ontbrekende bedrag erbij |
| Buffer jaar 4 is 4.000 | geen ongedekt tekort. Wel "Onder de buffer": hoogstens 200 kas tegenover 3.605 in jaar 5 |
| Buffer jaar 4 ook leeg | "Nog open" |
| Alle investeringen 2,8% | exact 195,00, zonder "minstens" |
| Ongewijzigd | €19,87, €26,91, €31,87 en €40,05; vereiste marge 4,22% |

De andere drie paden houden in elke proef hun waarde.

Rechtstreeks in de rekenkern, waar de oude versie nergens een tekort meldde:

| Andere route naar dezelfde grens | Uitkomst |
|---|---|
| Groei of marge van jaar 4 leeg | minstens 195,00 |
| Startkas leeg | minstens 195,00 |
| Alleen de buffer van jaar 4 leeg, behoefte 9.000 | minstens 3.545,86 |
| Uitgave van 9.000 in jaar 5, of in jaar 4 zelf | minstens 3.496,88 of 746,85 |
| Behoefte 1.000 in jaar 5 | "Onder de buffer", minstens 1.000 |
| Andere schuld | zelfde grens, eigen bedragen |

**Tegenproef.** Bij 2.532 willekeurige paden met een bewezen tekort zijn de open velden tot twaalf keer ingevuld en exact doorgerekend.
Geen invulling weerlegde het tekort. Een eerdere ronde gaf 24 meldingen, doordat de proef een lege rente op schuld als ontbrekend zag;
leeg betekent daar de rente uit de kapitaalkosten. Dat veld is daarna uit de proef gehaald.

`scripts/check.sh` slaagt met 392 tests en de typecontrole. Eén test in `backend/tests/test_waardering.py` bewaakt de grens en haar tegenvoorbeelden.

De grens hangt alleen af van de invoer van de belegger. Andere publicaties in de broncache leveren daarvoor geen eigen vorm; ze zijn niet apart doorgerekend.

### Wat open blijft

- Een eerder bewaarde berekening toont de uitkomst van toen. Een wijziging in de invoer rekent haar opnieuw door.
- Een ontbrekende marge telt als onbegrensd, hoewel 100% het maximum is. Een tekort dat pas daaruit zou volgen, blijft open.
- "Vanaf jaar 4" bij ontbrekende invoer staat er ook als alleen jaar 4 leeg is. Dat was al zo.
- Op 375 px steekt de keuzelijst met bewaarde berekeningen 4 px buiten de pagina, ook bij de ongewijzigde proef. Niet aangeraakt.

### Reparatie na R1

**Besluit:** de rente op schuld telt niet meer als nul wanneer zij ontbreekt. Een tekort dat alleen via een later kasverloop te bewijzen is,
blijft daardoor open zolang de rente of de schuld onbekend is. Dit vervangt de post "rente" in de opsomming onder Herstel hierboven.

#### Oorzaak

`_kasgrenzen` besliste zelf wat bruikbare invoer is en wat het gunstigste geval is, los van wat het exacte pad accepteert. Daardoor rekende zij
door met invoer die het pad afwijst (F1) en met een ondergrens die niet bestaat (F2). Voor F3 kende de uitkomst alleen "getoetst" of
"niet getoetst", terwijl een grens daartussen zit: het tekort staat vast, het bedrag niet.

#### Herstel

| Bevinding | Nu |
|---|---|
| R1-F1 | Een startomzet van nul is onbekend. Bij een aflossing boven de schuld stopt de grens, net als het exacte pad. Hetzelfde geldt voor een inkoop waarna er geen aandelen overblijven; het exacte pad en de grens delen daarvoor `_aandelen` |
| R1-F2 | Rente en schuld zijn bekend of onbekend. De aanname "laagst mogelijke schuld" is weg: bij een negatieve rente is minder schuld niet gunstiger |
| R1-F3 | Analyse levert `begrensd`: de momenten met alleen een ondergrens. Die heten niet meer "niet getoetst". Tabel en prijsgrenzen noemen ze met de reden dat het bedrag nog open is |

#### Bewijs

| Ahold-proef | Uitkomst |
|---|---|
| Startomzet nul, uitgave 4.000 in jaar 1 (app) | alleen de invoerfout, geen tekort |
| Investering jaar 4 leeg, aflossing 17.000 in jaar 4 (app) | "Nog open"; op de vorige versie minstens 8.746,85 |
| Hetzelfde met een aflossing van 15.000, wat kan (rekenkern) | minstens 6.746,85 |
| Opslag 0,2, uitgave 6.120 in jaar 5, rente leeg (rekenkern) | geen tekort. Met −0,5% blijft er 19,12 kas over, met 3% ontbreekt exact 400,88 |
| Investering jaar 4 leeg, inkoop van meer dan alle aandelen (rekenkern) | "Nog open" |
| Buffer jaar 4 is 4.000 (app) | tabel: "Onder de buffer", "Alleen een ondergrens van het tekort: binnen jaar 5". Prijsgrenzen: minstens 3.405,00 en "Het exacte bedrag hangt af van de ontbrekende invoer" |
| De proef uit het rapport (app) | minstens 195,00, ook bij de omgekeerde toets |
| Ongewijzigd (app) | €19,87, €26,91, €31,87, €40,05 en 4,22% |

De proeven van de eerste reparatie met een uitgave van 9.000 in jaar 4 of 5 geven dezelfde bedragen als toen.

**Tegenproef, nu met de gemiste routes.** De eerste ronde liet een lege rente, een onbekende start en een te hoge aflossing of inkoop buiten beschouwing.
Nu zitten zij erin, met een rente van −4% tot 4%. Bij 3.163 paden met een bewezen grens weerlegde geen van de twaalf invullingen per pad
het tekort, het bedrag of het moment. Bij 32 daarvan was geen invulling geldig, omdat de aflossing of inkoop dan te hoog uitviel; die paden bewijzen niets.

`scripts/check.sh` slaagt met 393 tests en de typecontrole; de architectuurcontrole en de opslagcontrole (36 van 36) slagen ook.
Eén test erbij bewaakt dat een grens nooit op afgewezen invoer rust.

#### Wat open blijft

- Is de investering van jaar 4 leeg en de aflossing in dat jaar te hoog, dan noemt de kaart eerst alleen de investering. De melding over de aflossing
  volgt zodra jaar 4 is ingevuld.
- Is alleen de aflossing van een jaar leeg, dan toetst AIMM latere jaren alleen nog met de buffer.

### Reparatie na R2

De kop "Reparatie na R1" stond als eigen hoofdstuk buiten de sectie Reparatie. Hij en deze kop vallen er nu onder; de tekst is gelijk gebleven.

#### Oorzaak

- **R2-F1.** `_velden` maakt van een geweigerde waarde `None`, net als van een leeg veld. `_pad` vulde daarna elke `None` bij de rente op schuld
  met de kapitaalkosten. Het herstel na R1 keek alleen in de grensberekening, terwijl de invoer daarvóór al haar betekenis had verloren.
- **R2-F2.** De tekst over het jaareinde kende twee vormen, met en zonder "volledig". De vorm voor nul getoetste jaren was vergeten.

#### Herstel

- Alleen een niet ingevulde rente volgt de kapitaalkosten. Vanaf een geweigerde rente, of bij een afgewezen reeks, blijft de rente onbekend.
  Wat alleen uit de buffer volgt, blijft bewezen. De rente op schuld is het enige veld dat bij leeg een andere waarde krijgt in de kasberekening.
- Tabel en prijsgrenzen zeggen altijd "volledig getoetst", ook bij nul jaren. De voorwaarde in de tekst is weg.

#### Bewijs

| Ahold-proef | Uitkomst |
|---|---|
| Investering jaar 4 leeg, uitgave 6.000 en rente −0,5% in jaar 5 (app) | "Nog open" met "rente op schuld: minstens 0"; geen tekort |
| Hetzelfde met rente 0% (rekenkern) | hoogstens 103,12 kas, onder de buffer. Met investering 2,8% exact 103,12 |
| Hetzelfde met een lege rente (rekenkern) | minstens 496,88: leeg volgt 5% |
| Hetzelfde met een reeks van twee rentes (rekenkern) | open met de invoerfout |
| Geweigerde rente of reeks, behoefte 3.800 in jaar 5 (rekenkern) | minstens 195,00 uit de buffer |
| Investering jaar 1 leeg, uitgave 5.000 in jaar 1 (app) | minstens 654,55 onder de buffer; "Alleen een ondergrens van het tekort: eind jaar 1" en "Nog geen jaareinde volledig getoetst", in beide kaarten zonder tegenspraak |
| De proef uit het rapport, en de ongewijzigde proef (app) | minstens 195,00; €19,87, €26,91, €31,87 en €40,05 |

**Tegenproef met geweigerde invoer.** Elk jaarveld met een grens kreeg willekeurig een geweigerde waarde of een reeks van de verkeerde lengte, daarna tien geldige
correcties. Van 5.297 paden met een bewezen grens hadden er 4.737 geweigerde invoer. Geen correctie weerlegde tekort, bedrag of moment.
Bij 90 paden was geen correctie geldig; die bewijzen niets.

`scripts/check.sh` (393 tests en de typecontrole), de architectuurcontrole en de opslagcontrole (36 van 36) slagen.
De bestaande test voor afgewezen invoer bevat nu ook een geweigerde rente en een afgewezen reeks.

#### Wat open blijft

Een lege rente ná een geweigerde rente geldt ook als onbekend tot de fout is hersteld. De kaart noemt die fout.

<!-- promptmanager-loop-run-trace run=805 -->
### Runspoor AIMM #210

Dit runspoor vat het opgeslagen bewijs van AIMM #210 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #210
- Keten: `Bugfix`
- Branch: `delivery/run-805-tekort-na-onvolledig-jaar` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bd406acfd3b6`, spec `2ac0eb2e3f5b`

#### Release

- Releasecommit: `c4f1159f1ec7`
- Mergecommit: `c1c95e35d317`
- Gedeployde commit: `c1c95e35d317`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bd406acfd3b6`, spec `2ac0eb2e3f5b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bd406acfd3b6`, spec `2ac0eb2e3f5b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bd406acfd3b6`, spec `2ac0eb2e3f5b`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `3f41b1f29f4f` samengevoegd vóór de review: merge `3be7a5b3c6c6`
- Controles op het samengevoegde resultaat (item #13812): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `4de2836e5903`, spec `2ac0eb2e3f5b`, bevindingen: 4
  - hoog: De nieuwe grensberekening gebruikt bedragen die het exacte pad afwijst, waardoor de Ahold-proef met nul startomzet ondanks de invoerfout een zeker tekort van 395 miljoen meldt en met een ontbrekende investering en 17.000 miljoen aflossing in jaar 4 een tekort van minstens 8.746,85 miljoen meldt ter…
  - hoog: Nul is geen veilige ondergrens voor de afgeleide schuldrente, want bij de Ahold-proef met 0,2 procentpunt opslag en 6.120 miljoen eenmalige uitgave in jaar 5 meldt een lege risicovrije rente minstens 16,88 miljoen tekort terwijl invullen van de toegestane −0,5% juist 19,12 miljoen kas overlaat.
  - hoog: Bij de gevraagde tegenproef met 4.000 miljoen buffer in jaar 4 bewijst de berekening binnen jaar 5 minstens 3.405 miljoen buffertekort, maar zowel de financieringstabel als de prijsgrenzen noemen datzelfde moment niet getoetst, waardoor de belegger niet kan onderscheiden wat al vaststaat en welk be…
  - middel: Bij elk onvolledig pad rekent \_kasgrenzen vanaf jaar 1 alle al exact berekende jaarbruggen opnieuw uit en verwijdert \_financiering de dubbele momenten achteraf, terwijl de bekende eindstand tot het eerste gat als vertrekpunt kan dienen.
  - Tegelijk met de controles (item #13812): controles green in 163 s, review in 60 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `8aece24bed26`, spec `1381a4618190`, bevindingen: 2
  - hoog: Bij de Ahold-proef met ontbrekende investering in jaar 4, een uitgave van 6.000 miljoen en een expliciete schuldrente van −0,5% in jaar 5 vervangt de grensberekening de afgewezen rente door 5% en meldt minstens 496,88 miljoen tekort, terwijl de toegestane correctie naar 0% bij 2,8% investering juis…
  - hoog: Met de investering van jaar 1 open en een eenmalige uitgave van 5.000 miljoen in dat jaar bewijst de Ahold-proef minstens 654,55 miljoen buffertekort aan het jaareinde, maar de financieringstabel vermeldt tegelijk ‘Nog geen jaareinde getoetst’, waardoor de belegger tegenstrijdige informatie krijgt …
  - Tegelijk met de controles (item #13840): controles invalid in 2 s, review in 53 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `bd406acfd3b6`, spec `2ac0eb2e3f5b`, bevindingen: 1
  - hoog: Bij de Ahold-proef met investering jaar 4 open en dat jaar 5.000 miljoen inkoop tegen €5 meldt de grensberekening minstens 351,85 miljoen buffertekort en blokkeert zij de prijsgrenzen voordat zij vaststelt dat de inkoop meer dan alle 873 miljoen aandelen vergt, terwijl correctie naar 1.000 miljoen …
  - Tegelijk met de controles (item #13847): controles green in 115 s, review in 56 s

#### Acceptatieproeven

- Versie `c4f1159f1ec7`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 04:02:13: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
