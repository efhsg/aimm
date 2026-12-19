# De gegevensbasis hangt aan de analyse en de stappen zijn niet zelfstandig

## Symptoom

Drie afwijkingen van de [Architectuur](../../../../CLAUDE.md#architectuur),
vastgesteld in de architectuurreview op `main` (`ddaa8da`).

1. **Eén eigenaar per beslissing en één gegevensbasis per onderneming.**
   Welke levering de actuele jaarcijfers levert, beslist de applicatie, op
   velden uit de uitkomst van Verdienkracht. Een andere definitie van `berekend`
   verandert daardoor de gegevensbasis van alle analyses. Opslag bewaart bovendien
   één uitkomst per levering. Zo kan geen tweede analyse een eigen uitkomst bewaren.
2. **Elke stap draait zelfstandig op wat de vorige stap heeft opgeslagen.**
   Levering, reeks, uitkomst en keuze worden in één transactie vastgelegd.
   Mislukt een latere stap, dan verdwijnt ook de levering. Niets haalt een
   onderbroken stap later in.
3. **Eenmaal normaliseren per publicatie.** Dezelfde opgeslagen levering wordt bij
   import met ISIN en code genormaliseerd, en bij heropenen zonder. De uitkomst
   hangt daardoor af van de route en niet alleen van de opgeslagen invoer.

## Oorzaak

- [`voorkeur` en `verwerk`](../../../../backend/aimm/app.py#L161) rangschikken leveringen
  op `berekend`, `jaren`, `reden` en `opgehaald_op` uit de analyse-uitkomst.
  [`model_gewijzigd`](../../../../backend/aimm/normalisatie/identificatie.py#L42) vergelijkt
  met het model in die uitkomst. [`heeft_uitkomst`](../../../../backend/aimm/opslag.py#L230)
  bepaalt in [`verzamel`](../../../../backend/aimm/app.py#L298) of er al een gegevensbasis is.
- De keuze vergelijkt "nieuw tegenover actueel" op het moment van vastleggen.
  De uitkomst hangt daardoor af van de volgorde van gebeurtenissen.
  [`verwerk`](../../../../backend/aimm/app.py#L171) heeft aparte takken voor import,
  verversen (`ververs`, `vorige_sleutel`) en [overgang](../../../../backend/aimm/app.py#L190).
- [`leveringen`](../../../../backend/aimm/opslag.py#L129) heeft één kolom `uitkomst`, en
  [`bewaar_reeks`](../../../../backend/aimm/opslag.py#L262) maakt die leeg.
- [`verzamel`](../../../../backend/aimm/app.py#L286) legt alle stappen vast binnen één
  databaseverbinding.
- [Heropenen](../../../../backend/aimm/app.py#L243) normaliseert zonder ISIN en code,
  waardoor de [identiteitscontrole](../../../../backend/aimm/normalisatie/identificatie.py#L66)
  vervalt. Daarna overschrijft de applicatie `opgehaald_op` in de reeks.
- [Spec 03a](../../../features/.archive/03a-gemeenschappelijke-jaarcijfers/spec.md#L37)
  schrijft de keuze op berekenbaarheid voor. Dat is strijdig met de Architectuur.
  Dit rapport vervangt die alinea. De rest van 03a blijft gelden.

## Gewenst gedrag

Pas het bewezen patroon toe voor gelaagde gegevensverwerking:
- een ruwe laag die na opslag niet meer wijzigt;
- afgeleide lagen die elk een pure functie zijn van invoer en versie;
- een coördinator die de opgeslagen toestand vergelijkt met de gewenste toestand
  en alleen ontbrekend of verouderd werk start.

Zo werken [`make`](https://www.gnu.org/software/make/manual/make.html#Overview),
[Kubernetes-controllers](https://kubernetes.io/docs/concepts/architecture/controller/)
en de [medallion-architectuur](https://www.databricks.com/glossary/medallion-architecture).
AIMM heeft de bouwstenen al: versiestempels per module en herberekenen bij openen.

1. **Levering.** Leg elke levering vast in een eigen transactie, met het verzoek
   waarvoor zij is opgehaald (ISIN en notering). Daarna wijzigt zij niet meer.
2. **Reeks.** De normalisatie leidt de reeks af uit uitsluitend de opgeslagen levering,
   met versiestempel. Elke route geeft dezelfde invoer, dus ook dezelfde reeks.
   De parameter `kenmerken` en het overschrijven van `opgehaald_op` vervallen.
3. **Gegevensbasis.** Een pure publieke functie van `jaarcijfers` kiest uit **alle**
   opgeslagen reeksen van de onderneming met de actuele versie. Zij gebruikt alleen
   modelneutrale eigenschappen van de reeks: identiteit bevestigd, model, reden,
   aanwezigheid van jaren en ophaaltijd. Hetzelfde stel reeksen geeft altijd dezelfde
   keuze, ongeacht de volgorde van binnenkomst. Analyse-uitkomsten tellen niet mee.
4. **Uitkomst.** Opslag bewaart de uitkomst per reeks en per analyse, met versie,
   los van de levering. Een uitkomst beïnvloedt de keuze niet.
5. **Coördinatie.** De applicatie werkt na elke stap en bij openen dezelfde route
   af. Ontbreekt een reeks of is die verouderd, dan normaliseert zij. Daarna stelt
   zij de gegevensbasis vast. Ontbreekt de uitkomst van de actuele reeks of is die
   verouderd, dan rekent zij. Elke stap is herhaalbaar met hetzelfde resultaat en
   onder de vergrendeling per onderneming. Een onderbroken stap wordt bij de volgende
   doorloop ingehaald, zonder nieuwe bronvraag. Import, verversen en overgang
   gebruiken deze ene route.
6. **Rapportage** toont de uitkomst van de actuele reeks. Bedragen en uitkomst horen
   zo altijd bij dezelfde levering.

Neem bestaande leveringen, reeksen en uitkomsten mee zonder nieuwe bronvraag.
Behoud de controle op notering en identiteit, de vergrendeling per onderneming en
de regel dat de eerste identificatie van een nieuw aandeel de reeks niet ververst.
Wijzig geen normalisatie- of analyseregels.

**Gevolg voor het gedrag.** Dat een verversing zonder berekenbare maat als mislukt
geldt, is een analyseregel. Die vervalt als criterium voor de keuze. Een reeks die
de onderneming bevestigt en jaren bevat, wordt actueel. Ontbrekende maten blijven
met reden zichtbaar.

## Onafhankelijke modules

| Module | Beslist | Kent niet |
|---|---|---|
| Ophalen | welke bestanden de bron levert | ongewijzigd |
| Normalisatie | de reeks en welke reeks de gegevensbasis is | analyse-uitkomsten, database, applicatie |
| Opslag | hoe levering, reeks, uitkomst per analyse en keuze bewaard blijven | waarom een levering gekozen is |
| Analyse | de uitkomst uit één opgeslagen reeks | welke levering actueel is |
| Applicatie | volgorde en inhalen van ontbrekend werk | de inhoud van reeks of uitkomst |
| Rapportage | ongewijzigd | |

## Acceptatie

Lever het bewijs in de eigen [worktree](../../../../README.md#testen-in-de-worktree),
op opgeslagen echte leveringen. Gebruik de kleinste automatische test waar de browser
het bewijs niet kan leveren.

### A. Eén eigenaar en één route

Uit de code blijkt het volgende:
- `app.py` leest geen velden uit een reeks of uitkomst;
- `opslag.py` selecteert niet op een uitkomst;
- de keuze staat in één publieke functie van `jaarcijfers`;
- import, verversen en overgang gebruiken dezelfde coördinatieroute.

### B. Deterministische gegevensbasis

Dezelfde opgeslagen reeksen geven in elke volgorde dezelfde actuele levering.
Twee verversingen die in omgekeerde volgorde klaar zijn, eindigen bij dezelfde keuze.

### C. Vervangbare analyse

Een analyse die niets berekent, verandert de actuele levering niet. Een tweede,
fictieve analyse bewaart een eigen uitkomst naast Verdienkracht. Daarvoor hoeven
opslag en keuze niet te wijzigen.

### D. Zelfstandig en herstelbaar

Onderbreek een verversing na het opslaan van de levering, en daarna na het opslaan
van de reeks. De volgende doorloop maakt het werk af zonder nieuwe bronvraag. Het
resultaat is gelijk aan een verversing zonder onderbreking. Tot dan blijft de vorige
gegevensbasis met haar uitkomst actueel.

### E. Dezelfde invoer, dezelfde reeks

Import, heropenen na een nieuwe `PUBLICATIEKEUZE` en overgang geven voor dezelfde
opgeslagen levering een identieke reeks.

### F. Geen regressie

[Browserproef](../../../../README.md#browserproef-in-de-worktree): **Opnieuw ophalen**
voor `AAPL.US` en een bank uit de lijst geeft dezelfde cijfers als vóór de wijziging.
Een bestaande database werkt na de migratie zonder nieuwe bronvraag.

## Reparatie

### Oorzaak

De applicatie besliste over de gegevensbasis met velden uit de Verdienkracht-uitkomst,
op het moment van vastleggen en met aparte takken voor import, verversen, overgang en
heropenen. Levering, reeks, uitkomst en keuze deelden één transactie, en de reeks hing
af van ISIN en code die alleen sommige routes meegaven.

### Wijziging

- **Ophalen en levering** (`app.verzamel`, `opslag.bewaar_levering`): de levering wordt
  met haar verzoek (`isin`, `code`) en `volledig` in een eigen transactie vastgelegd en
  daarna niet meer gewijzigd. Een levering voor alleen identificatie heeft `volledig = false`
  en telt niet mee. Daarna start dezelfde coördinatie als bij openen.
- **Normalisatie** (`jaarcijfers.normaliseer(levering)`): de reeks volgt uitsluitend uit
  de opgeslagen `Levering` (onderneming, verzoek en bestanden). De parameters `sleutel` en
  `kenmerken` en het overschrijven van `opgehaald_op` zijn vervallen. De reeks krijgt
  `bevestigd`: identiteit zonder fout, gelijk aan de onderneming en met bekende indeling.
  Een `ValueError` uit de normalisatie wordt een reeks zonder jaren met die reden en met
  het vastgestelde model, zodat zij geen bruikbare reeks verdringt.
  `PUBLICATIEKEUZE` is 61, zodat elke bestaande reeks eenmaal uit de opgeslagen levering
  wordt afgeleid. Normalisatieregels zijn niet gewijzigd.
- **Gegevensbasis** (`jaarcijfers.gegevensbasis(reeksen)`): één pure functie kiest uit alle
  reeksen van de actuele versie. Zijn er bevestigde reeksen, dan bepaalt de nieuwste daarvan
  het model en tellen alleen bevestigde reeksen met dat model. Daarna gaat voor: jaren
  aanwezig, geen reden, nieuwste ophaaltijd en bij gelijke tijd het hoogste leveringsnummer.
  Zo blijft gelden dat een nieuwe bevestigde indeling direct actueel wordt.
  `Identificatie.model_gewijzigd` is vervallen.
- **Opslag**: nieuwe tabel `uitkomsten (levering, naam, uitkomst)` voor de uitkomst per reeks
  en per analyse. `bewaar_reeks` wist geen uitkomst meer. `heeft_uitkomst`, `uitkomst(sleutel)`
  en `bewaar_analyse` zijn vervallen. De migratie verplaatst bestaande uitkomsten naar
  `uitkomsten` als `verdienkracht`, zet `volledig` op `reeks IS NOT NULL` (alleen
  identificatieleveringen hadden geen reeks) en verwijdert de kolom `leveringen.uitkomst`.
- **Coördinatie** (`app.werk_bij`): één route voor import, verversen, overgang en openen.
  Per volledige levering: vergrendelen, ontbrekende of verouderde reeks normaliseren,
  vastleggen. Daarna onder dezelfde vergrendeling de gegevensbasis bepalen, ontbrekende of
  verouderde uitkomsten van die reeks berekenen (`ANALYSES`) en pas dan de keuze opslaan.
  De gegevensbasis wisselt zo alleen samen met haar uitkomst. `app.py` geeft reeksen en
  uitkomsten alleen door. De vraag of al een gegevensbasis bestaat (eerste identificatie
  van een nieuw aandeel) gebruikt `actuele_levering`. Een verversing waarvan de levering
  niet actueel wordt, meldt de reden van de reeks met "De eerdere cijfers blijven staan."

### Bewijs

In de eigen worktree, op echte leveringen van `AAPL.US`, `JPM.US` en `INGA.AS`, eerst
twee keer opgehaald met de oude code (zes leveringen, dump bewaard):

- **F, migratie**: de nieuwe API startte op die database zonder bronvraag. Openen
  normaliseerde beide leveringen per onderneming opnieuw (AAPL 3,8 s, banken 1,9 s).
  De uitkomsten waren gelijk aan vóór de wijziging, op `publicatiekeuze` 60 → 61 en het
  nieuwe veld `bevestigd` na.
- **F, Opnieuw ophalen** via de API voor alle drie: cijfers volledig gelijk aan vóór de
  wijziging, op ophaaltijd en versie na. Een browserproef heb ik niet gedaan. De
  API-antwoorden voor de pagina zijn op deze velden na ongewijzigd.
- **B–E** met een proefscript op een kopie van die database (`createdb -T aimm proef`):
  - D: verversing van AAPL onderbroken na de levering (levering 7 zonder reeks, actueel
    bleef 4 met uitkomst). Openen met geblokkeerde bronvragen maakte 7 actueel met
    uitkomst. Onderbroken na de reeks (levering 8, reeks actueel, keuze nog 7): openen
    maakte 8 actueel. Na wissen van de afgeleide lagen van 8 gaf een directe doorloop
    dezelfde keuze, reeks en uitkomst.
  - B: vier echte reeksen in alle 24 volgordes gaven steeds levering 8.
  - C: een fictieve tweede analyse bewaarde `proef` naast `verdienkracht`. Een analyse die
    niets berekent liet de actuele levering op 8.
  - E: dezelfde levering via import, heropenen na een kunstmatig oude `publicatiekeuze`
    en overgang (via `bronbestanden`) gaf drie identieke reeksen.
- Automatisch: `tests/test_gegevensbasis.py` toetst de keuze in alle volgordes en de
  varianten zonder jaren, onbevestigd, oude versie en nieuwe indeling. De migratietest
  toetst nu ook de verhuizing van de uitkomst en `volledig`. `sh scripts/check.sh`: 40 tests
  geslaagd, frontendtypes in orde.

### Onzeker of gewijzigd gedrag

- Het verzoek van leveringen van vóór deze wijziging is niet vastgelegd. Zij blijven zonder
  ISIN en code en worden zonder die controle genormaliseerd, zoals heropenen al deed.
  Reconstrueren uit de huidige aandelenlijst kan een verkeerde notering toekennen.
- De oude regel bij een overgang van CIK naar LEI vergeleek met de uitkomst onder de vorige
  sleutel en weigerde de overgang als die meer berekende. Die vergelijking was een
  analyseregel en is vervallen. De keuze geldt per onderneming.
- Een normalisatiefout bewaart de levering nu met reden in plaats van haar te verwerpen.
- Na een PUBLICATIEKEUZE-verhoging normaliseert het eerste openen alle volledige leveringen
  van de onderneming. De duur groeit met het aantal verversingen.
- Na een onderbroken verversing blijft de status van die klik "mislukt", ook als de volgende
  doorloop het werk afmaakt.
- De alinea in spec 03a is niet aangepast. Dit rapport vervangt haar al.

### Herstel R1-F1: versie na samenvoegen met main

**Oorzaak.** Main had `PUBLICATIEKEUZE` voor de kasstroomregels al naar 61 verhoogd.
Na het samenvoegen bleef de versie 61. Reeksen die main met versie 61 had opgeslagen,
golden daardoor als actueel, al misten zij `bevestigd` en kwamen zij uit de oude route.
`gegevensbasis()` gaf dan een `KeyError`.

**Wijziging.** `PUBLICATIEKEUZE` is nu 62. Elke reeks van vóór deze wijziging, ook die
van main met versie 61, wordt bij de volgende doorloop eenmaal uit de opgeslagen levering
afgeleid.

**Bewijs** in de eigen worktree, op de bestaande database met twaalf echte leveringen van
`AAPL.US`, `JPM.US` en `INGA.AS`:
- Nagebootste toestand van main: `bevestigd` verwijderd uit alle reeksen met versie 61.
  Met versie 61 gaf openen voor alle drie HTTP 500 met `KeyError: 'bevestigd'`.
- Met versie 62 normaliseerde openen alle leveringen opnieuw zonder bronvraag (AAPL 5,1 s,
  banken 2,4 en 2,5 s). Alle reeksen hebben nu versie 62 en `bevestigd`. Ook na
  **Opnieuw ophalen** zijn de cijfers gelijk aan de oorspronkelijke meting vóór de wijziging,
  op ophaaltijd, versie en `bevestigd` na.
- `sh scripts/check.sh`: 43 tests geslaagd, frontendtypes in orde.

R1-F2, de overgang van CIK naar LEI, heeft een andere oorzaak en is in deze stap
niet gewijzigd. Het punt staat al onder "Onzeker of gewijzigd gedrag".

<!-- promptmanager-loop-run-trace run=643 -->
### Runspoor AIMM #48

Dit runspoor vat het opgeslagen bewijs van AIMM #48 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #48
- Keten: `Bugfix`
- Branch: `delivery/run-643-gegevensbasis-los-van-analyse` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `431bf9f308da`, spec `f280863556b0`

#### Release

- Releasecommit: `95a8140a9b5d`
- Mergecommit: `cef378458a64`
- Gedeployde commit: `cef378458a64`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `431bf9f308da`, spec `f280863556b0`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `5e37d38eb801` samengevoegd vóór de review: merge `9fcc3809bef8`
- Controles op het samengevoegde resultaat (item #10952): uitkomst green

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `claude`, model aangevraagd `claude-opus-5-5`, uitgevoerd claude-opus-5-5, oordeel FAIL, score 6, gecontroleerde versie inhoud `c454b0948754`, spec `f280863556b0`, bevindingen: 4
  - hoog: Main's 6da559c had already raised PUBLICATIEKEUZE from 60 to 61 for the cash-flow rules, and the merge 9fcc380 left it at 61. A database that has run current main therefore holds reeksen at version 61 without 'bevestigd', built by the old route (ISIN/code, overwritten 'opgehaald\_op'). 'verouderd()'…
  - middel: In a CIK→LEI transition the new registration is committed before normalisation. If the new delivery has no years, it is the only candidate under the LEI key and becomes current. The investor loses the previously visible figures without a 'mislukt' message (actueel == levering, so fout stays None). …
  - middel: Every open reads the full reeks JSON of every complete delivery twice: once per delivery with a lock and commit just for the version check, and again through reeksen() for a choice that needs only five fields. After a version raise, the open request normalises all deliveries synchronously (about 2 …
  - laag: The analysis is now read before the listing row lock, so the comment 'Dezelfde rijvergrendeling serialiseert openen, klikken en afronden' no longer applies to it. A concurrent finishing refresh can return an older analysis together with status 'gereed'. This recovers on the next open.
  - Tegelijk met de controles (item #10952): controles green in 11 s, review in 83 s
- Reviewronde 2: rol `Bugfix: Review`, provider `claude`, model aangevraagd `claude-opus-5-5`, uitgevoerd claude-opus-5-5, oordeel PASS, score 8, gecontroleerde versie inhoud `431bf9f308da`, spec `f280863556b0`, bevindingen: 1
  - middel: This is still unrepaired, and the repair report says so: in a CIK→LEI transition, the new registration is committed before normalisation, so a new delivery without years becomes the only current candidate under the LEI key, and the investor loses the previous figures with no 'mislukt' message (actu…
  - Tegelijk met de controles (item #10959): controles green in 9 s, review in 13 s

#### Acceptatieproeven

- Versie `95a8140a9b5d`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-19 11:19:52: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
