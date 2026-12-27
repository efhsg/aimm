# Een citaat neemt doorgehaalde woorden over als gewone tekst

## Symptoom

Streept de specialist een woord door, dan staat dat woord in een citaat als gewone tekst.
Het citaat kan daardoor het omgekeerde zeggen van wat het antwoord op het scherm zegt.
De review van AIMM #217 (D4.5) vond dit; het bestond al vóór die stap.

## Reproductie

Geconstrueerd. In de drie opgeslagen antwoorden van het Shell-gesprek op 26 december 2026
staat geen doorhaling. Of specialisten in echte antwoorden doorhalen, is niet vastgesteld.

1. Een antwoord bevat `De koers is ~~niet~~ verdedigbaar.`
2. Het scherm toont *niet* doorgehaald. De belegger leest: de koers is verdedigbaar.
3. Kies *+ Invoegen → Citeer antwoord* en kies deze zin, of selecteer haar en citeer.
4. **Werkelijk:** het citaat in mijn vraag luidt “De koers is niet verdedigbaar.”
5. **Verwacht:** het citaat zegt wat het scherm zegt. De doorgehaalde woorden vallen weg of
   blijven herkenbaar als doorgehaald.

De rij van D4.5 doet dit al goed: zij toont de doorhaling.

## Oorzaak

De tekst van een citaat komt uit `passagetekst` in `frontend/app/dialoog/antwoord.tsx`.
Die functie leest de weergegeven tekst en kent wel toevoegingen, regeleinden, lijstpunten en
tabelcellen, maar geen doorhaling. Een doorgehaald woord telt daardoor als gewone tekst.

Volgens het bouwverslag van D4.5 leest de servercontrole in `backend/aimm/duiding/vraag.py`
het antwoord op dezelfde manier. Dat heb ik niet zelf nagelezen. Herstel aan één kant kan
een geldig citaat laten afwijzen; bekijk beide kanten samen.

## Verwante gevallen

- De zinnenlijst onder *Citeer antwoord* en een eigen selectie gebruiken dezelfde functie.
- De kopie van D4.4 laat de opgeslagen Markdown staan; `~~niet~~` blijft daar leesbaar als doorhaling.
- De rij van D4.5 toont de doorhaling (`zin.ts`).

## Onzeker

- Of dit in echte antwoorden voorkomt. De opdracht aan de specialist vraagt niet om doorhalingen.
- Wat de server doet met een citaat waarin de doorgehaalde woorden ontbreken.

## Gewenst gedrag

- Het citaat van de zin uit de reproductie zegt niet langer “niet verdedigbaar” als gewone tekst.
- Een citaat zonder doorhaling is woord voor woord gelijk aan nu.
- De server aanvaardt het herstelde citaat bij verzenden.

## Acceptatie

1. Zet in de testomgeving een antwoord met `De koers is ~~niet~~ verdedigbaar.` in een gesprek.
2. Citeer die zin via *+ Invoegen → Citeer antwoord*. Het citaat bevat *niet* niet als gewone tekst.
3. Verstuur de vraag met de testdienst. De beurt start zonder weigering van het citaat.
4. Citeer een zin zonder doorhaling. Het citaat is gelijk aan de zin op het scherm.
5. Herhaal met een eigen selectie, ook als die in een doorhaling begint of eindigt.
   Een selectie van uitsluitend doorgehaalde woorden wordt herkenbaar geciteerd
   of niet aangeboden. De server weigert een vervalst citaat. De oorspronkelijke
   Markdown en de doorhaling in het antwoord en het overzicht blijven intact.

## Reparatie

**Keuze:** doorgehaalde woorden vallen weg uit het citaat. Het citaat blijft zo platte tekst die
woordelijk te controleren is, zonder een tweede schrijfwijze voor opmaak.

### Oorzaak

Scherm en server lazen het antwoord allebei zonder doorhaling te kennen. Drie plekken op het scherm
rekenden met die tekst: de zinnenlijst, de eigen selectie en het aanvullen van een selectie tot hele
woorden en bedragen. De servercontrole keurde “niet verdedigbaar” daardoor goed.

### Herstel

- `frontend/app/dialoog/antwoord.tsx`: `zonderDoorhaling` haalt doorgehaalde tekst weg, voor de citaattekst
  en voor het aanvullen. In `≈ ~~100~~ 110` hoort het teken zo bij 110. Een selectie van uitsluitend
  doorgehaalde woorden wordt niet aangeboden.
- `backend/aimm/duiding/vraag.py`: `_leesbaar` laat dezelfde tekst weg. In de beschrijving van een beeld toont
  het scherm geen doorhaling; daar blijft de tekst staan.
- Een lijstpunt zonder eigen tekst levert geen los streepje meer op. Zonder dit weigerde de server een selectie
  over een volledig doorgehaald punt.
- `README.md` noemt de regel.

### Bewijs

Eigen testomgeving, Ahold Delhaize uit de broncache, beurten via de testdienst. De antwoorden zijn
geconstrueerd en in de proefdatabase gezet. Echte antwoorden met een doorhaling zijn niet gezocht.

| Proef in de browser | Uitkomst |
|---|---|
| Zin uit de reproductie via *Citeer antwoord* | “De koers is verdedigbaar.” |
| Selectie van midden in *niet* tot in *verdedigbaar* | “verdedigbaar.” |
| Alleen *niet* geselecteerd | Niet aangeboden; het menu vraagt een zin te kiezen |
| Vraag met beide citaten verstuurd | 200, de beurt start |
| Zelfde verzoek, onderweg vervalst tot “niet verdedigbaar” | 422, citaat geweigerd |
| Doorhaling in het antwoord na verzenden | Alle 13 staan er nog |

Daarnaast zijn oude en nieuwe code vergeleken op willekeurige selecties in drie antwoorden, met doorhalingen
in alinea's, koppen, lijsten, tabellen, bedragen, links en nadruk. Elk citaat ging door de servercontrole.

- Alle zinnen uit de zinnenlijst van de drie antwoorden worden aanvaard.
- Zonder doorhaling: 6.981 selecties. Elk citaat dat de server al aanvaardde, is gelijk gebleven. De 85
  verschillende gevallen betreffen het losse streepje; die citaten weigerde de server eerder allemaal.
- Backendtests (457) en typecontrole slagen. Er is geen test toegevoegd: loopt één kant uit de pas, dan
  weigert de server het citaat zichtbaar.

### Routes

- Zinnenlijst, eigen selectie en *Vraag de tegenstem* gebruiken dezelfde citaattekst. De laatste is niet apart beproefd.
- Voorvertoning en verzending gebruiken dezelfde servercontrole; alleen verzending is beproefd.
- De kopie en de rij in het overzicht lezen de opgeslagen Markdown en zijn niet gewijzigd.

### Blijft open

- Een concept met een oud citaat waarin doorgehaalde woorden staan, wordt bij verzenden geweigerd met het verzoek
  opnieuw te citeren. Dat is bedoeld: dat citaat zegt iets anders dan het antwoord.
- De server weigert een selectie die precies op een celrand van een tabel begint of eindigt, of in een toevoeging
  van AIMM zoals een webadres. Hetzelfde geldt voor een selectie die met een los minteken begint en over een lijst
  doorloopt. De eerste twee gebeuren ook zonder doorhaling. De melding vraagt opnieuw te citeren.

### Vervolgherstel: R1-F1, R1-F2 en het verzonnen minteken

**Keuze:** het streepje van een lijstpunt staat alleen nog in een citaat waar dat punt echt begint. Eén los punt
vooraan of een half geselecteerd punt krijgt er geen, want daar lijkt het een minteken. Dit is een kleine
afwijking van “gelijk aan nu”: de woorden blijven gelijk, het streepje vervalt.

**Oorzaak.** Twee aannames werkten op meer plekken door dan de gemelde gevallen.

- *Twee Markdown-lezers lezen hetzelfde.* Dat klopt niet. `markdown-it` op de server las vier tildes als twee paren;
  het scherm streept alleen door bij precies twee. Een vergelijking op ruim 40.000 gegenereerde regels gaf na
  herstel van alleen die regel nog verschillen, bij kale webadressen met tildes en bij nadruk tegen een doorhaling.
- *Elk streepje vooraan is een lijstpunt.* De zinnenlijst sneed daardoor een echt minteken af (F1). De servercontrole
  aanvaardde andersom `- 3%` bij `Omzet 3%`. Dat laatste kon in de startversie ook al.

**Herstel.** Dit vervangt de eerder beschreven aanpassing van `_leesbaar`.

- Er is één lezer. `leesAntwoord` in `antwoord.tsx` geeft met `leestekst` de tekst zoals het scherm die toont. De API
  krijgt haar via de bestaande opvraag bij Rapportage (`gesprekspakket.ts`) en geeft haar aan Duiding.
  De eigen lezer van Duiding en de directe afhankelijkheid `markdown-it-py` zijn verwijderd.
- `leestekst` markeert waar een lijstpunt begint. `_staat_in` aanvaardt een streepje alleen als het letterlijk in de
  tekst staat of op zo'n plek hoort.
- De zinnenlijst snijdt niets meer af. Staan er letterlijke tildes vóór het gekozen woord, dan neemt een eigen
  selectie het hele woord ervoor mee; eerst nam zij een los stuk tilde mee, dat de server weigerde.

**Bewijs.** Eigen testomgeving, geconstrueerde antwoorden, Chromium en de testdienst.

| Proef | Uitkomst |
|---|---|
| `~~+ 5%~~ - 3%`, als alinea en (met 4%) als lijstpunt, via de zinnenlijst | `- 3%` en `- 4%`; aanvaard bij verzenden |
| `De koers is ~~~~niet~~~~ verdedigbaar.` via de zinnenlijst | Met tildes geciteerd zoals op het scherm; aanvaard |
| Hetzelfde citaat onderweg vervalst tot “De koers is niet verdedigbaar.” | 422 |
| `- 3%` bij `Omzet 3%`, bij `3%` en bij een los lijstpunt `3%` | Geweigerd |
| `3%` bij de tekst `- 3%` | Geweigerd: het minteken ontbreekt |
| Twee lijstpunten `3%` en `4%` samen; een lijstpunt met `- 3%` | Aanvaard |

- Willekeurige selecties in drie antwoorden (ongeveer 10.000): elke zin uit de zinnenlijst wordt aanvaard. In het
  antwoord zonder doorhaling zijn de zinnen gelijk aan de startversie. De bekeken eigen selecties die afwijken,
  verschillen alleen in het streepje.
- De proeven op `~~~~niet~~~~` en met `- 3%` zijn aan de servercontrole ook rechtstreeks gedaan.
- Backendtests (457), typecontrole en architectuurcontrole slagen. Veertig eerdere antwoorden meesturen gaf geen
  meetbaar langere opvraag.

**Routes.** Voorvertoning en verzending lopen beide via `stel_op` in `dialoog.py`; alleen verzending is in de browser
beproefd. Zinnenlijst, eigen selectie en *Vraag de tegenstem* delen `passagetekst`; de laatste is niet apart beproefd.

**Blijft open.**

- Een bewaard concept met een citaat dat met zo'n vervallen streepje begint, wordt geweigerd met het verzoek opnieuw
  te citeren.
- Een selectie die op een celrand of in een toegevoegd webadres begint of eindigt, wordt nog geweigerd. Dat
  gebeurde al en staat los van doorhaling. De eerder genoemde weigering bij een los minteken vóór een lijst is verholpen.

<!-- promptmanager-loop-run-trace run=831 -->
### Runspoor AIMM #236

Dit runspoor vat het opgeslagen bewijs van AIMM #236 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #236
- Keten: `Bugfix`
- Branch: `delivery/run-831-doorhaling-valt-weg-in-citaat` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `280638d68d1a`, spec `b7069b4cdc4f`

#### Release

- Automatisch geaccepteerd op 2026-12-27 01:46:37 na een positieve acceptatieproef (item #14309).
- Releasecommit: `33bb98c93374`
- Mergecommit: `4c65b5237d20`
- Gedeployde commit: `4c65b5237d20`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `280638d68d1a`, spec `b7069b4cdc4f`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `280638d68d1a`, spec `b7069b4cdc4f`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `280638d68d1a`, spec `b7069b4cdc4f`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `d6d8d9df55f3`, spec `b7069b4cdc4f`, bevindingen: 3
  - hoog: Bij '~~+ 5%~~ - 3%' biedt de zinnenlijst in Chromium '3%' aan doordat zij het overgebleven minteken als lijstmarkering verwijdert, waarna de server het citaat weigert, terwijl een eigen selectie correct '- 3%' oplevert en wordt aanvaard.
  - hoog: Bij 'De koers is ~~~~niet~~~~ verdedigbaar.' toont Chromium het woord met de letterlijke tildes zonder doorhaling, terwijl de gewijzigde server het verwijdert en daardoor het vervalste citaat 'De koers is verdedigbaar.' aanvaardt dat de startversie nog weigerde.
  - middel: Bij iedere selectiewijziging worden beide grensblokken en hun voorafgaande inhoud gekopieerd, ook binnen dezelfde alinea zonder doorhaling, en worden reeds gekopieerde fragmenten opnieuw gekloond om doorhalingen te verwijderen, terwijl de bestaande tekstlezers die knopen rechtstreeks kunnen oversla…
  - Tegelijk met de controles (item #14295): controles green in 112 s, review in 102 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `280638d68d1a`, spec `b7069b4cdc4f`, bevindingen: 1
  - hoog: Voor elke voorvertoning en verzending worden alle eerdere antwoorden opnieuw verstuurd en ontleed, waardoor een gesimuleerde leesfout in één ongeciteerd antwoord zelfs een vraag zonder citaat blokkeert en de belegger ten onrechte het advies krijgt over te stappen op andere cijfers of een nieuw gesp…
  - Tegelijk met de controles (item #14302): controles green in 106 s, review in 95 s

#### Acceptatieproeven

- Versie `33bb98c93374`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
