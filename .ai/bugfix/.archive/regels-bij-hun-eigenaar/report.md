# Opslag, applicatie en gedeelde code kennen regels van een andere eigenaar

## Symptoom

Drie afwijkingen van de [Architectuur](../../../../CLAUDE.md#architectuur), vastgesteld
in de architectuurreview op `main` (`7292dda`). De review las de code en draaide niets.
Er is geen fout bedrag gevonden. Het gevolg is onderhoudsrisico: dezelfde regel moet
op meer plekken tegelijk wijzigen, en geen controle merkt het op als dat misgaat.

1. **Opslag en opruimen kennen regels van Normalisatie.** De norm: "Wijzig een regel
   alleen bij de module die erover beslist." Normalisatie maakt de sleutel van een
   onderneming en de opbouw van de reeks. Opslag, opruimen en de applicatie lezen
   beide rechtstreeks. Een nieuwe sleutelsoort of andere reeksopbouw vraagt daardoor
   wijzigingen in vier bestanden bij een gelijke interface.
2. **De applicatie kiest mee over de gegevensbasis.** Normalisatie kiest de
   gegevensbasis. In één geval legt de applicatie die keuze naast zich neer.
   Het gedrag beschermt de belegger, maar staat bij de verkeerde eigenaar.
3. **Modelregels staan in gedeelde code.** De norm: "Binnen beide modules blijven
   modelregels gescheiden achter de publieke API." Vier voorwaarden op bank,
   verzekeraar of onderneming staan buiten de modelmodules.

De andere twee afwijkingen uit dezelfde review staan in
[rapportage-beslist-zelf](../rapportage-beslist-zelf/report.md). Dat rapport gaat voor.

## Oorzaak

De architectuurcontrole ziet imports en namen. Een regel die een grens oversteekt
als tekstvoorvoegsel, veldnaam of SQL, ziet zij niet. Zo'n regel belandde telkens
op de plek waar het antwoord het eerst nodig was.

**1. Opslag en opruimen**

- **Sleutelvorm.** Normalisatie maakt `LEI:`, `CIK:` en `ISIN:`
  ([identificatie.py](../../../../backend/aimm/normalisatie/identificatie.py#L36)).
  Opslag beslist dat een `ISIN:`-sleutel wijkt en filtert op `LEI:`
  ([opslag.py](../../../../backend/aimm/opslag.py#L367), ook regel 455 en 1067).
  [opruimen.py](../../../../backend/aimm/opruimen.py#L111) doet dat op regel 111, 118 en 131.
- **Reeksopbouw.** Opslag leest in SQL `reeks -> 'jaren'`
  ([opslag.py](../../../../backend/aimm/opslag.py#L1128)).
  [opruimen.py](../../../../backend/aimm/opruimen.py#L54) leest `reeks["jaren"]`.
  De applicatie leest `opgehaald_op` en `onbereikbaar`
  ([app.py](../../../../backend/aimm/app.py#L233), ook regel 259). Het rapport
  [gegevensbasis-los-van-analyse](../gegevensbasis-los-van-analyse/report.md#L108)
  eiste al dat `app.py` geen velden uit een reeks leest.

**2. Applicatie**

[`werk_bij`](../../../../backend/aimm/app.py#L201) laat een onleesbare actuele levering
alleen wijken voor een nieuwere. Die regel staat buiten
[`gegevensbasis`](../../../../backend/aimm/normalisatie/__init__.py#L161).

**3. Modelregels**

De verdeling naar model in de publieke ingang is in orde. Deze vier plekken bevatten
een modelregel:

- welke dossiers een bank of verzekeraar extra nodig heeft
  ([normalisatie/\_\_init\_\_.py](../../../../backend/aimm/normalisatie/__init__.py#L123));
- dat een verzekeraar geen rapportpakketten gebruikt
  ([normalisatie/\_\_init\_\_.py](../../../../backend/aimm/normalisatie/__init__.py#L233));
- dat alleen een bank de toelichting op de winst per aandeel meetelt
  ([boekwaarde.py](../../../../backend/aimm/normalisatie/boekwaarde.py#L56));
- welke modellen een kasrendement of een boekwaarde krijgen
  ([analyse/\_\_init\_\_.py](../../../../backend/aimm/analyse/__init__.py#L26),
  [analyse/prijs.py](../../../../backend/aimm/analyse/prijs.py#L33)).

## Gewenst gedrag

Elke regel staat bij haar eigenaar. Geen bedrag, melding of schermbeeld wijzigt.
De bouwer kiest de bewerking en zoekt per deel naar verwante gevallen. De delen
zijn onafhankelijk; lever en bewijs ze per deel.

1. **Normalisatie beantwoordt vragen over sleutel en reeks.** Opslag, opruimen en
   de applicatie herkennen geen sleutelvoorvoegsel en lezen geen veld van de reeks.
   Ze krijgen het antwoord via de publieke API van Normalisatie. Opslag blijft
   onafhankelijk van Normalisatie; de applicatie geeft het antwoord door.
   Een bestaande database werkt zonder nieuwe bronvraag.
2. **Eén keuze van de gegevensbasis.** `gegevensbasis` weegt zelf mee dat een
   levering nu onleesbaar is. De applicatie volgt de uitkomst. Het gedrag blijft:
   alleen een nieuwere levering verdringt cijfers die nu niet opnieuw te berekenen zijn.
3. **Modelregels bij het model.** Binnen Normalisatie en Analyse beslist elk model
   alleen over de keuzes uit Oorzaak 3 die daar voor dat model gelden.
   Gedeelde code bevat geen voorwaarde op een modelnaam, behalve de verdeling
   naar model in de publieke ingang.

Voeg geen nieuwe architectuurregel toe. De beschermde bestanden blijven ongewijzigd.

## Onafhankelijke modules

| Module | Beslist na dit herstel | Kent niet |
|---|---|---|
| Normalisatie | sleutelsoort, opbouw van de reeks, gegevensbasis inclusief onleesbare leveringen | database, applicatie |
| Opslag | hoe levering, reeks en keuze bewaard blijven | de vorm van een sleutel, de velden van een reeks |
| Applicatie en opruimen | volgorde, doorgeven, bewaarregels | de vorm van een sleutel, de velden van een reeks |
| Modelmodules | wat hun model extra vraagt of weglaat | elkaars regels |
| Ophalen, Rapportage | ongewijzigd | |

## Buiten dit rapport

Deze punten uit dezelfde review vragen een besluit van Erwin of een eigen stap.

- **Normvraag over vaste lijsten.** Is een vaste lijst als terugval een proefselectie?
  Kent het register een onderneming niet, dan neemt de applicatie haar leveringen uit
  elke vaste lijst over ([opslag.py](../../../../backend/aimm/opslag.py#L395)).
- **Vereenvoudigingen.**
  - [ophalen/ai.py](../../../../backend/aimm/ophalen/ai.py) heeft geen aanroeper.
  - Het veld `schaal=1` wordt geschreven en nergens gelezen.
  - De oude migratie kan weg zodra vaststaat dat `main` is gemigreerd
    ([opslag.py](../../../../backend/aimm/opslag.py#L750), [app.py](../../../../backend/aimm/app.py#L264)).
  - `Verdienkracht.onderneming` doet niets ([app.py](../../../../backend/aimm/app.py#L504))
    en `Gedeeld.deel` negeert vijf van zijn zes argumenten
    ([bronlevering.py](../../../../backend/aimm/bronlevering.py#L82)).
  - `zet_klaar` is testomgevingscode in [app.py](../../../../backend/aimm/app.py#L615).
  - [vergelijk.py](../../../../scripts/vergelijk.py#L53) speelt `lever` na met een eigen
    brontabel.

## Acceptatie

Lever het bewijs in de eigen [worktree](../../../../README.md#testen-in-de-worktree), op
opgeslagen echte leveringen. `sh scripts/architectuur.sh` blijft zonder schendingen.
[`sh scripts/vergelijk.sh <startcommit>`](../../../../README.md#twee-codeversies-vergelijken)
meldt voor elk deel alles gelijk. Deze vergelijking dekt vooral deel 3
(Normalisatie en Verdienkracht). Ze toetst het opruimen, `werk_bij` en Prijs niet.

### A. Sleutel en reeks bij Normalisatie

- Buiten `backend/aimm/normalisatie` staat in `backend/aimm` geen uitvoerbare code die
  `LEI:`, `CIK:` of `ISIN:` herkent, ook niet in SQL.
- `opslag.py`, `opruimen.py`, `app.py` en `bronlevering.py` lezen geen veld van een reeks.
- `sh scripts/opslagcontrole.sh` slaagt.
- Een kopie van de bestaande database opent na de wijziging zonder nieuwe bronvraag,
  met dezelfde actuele levering per onderneming.
- Met dezelfde databasekopie en broncache geeft `opruimen.beoordeel` vóór en na
  de wijziging per levering hetzelfde oordeel, zonder iets te verwijderen.
  Neem een geval mee waarin de gekozen levering geen jaarcijfers heeft en een
  oudere wel. De laatste levering met jaarcijfers moet behouden blijven.

### B. Eén keuze

`app.py` vergelijkt geen leveringen meer. Met een onleesbare actuele levering en een
oudere leesbare blijft de actuele staan; met een nieuwere leesbare wordt die actueel.
De kleinste automatische test bewaakt die twee gevallen bij `gegevensbasis`.

Controleer het eerste geval eenmalig op een databasekopie met een gewijzigde
publicatiekeuze en een hogere analyseversie. Vergelijk de opgeslagen reeks en
analyse-uitkomst van de onleesbare levering vóór en na `werk_bij`. Beide blijven
ongewijzigd.

### C. Modelregels

De vier plekken onder Oorzaak 3 bevatten geen voorwaarde op een modelnaam.
Het rapport noemt welke banken en verzekeraars de gebruikte lijst bevat.
Bereken Prijs vóór en na de wijziging met dezelfde opgeslagen prijsbronnen
voor een bank, een verzekeraar en een gewone onderneming met een bekend
kasrendement. De uitkomsten blijven gelijk, inclusief het kasrendement en
de uitkering van de onderneming.

## Reparatie

### A. Normalisatie beantwoordt vragen over sleutel en reeks

| Vraag | Publieke functie van Normalisatie | Gebruikt door |
|---|---|---|
| Wijkt deze sleutel voor een bevestigde onderneming? | `voorlopig` | Opslag, via de applicatie |
| Kan een levering onder deze sleutel een koppeling bevestigen? | `kan_bevestigen` | `app.py`, `bronlevering.py`, `opruimen.py` |
| Heeft de reeks jaarcijfers? | `heeft_jaarcijfers` | `opruimen.py` |
| Wanneer is de nieuwste levering opgehaald? | `laatst_opgehaald` | `app.py` |
| Waarom telt een nieuwere levering niet, of wat ontbreekt er? | `voorbehoud` | `app.py` |

- `Broncache` krijgt `voorlopig` bij het maken mee, van de applicatie en van
  `scripts/broncache.py`. Zij gebruikt het alleen om tussen meer sleutels te kiezen. Ontbreekt het
  antwoord dan, dan stopt zij met een fout.
- `identificaties` en `onbeoordeeld` filteren niet meer op sleutel. De applicatie slaat over wat
  volgens Normalisatie niets kan bevestigen, vóór het lezen van bestanden.
- `opruimen.py` had de LEI-regel op drie plekken. Dat is nu één functie.

### B. Eén keuze

- `gegevensbasis(reeksen, vorige, onleesbaar)` bevat de regel uit `werk_bij`. `app.py` vergelijkt
  geen leveringen meer.
- `werk_bij` rekent de analyse van een onleesbare levering niet opnieuw uit. Anders zou een hogere
  analyseversie een nieuwe uitkomst op verouderde jaarcijfers zetten.
- Eén test bewaakt de twee gevallen bij `gegevensbasis`.

### C. Modelregels

- Elk model in Normalisatie noemt zelf zijn SEC-dossiers (`dossiers`) en of het rapportpakketten
  gebruikt (`RAPPORTPAKKETTEN`). `banken` geeft de toelichting op de winst per aandeel zelf op.
- Elk model in Analyse noemt zelf of Prijs de koers tegen de boekwaarde of de kas afzet
  (`PRIJS_OP_BOEKWAARDE`).
- Verwant geval, ook hersteld: de lijst met vervallen uitkomsten per model stond in de publieke
  ingang van Analyse. Elk model noemt ze nu zelf (`UITKOMSTEN`).

### Bewijs

Startversie `23f9d4b` en deze versie draaiden op klonen van dezelfde databasekopie, met de gedeelde
broncache alleen-lezen. De kopie is een `pg_dump` van de database van `main`, aangevuld met
Travelers, ABN AMRO, NN en Tryg uit `loop-65`. Hun prijsbronnen zijn eenmaal opgehaald.

| Proef | Uitkomst |
|---|---|
| `check.sh` | 279 tests geslaagd, frontend-types in orde |
| `architectuur.sh` | geen schendingen |
| `opslagcontrole.sh` | groen, 35 van 35 leveringen |
| `vergelijk.sh 23f9d4b` | alles gelijk, 140 van 140 onderdelen, exitstatus 0 |
| Databasekopie openen | geen bronvraag, dezelfde actuele levering per onderneming |
| `opruimen.beoordeel` | voor 17 leveringen gelijk, over alles en per onderneming |
| Gekozen levering zonder jaarcijfers (Alphabet, reeks op de kopie aangepast) | gelijk; levering 67 blijft als ‘laatste levering met jaarcijfers’ |
| `werk_bij`, actuele levering onleesbaar, oudere leesbaar (Alphabet) | actuele blijft; reeks en uitkomst ongewijzigd |
| `werk_bij`, actuele levering onleesbaar, nieuwere leesbaar (Alphabet) | nieuwere wordt actueel |
| Prijs van 13 noteringen | volledige uitkomst gelijk |
| Voorlopige sleutel naast een LEI, strijdige sleutels en een keten (nagebouwde cache) | gelijk |
| Overgang van CIK naar LEI, zes stappen | gelijk, en zoals de README beschrijft |

- De onleesbare levering is nagebootst met een leesfout in Opslag. Publicatiekeuze en analyseversie
  stonden in die proef allebei één hoger.
- De lijst `loop-65` bevat vijf banken (ING, ABN AMRO, Nordea, Santander, Bank of America) en vijf
  verzekeraars (NN, Sampo, Tryg, Travelers, Progressive).
- Prijs rekent bij Bank of America met de boekwaarde (koers / boekwaarde 1,158). Netflix (3,64%) en
  Shell (6,17%) houden hun kasrendement en hun uitkering.
- De eerste ronde ving twee fouten in dit herstel: `banken` noemde `RAPPORTPAKKETTEN` niet en A4 keurde
  een datumbewerking af. Na herstel zijn deze controles opnieuw gedraaid.

### Grenzen

- Geen van de drie verzekeraars in de prijsproef (Travelers, NN, Tryg) geeft een berekende
  koers / boekwaarde: het bewijs voor één soort aandelen of de jaarcijfers ontbreken. Hun redenen en
  overige velden zijn wel gelijk.
- `scripts/proef_overgang.py` werkt op de startversie al niet: het nagebootste antwoord mist `headers`,
  dat `web.py` leest. De proef draaide met een tijdelijke kopie die dat veld toevoegt. Het script zelf
  is niet gewijzigd.
- `zet_klaar` leest `jaren` uit de analyse-uitkomst, niet uit de reeks. Die testomgevingscode valt
  buiten dit rapport en is niet gewijzigd.

<!-- promptmanager-loop-run-trace run=740 -->
### Runspoor AIMM #145

Dit runspoor vat het opgeslagen bewijs van AIMM #145 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #145
- Keten: `Bugfix`
- Branch: `delivery/run-740-regels-bij-hun-eigenaar` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `42d8cdafe82d`, spec `2c527b9dd75b`

#### Release

- Releasecommit: `83bbbc491c38`
- Mergecommit: `50fa3b62f5c0`
- Gedeployde commit: `50fa3b62f5c0`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `42d8cdafe82d`, spec `2c527b9dd75b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `42d8cdafe82d`, spec `2c527b9dd75b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `42d8cdafe82d`, spec `2c527b9dd75b`
- Eerdere controlerondes: 0

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `42d8cdafe82d`, spec `2c527b9dd75b`, bevindingen: 2
  - middel: De opslagcontrole maakt Broncache zonder 'voorlopig' en stopt daardoor bij een voorlopige en bevestigde sleutel voor hetzelfde ISIN met een TypeError, terwijl de startversie het register gewoon beoordeelt en de huidige echte cache met één sleutel per ISIN deze regressie niet blootlegt.
  - laag: Bij iedere gewone melding zoekt Normalisatie tweemaal de nieuwste levering en verwerkt zij alle ophaaltijden opnieuw, terwijl 'laatst\_opgehaald' alleen nodig is wanneer een vastgelegde opvraagfout tegen een begintijd moet worden afgewogen.
  - Tegelijk met de controles (item #12810): controles green in 61 s, review in 66 s

#### Acceptatieproeven

- Versie `83bbbc491c38`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-23 23:41:07: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
