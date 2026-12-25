# D4.2 — De vraag verrijken in Tiptap: bouwrapport

## Resultaat

Ik verrijk mijn vraag in één editor met een rol, een vaste vraag, mijn aanname, een cijfer en een citaat. **Wat stuur ik mee?**
toont de vraag precies zoals de specialist haar krijgt. Een cijfer houdt zijn eenheid, status, herleiding en voorbehoud. Een
citaat houdt zijn afzender. Wat niet meer klopt, houdt het versturen tegen; mijn concept blijft staan. De server leidt de
betekenis van elk cijfer af uit de vastgelegde cijfers en neemt haar niet over uit de browser.

## Waar elke beslissing staat

| Beslissing | Plaats |
|---|---|
| Tekst van een verwijzing in de modelinvoer, of zij mag en of een citaat historie is | `backend/aimm/duiding/vraag.py` |
| Hoe de specialist een aanname, citaat en cijfer moet lezen | `duiding/dialoog.md`, onder **Verwijzingen** |
| De vragen achter `/toets` en `/verklaar` | `duiding/opdrachten.md`, gekeurd bij de build |
| Welke cijfers te kiezen zijn | De kaart zelf, met `cijfer(…)` uit `frontend/app/cijferkenmerk.ts` |
| Op welke cijfers een cijfer rust | De kaart zelf, met `uit` in dezelfde `cijfer(…)` |
| Waarde, eenheid, status en herkomst van een cijfer | `frontend/app/dialoog/cijfers.tsx`, gelezen uit dezelfde weergave als het scherm |
| Uit welke vastgelegde cijfers het pakket komt | De applicatie, `rapporteer` in `backend/aimm/dialoog.py` |
| Waar Rapportage het pakket voor de server maakt | `frontend/pages/api/gesprekspakket.ts` |
| De keuzelijsten en **Vraag de tegenstem** | `frontend/app/dialoog/verrijking.tsx` |

- Er is geen tweede lijst met cijfers. Een kaart die een cijfer aanwijst, brengt het vanzelf in de keuzelijst.
- De voorvertoning rekent de vraag niet zelf uit. Zij toont de tekst van de server.
- De browser stuurt alleen verwijzingen, de basis en de periode. De applicatie geeft de vastgelegde uitkomsten aan
  Rapportage, die er met dezelfde kaarten het pakket en de betekenis van elk cijfer van maakt.
- `docs/ontwerp/dialoog/design.md` klopt al met deze bouw en is niet gewijzigd.

## Herstel na review 1

| Bevinding | Foute aanname | Waar zij besliste | Nu |
|---|---|---|---|
| R1-F1 | Wat de browser tweemaal hetzelfde zegt, klopt. | `Beurt` en `stel_op` in `dialoog.py`, de cijfertoets in `vraag.py`, het verzoek in `index.tsx` | De velden `pakket` en `cijfers` zijn weg uit het verzoek. De server toetst aan het pakket uit de vastgelegde cijfers. |
| R1-F2 | Alles over een cijfer staat binnen zijn eigen HTML-element. | `cijfers.tsx`, en elke kaart met een cijfer dat op andere cijfers rust | De kaart noemt de onderliggende cijfers met `uit`. Hun waarde, status, berekening en voorbehoud gaan mee, ook over meer lagen. |
| R1-F3 | Opmaaktekens hebben nooit betekenis. | De citaatcontrole in `vraag.py`, de selectie in `antwoord.tsx` | Een Markdown-lezer bepaalt wat opmaak is. `~`, `≈`, `−`, `±`, `<`, `>` en `%` tellen mee en een los stuk van een getal is geen citaat. |
| R1-F4 | Een id wijst één herkomst aan, ongeacht gegevensversie en periode. | `index.tsx` en `bewijs.tsx` | De herkomst opent met de basis en periode van het gekozen cijfer. Is het cijfer daar niet met dezelfde tekst, dan zegt AIMM dat. |
| R1-F5 | Een blok hoort na de hele lijst. | `voegBlokkenIn` in `verwijzingen.tsx` | Het blok komt op de cursor, binnen het lijstpunt. |

De vijf gevallen zijn herhaald in Chromium met de testdienst:

- **Ahold, schatting.** Bij het aantal van 2025 staan de deling 2.264 / 2,50, het bereik 903,6–907,6 miljoen en de aanname over
  vergoedingen in de voorvertoning. De bewaarde modelinvoer was er gelijk aan.
- **Shell, bedrijfsresultaat.** De groei 22.283 → 27.582 (+23,8%) noemt voor beide jaren de posten Revenue, Operating Expense en
  Interest Expense, de berekening en de controle, met de aftrek van `InterestAndOtherIncome`.
- **Vervalste verwijzing.** Een cijfer als “rechtstreeks gerapporteerd”, met een gelijkluidende tweede beschrijving, geeft een
  weigering. Dat geldt ook voor een andere basis of periode. Een meegestuurd vals pakket verandert de opdracht niet.
- **Citaat.** `De marge is 5%` wordt geweigerd als het antwoord `~5%` zegt, ook als alleen het teken ontbreekt. Er kwam geen beurt
  bij en het concept bleef staan.
- **Vervallen cijfer.** Na overstappen opent het oude cijfer zijn eigen vijfjaarsherkomst. Pas na **Kies opnieuw** opent de nieuwe.
- **Lijst.** De aanname blijft tussen het eerste en tweede punt, ook halverwege een punt en in een leeg punt.

De waarschuwing bij overstappen en het label Historie bij oude citaten werken nog. Bij Ahold, Shell, Nike en Bank of America
heeft over vijf en tien jaar elk berekend of geschat cijfer een toelichting. Het pakket kost de server daar 0,1 tot 0,5 seconde.

## Herstel na review 2

| Bevinding | Foute aanname | Waar zij besliste | Nu |
|---|---|---|---|
| R2-F1 | Eén jaar kan de onzekerheid van een hele periode tonen. | De tegel Kas na leases en rente / groepswinst in `kerncijfers.tsx`. Ook het kasrendement in `prijs.tsx`: het noemt een percentage met de gemiddelde kas, maar gaf alleen het laatste jaar mee. | De verhouding geeft elk meegeteld jaar, de opgetelde bedragen en het periodeoordeel mee. Het kasrendement geeft ook de gemiddelde kas mee. |
| R2-F2 | Een teken hoort alleen bij een getal als het eraan vast staat of in hetzelfde stuk opmaak zit. | `_staat_in` in `vraag.py` en `geselecteerd` in `antwoord.tsx` | Een min of plus telt ook na een spatie, vóór een valuta en vóór een vet getal. Vóór een gewoon woord blijft een streepje een streepje. |

De zin over de periode staat op één plaats, `periodeontvangsten` in `kasmaat.ts`, voor de kaart en voor het cijfer. Hij volgt de
conclusie uit de analyse en noemt nu ook waarom zij standhoudt. Daardoor verandert ook de zin op de kaart en in het pakket.

- **Shell, 105,0%.** Voorvertoning en bewaarde modelinvoer zijn gelijk. Er staat 123.617 tegenover 117.780 miljoen USD, en “Over
  2021–2025 is 16.458 miljoen USD aan ontvangsten niet in te delen; die conclusie houdt stand: als ze meetellen, is de kas alleen
  hoger.” Elk van de vijf jaren heeft zijn eigen bedrag en afleiding.
- **Open conclusie.** Over tien jaar staat bij Shell en Ahold de conclusie open. Er staat dan geen reden dat zij standhoudt.
- **Minteken.** Selecteer ik `5%` in `De marge is − 5%.`, dan wordt het citaat `− 5%.`. Verander ik het in `5%`, dan weigert de
  server. Er komt geen beurt bij en het concept blijft staan.
- **Verwante gevallen.** `6%` uit `is - 6%` wordt `is - 6%`, zodat het streepje niet op een opsomming lijkt. `7` uit `− € 7` en
  een vet `4%` na `−` houden hun teken. `winst` uit `Omzet - winst - kas` en `3%` uit een opsomming blijven zoals ze zijn.
- **Ahold.** De schatting, de weigeringen, het vervallen cijfer, de overstapwaarschuwing en Historie zijn herhaald en gelijk.

## Herstel na review 3

**R3-F1.** Foute aanname: een spatie scheidt altijd twee woorden. Zij besliste bij het begin en het einde van de selectie
(`geselecteerd` in `antwoord.tsx`) en van het citaat (`_staat_in` in `vraag.py`). Beide volgen nu dezelfde regel: hoogstens drie
cijfers, gevolgd door groepen van precies drie, zijn één getal. Welk soort spatie ertussen staat, maakt niet uit. Een apostrof in
een getal telt bij de server ook als deel ervan.

De server las alinea's, punten en cellen bovendien als één doorlopende regel. Een teken of cijfer aan het eind van de ene alinea
kon zo bij de volgende gaan horen. Nu blijven ze gescheiden.

Chromium met de testdienst, antwoord `De kasstroom was − 1 250 miljoen EUR.` met een smalle spatie in het getal:

- `250 miljoen EUR.` selecteren geeft het citaat `− 1 250 miljoen EUR.`. Voorvertoning en bewaarde modelinvoer zijn gelijk en
  bevatten het hele bedrag.
- Stuur ik het verkorte citaat, dan weigert de server. Er komt geen beurt bij en het concept blijft staan.
- Eindigt de selectie in het getal, op `1`, `1 25` of midden in de laatste groep, dan wordt het `− 1 250`. Uit `12 345 678` geeft
  elk deel het hele getal.
- `260` uit `In 2024 260 winkels` en beide kanten van `1 300 – 1 500` blijven aparte getallen. `− 2.470` en `− 5%` werken als eerst.

De servercontrole is apart nagegaan met 69 gevallen, waaronder de 32 van review 2, tabelcellen en opeenvolgende punten.

## Herstel na review 4

**R4-F1.** Foute aanname: het getal in een bedrag staat los van wat ervoor staat. De regel voor duizendtallen sloot daarom elke
letter vóór het getal uit, terwijl de regel voor tekens een valutacode wel kende. Dat besliste bij beide selectiegrenzen in
`antwoord.tsx` en in `_staat_in` in `vraag.py`. Beide regels rusten nu op één beschrijving van een bedrag: een teken, een munt en
een getal, met of zonder spatie ertussen. Een munt is een code van drie hoofdletters of een valutateken, zonder lijst van valuta's.
De tekenregel gold bovendien voor een min, maar niet voor `≈` vóór een munt. Ook dat is nu gelijk: `5` uit `≈ EUR 5` houdt `≈`.

Chromium met de testdienst, antwoord `De kasstroom was − EUR1 250 miljoen.`:

- `250 miljoen.` selecteren geeft het citaat `− EUR1 250 miljoen.`. Voorvertoning en bewaarde modelinvoer zijn gelijk en bevatten
  het hele bedrag. Het verkorte citaat wordt geweigerd, zonder nieuwe beurt en met behoud van het concept.
- Eindigt de selectie in het bedrag, op `EUR`, `1` of ergens in `250`, dan wordt het `− EUR1 250`.
- `≈ US$ 3 400` en `−€9 100` blijven heel. De gevallen van review 3 met gewone duizendtallen, losse getallen, bereiken,
  puntgroepering en losse mintekens geven dezelfde uitkomst als eerst.

De servercontrole is nagegaan met 123 gevallen, waaronder de 69 van review 3.

## Gezien in de browser bij de eerste bouw

AD.AS uit `loop-65` nr. 2, vijf jaar, met de testdienst in Chromium.

| Stap | Uitkomst |
|---|---|
| 1 | Een selectie in het antwoord en **Vraag de tegenstem** geven de rol Tegenstem, het citaat met afzender en één toetsvraag. Een tweede klik voegt niets toe. |
| 2 | Het aantal van 2025 kwam midden in de tekst, de aanname in een eigen blok. In de voorvertoning staat 2.264 miljoen EUR / 2,50 EUR = ≈ 905,6 miljoen, het bereik 903,6–907,6 miljoen, dat geen vergoeding op andere eigenvermogensinstrumenten is aangenomen, en “gewogen gemiddelde, verwaterd”. Voor 2021 staat er 2.246 / 2,17 met 1.032,4–1.037,6. |
| 3 | Na versturen en herladen was de bewaarde modelinvoer teken voor teken gelijk aan de voorvertoning. |
| 4 | `@tegenstem`, `/toets` en **Citeer antwoord** werken met alleen toetsen. Escape sluit de lijst, de tekst blijft en er komt geen beurt bij. `a@b.nl` en `en/of` openen geen lijst. Op 390 × 844 en 360 × 740 lukte alles via de knoppen. |
| 5 | Na een andere periode en na een nieuwe gegevensversie staat het cijfer op **Vervallen** en kan ik niet versturen. **Kies opnieuw** gaf na de nieuwe versie ≈ 842,8 miljoen. Verwijderen werkt ook. Een citaat uit beurt 1 heet daarna historie, in de voorvertoning en in de modelinvoer, ook nog in beurt 3. |

De server weigerde met uitleg, zonder een beurt te bewaren: een gewijzigd citaat, een citaat met een andere rol, een beurt die
niet in dit gesprek staat, een cijfer met een andere waarde, status, versie, periode of ander jaar, en een onbekende rol. Een
bericht in de vorm van D4.1 werkt nog. De keuzelijst is ook gezien bij Bank of America, Shell en Nike.

| Hoogte van het gesprek, 1366 × 768 | D4.1 | Nu |
|---|---:|---:|
| Lege editor | 58% | 63% |
| Lege editor, ander tijdvak op het scherm | 52% | 57% |
| Met een selectie | – | 57% |

De stand bij D4.1 had een gekozen kaart, de nieuwe niet; dat scheelt een regel.

## Aanwijzingen tijdens de bouw

**De afleiding ontbrak bij het aantal aandelen.** De selectie van uitlegregels sloot regels binnen een lijst of een dieper
uitklapdeel uit, maar keek daarbij ook buiten het cijfer. Het aantal staat zelf in zo'n lijst, dus verviel al zijn uitleg. De
regel kijkt nu alleen binnen het cijfer. Dat herstelt ook de andere cijfers uit uitklapbare jaarbedragen, voor elk jaar.
Zoeken op `905,6` geeft één treffer.

**Overstappen vóór beurt 1 liet oude getallen in gewone tekst ongemerkt staan.** Staat er al tekst, dan vraagt AIMM na elke
overstap om de getallen na te kijken. Het herkent geen cijfers in de tekst en houdt het versturen niet tegen.

## Herhalen

    sh scripts/klaarzetten.sh AD.AS
    sh scripts/proef_dialoog.sh aan

Volg daarna de acceptatietest van de eigenaar. De testdienst noemt nu ook het geschatte aantal aandelen, zodat er iets te
citeren is. De proefscripts staan niet in Git. Er is geen automatische test toegevoegd.

## Grenzen

- Zonder de webcontainer werken voorvertoning en verzending niet. De server zegt dat en bewaart niets.
- `/api/gesprekspakket` in de webcontainer vraagt geen aanmelding. Het rekent alleen om wat het krijgt en leest of bewaart niets.
- Kan een latere versie van AIMM oude vastgelegde cijfers niet meer lezen, dan vraagt de server om over te stappen. Eerdere
  beurten blijven leesbaar.
- Een nieuw afgeleid cijfer op een kaart krijgt alleen de onderliggende uitleg als de kaart `uit` invult. Niets dwingt dat af.
- Een streepje met spaties tussen twee getallen, zoals `2021 – 2025`, kan ook een min zijn. Selecteer ik `2025`, dan gaat het
  streepje mee.
- Een munt in kleine letters, zoals `kr`, is niet van een gewoon woord te onderscheiden. Selecteer ik `250` in `− kr 250` of
  `− kr1 250`, dan gaat de rest van het bedrag niet vanzelf mee en houdt de server dat niet tegen. Elke lettergroep als munt lezen
  zou ook `FY25 250 miljoen` samenvoegen.
- Twee losse getallen met alleen een spatie ertussen, zoals `5 250`, zien eruit als één getal. Het citaat neemt dan beide mee. De
  tekst blijft letterlijk die van het antwoord.
- Het kasrendement staat bij Ahold en Nike open. Dat een ingevuld kasrendement elk jaar van de gemiddelde kas meegeeft, is
  daarom alleen gezien met een tijdelijk nagebootste uitkomst op hun vastgelegde cijfers.
- Een ontkenning of begrenzing in woorden, zoals “min” of “ongeveer”, gaat alleen mee als ik haar selecteer.
- Hoe Codex zelf op aannames, citaten en cijfers reageert, is niet gezien. Ook een echte telefoon is niet geprobeerd.
- Alleen cijfers met een eigen plek op een kaart zijn te kiezen. Conclusies en grafiekpunten zonder bedrag niet.
- Een getal dat ik zelf typ of met een openingsvraag invoeg, is gewone tekst en wordt niet gecontroleerd.
- Is een cijfer op meer kaarten te zien, dan staat het per kaart in de keuzelijst.

<!-- promptmanager-loop-run-trace run=777 -->
## Runspoor AIMM #182

Dit runspoor vat het opgeslagen bewijs van AIMM #182 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #182
- Keten: `Implementation`
- Branch: `delivery/run-777-d4-2-editor` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `67b0be0a093e`, spec `d7f7dac1c35a`

### Release

- Automatisch geaccepteerd op 2026-12-25 04:55:21 na een positieve acceptatieproef (item #13323) en het oordeel van de Supervisor (item #13324).
- Releasecommit: `a7132ac06b54`
- Mergecommit: `b3a1815f189c`
- Gedeployde commit: `b3a1815f189c`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67b0be0a093e`, spec `d7f7dac1c35a`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67b0be0a093e`, spec `d7f7dac1c35a`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `67b0be0a093e`, spec `d7f7dac1c35a`
- Eerdere controlerondes: 4

### Hoofdbranch

- Hoofdbranch `087ddd40cb19` samengevoegd vóór de review: merge `50cd3c0b5a98`
- Controles op het samengevoegde resultaat (item #13282): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `0de3c19e5f53`, spec `d7f7dac1c35a`, bevindingen: 5
  - hoog: De server vergelijkt de verwijzing uitsluitend met een tweede door de browser aangeleverde beschrijving, waardoor ik bij de echte Ahold-basis in de voorvertoning 905,6 miljoen als rechtstreeks gerapporteerd kon laten gelden zonder enig voorbehoud, zodat een foutieve rapportage of gewijzigd verzoek …
  - hoog: De herkomst wordt afgeleid uit de HTML direct binnen het gekozen element, waardoor bij Shell voor de groei van het bedrijfsresultaat van 22.283 naar 27.582 miljoen USD in de voorvertoning uitsluitend de kaartnaam meegaat, terwijl de jaarbedragen wel tonen dat AIMM rente terugtelt en andere baten ui…
  - middel: De controle verwijdert ook betekenisvolle tekens uit de aangeleverde passage en het antwoord, waardoor de rechtstreeks beproefde wijziging van ‘De marge is ~5%.’ naar ‘De marge is 5%.’ wordt geaccepteerd en een aangepast of geplakt citaat een benadering als exacte uitspraak aan de specialist kan to…
  - middel: Na de overstap van vijf naar tien jaar bij Ahold opende de vervallen verwijzing naar het aantal aandelen van 2025 de herkomst van de nieuwe tienjaarsbasis doordat alleen de cijfer-ID wordt opgezocht, waardoor bij een gewijzigde levering de belegger een oude waarde aan nieuwe bronposten kan toetsen.
  - middel: In de browser verscheen een aanname met de cursor aan het einde van het eerste opsommingspunt achter het tweede punt doordat blokken altijd na de volledige lijst worden ingevoegd, waardoor de aanname bij de verkeerde uitspraak kan komen te staan en de gevraagde leesvolgorde verloren gaat.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `3957004bb69a`, spec `d7f7dac1c35a`, bevindingen: 2
  - middel: Door mee.slice(-1) krijgt Shells geschatte kas-winstverhouding van 105,0% alleen de herkomst van 2021 met 2.928 miljoen USD aan onduidelijke ontvangsten, terwijl het volledige pakket over 2021–2025 16.458 miljoen vermeldt en uitlegt waarom de conclusie standhoudt, waardoor de belegger bij het ingev…
  - middel: De selectie en servercontrole herkennen een losstaand minteken onvoldoende, waardoor de rechtstreeks beproefde selectie ‘5%’ uit ‘De marge is − 5%.’ wordt geaccepteerd en een belegger bij een specialist die een spatie na het minteken gebruikt onbedoeld een negatieve marge als positief kan laten toe…
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `deb5bbb72834`, spec `d7f7dac1c35a`, bevindingen: 1
  - middel: De selectie en servercontrole behandelen een spatie binnen een getal als woordgrens, waardoor bij een specialist die duizendtallen met een smalle spatie groepeert de rechtstreeks beproefde selectie ‘250 miljoen EUR.’ uit ‘De kasstroom was − 1 250 miljoen EUR.’ als geldig citaat meegaat en de tegens…
  - Tegelijk met de controles (item #13298): controles green in 51 s, review in 68 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `862dd2600cb5`, spec `d7f7dac1c35a`, bevindingen: 1
  - middel: De herkenning van duizendtallen sluit een voorafgaande letter uit, waardoor bij een specialist die de valutacode direct voor het bedrag schrijft zowel Chromium als de server de beproefde selectie ‘250 miljoen.’ uit ‘De kasstroom was − EUR1 250 miljoen.’ als volledig citaat doorgeven en de tegenstem…
  - Tegelijk met de controles (item #13309): controles green in 46 s, review in 60 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `67b0be0a093e`, spec `d7f7dac1c35a`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #13316): controles green in 46 s, review in 47 s

### Acceptatieproeven

- Versie `6f4ee1098e88`: AFKEUREN
- Versie `a7132ac06b54`: AKKOORD

### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
