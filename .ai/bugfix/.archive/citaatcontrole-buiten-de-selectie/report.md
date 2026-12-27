# De citaatcontrole betrekt tekst buiten de selectie

## Symptoom

Bij [AIMM #236](../doorhaling-valt-weg-in-citaat/report.md) bleek in de tweede review
dat een nagebootste leesfout in een oud antwoord ook een vraag zonder citaat blokkeert.
De melding wijst naar de cijfers. Bij veertig leesbare antwoorden was geen vertraging meetbaar.
Een storing bij een belegger is niet vastgesteld.

Ook kan de server een passage weigeren wanneer de selectie op een celrand eindigt
of gedeeltelijk in een door AIMM toegevoegd webadres valt. Dat bestond al vóór #236.

## Reproductie en oorzaak

Gebruik de testdienst met twee voltooide antwoorden. Laat alleen de tekstlezing van
het eerste antwoord mislukken. Bekijk en verstuur een vraag zonder citaat en een
vraag die alleen het tweede antwoord citeert. In `stel_op` gaan alle voltooide
antwoorden naar Rapportage. Eén fout in die verzameling treft de hele vraag.

Selecteer daarnaast in het tweede antwoord tekst van een tabelcel tot op de celrand
en tekst bij een link tot in het door AIMM toegevoegde adres. Vergelijk wat als citaat
wordt aangeboden met wat de server aanvaardt.

## Gewenst gedrag

Volgens [D4.2](../../../features/.archive/d4-2-editor/spec.md) mag alleen een echte passage
uit de bedoelde beurt mee. Beperk de tekstcontrole tot de geciteerde antwoorden.
Behoud de gesprekscontext, rol, bronversie en betekenis. Een onleesbare geciteerde
bron blokkeert dat citaat met een passende uitleg. Laat de belegger geen cijfers wijzigen.

## Acceptatie

1. Herhaal de foutproef. Beide vragen zijn te bekijken en te versturen. Toon aan
   welke antwoorden voor de citaatcontrole worden gelezen.
2. Citeer het onleesbare antwoord zelf. Weiger zonder verzending en zonder verlies
   van het concept. Controleer ook een vervalst citaat en een andere beurt.
3. Citeer via selectie en Tegenstem bij beide randen van een cel en een toegevoegd
   adres. Selecteer de tekst van de eerste cel vanaf het einde van de vorige rij
   en die van de laatste cel tot het begin van de volgende rij.
   De server aanvaardt de gekozen antwoordtekst. Een celscheiding hoort alleen
   tussen gekozen teksten uit dezelfde rij. Alleen een celscheiding of toevoeging
   levert geen citaat op. Behoud mintekens en laat doorgehaalde woorden weg.
4. Laat oude onjuiste citaten opnieuw kiezen. Verander geen opgeslagen tekst.

## Reparatie

### Oorzaak

- **Te veel gelezen.** `stel_op` in `dialoog.py` liet Rapportage bij elke vraag alle eerdere antwoorden lezen.
  Eén leesfout maakte het hele pakket ongeldig, met een melding over de cijfers.
- **Grens zonder tekst.** Het scherm nam de grens van de selectie letterlijk. Lag die op een celrand, in een webadres
  van AIMM of voorbij het antwoord, dan kwam er een losse celscheiding in het citaat, werd een woord of getal niet
  aangevuld of werd er niets aangeboden.

### Herstel

- `geciteerd` in `duiding/vraag.py` bepaalt uit welke beurten de vraag citeert. De applicatie geeft alleen die
  antwoorden mee. De beurtgegevens voor de controle van nummer, rol en historie blijven volledig.
- `gesprekspakket.ts` geeft een onleesbaar antwoord als `null` terug. Duiding weigert dan alleen dat citaat en zegt
  welk antwoord niet te lezen is. De melding noemt geen cijfers en stelt voor het citaat te verwijderen.
- `begrens` in `antwoord.tsx` zet beide grenzen eerst op de gekozen antwoordtekst. Toevoegingen van AIMM tellen,
  net als doorhalingen, ook niet mee bij het aanvullen tot hele woorden en bedragen.
- `alsRij` plaatst een celscheiding alleen tussen gekozen cellen met tekst uit dezelfde rij. Het citaat en de tekst
  waaraan de server toetst, gebruiken dezelfde regel. Een lege cel tussen twee gevulde blijft zichtbaar.
- `README.md` noemt beide regels.

### Bewijs

Eigen testomgeving, Ahold Delhaize uit de broncache, Chromium en de testdienst. De twee antwoorden zijn geconstrueerd.
De leesfout is in de draaiende webcontainer nagebootst bij alleen het eerste antwoord; daar is ook vastgelegd welke
antwoorden werden gelezen. Dezelfde proef draaide op de startversie en op het herstel.

| Proef | Startversie | Herstel |
|---|---|---|
| Vraag zonder citaat | 422, “stap over op de cijfers van nu” | 200; geen antwoord gelezen |
| Citaat uit het tweede antwoord | 422, zelfde melding | 200; alleen het tweede gelezen |
| Citaat uit het onleesbare antwoord | 422, zelfde melding | 422 met passende uitleg; geen beurt erbij, concept gelijk |
| Vervalst citaat, onbekende beurt, verkeerd nummer | Geweigerd | Geweigerd |
| Oud citaat met webadres erin | Geweigerd met “citeer opnieuw” | Gelijk |
| Eerste cel vanaf het eind van de vorige rij | Losse celscheiding, geweigerd | `Marge`, aanvaard |
| Laatste cel tot het begin van de volgende rij | Losse celscheiding, geweigerd | Alleen de celtekst, aanvaard |
| Minteken-cel tussen beide buren | `\| - 3% \|` | `- 3%`, aanvaard |
| `100` met webadres, gevolgd door `%` | `100`, geweigerd | `100 %`, aanvaard |
| Alleen een celscheiding of webadres | `\|` of `,` aangeboden | Niets aangeboden |
| Drievoudige klik op de slotalinea | Vorige selectie bleef staan | De slotalinea, aanvaard |

Vanaf de vierde rij is de startversie zonder leesfout gemeten.

- Alle 25 vaste grensgevallen geven een aanvaard citaat of, waar geen antwoordtekst is gekozen, geen aanbod.
- Willekeurige selecties: op de startversie weigerde de server 227 van 1.222, na herstel 0 van 542.
- Alle zinnen uit de zinnenlijst worden aanvaard, zonder celscheiding aan een rand.
- `check.sh` (457 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen. Er is geen test toegevoegd:
  lopen scherm en server uiteen, dan weigert de server zichtbaar.

### Routes

- Voorvertoning en verzending: beide beproefd in het scherm, ook met het onleesbare antwoord.
- *Citeer antwoord* met een eigen selectie, de zinnenlijst en *Vraag de tegenstem*: beproefd. Tegenstem is met een cel
  en een webadres ook verstuurd; bij alleen een webadres komt er geen citaat.
- *Opnieuw proberen* gebruikt de vastgelegde modelinvoer en leest geen antwoord. Niet gewijzigd, niet beproefd.

### Grenzen

- Direct tegen een link aan geschreven tekst telt nu als één woord, zoals elders in een alinea: `jaarverslag` met een komma
  na het webadres wordt `jaarverslag,`.
- Begint een selectie vóór een lijstpunt met subpunten en eindigt zij daarin, dan vervalt het streepje van dat eerste
  punt, zoals al gebeurde bij een selectie vanaf het punt zelf.
- Opgeslagen vragen en concepten zijn niet aangepast. Een oud onjuist citaat vraagt om opnieuw te citeren.
- Alleen Chromium is beproefd. Naar een echte leesfout in een opgeslagen antwoord is niet gezocht.

### Vervolgherstel: R1-F1

**Keuze:** een citaat dat alleen uit `|` bestaat, vervalt altijd, ook als het antwoord dat teken letterlijk bevat. In een
oud concept is het niet van een celscheiding te onderscheiden en het zegt niets.

**Oorzaak.** Het eerste herstel veranderde alleen wat het scherm aanbiedt. De tekst waaraan de server toetst, schreef een
celscheiding als gewone `|`. De server kon haar dus niet van antwoordtekst onderscheiden en aanvaardde `|`, `Marge |` en
`| - 3% |` uit een oud concept nog steeds. Voor het streepje van een lijstpunt was dit in #236 al opgelost met een eigen
teken; voor cellen niet.

**Herstel.**

- `leestekst` in `antwoord.tsx` markeert een celgrens met een eigen teken, `CEL`, zoals `PUNT` bij een lijstpunt.
- `_staat_in` in `vraag.py` laat een `|` alleen als celgrens gelden tussen woorden op dezelfde regel. Aan een rand van een
  regel telt alleen een `|` dat letterlijk in het antwoord staat. Een passage met een van beide tekens zelf wordt geweigerd.
- Scherm en server laten een passage van alleen `|` vallen.

**Bewijs.** Zelfde testomgeving, een geconstrueerd antwoord met ook letterlijke pijptekens in een alinea en een cel.

| Proef | Uitkomst |
|---|---|
| Zestien foute passages, waaronder `\|`, `\| - 3% \|`, `Marge \|`, `\| 110`, een scheiding over twee rijen en de eigen tekens | Alle geweigerd |
| Dertien juiste passages, waaronder `- 3%`, hele rijen, een lege middencel, `- \| 7%` en letterlijke `\|` | Alle aanvaard |
| 170 verschillende citaten uit 568 willekeurige selecties | Alle aanvaard |
| Alle zinnen uit de zinnenlijst van dit antwoord | Alle aanvaard |
| Alleen het letterlijke `\|` geselecteerd | Niet aangeboden |
| Concept met `Marge \|`, onderweg teruggezet naar de oude vorm | Voorvertoning en verzending weigeren; geen beurt erbij, concept gelijk |
| Dezelfde passage opnieuw gekozen | 200 |

`check.sh` (457 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen. Er is geen test toegevoegd.

**Routes.** Voorvertoning en verzending delen `_staat_in`; beide zijn beproefd. Eigen selectie, zinnenlijst en *Vraag de
tegenstem* delen `passagetekst`; Tegenstem is na dit vervolgherstel niet opnieuw beproefd.

**Grens.** Een oud concept waarvan de losse `|` aan de rand toevallig ook letterlijk naast die woorden in het antwoord
staat, wordt aanvaard: die passage staat er dan woordelijk.

### Vervolgherstel: R2-F1

**Oorzaak.** Het vorige vervolgherstel gaf een celscheiding alleen in de servertekst een eigen teken. Op het scherm bleef zij
een gewone `|`, en de zinnenlijst knipte elke `|` aan een rand weg. Zo werd de cel `|−3%|` in de lijst `−3%`. De server
aanvaardde dat, omdat hij een `|` tegen een getal aan niet als deel van dat getal zag. Dat laatste kon in de startversie ook al.

**Herstel.**

- `passagetekst` in `antwoord.tsx` gebruikt hetzelfde teken `CEL` als de servertekst. `alsCitaat` haalt alleen dat teken aan een
  rand weg en maakt van de overige een `|`. De zinnenlijst en de eigen selectie gebruiken dezelfde functie. Een `|` van de
  specialist wordt nergens meer weggeknipt.
- De server weigert een passage die direct na een `|` begint, zoals `−3%` uit `|−3%|`. Een eigen selectie neemt de
  strepen al mee, omdat zij tot het hele woord aanvult.

**Bewijs.** Zelfde testomgeving, een geconstrueerd antwoord met formules in cellen, een alinea, vette tekst en een link.

| Proef | Uitkomst |
|---|---|
| Cel `\|−3%\|` in de zinnenlijst | De hele rij met alle strepen, aanvaard |
| Alleen het getal geselecteerd binnen vijf formules `\|…\|` | Steeds met beide strepen, aanvaard |
| De vijf getallen zonder strepen, rechtstreeks naar de server | Geweigerd |
| Losse celscheidingen uit R1-F1, waaronder `Marge \|` en `\| - 3% \|` | Nog steeds geweigerd |
| Hele zinnenlijst en 205 citaten uit 656 willekeurige selecties | Alle aanvaard |
| *Vraag de tegenstem* op de cel `\|−3%\|`, verstuurd | 200; de vraag bevat `\|−3%\|` |

`check.sh` (457 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen. Er is geen test toegevoegd.

**Routes.** Zinnenlijst, eigen selectie en Tegenstem zijn beproefd. Voorvertoning en verzending delen dezelfde servercontrole.

**Grens.** Staan er spaties binnen de strepen, zoals `| −4% |`, dan houdt de zinnenlijst ze. Wie zelf alleen `−4%` selecteert,
citeert alleen dat, zoals in de startversie: een losse `|` tussen spaties kan ook een gewoon scheidingsteken zijn.

<!-- promptmanager-loop-run-trace run=833 -->
### Runspoor AIMM #238

Dit runspoor vat het opgeslagen bewijs van AIMM #238 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #238
- Keten: `Bugfix`
- Branch: `delivery/run-833-citaatcontrole-buiten-de-selectie` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `b5b5b7ff9c13`, spec `da967c48bc6c`

#### Release

- Automatisch geaccepteerd op 2026-12-27 02:27:26 na een positieve acceptatieproef (item #14338).
- Releasecommit: `96382486c839`
- Mergecommit: `b538991c0ffa`
- Gedeployde commit: `b538991c0ffa`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b5b5b7ff9c13`, spec `da967c48bc6c`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b5b5b7ff9c13`, spec `da967c48bc6c`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `b5b5b7ff9c13`, spec `da967c48bc6c`
- Eerdere controlerondes: 2

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `2407e246965c`, spec `da967c48bc6c`, bevindingen: 2
  - hoog: Met de tabeltekst uit de huidige webcontainer accepteert vraagtekst zowel '|' als '| - 3% |' als letterlijk citaat, waardoor een oud concept zonder opnieuw kiezen zelfs een inhoudsloze passage aan een specialist kan toeschrijven, in strijd met acceptatiepunten 3 en 4.
  - middel: Hoewel Rapportage alleen geciteerde antwoorden verwerkt, haalt de applicatie vóór verzending driemaal alle beurtkolommen op, inclusief ongeciteerde antwoordteksten en modelinvoer, terwijl de controles grotendeels aan beurtgegevens genoeg hebben en voor dit extra werk geen merkbare vertraging is aan…
  - Tegelijk met de controles (item #14317): controles green in 113 s, review in 57 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `7bc7fc909f15`, spec `da967c48bc6c`, bevindingen: 1
  - hoog: Bij een tabelcel met de letterlijke formule '|−3%|' biedt de zinnenlijst nu '−3%' aan en accepteert de server dit als citaat, terwijl de startversie beide strepen behield, waardoor de belegger een negatieve waarde aan de specialist kan toeschrijven waar die een absolute waarde schreef.
  - Tegelijk met de controles (item #14324): controles green in 118 s, review in 65 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `b5b5b7ff9c13`, spec `da967c48bc6c`, bevindingen: 1
  - hoog: De server controleert een aangehechte '|' alleen aan het begin, waardoor 'vraagtekst' het door de vorige zinnenlijst gemaakte 'Marge | |−3%' uit 'Marge | |−3%|' nog accepteert en de belegger een onvolledige absolute waarde aan de specialist kan toeschrijven zonder opnieuw te kiezen.
  - Tegelijk met de controles (item #14331): controles green in 116 s, review in 48 s

#### Acceptatieproeven

- Versie `96382486c839`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
