# Een herzien dividend blokkeert alle perioden op Prijs

## Symptoom

Nike Inc (NKE.US, US6541061031), 30 december 2026, gereproduceerd op `9c981592`.
Bij het verversen meldt Prijs ‘EODHD noemt een eerder geleverd dividend niet of niet
volledig meer (ex-datum 1989-03-01)’. De koers is bijgewerkt tot 32,47 USD, maar
de verandering met dividend blijft zelfs over één jaar open. Opnieuw proberen met
dezelfde bronbestanden geeft dezelfde fout.

## Oorzaak

De bewaarde levering van 29 december heeft 167 ex-datums. EODHD levert op 30 december
164 ex-datums en herziet ook bedragen. Hieronder staan de verdwenen regels en de
bijbehorende nabije datums uit beide bestanden, in USD per aandeel op de huidige basis.

| Verdwenen ex-datum | Oud value | Oud unadjustedValue | Andere ex-datum | Oud value | Nieuw value |
|---|---:|---:|---|---:|---:|
| 1989-03-01 | 0.00234 | 0.14976 | 1989-03-13 | 0.1504 | 0.00234 |
| 1995-06-05 | 0.25 | 8 | 1995-06-06 | 0.00097 | 0.00781 |
| 2001-09-13 | 0.12 | 0.96 | 2001-09-17 | 0.0075 | 0.015 |

In `normalisatie/prijs.py` keurt `controleer` via `_weggevallen` de levering al af
op grond van de vorige reeks. Alle drie de nabije datums stonden al in die reeks.
De controle ziet daardoor geen verschuiving en kan geen broncorrectie onderscheiden
van een weggevallen betaling. De applicatie behoudt het oude bestand. Dat is ouder
dan de koers en dus onbruikbaar voor alle perioden.

Bij afzonderlijke toetsing met de koers en splitsingen van 30 december bevestigt de
gecorrigeerde koers de nieuwe reeks vanaf 2 december 1980. Bij de oude bedragen
blijven begindagen tot en met 7 maart 2007 onbevestigd.

## Gewenst gedrag

Normalisatie aanvaardt een herziening van historische dividenden als de koers van
dezelfde notering de herziene reeks over de betrokken periode bevestigt. De belegger
ziet dan bij verversen de verandering met dividend voor alle bevestigde perioden,
zonder ophaalfout. Een nabije betaling op zichzelf bewijst geen correctie.
Een werkelijk ingekorte, onleesbare of bij verlies van betalingen onvoldoende
onderbouwde levering mag de bewaarde reeks niet vervangen. Behoud de bescherming
tegen achterlopende bronnen en laat de verandering zonder dividend ongemoeid.

## Acceptatie

Speel in de eigen testomgeving de verversing van NKE.US na met de EODHD-koersen,
splitsingen en dividenden tot en met 30 december 2026. De drie verdwenen regels uit
de tabel toevoegen aan een eerdere kopie van de nieuwe reeks volstaat om de afwijzing
te reproduceren. Geef die kopie de ophaaldag 29 december en ververs zoals op Prijs.

De nieuwe reeks wordt bewaard zonder dividendfout. Over 30 december 2025 tot en met
30 december 2026 gaat de koers van 61,19 naar 32,47 USD. Met 1,64 USD dividend is
de verandering −44,3%, zonder dividend −46,9%. Over Alles is de dividendsom
16,88908 USD per aandeel bij deze levering.

Laat bij dezelfde verversing ook de 0,41 USD van 1 december 2026 uit de nieuwe reeks
weg. De koers spreekt die levering tegen. De vorige reeks blijft bewaard en er
verschijnt geen rendement met een te lage dividendsom.

## Reparatie

**Oorzaak.** `controleer` keurde een levering af zodra een eerdere ex-datum ontbrak, zonder
de koers te raadplegen die een broncorrectie van een verlies kan onderscheiden.

**Herstel.** De beslissing blijft in `normalisatie/prijs.py`. Mist een nieuwe reeks een eerdere
betaling, dan toetst `_onbevestigd_weg` elke verdwenen ex-datum met de bestaande koerstoets.
De nieuwe reeks moet kloppen vanaf de koersdag vóór de ex-datum tot de laatste koers.
Met de verdwenen betaling erbij mag zij niet kloppen. Die tweede eis voorkomt dat een betaling
verdwijnt die kleiner is dan de afronding van de koers. De melding noemt nu de laatste ex-datum
die de koers niet bevestigt. In `app.py` komt het dividend na de koers en de splitsingen
aan de beurt, zodat de toets de geldende bestanden gebruikt.

**Bereik.** Prijs openen en Mijn aandelen bijwerken gebruiken dezelfde ophaalfunctie en controle.
Kaart, tabel, gekopieerd cijferpakket en dialoog lezen de uitkomst die daaruit volgt; daar is
niets gewijzigd.

**Bewijs.** Invoer: de op `main` bewaarde Nike-bestanden (dividend van 29 december, koers en
splitsingen van 30 december 2026) en een verse dividendlevering van EODHD met 164 ex-datums.
De verversing liep via `open_prijs` in de eigen testomgeving, met deze bestanden als bronantwoord.

| Vorige reeks | Nieuwe levering | Uitkomst |
|---|---|---|
| Echte levering van 29 december | 164 ex-datums | Bewaard, geen dividendfout |
| Kopie met de drie verdwenen regels | 164 ex-datums | Bewaard, geen dividendfout |
| Dezelfde kopie | Ook zonder 1 december 2026 | Geweigerd op 2026-12-01, vorige reeks bewaard, met dividend open in elke periode |

Bij de aanvaarde levering gaat de koers over één jaar van 61,19 naar 32,47 USD: −44,3% met
1,64 USD dividend, −46,9% zonder. Over Alles is de dividendsom 16,88908 USD. De verandering
zonder dividend is in alle drie de gevallen gelijk.

De controle zelf weigerde bij Nike ook een lege reeks, alleen de laatste twintig regels en een reeks
waaruit ook 1989-03-13 ontbrak. Bij de tien andere bewaarde noteringen met dividend is verspreid over de
reeks telkens één regel weggelaten, vier tot zes keer per notering; geen enkele keer werd dat aanvaard.
Regressietest: `test_alleen_de_koers_bewijst_dat_een_verdwenen_dividend_een_correctie_is`.
De backendtests en de architectuurcontrole slagen. De rente viel buiten de naspeling en het
scherm is niet in een browser bekeken.

**Open.** Een verdwenen betaling van vóór de eerste bruikbare koers, of te klein voor de afronding,
blijft de levering blokkeren: de koers bewijst dan geen correctie.

### Herstel van A1-F1: een nabije ex-datum omzeilde de koers

**Oorzaak.** `_weggevallen` streepte een verdwenen ex-datum weg tegen een nieuwe ex-datum binnen
31 dagen met minstens hetzelfde bedrag. `_onbevestigd_weg` kreeg die datum daardoor niet te zien.

**Herstel.** `_weggevallen` geeft nu elke verdwenen ex-datum door, met de mogelijke vervanger.
De koers beslist, met een eis per geval:

- Zonder vervanger geldt de eerdere eis: de koers bevestigt de nieuwe reeks en spreekt de verdwenen betaling tegen.
- Met vervanger weigert AIMM als de koers de vorige reeks bevestigt en de nieuwe tegenspreekt. De toets
  ligt een maand vóór beide datums, zodat alleen een verschil in datum niet telt.

Eerst is ook bij een vervanger volledige bevestiging geëist. Dat is verworpen. Bij Disney vóór juni 2007 en Ahold Delhaize
vóór juli 2016 kan de koers een verschuiving niet bevestigen; een onschuldige correctie daar zou opnieuw
alle perioden blokkeren.

In dezelfde functies zijn ook R1-F2 en R1-F3 verholpen. De nieuwe reeks wordt eenmaal getoetst in plaats van per datum.
Het dividend wacht alleen nog op koers en splitsingen, niet meer op FIRDS, rente en wisselkoersen.
Dit vervangt de volgorde die hierboven bij het eerste herstel staat.

**Bewijs.** Zelfde invoer en route (`open_prijs`) als hierboven; de goede reeks telt 164 regels.

| Vorige reeks | Nieuwe levering | Uitkomst |
|---|---|---|
| Goede reeks | A: 1995-06-06 vervangen door 1995-06-05 met 0,25 USD | Geweigerd op 1995-06-06, vorige reeks bewaard |
| Goede reeks | B: 2026-12-01 vervangen door 2026-12-08 met 0,82 USD | Geweigerd op 2026-12-01, vorige reeks bewaard |
| Goede reeks | A en B samen | Geweigerd, vorige reeks bewaard |
| 0,41 USD op 28 november of 2 december | Goede reeks, 1 december | Bewaard, 1,64 en 16,88908 USD |
| Echte levering van 29 december, en de kopie met drie regels | Goede reeks | Bewaard, 1,64 en 16,88908 USD |
| Kopie met drie regels | Ook zonder 1 december 2026 | Geweigerd, vorige reeks bewaard |

Bij Nike en de tien andere noteringen is een steekproef van de ex-datums getoetst. Een weggelaten betaling werd nergens
aanvaard, een vorige reeks met een dag verschil steeds hersteld. Een verschoven en verdubbelde betaling
werd alleen aanvaard waar de koers de vorige reeks ook niet bevestigde. Twee gevallen zijn aan
de regressietest toegevoegd. De backendtests (523) en de architectuurcontrole slagen.

**Open.**

- Na een weigering is de bewaarde reeks ouder dan een nieuwe koers. Dan blijft de verandering met dividend
  in alle perioden open tot een bruikbare levering volgt. Dat is de bestaande bescherming tegen achterlopende bronnen.
- Bevestigt de koers de vorige reeks ook niet, dan wordt een verschoven betaling aanvaard, ook met een
  verkeerd bedrag. Prijs toont de perioden die daarop rusten dan als niet bevestigd, zonder rendement.
- Een gewijzigd bedrag op dezelfde ex-datum geldt niet als verdwenen betaling en wordt aanvaard, zoals voorheen.
  Klopt het niet met de koers, dan staan alleen de perioden open die ervan afhangen.

<!-- promptmanager-loop-run-trace run=935 -->
### Runspoor AIMM #340

Dit runspoor vat het opgeslagen bewijs van AIMM #340 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #340
- Keten: `Bugfix`
- Branch: `delivery/run-935-dividend-na-broncorrectie` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `37671785365d`, spec `c1a5ef2aa8c7`

#### Release

- Automatisch geaccepteerd op 2026-12-31 01:42:54 na een positieve acceptatieproef (item #16233).
- Releasecommit: `d4676eb623d5`
- Mergecommit: `26b52c37b654`
- Gedeployde commit: `26b52c37b654`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run:
  - 2026-12-31 01:15:48: PromptManager wees af de release: Release — Expected: Gewenst gedrag in het rapport: een nabije betaling op zichzelf bewijst geen correctie, en een onvoldoende onderbouwde levering mag de bewaarde reeks niet vervangen. Spreekt de koers de levering tegen, dan blijft de vorige reeks met haar bevestigde perioden staan. Observed: De ge…

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `37671785365d`, spec `c1a5ef2aa8c7`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `37671785365d`, spec `c1a5ef2aa8c7`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `37671785365d`, spec `c1a5ef2aa8c7`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `bf45dc972d63` samengevoegd vóór de review: merge `6677c8e1de8c`
- Controles op het samengevoegde resultaat (item #16223): uitkomst green
- Hoofdbranch `6354b1857ef0` samengevoegd na de acceptatie: merge `c7f3aeeea8cd`
- Controles op het samengevoegde resultaat (item #16243): uitkomst green; deze controles gaven de geaccepteerde release vrij
- Hoofdbranch `44dc5ee86c38` samengevoegd na de acceptatie: merge `d4676eb623d5`
- Controles op het samengevoegde resultaat (item #16249): overgenomen van item #16243, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `b8ac6a4a7b37`, spec `c1a5ef2aa8c7`, bevindingen: 3
  - middel: Een nieuwe ex-datum binnen 31 dagen geldt nog zelfstandig als bewijs voor een verdwenen betaling, waardoor een geconstrueerde combinatie van echte Nike-regels uit de leveringen van 29 en 30 december met 0,25 USD op 5 juni 1995 in plaats van 0,00781 USD op 6 juni wordt bewaard ondanks tegenspraak va…
  - middel: Bij Nike doorloopt de controle de volledige koershistorie achtmaal voor drie verdwenen datums, doordat \_dividend beide reeksen al toetst en klopt de ongewijzigde nieuwe reeks per datum opnieuw toetst, terwijl één gedeelde uitkomst voor die reeks volstaat.
  - middel: Elke dividendopvraag wacht nu ook op FIRDS, rente en wisselkoersen terwijl alleen de beoordeling van een verdwenen betaling de geldende koers en splitsingen nodig heeft, waardoor een trage onafhankelijke bron het verversen onnodig verlengt.
  - Tegelijk met de controles (item #16168): controles green in 384 s, review in 90 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 7, gecontroleerde versie inhoud `37671785365d`, spec `c1a5ef2aa8c7`, bevindingen: 2
  - middel: Bij naspeling met de opgeslagen Nike-bestanden en geval B uit A1-F1 volstaat het ontbreken van de gecorrigeerde koers op 30 oktober 2026 om de verschoven en verdubbelde betaling te aanvaarden, doordat één onbevestigde toetsdag van de vorige reeks als toestemming geldt, hoewel de overige koersen de …
  - middel: De volledige koerstoets van de vorige reeks in \_dividend levert een ongebruikte uitkomst op en bij weersproken verschuivingen wordt dezelfde aangevulde reeks opnieuw per datum getoetst, waardoor de verversing onnodig de hele koershistorie doorloopt.
  - Tegelijk met de controles (item #16223): controles green in 544 s, review in 93 s

#### Acceptatieproeven

- Versie `d9af0cbda60c`: AFKEUREN
- Versie `6677c8e1de8c`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
