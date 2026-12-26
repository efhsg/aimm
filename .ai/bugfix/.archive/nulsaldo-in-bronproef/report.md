# De bronproef voor saldering vervangt een gemelde nul

## Symptoom en oorzaak

AIMM #212, R4-F1, versie 23b75ee. De test voor de aftrek in
`backend/tests/test_weerbaarheid.py` kiest met `or` tussen het gemelde
saldo en de som van de onderdelen. Een expliciete nul verdwijnt zo.
De huidige testgevallen gebruiken geen gemelde nul. Het risico is dat een
toekomstige proef slaagt zonder de bedoelde XBRL-invoer te gebruiken.

## Reproductie

Gebruik in de bestaande proef een lening van 41, een aftrek van 40 en
een gemeld saldo van 0 met een afrondingsmarge van 0,5. Controleer vóór
normalisatie de feiten voor het subtotaal, kort en passiva. Ze krijgen 1
in plaats van de opgegeven 0.

## Verwacht en te toetsen

Gebruik de som alleen als de opgave ontbreekt. Herhaal de proef met
gemelde nul en zonder opgave. De invoer is respectievelijk 0 en 1.
Bij invoer van de werkelijke nul geeft de productiecode al voor kort en
totaal hoogstens 1 en bij nul kas een onzeker oordeel. Behoud dit gedrag
en het bestaande geval van 40 min 40 met gemeld saldo 1. Beperk de
reparatie tot de bestaande bronproef.

## Reparatie

**Oorzaak.** `posten.pop("gemeld", None) or som` behandelt een gemelde 0 als een
ontbrekende opgave. De proef rekende daardoor met 41 min 40.

**Herstel.** In `backend/tests/test_weerbaarheid.py` is de som nu alleen de
standaardwaarde als `gemeld` ontbreekt. De bestaande bronproef kreeg één rij: lening 41,
aftrek 40, gemeld 0. Die rij faalt met de oude keuze, zodat de fout niet ongemerkt
terugkomt. De productiecode is ongewijzigd.

**Bewijs.** De testfunctie is vóór en na het herstel rechtstreeks gedraaid. De invoer is
afgelezen vlak vóór `opbouw`, voor het subtotaal, kort en passiva. Elke rij gaf hetzelfde
bij beide ankers, met de aftrek in de balans en in de toelichting.

| Lening, gemeld saldo | Invoer voor herstel | Invoer na herstel | Grenzen na herstel | Oordeel bij nul kas |
|---|---|---|---|---|
| 41, gemeld 0 | 1, 1, 1 | 0, 0, 0 | geen ondergrens, hoogstens 1 | onzeker (voor herstel: tekort) |
| 41, geen opgave | 1, 1, 1 | 1, 1, 1 | 1 tot 1 | tekort |
| 40, gemeld 1 | 1, 1, 1 | 1, 1, 1 | geen ondergrens, hoogstens 1 | onzeker |

`sh scripts/check.sh` slaagt: 421 backendtests en de TypeScript-controle.

**Andere routes.** Alleen deze testfunctie leest de opgave `gemeld` van haar rijen. Een zoekactie in `backend/tests`
op een opgehaalde waarde (`pop` of `get`) gevolgd door `or` gaf geen andere treffer.
De broncache is niet geraadpleegd: de fout zat in de opbouw van de testinvoer.
Er blijft binnen deze opdracht niets open.

<!-- promptmanager-loop-run-trace run=813 -->
### Runspoor AIMM #218

Dit runspoor vat het opgeslagen bewijs van AIMM #218 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #218
- Keten: `Bugfix`
- Branch: `delivery/run-813-nulsaldo-in-bronproef` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `67393eb30a03`, spec `701c42cc4c9e`

#### Release

- Releasecommit: `06844f1b8c04`
- Mergecommit: `6784cf156892`
- Gedeployde commit: `6784cf156892`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67393eb30a03`, spec `701c42cc4c9e`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67393eb30a03`, spec `701c42cc4c9e`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67393eb30a03`, spec `701c42cc4c9e`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `67393eb30a03`, spec `701c42cc4c9e`, bevindingen: 1
  - middel: Python berekent de standaardwaarde van pop altijd en telt daarbij ook het gemelde saldo mee, waardoor de proef bij een opgave onnodig rekent zonder gevolgen voor de gecontroleerde invoer of het beleggersoordeel.
  - Tegelijk met de controles (item #13979): controles green in 87 s, review in 48 s

#### Acceptatieproeven

- Versie `06844f1b8c04`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 05:23:12: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
