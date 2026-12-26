# Bouwverslag 17 · Beslissing

## Wat de belegger nu kan

Naast Verdienkracht en Prijs staat per notering het tabblad **Beslissing**. De belegger legt een keuze, een reden en een of twee jaarcijfers
met een eigen grens vast, met of zonder een bewaarde berekening. AIMM vergelijkt elk later boekjaar met die grens.
**Mijn aandelen** toont dezelfde stand, bijvoorbeeld “Buiten je grens · bekijk je reden opnieuw”. Een nieuw besluit vervangt het vorige; dat blijft leesbaar met zijn laatste stand.

## Proefopzet

Invoer: de leveringen van UNH, WMT, BAC, NN en AD.AS uit de gedeelde broncache, alleen-lezen, in de eigen testomgeving van de worktree.

- **Bronproef.** De jaarcijfers uit elke levering zijn naast de tabel in de spec gelegd. Alle waarden daarin komen overeen.
- **Volgend jaarverslag.** De genormaliseerde jaarreeks is eerst beperkt tot het vertrekjaar, geanalyseerd en als uitkomst bewaard. Daarna is via de
  functie achter de route een besluit vastgelegd en is dezelfde levering met meer jaren opnieuw verwerkt via `werk_bij`, de route die ook na echt ophalen loopt.
- **Herziening.** Eén jaarwaarde in de analyse-uitkomst is vervangen. De 9% van BAC over 2023 en de 8,7051% van UNH over 2023 zijn verzonnen.
  De 65,57% van BAC over 2024 is berekend met de eerdere inkomsten van 101.887 miljoen.
- **Scherm.** In een echte browser op 1280 en 390 pixels breed. De twee berekeningen bij AD.AS en de tweede notering (ADRNY.US) zijn als testgegevens in de proefdatabase gezet.

## Uitkomsten

| Proef | Stand | Verloop |
|---|---|---|
| UNH vanaf 2023, marge minstens 8,3% | Buiten, 2 jaar op rij | 2023 8,71% · 2024 8,07% · 2025 4,24% |
| UNH, vertrekjaar herzien | Buiten, 2 op rij | 2023 toen 8,707%, nu 8,705% |
| UNH, 2024 ontbreekt | Buiten, 1 op rij | 2024 open, eerder 8,07% |
| UNH, cijfers lopen niet verder dan 2024 | Laatste bekende stand t/m 2025, zo gemeld | Ongewijzigd |
| UNH, reeks begint pas in 2025 | Buiten, 2 op rij | 2023 en 2024 blijven staan |
| WMT vanaf 2022, marge minstens 3,9% | Binnen | 2023 3,34% buiten · 2024 4,17% · 2025 4,31% · 2026 4,18% |
| WMT na 2023 verkopen, hoogstens 3,9% | Buiten in 2024 bij 4,17% | Het eerdere besluit blijft op de stand van 2023 |
| BAC vanaf 2022, 2023 fictief 9% en 64,07% | Buiten | Rendement en kostenratio beide buiten |
| BAC, rendement 2023 herzien naar open | Buiten, door de kostenratio | Rendement: “Open”, eerder 9,00%, telt niet mee |
| BAC, 2024 met 65,57% | Buiten, 2 op rij | Kostenratio 64,07% · 65,57% |
| BAC, 2024 herzien naar 63,12% | Open vóór binnen | Kostenratio binnen, eerder 65,57% |
| BAC, 2025 | Binnen | Rendement 12,62% · kostenratio 61,65% |
| NN vanaf 2023, verzekeringsmarge minstens 10% | Binnen | 2023 9,22% · 2024 11,74% · 2025 11,89% |

AD.AS op het scherm: bij marge minstens 3,5% vallen 2023 en 2024 vooraf buiten de grens. Na vastleggen staat er “Nog geen nieuw jaarverslag” met
vertrekjaar 2025. Bij het tweede besluit voldoet de omzetgroei van 2023 (2,01%) en toont de marge van 2025 als 3,835%, buiten de grens van 3,84%.
De gekoppelde rekenproef gaat open met prijsgrenzen, zone en positielimiet, en blijft gekoppeld nadat een andere berekening is bewaard.

| Randgeval | Uitkomst |
|---|---|
| Jaarcijfers veranderd tussen bekijken en vastleggen, of een besluit twee keer verzonden | Geweigerd met de reden, niets extra bewaard |
| Lege reden, geen grens, twee keer hetzelfde cijfer, berekening van een andere notering | Geweigerd |
| AD.AS verwijderd en herplaatst | Beide besluiten terug, met de melding dat dit de laatste bekende stand is; na openen van Verdienkracht weer actueel |
| Tweede notering van dezelfde onderneming | Begint leeg en houdt een eigen besluit |
| Beslissing openen zonder jaarcijfers | Geen bronvraag; verwijzing naar Verdienkracht |
| Telefoon, 390 pixels | Geen horizontale overloop; elke stand staat in tekst |

In de 36 leveringen van de standaardlijst en het register rust elke berekende omzetgroei op aansluitende boekjaren.

## Herstel na review

De eerste drie fouten kwamen uit dezelfde soort aanname: een nummer of een buurrij staat voor de context van een gegeven. De context is nu het gegeven zelf.

| Bevinding | Aanname en waar zij besliste | Nu | Proef |
|---|---|---|---|
| R1-F1 | Opeenvolgende jaarnummers sluiten aan. Besliste in de jaargroei van `kerncijfers.py`, dus op Beslissing en in de omzetgroei op Verdienkracht | De data van beide omzetperioden beslissen. Begint het nieuwe boekjaar niet op de dag na het vorige, dan blijft de groei open met de reden; 52 en 53 weken blijven geldig | AD.AS met 2024 van 1 oktober 2023 t/m 30 september 2024: “Open”, 90 dagen ertussen. Ongewijzigd: 3,35%, binnen |
| R1-F2 | Een aandeelnummer staat voor een notering. Besliste in de lijst en in `/api/v1/beslissingen` | De server noemt per aandeel ISIN en code; de lijst toont een stand alleen als beide kloppen. Oude standen vervallen bij laden en na een fout. Wijkt de lijst af van de server, dan leest zij zich opnieuw | Verouderde ticker AHOG.XETRA: geen stand bij de oude ticker, daarna AD.AS met zijn eigen besluit. Bij een fout geen standen, wel de melding |
| R1-F3 | Alle bedragen onder een cijfer hebben de valuta van het nieuwste jaar. Besliste in `toetscijfer.py`, voor elk model | Elk bedrag draagt de valuta van zijn eigen bronpost | 2024 in USD en 2025 in EUR: 89.356 miljoen USD naast 92.352 miljoen EUR, groei open |
| R1-F4 | Alleen een andere waarde is een herziening, en voorbehouden horen bij het punt van toen. Besliste in `beslissing.py` en op het scherm | Ook een ander voorbehoud of een andere grondslag telt. “Bij je besluit beperkt” en “Nu beperkt” staan apart | AD.AS 2025 van gerapporteerd naar afgeleid, bij 3,60%: het scherm toont “Nu beperkt 2025” naast 3,84% van toen. Gelijke waarde: zie de tweede ronde |

De perioden, valuta en vaststelling in deze proeven zijn aangepast in een kopie van de echte AD.AS-cijfers. De verouderde lijst en de laadfout zijn in de browser nagebootst.
De bronproeven hierboven zijn op deze versie herhaald voor UNH, WMT, BAC, NN en de omzetgroei van AD.AS, met dezelfde uitkomsten;
bij UNH zonder de proeven met een ontbrekend jaar, achterlopende cijfers en een verschoven venster.
Geen van de 36 leveringen krijgt door de aansluitingseis een open groeijaar. De analyseversie is verhoogd, zodat opgeslagen uitkomsten de eis ook krijgen.

De bestaande backendtests met de vijf nieuwe zijn geslaagd (430), net als de architectuurcontrole en de TypeScript-controle.

### Tweede ronde

- **R2-F1.** Aanname: een klein verschil in data hoort bij een boekjaar van 52 of 53 weken. Zij besliste alleen in `sluit_niet_aan`. Aansluiten en jaarlengte zijn
  twee vragen: ook een wekenjaar begint op de dag na het vorige. De tolerantie is vervallen; een ontbrekende datum laat de groei ook open.
  Een verschil in lengte blijft een voorbehoud.
- **R2-F2.** Aanname: over het oudste zichtbare jaar zeggen nieuwe cijfers niets als de waarde gelijk is. Zij besliste in `_verwerk`, voor elk model, en bij omzetgroei zelfs
  bij een andere waarde. Een toetscijfer scheidt nu wat het jaar zelf begrenst van wat alleen naast het vorige jaar is vast te stellen (`overgang`).
  Valt de voorganger weg, dan blijft alleen dat tweede staan. Al het andere volgt de cijfers van nu.

| Proef met AD.AS | Uitkomst |
|---|---|
| 2024 eindigt 29 december 2024, 2025 begint 30 december (de echte data) | 3,35%, binnen |
| 2024 eindigt 31 december: 2 dagen overlap | Open met de reden |
| 2024 eindigt 28 december: 1 dag ertussen | Open met de reden |
| 2024 eindigt 30 september: 90 dagen ertussen | Open met de reden |
| Latere reeks met alleen 2025, niets gewijzigd | Marge, rendement en omzetgroei blijven staan, geen herziening |
| Zelfde reeks, bedrijfsresultaat 2025 afgeleid, marge gelijk | Scherm: “Onderbouwing herzien” en “Nu beperkt 2025. Het bedrijfsresultaat is afgeleid volgens AIMM.” |
| Zelfde reeks, nieuw voorbehoud bij de omzet van 2025 | Groei blijft 3,35%, voorbehoud onder “Nu beperkt” |
| Zelfde reeks, omzet van 2025 herzien | Groei van toen blijft 3,35%, die van nu is open |

Alle 162 jaarovergangen met omzet in de 36 leveringen sluiten op de dag aan. De strengere eis laat dus geen bestaande groei vervallen.
De bronproeven van UNH, ook met het verschoven venster, WMT, BAC en NN gaven dezelfde uitkomsten.

### Waarschuwing vóór het vastleggen

Drie aannames in `frontend/app/beslissing/gegevens.ts` lieten een wijziging wegvallen:

- Een geslaagde hertoets betekent dat er niets meer te melden is. De automatische hertoets wiste zo de reden van een weigering.
- Er is hoogstens één wijziging tegelijk (R4-F1). De server noemt bij een weigering alleen de eerste reden, en die onderdrukte de gewijzigde jaarcijfers.
  Een nieuw besluit uit een ander venster bleef zonder klik op vastleggen zelfs helemaal ongemeld.
- Een weigering komt binnen vóór het opnieuw laden (R5-F1). De afhandeling begon daarom met een lege lijst en wiste wat het laden al had vastgesteld.

Nu vergelijkt het scherm bij elk opnieuw laden zelf met wat er eerst stond: het actieve besluit en de versie van de jaarcijfers. Elke wijziging heeft een eigen regel
en verdringt de andere niet. Een weigering voegt alleen haar eigen regel toe, dus de volgorde van de antwoorden doet er niet toe. Alleen een geslaagd besluit of **Wissen** haalt de regels weg. De controle bij bewaren op de server is niet gewijzigd.

Browserproef met UNH, marge minstens 4,3%. Tussen bekijken en vastleggen veranderde de proefdatabase zoals een tweede venster dat doet. De marge over 2025 wisselde
tussen de echte 4,24% (buiten) en 4,47% (binnen).

| Gewijzigd | Na de eerste klik en de hertoets | Bewust opnieuw vastleggen |
|---|---|---|
| Cijfers en besluit | Geweigerd (409). Beide wijzigingen en “Er is niets vastgelegd.” zichtbaar bij 4,47%; ook na aanpassen van de reden | Bewaard met 4,47% |
| Alleen cijfers | Geweigerd. Alleen de regel over de jaarcijfers | Bewaard met de getoonde waarde |
| Alleen besluit | Geweigerd. Alleen de regel over het nieuwe besluit | Bewaard |
| Beide, tijdens een bezoek aan Prijs; klik tijdens het laden, leesantwoord vóór de weigering | Geweigerd. Beide wijzigingen en “Er is niets vastgelegd.” zichtbaar bij 4,47% | Bewaard met 4,47% |
| Zelfde, weigering vóór het leesantwoord | Zelfde uitkomst | Bewaard met 4,47% |
| Beide, tijdens een bezoek aan Prijs | Zonder klik: beide regels bij terugkomst; weg na Wissen | Niet uitgevoerd |

De twee antwoordvolgordes zijn afgedwongen door de antwoorden in de browser te vertragen. Zij zijn op de huidige versie getoetst; de overige regels vóór het herstel van R5-F1.
Bij een tweede weigering blijven ook eerder vastgestelde wijzigingen staan tot bewaren of Wissen.

## Keuzes

- **Grens op de ongeronde waarde.** Het scherm toont zoveel decimalen als nodig is om te zien aan welke kant van de grens een waarde ligt.
- **Bevroren met herkomst.** Een besluit bewaart de bedragen en bronnen van toen, zodat het leesbaar blijft als de jaarcijfers veranderen.
- **Eén bijwerkpad.** De stand volgt `werk_bij`. Het tabblad en de lijst lezen alleen.
- **Pagina openen op Beslissing.** De pagina van een aandeel vroeg ontbrekende cijfers altijd meteen op. Op dit tabblad doet zij dat niet meer; het
  gebeurt zodra Verdienkracht of Prijs opengaat.
- **Vijf tests** (`backend/tests/test_beslissing.py`): grens en gelijkheid, de telling op rij, herziening met achterlopende cijfers,
  een nieuw voorbehoud bij het oudste jaar, en een gewijzigd boekjaareinde.

## Grenzen

- Is de omzet van het oudste zichtbare jaar herzien en ontbreekt het jaar ervoor, dan staat de groei van nu open. De oude groei rust dan op een vervallen bedrag.
- Een echt nieuw jaarverslag is nagespeeld, niet afgewacht.
- De aansluitingseis geldt voor de groei van jaar op jaar. Meerjaarsgroei en het verschil in kas op Verdienkracht toetsen haar niet; dat gedrag bestond al.
- Valt een jaar tijdelijk weg en komt het terug, dan blijven beide wisselingen bij dat jaar staan.
- Het besluit staat niet in het cijferpakket en niet in een gesprek.
- De roadmaptekst van stap 17 voldeed al aan de spec en is niet gewijzigd; de status staat nog op “gereviewd”.

<!-- promptmanager-loop-run-trace run=819 -->
## Runspoor AIMM #224

Dit runspoor vat het opgeslagen bewijs van AIMM #224 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #224
- Keten: `Implementation`
- Branch: `delivery/run-819-17-beslissing` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `1793ebdc272f`, spec `6f1b142a011b`

### Release

- Automatisch geaccepteerd op 2026-12-26 14:23:54 na een positieve acceptatieproef (item #14122) en het oordeel van de Supervisor (item #14123).
- Releasecommit: `354bdfc54c36`
- Mergecommit: `ca28db116f81`
- Gedeployde commit: `ca28db116f81`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1793ebdc272f`, spec `6f1b142a011b`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1793ebdc272f`, spec `6f1b142a011b`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `1793ebdc272f`, spec `6f1b142a011b`
- Eerdere controlerondes: 5

### Hoofdbranch

- Hoofdbranch `faec7b96e41d` samengevoegd vóór de review: merge `940bb7014389`
- Controles op het samengevoegde resultaat (item #14101): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e94a9e2633cc`, spec `6f1b142a011b`, bevindingen: 4
  - hoog: Bij een wijziging van boekjaareinde kan een kort overgangsboekjaar buiten de jaarreeks vallen en berekent de nieuwe toets toch groei tussen opeenvolgende jaarnummers, zoals bevestigd met de omzetbedragen van AD.AS en twee geldige jaarperioden van 1 oktober 2023 tot 30 september 2024 en 30 december …
  - hoog: De lijst koppelt standen uitsluitend aan het onveranderlijke aandeelnummer en behoudt oude standen tijdens laden en na een laadfout, waardoor na een beurswissel de keuze van de vorige notering bij de nieuwe kan staan en bij een wissel in een tweede browservenster zelfs een geslaagde standopvraag de…
  - middel: Bij een wisseling van rapportagevaluta blijft de groeitoets terecht open, maar ‘Bekijk bedragen’ gebruikt voor beide omzetposten de valuta van het nieuwste jaar, waardoor in een proef met USD in 2024 en EUR in 2025 het oude dollarbedrag als eurobedrag verschijnt en de belegger de breuk verkeerd kan…
  - middel: Wanneer een nieuwe publicatie het bedrijfsresultaat van het vertrekjaar herziet van rechtstreeks gerapporteerd naar afgeleid, toont het scherm de herziene waarde maar sluit het die uit van de lijst met beperkingen, waardoor de belegger bij het heroverwegen van zijn reden de gewijzigde vergelijkbaar…
  - Tegelijk met de controles (item #14072): controles green in 95 s, review in 126 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `58c3ad007d99`, spec `6f1b142a011b`, bevindingen: 2
  - hoog: De nieuwe tolerantie accepteert elk gat of elke overlap van minder dan zeven dagen, waardoor bij een overgang van kalenderjaar naar wekenjaar met de echte AD.AS-omzetten en een aangepast jaareinde op 31 december 2024 tegenover een start op 30 december 2024 ondanks twee dubbel getelde dagen zonder v…
  - middel: Wanneer het vertrekjaar door een verschoven of verkorte jaarreeks het oudste zichtbare jaar wordt, verwerpt '\_verwerk' bij gelijke waarde alle gewijzigde onderbouwing vóór de herzieningscontrole, waardoor in de proef met AD.AS 2025 de overgang naar een afgeleid bedrijfsresultaat onzichtbaar bleef e…
  - Tegelijk met de controles (item #14079): controles green in 114 s, review in 121 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `3eb6ac8f4a29`, spec `6f1b142a011b`, bevindingen: geen bevindingen
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `3f309bcf040c`, spec `6f1b142a011b`, bevindingen: 1
  - middel: Als in een tweede venster zowel de jaarcijfers zijn ververst als een ander besluit is vastgelegd, meldt de server eerst het besluitconflict en onderdrukt de nieuwe waarschuwing daarna de aangetoonde versiewijziging, waardoor de belegger bij opnieuw vastleggen ongemerkt een andere grondslag kan acce…
  - Tegelijk met de controles (item #14101): controles green in 89 s, review in 32 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `7371d916a0cc`, spec `6f1b142a011b`, bevindingen: 1
  - middel: Bij terugkeer van Prijs kan de belegger al vastleggen terwijl het scherm opnieuw laadt, en wanneer het leesantwoord vóór de weigering binnenkomt wist de 409-afhandeling beide vastgestelde wijzigingen, waardoor in de nagebootste UNH-proef na de hertoets alleen het besluitconflict zichtbaar bleef en …
  - Tegelijk met de controles (item #14108): controles green in 95 s, review in 44 s
- Reviewronde 6: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `1793ebdc272f`, spec `6f1b142a011b`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #14115): controles green in 89 s, review in 31 s

### Acceptatieproeven

- Versie `b1c0815f5565`: AFKEUREN
- Versie `354bdfc54c36`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
