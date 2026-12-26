# De dialoog wijst een juist bedrag af om wat ernaast staat

## Symptoom

In het gesprek *Groei van omzet tot winst* bij Shell PLC (SHELL.AS, vijf jaar, 2021–2025) staat bij drie
bedragen *niet te controleren*. Elk bedrag is gelijk aan het vastgelegde cijfer waar de specialist naar verwees.
De belegger leest twijfel over cijfers die vaststaan en kan op die plek het bewijs niet openen.

De drie beurten bevatten 23 cijferverwijzingen. Twintig zijn bevestigd, drie afgewezen, alle drie onterecht.
Dezelfde drie verwijzingen zijn elders in hetzelfde antwoord wel bevestigd. De afwijzing komt dus uit de zin, niet uit het cijfer.

Stand: `main` op 26 december 2026. De beslissing staat alleen in
[uitspraak.ts](../../../../frontend/app/dialoog/uitspraak.ts), ongewijzigd sinds `41cdf51`.

## Reproductie

De opgeslagen antwoorden zijn nagespeeld met de onveranderde regels: het antwoord gelezen zoals `leesAntwoord`
dat doet en per vindplaats `afwijkendeWeergave` aangeroepen met de `verwijzingen` van de beurt. Dat gaf precies
de drie afwijzingen van het scherm, met dezelfde woorden. Er is geen beurt verstuurd.

| | Zin in het antwoord | De verwijzing wijst naar | Uitslag nu |
|---|---|---|---|
| R1 · beurt 1 | Komt de groepswinst in 2026 boven de `[20.630 miljoen USD](aimm:423f-24)` van 2021, dan is de daling sinds dat jaar volledig goedgemaakt. | Groepswinst 2021 · 20.630 miljoen USD | de verwijzing gaat over 2021, hier staat een ander jaar of een andere periode |
| R2 · beurt 1 | Tegelijk steeg de winst per aandeel van `[2,57 USD](aimm:423f-25)` naar `[3,00 USD](aimm:423f-9)`, dankzij het lagere aantal aandelen. | Winst per aandeel 2025 · 3,00 USD | de verwijzing gaat over Winst per aandeel, hier staat een ander begrip |
| R3 · beurt 2 | Het totale verschil bedraagt `[27.582 miljoen USD](aimm:423f-7)` − `[18.119 miljoen USD](aimm:423f-8)` = **9.463 miljoen USD**. | Groepswinst 2025 · 18.119 miljoen USD | AIMM legde 18.119 miljoen USD vast |

**Verwacht:** alle drie bevestigd, met het bewijs van dat cijfer te openen. In R2 is 2,57 USD al bevestigd, in R3 27.582 miljoen USD.

## Oorzaak

**R1 — het jaar vóór het getal wint altijd.** `weerlegd` geeft een getal wat er sinds het vorige getal staat.
Alleen als daar niets staat, telt wat volgt. Hier staat 2026 ervoor, dus *van 2021* direct na het bedrag telt niet mee.
Dit is een bewuste, voorzichtige regel. Het [bouwverslag van D4.3](../../../features/.archive/d4-3-cijferverwijzingen/implementation/report.md#open)
noemt hem onder *Soms te streng*: “een ander jaar vóór het getal dan erna”. De code doet wat is afgesproken; de uitkomst voor de belegger is onjuist.

**R2 — een begrip na het tweede getal verdringt het begrip van de zin.** *Winst per aandeel* is aan 2,57 USD gegeven.
Voor 3,00 USD blijft alleen *aantal aandelen* uit de bijzin over, en dat telt als zijn begrip. Wat bij het vorige getal
hoort, geldt pas als er niets volgt. Dit is dezelfde bewuste regel; dit gevolg staat niet bij de bekende kosten.

**R3 — het minteken van een aftrekking telt als teken van het bedrag.** `ontleed` zoekt een teken in de tekens vlak
vóór de verwijzing en staat daar één spatie toe. Wat vóór het teken staat, weegt niet mee. Dit is een fout:

- De [spec van D4.3](../../../features/.archive/d4-3-cijferverwijzingen/spec.md) staat toe dat een eigen berekening van de specialist verwijst naar de gebruikte invoer.
- De opmerking boven de regel zegt dat een min met een spatie een gedachtestreep is. De regel doet dat niet.
- `inBerekening` in hetzelfde bestand herkent ` − ` tussen bedragen wel als berekening, maar alleen voor het begrip en pas ná de controle van het teken.
- D4.3 bewees berekeningen met een deling (`2.264 / 2,50`). Alleen bij een aftrekking is het bewerkingsteken ook een teken van een getal.

**De gedeelde keuze.** AIMM leest geen zinnen; alleen volgorde beslist. Die grens koos de herziening na review 4 van D4.3
bewust, omdat elke taalregel een nieuw gat gaf. De voorrang is daarbij hard gemaakt: vóór gaat boven na, na boven het
vorige getal, en het teken kijkt niet verder dan één plek terug. Een herstel hoort die grens te houden: geen woordenlijst.

**De server doet niet mee.** [vraag.py](../../../../backend/aimm/duiding/vraag.py) beoordeelt geen cijferverwijzingen.
Zij leest een antwoord alleen om te toetsen of een citaat er woordelijk in staat. Die regel (`_TEKEN`) en de selectie in
[antwoord.tsx](../../../../frontend/app/dialoog/antwoord.tsx) lezen ` − ` vóór een getal ook als teken. Het gevolg is dat een
citaat dat bij 18.119 begint het minteken meeneemt. Dat is juist en hoeft niet te veranderen.

## Verwante gevallen

Nagespeeld met dezelfde cijfers van Shell. De links staan hier als tekst tussen haken.

| Oorzaak | Zin | Uitslag nu | Oordeel |
|---|---|---|---|
| R1 | Sinds 2021 daalde de groepswinst naar [18.119 miljoen USD] in 2025. | afgewezen: ander jaar | onterecht |
| R1 | Vergeleken met 2021 is de groepswinst van [18.119 miljoen USD] over 2025 lager. | afgewezen: ander jaar | onterecht |
| R2 | … van [2,57 USD] naar [3,00 USD], terwijl de groepswinst daalde. | 3,00 USD afgewezen: ander begrip | onterecht |
| R3 | [27.582 miljoen USD] - [18.119 miljoen USD], ook met – en met een eerste bedrag zonder link | tweede bedrag afgewezen | onterecht |
| R3 | [20.630 miljoen USD] − [3.591 miljoen USD], link naar Saldo van rente en dividend 2021 · -3.591 miljoen USD | bevestigd | onterecht bevestigd: de aftrekking levert het teken dat bij het bedrag ontbreekt |
| R3 | De groepswinst kwam – [18.119 miljoen USD] in 2025 – lager uit. | afgewezen | de gedachtestreep uit de opmerking; mag afgewezen blijven |

*Dankzij het lagere aantal aandelen steeg de winst per aandeel van [2,57 USD] naar [3,00 USD]* wijst beide bedragen af.
Dat zijn twee begrippen vóór één getal, een grens die D4.3 al noemt. Zij valt buiten dit herstel.

**Doorwerking.** De toevoeging gaat mee in de kopie van [D4.4](../../../features/.archive/d4-4-antwoord-meenemen/spec.md) en telt mee in
[D4.5](../../../features/.archive/d4-5-gesprek-overzien/spec.md) en [D4.6](../../../features/.archive/d4-6-twijfel-naast-het-getal/spec.md).
De bronproef van D4.6 beschrijft deze drie toevoegingen en vervalt op dat punt na herstel.

## Controle op herstel

- **Bevestigd na herstel.** R1, R2 en R3. Het Shell-gesprek toont 23 van 23 verwijzingen als gecontroleerd getal.
  De onterechte afwijzingen uit Verwante gevallen volgen hun oorzaak.
- **Afgewezen blijft** elke regel hieronder, met de cijfers van Shell. Vandaag zijn ze allemaal afgewezen.

  | Zin | Waarom |
  |---|---|
  | Komt de groepswinst in 2026 boven de [18.119 miljoen USD → 2025] van 2021, dan … | het jaar erna spreekt tegen |
  | In 2024 was de groepswinst [18.119 → 2025], in 2025 [16.521 → 2024]. Ook met *en in 2025*. | verwisselde jaren, beide |
  | In 2021 was de winst per aandeel [3,00 USD → 2025], hoger dan in 2025 verwacht. | het jaar ervoor spreekt tegen |
  | De winst per aandeel was [2,57 USD] tegenover [3,00 USD → winst per aandeel] dividend per aandeel. | begrip direct na het getal |
  | Dat is [17.837 → winst voor aandeelhouders] voor de groepswinst en [18.119 → groepswinst] voor de winst voor aandeelhouders. | verwisselde begrippen, beide |
  | De groepswinst veranderde in 2021–2025 met [12,2% → −12,2%]. | teken ontbreekt |
  | De groepswinst was in 2025 −[18.119 miljoen USD], ook met een spatie na de min. | positief bedrag als negatief getoond |

- **De vijf foute links van de proefdienst** ([README](../../../../README.md), AD.AS) blijven afgewezen en de twee goede bevestigd.
  Met de cijfers van Shell geven dezelfde zinnen vandaag die uitkomst. De vijfde, `aimm:inkoopprijs`, is geen
  cijferverwijzing; `antwoord.tsx` wijst haar af en deze regels raken haar niet.
- **Het spiegelbeeld van R3** hoort na herstel afgewezen te zijn: 3.591 staat er zonder zijn minteken.
- **Geen woordenlijst.** Het herstel gebruikt alleen plaats, leestekens of gegevens uit het pakket. Lukt R1 of R2 niet
  zonder een regel uit de tabel goed te keuren, dan blijft die afwijzing staan en meldt het verslag dat. R3 is hoe dan ook te herstellen.
- De citaatregels in `vraag.py` en `antwoord.tsx` blijven gelijk.
- Geen automatische test, tenzij de bouwer een ernstig risico ziet dat deze proef mist.

## Onzeker

- De proef gebruikte de begrippen uit de `verwijzingen` van de beurt. Het scherm voegt de vastgelegde gegevens van de
  basis toe. De uitkomst was gelijk aan het scherm, dus dat verschil speelde hier niet.
- Hoe vaak deze zinsvormen in andere gesprekken voorkomen, is niet gemeten. Alleen dit gesprek is nagespeeld.

## Reparatie

**Uitkomst.** R1, R2 en R3 zijn bevestigd; de drie Shell-beurten geven 23 van 23. Elke regel uit *Afgewezen blijft*, de foute links van
de proefdienst en het spiegelbeeld van R3 blijven of worden afgewezen. Er is geen woordenlijst bijgekomen.

**Wat is gewijzigd**, alles in [uitspraak.ts](../../../../frontend/app/dialoog/uitspraak.ts):

| Oorzaak | Regel nu |
|---|---|
| R1 | Spreekt het jaar vóór het getal tegen, dan telt ook het jaar dat er direct op volgt: hoogstens één woord ertussen, zonder komma. Kan dat jaar de aanloop van een volgend getal zijn, dan telt het niet. |
| R2 | Een begrip of jaar na het getal verdringt niet wat vóór de getallen staat als het in een bijzin staat (na komma, haakje of streep, met minstens twee woorden ertussen). Hetzelfde geldt als het pakket aantoont dat het bij iets anders hoort: het volgende cijfer gaat erover, of AIMM kent het alleen in een andere maat, zoals aandelen naast USD. |
| R3 | Een min met een spatie erna trekt af als er een bedrag vóór staat, eventueel met zijn jaar of een toelichting tussen haakjes. Anders is het een teken. Een jaartal is geen bedrag. |

[beurt.tsx](../../../../frontend/app/dialoog/beurt.tsx) geeft de cijfers zelf door in plaats van alleen hun namen, want de maat telt nu mee.
De citaatregels in `vraag.py` en `antwoord.tsx` zijn gelijk gebleven.

**Routes.** `controleer` in `beurt.tsx` is de enige aanroeper. De regels gelden voor begrip en jaar in elke zin, lijst en tabelcel.

**Bewijs.** Nagespeeld in de container van de frontend met `react-markdown`, de oude en de nieuwe versie naast elkaar:

| Proef | Uitkomst |
|---|---|
| Alle tien opgeslagen antwoorden met cijferverwijzingen (AD.AS, NKE.US, GPC.US, SHELL.AS) | 99 naar 102 van 106 bevestigd; alleen de drie van Shell veranderen |
| Alle zinnen uit dit rapport en verwante zinnen, met de cijfers van Shell | Alle met de verwachte uitslag |
| Elke link in die antwoorden vervangen door een ander jaar of begrip uit het pakket | 21 extra bevestigingen, alle in de drie zinnen van R1–R3. Geen daarvan noemt een ander begrip of jaar dan het cijfer. Niets wordt nieuw afgewezen. |
| Elk cijfer uit de pakketten met zijn eigen naam en jaar | Zelfde uitkomst als voorheen |

Ook hersteld bij dezelfde oorzaak: *naar 3,00 USD dankzij het lagere aantal aandelen* zonder komma; *de groepswinst daalde van … naar …,
de winst per aandeel steeg van … naar …*; en *van … in 2024 naar … in 2025* na een eerder jaar. *− USD 18.119 miljoen*, met de munt buiten
de link, werd als positief bedrag bevestigd en is nu afgewezen.

Er is geen automatische test bijgekomen. De proef is niet in de browser gedaan.

**Open**

- Een foute koppeling kan bevestigd worden als het eigen jaar er direct achter staat (*In 2021 lag de groepswinst met [18.119 → 2025]
  boven 2025*) of als het eigen begrip vooraan staat en een ander begrip in een bijzin volgt (*[3,00 → winst per aandeel], het betaalde
  dividend per aandeel*). Op plaats alleen zijn deze niet te onderscheiden van de juiste zinnen. Het bewijsblok noemt altijd het echte begrip en jaar.
- Vier juiste verwijzingen in andere gesprekken blijven afgewezen: *Daalt het aantal aandelen in 2026 verder onder ≈ 905,6 miljoen
  aandelen, dan …*. Bij drie noemt de zin het jaar van het cijfer niet; bij de vierde staat *van 2025* vóór het getal, naast 2026.
- Ook afgewezen, door een andere regel: *De winst steeg naar 3,00 USD per aandeel*, waar het getal het begrip in tweeën deelt.

### Herstel na review 1

Dit deel vervangt hierboven de regels, de tellingen en de open punten waar die afwijken.

**Beslissing.** Een zin als *Sinds 2021 daalde de groepswinst naar [18.119 miljoen USD] in 2025* blijft afgewezen, hoewel zij juist is: zij heeft
dezelfde vorm als het onjuiste *In 2021 lag de groepswinst met [18.119 miljoen USD] boven 2025*.

**Gedeelde aanname.** De eerste versie leidde uit plaats, komma's en aantal woorden af bij welk getal een jaar of begrip hoort. Dat is opnieuw
zinnen lezen, en elke vorm had een tegenvoorbeeld. `losVan` en `directNa` zijn vervallen. Nu mag alleen een feit uit het pakket de
volgorderegel van D4.3 opzijzetten; plaats kan dat hooguit verder beperken.

| Bevinding | Regel nu | Uitslag |
|---|---|---|
| R1-F1 | Alleen een jaar waarvoor AIMM dit begrip niet kent, zoals 2026, verliest zijn voorrang. Dan moet het eigen jaar direct naast het getal staan, en erna alleen bij het laatste getal van de zin. | Beide links afgewezen, ook met 2026 in plaats van 2024 |
| R1-F2 | Een begrip na het getal vervalt alleen als AIMM het uitsluitend in een andere maat kent, zoals aandelen of miljoenen naast 3,00 USD, en het niet direct naast het getal staat. | 3,00 USD afgewezen; R2 blijft bevestigd |
| R1-F3 | Een bedrag tussen haakjes vóór de min is een deel van de aftrekking. Alleen een toelichting achter een ander bedrag wordt overgeslagen. Een bedrag als toelichting bij een jaartal telt niet. | 3.591 afgewezen, 18.119 bevestigd, ook bij (a − b) − c |

**Bewijs.** Startversie en nieuwe versie naast elkaar, op dezelfde manier als hierboven:

| Proef | Uitkomst |
|---|---|
| Alle tien opgeslagen antwoorden met cijferverwijzingen | 99 naar 103 van 106 bevestigd; niets nieuw afgewezen. Shell 23 van 23. De vierde is *in 2026 verder onder het niveau van 2025 van ≈ 905,6 miljoen aandelen* (AD.AS). |
| 54 zinnen: R1–R3, alle regels uit *Afgewezen blijft*, de links van de proefdienst, de drie bevindingen, beide zinnen van de monitor en varianten | Alle met de verwachte uitslag |
| Links in die antwoorden vervangen door een ander jaar of begrip | 14 extra bevestigingen, alle in de zinnen van R2 en R3. Geen daarvan noemt een ander begrip of jaar dan het cijfer. |
| Elk cijfer uit de vier pakketten met zijn eigen naam en jaar | Geen verschil |

Typecontrole en architectuurcontrole slagen. Er is geen automatische test bijgekomen en geen browserproef gedaan.

**Open**

- Van de verwante gevallen blijven de twee zinnen bij R1 afgewezen (zie Beslissing). *Van … naar [18.119 miljoen USD], terwijl de
  netto-omzet steeg* blijft dat ook: beide begrippen staan in miljoenen USD, net als bij een verkeerd begrip in R1-F2.
- Drie verwijzingen in de opgeslagen antwoorden blijven afgewezen (AD.AS, NKE.US, GPC.US): *Daalt het aantal in 2026 verder onder
  [≈ 905,6 miljoen aandelen]*. De zin noemt het jaar van het cijfer niet, dus de lezer ziet niet dat het om 2025 gaat.
- *In 2026 komt de groepswinst met [18.119 miljoen USD → 2025] boven 2025* wordt bevestigd. Deze vorm is gelijk aan R1; het bewijsblok
  toont dat het bedrag van 2025 is.

### Herstel na review 2

Dit deel vervangt wat hierboven staat over onbekende jaren en over het jaar achter een bedrag in een aftrekking.

**Gedeelde aanname.** Beide fouten lazen ontbreken als bewijs. Een jaar of maat die niet in de meegegeven cijfers stond, gold als iets
wat AIMM niet kent. Het scherm krijgt bij een beurt alleen de cijfers die het antwoord aanwijst. De rest komt uit de vastgelegde basis, en die kan onleesbaar zijn.

| Bevinding | Regel nu | Uitslag |
|---|---|---|
| R2-F1 | Alleen de gelezen basis bewijst wat AIMM niet kent, voor het jaar (R1) en voor de maat (R2). Zonder basis geldt de volgorderegel van D4.3. Een jaar verliest zijn voorrang alleen als het ná het laatste vastgelegde jaar van dat begrip komt; een eerder jaar kan buiten de gekozen periode vallen. | *In 2021 …* afgewezen, met en zonder basis. Ook *In 2019 lag de groepswinst met [18.119 → 2025] boven 2025*. |
| R2-F2 | Een min trekt alleen af als het bedrag er direct vóór staat, eventueel tussen haakjes of met een toelichting tussen haakjes. Een los jaar ertussen telt niet meer. | 18.119 afgewezen, 20.630 bevestigd |

`beurt.tsx` geeft de basis nu apart mee, naast de namen van de begrippen.

**Bewijs.** Startversie en nieuwe versie naast elkaar. *Zonder basis* kreeg de controle alleen de cijfers die de tekst aanwijst.

| Proef | Met basis | Zonder basis |
|---|---|---|
| 106 verwijzingen in de opgeslagen antwoorden | 99 naar 103 bevestigd: R1, R2, R3 en de zin van AD.AS over het niveau van 2025 | 100 naar 101: alleen R3 |
| Nieuw afgewezen | 0 | 0 |
| 35 zinnen: R1–R3, alle regels uit *Afgewezen blijft*, beide reviewrondes en varianten | Alle met de verwachte uitslag | Alleen zinnen met een aftrekking wijken af van de startversie |

Typecontrole en architectuurcontrole slagen. De onleesbare basis is nagebootst in de proef, niet in de browser.

**Open**

- Is de basis niet te lezen, dan blijven R1 en R2 afgewezen, zoals in de startversie. AIMM kan dan niet aantonen welk jaar of welke maat het niet kent.
- *[20.630 miljoen USD] in 2021 − [18.119 miljoen USD] in 2025* wijst het tweede bedrag af, zoals in de startversie. Met *(2021)* tussen haakjes is het bevestigd.

<!-- promptmanager-loop-run-trace run=804 -->
### Runspoor AIMM #209

Dit runspoor vat het opgeslagen bewijs van AIMM #209 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #209
- Keten: `Bugfix`
- Branch: `delivery/run-804-juist-bedrag-afgewezen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `53da44f4e8a8`, spec `f3c372a56aba`

#### Release

- Releasecommit: `bfecb08efdd9`
- Mergecommit: `4635dea26150`
- Gedeployde commit: `4635dea26150`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `53da44f4e8a8`, spec `f3c372a56aba`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `53da44f4e8a8`, spec `f3c372a56aba`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `53da44f4e8a8`, spec `f3c372a56aba`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `3f41b1f29f4f` samengevoegd vóór de review: merge `633658d315ba`
- Controles op het samengevoegde resultaat (item #13804): uitkomst green
- Hoofdbranch `b02c644a8f0f` samengevoegd na de acceptatie: merge `bfecb08efdd9`
- Controles op het samengevoegde resultaat (item #13863): uitkomst green; deze controles gaven de geaccepteerde release vrij

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `57c8362c1ba1`, spec `f3c372a56aba`, bevindingen: 4
  - hoog: Bij ‘In 2024 was de groepswinst \[18.119 miljoen USD → 2025\] (2025, ter vergelijking: \[16.521 miljoen USD → 2024\])’ wees de startversie beide links af, maar door de komma kent directNa het vergelijkingsjaar aan het eerste bedrag toe en bevestigt AIMM de verkeerde jaarwinst.
  - hoog: Bij ‘De winst per aandeel bedroeg \[2,57 USD\] tegenover \[3,00 USD → winst per aandeel\] (het gewone dividend per aandeel)’ verwierp de startversie de tweede link, maar losVan negeert de expliciete toelichting wegens het haakje en twee tussenwoorden, waardoor de belegger een onbewezen dividend bevesti…
  - hoog: naBedrag verwijdert ook een volledige eerste operand tussen haakjes, waardoor ‘(20.630 miljoen USD) − \[3.591 miljoen USD → −3.591 miljoen USD\]’ het ontbrekende minteken alsnog bevestigd krijgt en dezelfde aftrekking met het positieve Shell-bedrag van 18.119 miljoen USD onterecht wordt afgewezen.
  - middel: Bij iedere verwijzing maakt controleer dezelfde lijst van basis- en beurtcijfers en bepaalt anderBegrip opnieuw de begripsnamen en zo nodig de maten, terwijl deze gegevens gedurende de controle van één antwoord gelijk blijven en eenmaal voorbereid kunnen worden.
  - Tegelijk met de controles (item #13804): controles green in 208 s, review in 73 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `48253c0ea031`, spec `f3c372a56aba`, bevindingen: 2
  - hoog: Als de basis onleesbaar is en het antwoord alleen naar de groepswinst van 2025 verwijst, behandelt AIMM 2021 als onbekend en bevestigt het de monitorzin ‘In 2021 lag de groepswinst met \[18.119 miljoen USD\] boven 2025’, terwijl de startversie en dezelfde controle met de volledige basis deze verkeerd…
  - hoog: Bij ‘Groepswinst: 2021 \[20.630 miljoen USD\] en 2025 − \[18.119 miljoen USD\]’ leest naBedrag ‘en 2025’ als toelichting bij het voorgaande bedrag en de min als aftrekking, waardoor AIMM anders dan de startversie beide links bevestigt terwijl de belegger voor 2025 een verlies leest.
  - Tegelijk met de controles (item #13819): controles green in 253 s, review in 67 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `53da44f4e8a8`, spec `f3c372a56aba`, bevindingen: 1
  - hoog: Bij de Shell-berekening '20.630 miljoen USD\n− \[3.591 miljoen USD\] = 17.039 miljoen USD' binnen één Markdown-alinea verliest naBedrag de eerste operand door het regeleinde, waardoor AIMM de verwijzing naar −3.591 ten onrechte bevestigt en bij dezelfde schrijfwijze het positieve bedrag van 18.119 af…
  - Tegelijk met de controles (item #13827): controles green in 243 s, review in 63 s

#### Acceptatieproeven

- Versie `bd9b07b5c6e2`: geen gevraagde controles

#### Eigenaarsbesluiten

- 2026-12-26 04:05:55: release geaccepteerd via MCP

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
