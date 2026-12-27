# Een citaat van een absolute waarde kan de sluitstreep missen

## Symptoom en reproductie

De [review van #238](../citaatcontrole-buiten-de-selectie/report.md) vond R3-F1.
Bij een tabel met de cellen `Marge` en `|−3%|` aanvaardt de server ook
`Marge | |−3%` en `|−3%`. Bevestigd met de gelezen rij
`Marge\n\x02\n|−3%|` en de echte servercontrole in `duiding/vraag.py`.
De controle herkent de aangehechte streep alleen aan het begin.

De huidige zinnenlijst en selectie nemen de volledige formule over. Alleen een
tussenversie maakte het onjuiste citaat. Er is geen bekend opgeslagen geval.
De server moet ook een gewijzigd citaat toetsen volgens D4.2.

## Gewenst gedrag

Een citaat mag een absolute waarde niet halverwege afbreken. Behoud gewone
tekst, letterlijke strepen en het onderscheid met een celscheiding.

## Acceptatie

1. Bekijk en verstuur via de testdienst een citaat van de hele rij en van
   de volledige formule. Beide lukken, ook voor een waarde in gewone tekst.
2. Laat links, rechts of aan beide kanten de aangehechte streep weg.
   Alleen de onvolledige citaten worden geweigerd. Geen beurt erbij.
3. Controleer een gewone tabel zonder formule, een los scheidingsteken
   tussen woorden en een negatief percentage zonder absolute waarde.
   Controleer de selectie en de zinnenlijst. Bewaar een kleine regressieproef.

## Reparatie

**Keuze:** een formule met spaties erin, zoals `|marge − gemiddelde|`, geldt ook als één absolute waarde. Het rapport noemt
alleen `|−3%|`, maar bij zo'n langere formule brak ook een gewone selectie op het scherm het citaat af.

### Oorzaak

De server keek alleen of er vlak vóór het citaat een `|` stond, niet erna. Server en scherm kenden bovendien geen
formule als geheel: het scherm vulde aan tot de eerstvolgende spatie, en de server zag `|marge` als een heel woord.

### Herstel

- `_staat_in` in `backend/aimm/duiding/vraag.py` weigert een citaat dat direct vóór een aangehechte `|` eindigt, zoals het al
  een citaat weigerde dat er direct na begint. Het weigert ook elke grens midden in een formule.
- Een formule heeft een `|` aan beide kanten tegen de inhoud aan, zonder letter of cijfer direct erbuiten. Een los `|` tussen
  spaties, `A|B` en een celscheiding zijn dus geen formule.
- `geselecteerd` in `frontend/app/dialoog/antwoord.tsx` vult een selectie met dezelfde regel aan tot de hele formule.
- `backend/tests/test_citaat.py` is de gevraagde kleine regressieproef.

### Bewijs

Eigen testomgeving, Ahold Delhaize uit de broncache, Chromium en de testdienst. Het antwoord is geconstrueerd, met formules in
een alinea, tabelcellen, vette tekst en rond een link, naast gewone tabelrijen, `Omzet | winst`, `A|B`, `−5%` en `-4%`.

| Proef | Uitkomst |
|---|---|
| Startversie van de servercontrole: `Marge \| \|−3%`, `\|−3%`, `\|marge`, `gemiddelde\|` | Aanvaard; na herstel geweigerd |
| 17 juiste citaten, waaronder de hele rij, de hele formule en alle gewone gevallen | Voorvertoning aanvaardt alle |
| 21 onvolledige citaten: streep links, rechts of beide weg, of een halve langere formule | Voorvertoning en verzending weigeren alle; geen beurt erbij |
| 15 vaste selecties, zoals alleen `gemiddelde` of `−3%` | Steeds de hele formule; `−5%`, `110` en `winst` blijven zoals ze zijn |
| 225 verschillende citaten uit 400 willekeurige selecties | Alle aanvaard |
| Alle 12 zinnen uit de zinnenlijst | Alle aanvaard, formules heel |
| Rij, formule in de cel en formule in de alinea samen verstuurd | Aanvaard |
| Rij uit de zinnenlijst en *Vraag de tegenstem* op `gemiddelde`, verstuurd via het scherm | Aanvaard, met `\|marge − gemiddelde\|` |

`check.sh` (468 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen.

### Routes

- Voorvertoning en verzending delen `_staat_in`; beide beproefd.
- Eigen selectie, zinnenlijst en *Vraag de tegenstem*: beproefd.
- *Opnieuw proberen* stuurt de vastgelegde invoer opnieuw en toetst geen citaat. Niet gewijzigd, niet beproefd.

### Grenzen

- Staan de strepen los, zoals `| −4% |`, dan zijn ze niet te onderscheiden van een scheidingsteken. `−4%` alleen blijft citeerbaar.
- Staat er een letter of cijfer tegen de streep aan en staan er spaties binnen, zoals `2|a − b|`, dan herkent AIMM de formule
  niet als geheel. `2|a` wordt dan nog aanvaard; `2|−7%|` is wel beschermd.
- Uit `A|B` is `A` alleen niet meer te citeren, net als `B` al niet. Het scherm bood altijd al `A|B` aan.
- Een oud concept met een afgebroken formule vraagt om opnieuw te citeren. Opgeslagen vragen zijn niet aangepast.

### Vervolgherstel: R1-F1

**Oorzaak.** De regel voor een hele formule gold bij de servercontrole en de eigen selectie, maar niet bij het knippen van
zinnen. De punt van een afkorting, zoals in `|€ 5 mln. − € 8 mln.|`, gold daar als einde van de zin. De zinnenlijst bood dan alleen
een half citaat aan, dat de server terecht weigerde. De eerste zin in de rij van een beurt gebruikt dezelfde knipper.

**Herstel.**

- `knipZinnen` in `frontend/app/dialoog/zin.ts` begint geen zin midden in een formule, en ook niet waar geen witruimte staat. Dat laatste
  houdt een streep na een afkorting ook bij de zin als AIMM de formule niet herkent, zoals in `x|5 mln.|`.
- De formuleregel staat voor het scherm nu alleen in `zin.ts`; de eigen selectie in `antwoord.tsx` gebruikt haar daarvandaan.
- Een factor vóór de streep telt nu mee: `2|a − b|` is een formule, op het scherm en bij de server. Dit vervangt de tweede grens
  hierboven voor cijfers; `2|a` wordt nu geweigerd.

**Bewijs.** Zelfde testomgeving, een geconstrueerd antwoord met het gemelde geval en varianten: twee zinnen in één alinea, `EUR` na de
afkorting, een factor, vette tekst in een lijstpunt en een tabelcel, naast de gewone gevallen van hierboven.

| Proef | Uitkomst |
|---|---|
| Vorige knipper op het gemelde geval | `Het verschil is \|€ 5 mln. − € 8 mln.` en los `\|.` |
| Zinnenlijst na herstel, 18 zinnen | Alle aanvaard, formules heel; gewone zinnen, `Bijv.` en `vs.` geknipt zoals voorheen |
| Eerste zin in de rij van de beurt | `Het verschil is \|€ 5 mln. − € 8 mln.\|.` |
| Gemelde zin uit de lijst gekozen, bekeken en verstuurd via het scherm | Aanvaard, met beide strepen |
| 9 juiste en 9 onvolledige citaten rechtstreeks naar de server | Juiste aanvaard; onvolledige geweigerd, geen beurt erbij |
| 6 vaste selecties en 98 verschillende citaten uit 120 willekeurige | Formules heel; alle willekeurige aanvaard |

De regressieproef bevat nu ook de factor. Voor de zinnenknipper is geen test toegevoegd: knipt hij toch verkeerd, dan weigert de server
dat zichtbaar. `check.sh` (470 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen.

**Routes.** `knipZinnen` heeft twee aanroepers, de zinnenlijst en de eerste zin in de rij; beide zijn beproefd.

**Grenzen.**

- Staat een letter tegen de streep aan en staan er spaties binnen, zoals `x|a − b|`, dan herkent AIMM de formule nog niet als
  geheel. Een letter ervoor is niet te onderscheiden van een gewoon scheidingsteken, zoals in `A|B en C|`.
- Zinnen die zonder spatie aan elkaar staan, zoals `steeg.[1] Kosten daalden.`, vormen nu samen één zin.

### Vervolgherstel: R2-F1

**Oorzaak.** `geselecteerd` vulde het begin van een selectie in vaste volgorde aan: eerst het woord en de formule, daarna het teken
vóór een getal. Bij een streepje hoort ook het woord ervoor, en dat kon het einde van een formule zijn. Daarna keek het scherm niet opnieuw
of het begin in een formule viel. Zo werd `2%` in `|marge − doel| - 2%` het citaat `doel| - 2%`, dat de server terecht weigerde.

**Herstel.** In `frontend/app/dialoog/antwoord.tsx` loopt elke verplaatsing van het begin nu door één functie, `naarBegin`. Die gaat steeds
verder terug tot het begin buiten elke formule ligt. Staat een teken direct tegen een sluitstreep, zoals in `|a − b|− 2%`, dan gaat die formule ook
mee. Bij het einde van een selectie gebeurde die herhaling al. De servercontrole is niet gewijzigd.

**Bewijs.** Zelfde testomgeving. Een geconstrueerd antwoord combineert 7 linkerdelen, 9 scheidingen en 6 rechterdelen: formules, een factor,
bedragen, duizendtallen, mintekens, `≈`, `~`, `|` en gewone woorden. Daarnaast het gemelde geval, vette tekst en een tabelcel.

| Proef | Uitkomst |
|---|---|
| `2%` geselecteerd in `\|marge − doel\| - 2%`, ook vet en als `\|m − d\| - 2%` in een tabelcel | De hele tekst, met de formule heel |
| `2%` in `\|a − b\| - \|c − d\| - 2%` | `\|c − d\| - 2%` |
| 825 selecties van één woord of getal, samen 151 verschillende citaten | Bij elke selectie een aanbod; de server aanvaardt alle citaten |
| Citaat van het gemelde geval, rechtstreeks naar de server verstuurd | Aanvaard |

`check.sh` (470 tests en typecontrole), `architectuur.sh` en `opslagcontrole.sh` slagen. Er is geen test toegevoegd: vult het scherm verkeerd aan,
dan weigert de server dat zichtbaar.

**Routes.** *Citeer antwoord* en *Vraag de tegenstem* gebruiken dezelfde `geselecteerd`; de aangeboden tekst is beproefd, de knoppen zelf niet
opnieuw. De zinnenlijst vult niets aan en is niet gewijzigd.

<!-- promptmanager-loop-run-trace run=837 -->
### Runspoor AIMM #242

Dit runspoor vat het opgeslagen bewijs van AIMM #242 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #242
- Keten: `Bugfix`
- Branch: `delivery/run-837-citaat-mist-sluitstreep` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `ff8fadc06891`, spec `02941407be00`

#### Release

- Automatisch geaccepteerd op 2026-12-27 03:16:04 na een positieve acceptatieproef (item #14381).
- Releasecommit: `683d70382c70`
- Mergecommit: `c0463bb97d27`
- Gedeployde commit: `c0463bb97d27`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ff8fadc06891`, spec `02941407be00`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ff8fadc06891`, spec `02941407be00`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `ff8fadc06891`, spec `02941407be00`
- Eerdere controlerondes: 2

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `23e89d67cd91`, spec `02941407be00`, bevindingen: 2
  - hoog: Bij het geconstrueerde antwoord 'Het verschil is |€ 5 mln. − € 8 mln.|.' knipt de echte zinnenknipper vóór de sluitstreep en verdwijnt het resterende '|.' uit de lijst, waardoor de belegger alleen een onvolledig citaat kan kiezen dat de gerepareerde server terecht weigert en hij de formule alsnog h…
  - middel: De nieuwe algemene grenscontrole weigert ook 'Omzet' uit 'Omzet|Winst', terwijl de startversie dit aanvaardde en er geen absolute waarde staat, waardoor een gewijzigd citaat onnodig kan worden afgewezen hoewel het scherm zelf al beide woorden selecteert.
  - Tegelijk met de controles (item #14362): controles green in 114 s, review in 53 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `efd2bd96936f`, spec `02941407be00`, bevindingen: 1
  - hoog: Bij selectie van '2%' uit '|marge − doel| - 2%' verplaatst de aanvulling voor het minteken de selectie na de formulecontrole terug tot 'doel| - 2%', waardoor de server het automatisch gevormde citaat terecht weigert en de belegger opnieuw moet selecteren.
  - Tegelijk met de controles (item #14369): controles green in 116 s, review in 47 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `ff8fadc06891`, spec `02941407be00`, bevindingen: 1
  - middel: Bij selectie van '2%' uit '−|x|− 2%' levert de aanvulling '|x|− 2%' op doordat zij precies bij de openingsstreep stopt, waarna de server het ontbrekende minteken terecht opmerkt en de belegger opnieuw moet selecteren; deze combinatie kwam niet voor in de vijf opgeslagen antwoorden van de testomgevi…
  - Tegelijk met de controles (item #14376): controles green in 121 s, review in 69 s

#### Acceptatieproeven

- Versie `683d70382c70`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
