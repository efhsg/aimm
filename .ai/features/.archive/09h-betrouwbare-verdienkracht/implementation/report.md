# 09h — Betrouwbare jaarcijfers in Verdienkracht: bouwverslag

## Resultaat

**§1 Eén jaarreeks na verversen.** Bevestigt een opvraag dat een CIK en een LEI bij dezelfde
onderneming horen, dan volgen alle aandelen van de CIK de LEI. De leveringen onder de CIK blijven deel
van de gegevensbasis. Een nieuwe levering zonder bruikbare jaarcijfers verdringt de vorige reeks dus niet.

- **Eén regel voor strijdigheid.** Eén CIK hoort bij één LEI (`normalisatie.bevestigde_koppeling`). De
  regel geldt vóór het ophalen van jaarstukken en onder vergrendeling bij `deel`, `bewaar` en klaarzetten.
- **Bewijs uit de leveringen zelf.** De toets gebruikt het oorspronkelijke EODHD-, GLEIF- en FIRDS-bestand
  van elke opgeslagen levering, met het ISIN en de noteringscode van dat verzoek. Leveringen van vóór deze
  versie worden bij de eerste toets eenmalig beoordeeld (`leveringen.bevestigt`). De eerdere fout ontstond
  doordat alleen nieuw vastgelegde overgangen telden.
- **Alleen de CIK.** Levert een notering alleen de bevestigde CIK op, dan verwijst haar levering naar de
  bevestigende levering (`leveringen.bevestiging`). Normalisatie toetst die opnieuw aan haar eigen verzoek.

**§2 De publicatie bewijst de grondslag.** Elke publicatie krijgt een eigen grondslag uit de taxonomie van
al haar XBRL-feiten, los van het financiële model (`normalisatie/grondslag.py`). Een publicatie met
strijdig of ontbrekend bewijs levert geen feiten, ook niet als ze ouder is. Het scherm noemt haar, met de
reden. Een SEC-indiening telt mee in deze lijst zodra Companyfacts haar noemt, ook met alleen DEI-feiten.
Het bewijs per publicatie staat onder Verdienkracht. Een SEC-jaarverslag dat AIMM niet verwerkt
(alles behalve us-gaap 10-K) toont IFRS of US GAAP en welke uitkomsten ontbreken.

**§3 Bekend bedrag buiten de vergelijking.** De kasgrafiek volgt de valuta van de vergelijking. Een
uitgesloten groepswinst staat met bedrag, eigen valuta en reden bij de grafiek en in de tekst voor
schermlezers. Ontbrekend en nul blijven daarvan te onderscheiden.

**Ophalen.** Het ESEF-register wordt per opvraag eenmaal gelezen; de levering bewaart dat antwoord.

## Bewijs

PostgreSQL-proeven in de eigen testomgeving, met de gewone route `lever`/`verzamel`. Alleen de antwoorden
op webaanvragen zijn nagebootst, uit broncache `loop-65`. B heeft geen ISIN bij EODHD; GLEIF is leeg en
FIRDS geeft de LEI. C is Apple (CIK 320193).

| Proef | Uitkomst |
|---|---|
| Vóór de upgrade: B op de LEI en A op CIK 40987, gemaakt met de code van `496ab1f`. Daarna deze code, B met CIK 320193 en 999 | Beide stoppen na identificatie, zonder ESEF- of SEC-aanvraag: "De koppeling is strijdig met een eerdere bevestiging: CIK:320193, CIK:40987 bij LEI:…". A houdt SEC 2020–2024, B ESEF 2020–2025, C SEC 2017–2026, elk met de eigen ophaaltijd |
| Zelfde beginstand, B opnieuw met CIK 40987 | A en B dezelfde ESEF-reeks met nieuwe ophaaltijd |
| Zelfde beginstand, eerst A met alleen CIK 40987 (bevestigd via FIRDS) | Slaagt; A en B dezelfde ESEF-reeks |
| Nieuw bevestigde overgang, daarna 320193 en 999 | Stopt met dezelfde uitleg; A, B en C ongewijzigd. Herbevestiging van B en verversen van A slagen daarna |
| Nieuw aandeel D zonder verversen | CIK 320193 en 999 stoppen; CIK 40987 deelt de bestaande levering |
| `deel` en `bewaar` rechtstreeks met 320193 | Beide stoppen |
| B bevestigd, ESEF-verslagen onbereikbaar | A en B houden bron, marge en ophaaltijd, zowel vanaf SEC als vanaf ESEF; B noemt de reden |
| Aantal aanvragen bij verversen | ESEF-register 1, ESEF-verslagen 10 |
| Publicaties van Ahold met de indeling bank en verzekeraar | IFRS, bewezen door vijf ESEF-verslagen |
| Genuine Parts met een toegevoegd `ifrs-full`-feit in de 10-K over 2022 | Alleen die indiening is uitgesloten, met de reden; US GAAP en tien boekjaren blijven staan |
| Apple met alleen DEI-feiten voor de nieuwste 10-K `0000320193-26-000026` | De 10-K over 2026 staat op het scherm als "Niet in de vergelijking … grondslag open. De publicatie bevat geen XBRL-feiten van IFRS of US GAAP." US GAAP en 2016–2025 blijven staan. Met daarnaast een toegevoegd `ifrs-full`-feit in de 10-K over 2022 blijft ook die uitgesloten als strijdig. In beide gevallen is de analyse buiten de bewijslijst gelijk aan `b7a36be` |
| Apple met alleen DEI-feiten in alle indieningen | Geen jaarcijfers, grondslag open, met dezelfde reden |
| Ahold met een toegevoegd `us-gaap`-feit in het ESEF-verslag over 2023 | Alleen dat verslag is uitgesloten; 2023 komt uit de vergelijkende cijfers van het verslag over 2024 |
| Novartis (20-F `0001114448-26-000004`) en Shell-SEC (20-F `0001628280-26-017024`), opgeslagen leveringen | SEC, IFRS, "AIMM verwerkt IFRS-jaarcijfers uit een SEC 20-F nog niet", met de ontbrekende uitkomsten |
| Browser: kas 2025 in USD en groepswinst in EUR; 2021 en 2022 kas in EUR en winst in USD (fictief) | "groepswinst 95 miljoen EUR", "2021: 70 miljoen USD" en "2022: 0 miljoen USD", ook voor schermlezers |
| Browser: de reeks uit de spec | Schaal EUR; 2025 apart met 130 miljoen USD, groepswinst ontbreekt |
| 20 leveringen `loop-65`, code van `496ab1f` tegenover deze versie | Alle jaarbedragen en analyse-uitkomsten gelijk. Alleen de aanduiding van bron, verslag en grondslag verschilt. Tryg (leeg register): bron `EODHD (alleen identificatie)`, grondslag open |

`check.sh`: 67 tests geslaagd met PostgreSQL en TypeScript zonder fouten. `architectuur.sh`: geen
schendingen. `opslagcontrole.sh`: 20 van 20. `tests/test_overgang.py` bewaart de kern van de
eerste proeven: bewijs van vóór de upgrade, een strijdige CIK, alleen de CIK via FIRDS en een onbruikbare
levering.

## Klaargezet voor de acceptatietest

De testomgeving van deze worktree staat in de beginstand van §1.

| Aandeel | Proef |
|---|---|
| Overgangsproef A (PROEFA.US) en B (PROEFB.AS) | §1. Speel elke stap na met `sh scripts/proef_overgang.sh <stap>`; de stappen staan in de README onder "Een overgang naspelen". `begin` zet de proef terug |
| Apple (AAPL.US) | §1, controle dat een andere onderneming niet meebeweegt |
| Novartis (NVSEF.US) en Shell ADR (SHEL.US) | §2 |
| Fictieve reeks 09h (FICT.AS) | §3 |

Van SEC 2020–2024 naar ESEF 2020–2025 is 2025 het extra boekjaar. De marge gaat van 5,23 % naar 3,84 %,
omdat de proef de cijfers van twee echte ondernemingen combineert.

## Beperkingen

- **Indiening buiten Companyfacts.** Ontbreekt een SEC-indiening geheel in Companyfacts, dan staat zij niet in de
  bewijslijst.
- **Opnieuw ophalen** in het scherm bevraagt echte bronnen. Die kennen A en B niet.
- **Beschadigd bewijs.** Is een nog niet beoordeeld identificatiebestand onder een LEI onleesbaar, dan
  stopt elke opvraag die ophaalt, met het nummer van die levering. Een strijdige koppeling is dan niet uit
  te sluiten.
- **SEC-opvraag bij een LEI.** Een LEI met CIK en een leeg ESEF-register vraagt SEC op. Faalt die opvraag,
  dan mislukt het ophalen.
- **Overstap naar IFRS.** Het nieuwste jaarverslag met bewezen grondslag beslist. Stapt een onderneming over
  van een us-gaap 10-K naar een IFRS 20-F, dan verschijnen de oudere US GAAP-jaren niet meer.
- **Beheeropdracht voor de broncache.** Verversen van een notering met alleen een CIK waarvan de lijst al
  een LEI kent, stopt daar nog, zoals voorheen.

<!-- promptmanager-loop-run-trace run=681 -->
## Runspoor AIMM #86

Dit runspoor vat het opgeslagen bewijs van AIMM #86 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #86
- Keten: `Implementation`
- Branch: `delivery/run-681-09h-betrouwbare-verdienkracht` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `bdb1cd83724e`, spec `95bc44b15d81`

### Release

- Releasecommit: `b8ae78cd1d14`
- Mergecommit: `8311c7fd7bfb`
- Gedeployde commit: `8311c7fd7bfb`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bdb1cd83724e`, spec `95bc44b15d81`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bdb1cd83724e`, spec `95bc44b15d81`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `bdb1cd83724e`, spec `95bc44b15d81`
- Eerdere controlerondes: 2

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `8bc41ed1eba8`, spec `95bc44b15d81`, bevindingen: 7
  - kritiek: De reparatie van #60 controleert alleen nieuw vastgelegde overgangen, waardoor na de upgrade een bestaande LEI-registratie met opgeslagen bewijs voor CIK 40987 bij de eerste foutieve verversing met CIK 320193 alsnog alle Apple-registraties kan overnemen en hun eigen jaarcijfers kan vervangen.
  - hoog: Bij hergebruik van de bevestiging verdwijnen het oorspronkelijke ISIN en de noteringscode, waardoor mijn proef met ontbrekend EODHD-ISIN, bevestigde hoofdticker en een geldige FIRDS-koppeling eerst slaagde maar het tweede aandeel met alleen dezelfde CIK vervolgens ten onrechte niet kon verversen.
  - hoog: De ESEF-grondslag hangt af van de door het model geselecteerde resultaatposten, waardoor dezelfde door mij doorgerekende publicatie met ifrs-full:Revenue en ifrs-full:ProfitLossFromOperatingActivities bij een onderneming IFRS toont en bij banken en verzekeraars ten onrechte meldt dat XBRL-bewijs on…
  - hoog: Alleen de nieuwste SEC-indiening wordt op strijdige taxonomieën gecontroleerd terwijl de jaarreeks ook oudere indieningen verwerkt, zodat een oudere gemengde of herziene 10-K ongemerkt met haar US GAAP-posten kan meetellen in de historische vergelijking en het oordeel over de margeontwikkeling kan …
  - hoog: De nieuwe grafiektekst gebruikt voor uitgesloten groepswinst altijd de kasvaluta, hoewel normalisatie bij een latere winstherziening een afzonderlijke winstbron met een andere valuta bewaart, waardoor bijvoorbeeld een bekende EUR-winst als USD wordt gepresenteerd en de belegger de omvang van de win…
  - middel: Elke ESEF-levering vraagt hetzelfde register tweemaal op en overschrijft het eerste antwoord, waardoor een extra netwerkfout de verversing kan laten mislukken en de opgeslagen levering bij een tussentijdse registerwijziging de oorspronkelijke publicatiekeuze niet meer verklaart.
  - middel: De eigenaar kan de gevraagde overgang niet zelfstandig naspelen doordat B bij opnieuw ophalen altijd mislukt, de benodigde proefscripts buiten Git staan en de klaargezette ESEF-reeks geen extra boekjaar bevat.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `7c7908aacb58`, spec `95bc44b15d81`, bevindingen: 1
  - middel: De nieuwe publicatielijst doorzoekt uitsluitend ifrs-full en us-gaap, waardoor bij een onvolledige Companyfacts-levering met alleen DEI-feiten voor de nieuwste 10-K die indiening geheel verdwijnt uit Verdienkracht en de belegger geen verklaring krijgt voor het ontbrekende jaar, zoals gereproduceerd…
  - Tegelijk met de controles (item #11843): controles green in 32 s, review in 106 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `bdb1cd83724e`, spec `95bc44b15d81`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11850): controles green in 26 s, review in 51 s

### Acceptatieproeven

- Versie `b8ae78cd1d14`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 02:48:40: beschermde paden geaccepteerd: `scripts/architectuur/__pycache__/controle.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/__pycache__/app.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/__pycache__/opslag.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/analyse/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/analyse/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/analyse/__pycache__/ondernemingen.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/analyse/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/lezers/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/ondernemingen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/functie.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/kostensoort.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/ophalen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/onleesbaar/backend/aimm/ophalen/__pycache__/web.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/__pycache__/app.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/__pycache__/opslag.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/analyse/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/analyse/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/analyse/__pycache__/ondernemingen.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/analyse/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/lezers/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/ondernemingen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/functie.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/kostensoort.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/ophalen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schending/backend/aimm/ophalen/__pycache__/web.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/__pycache__/app.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/__pycache__/opslag.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/analyse/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/analyse/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/analyse/__pycache__/ondernemingen.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/analyse/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/__pycache__/banken.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/__pycache__/verzekeraars.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/lezers/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/ondernemingen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/functie.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/normalisatie/ondernemingen/strategieen/__pycache__/kostensoort.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/ophalen/__pycache__/__init__.cpython-313.pyc`, `scripts/architectuur/voorbeelden/schoon/backend/aimm/ophalen/__pycache__/web.cpython-313.pyc`
- 2026-12-22 03:08:54: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
