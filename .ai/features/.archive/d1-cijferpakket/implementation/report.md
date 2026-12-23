# Bouwverslag D1 · Cijferpakket

## Resultaat

Bovenaan elk aandeel staat **Cijferpakket bekijken**. De knop opent vanuit Verdienkracht en Prijs hetzelfde venster met de tekst die
**Kopiëren** op het klembord zet. AIMM meldt “Gekopieerd.” of “Kopiëren is niet gelukt.” In dat laatste geval is de tekst al geselecteerd om
zelf te kopiëren.

De tekst noemt de notering, koersvaluta, verslagvaluta, boekjaren, ophaaldatum en koersdatum. Daarna volgen Verdienkracht over de gekozen vijf
of tien jaar en Prijs met zijn eigen perioden. Geschat, afgeleid, tabelbedrag, minstens, hoogstens en open met reden blijven staan.

## Keuzes

- **Eén weergave, twee vormen.** `tekstvorm.tsx` rendert de componenten van het scherm nog eens als tekst. Daardoor staat geen beslissing over
  selectie, afronding of voorbehoud op een tweede plek. Een grafiek komt mee via haar beschrijving, een tabel als regel per reeks.
  Uitklapbaar bewijs blijft op het scherm. Wat daarin van belang is voor de status, noemt de tekst zelf: “(afgeleid)” staat bij elk bedrag
  waarvan de opgeslagen herkomst meer dan één post optelt of aftrekt of een formule noemt. Voor kasposten en de uitkering staat dat in één regel per
  onderdeel. Alleen de meetellende posten beslissen: ook een berekende grens is afgeleid, een open bedrag met alleen bekende posten niet.
- **Een grens houdt haar richting.** In de kasbrug staat de aftrek in de tekst in de naam, “Af: bruto investeringen minstens 52”. Het
  minteken van de grafiek zou de ondergrens omkeren.
- **Alleen lezen.** Vanuit Verdienkracht leest het pakket de opgeslagen prijs met één GET. Heropenen leest opnieuw en wacht op
  het antwoord. Vanuit Prijs doet het geen enkel verzoek en geeft het de prijs op het scherm.
  Het tabblad Prijs werkt de koers bij zoals voorheen.
- **Cijfers die bij elkaar horen.** De prijs verschijnt alleen als hij op de getoonde jaarcijfers rust. Anders staat er dat er nog geen opgeslagen
  prijs bij deze notering en deze jaarcijfers is. Meldt de server dat er geen geldige prijs is, dan vervalt de eerdere, ook op het tabblad Prijs.
- **Voorbehouden volgen de cijfers.** Een ontbrekend boekjaar, verouderde winst of deels opgehaalde jaarcijfers blijven tijdens een verversing
  vermeld op beide tabbladen en in het pakket. De tekst zegt bovenaan dat de verversing loopt en op welke jaarcijfers de uitkomsten nog rusten.

Alleen de rapportage en de README zijn gewijzigd. Er is geen architectuurconflict.

## Bewijs

Proeven in de browser op de testomgeving van deze werkmap, 23 december 2026, met Ahold Delhaize, ABN AMRO, NN, Nike, Shell Amsterdam, Sligro,
Bank of America, Travelers en ASML.

| Vraag | Uitkomst |
| --- | --- |
| Staan de voorbeelden uit de bronproef in de tekst? | Ja, alle vijf aandelen. Shell: 27.582 (afgeleid) en ≈ 123.617 miljoen USD, koers in EUR. Ahold: 3.542 en 3,8%. Sligro: rendement 2023 open met reden, marge 0,5%. ABN AMRO: 64,4%, minstens 7,5%, koers / boekwaarde ontbreekt. NN: 1.369 en 1.509. |
| Is afleiding herkenbaar buiten het bedrijfsresultaat? | Ja. Bank of America: totale inkomsten 113.097 (afgeleid) in 2025 en ook in 2021–2024. Travelers: winst na belasting. Bruto investeringen: Sligro 2022–2024 (2024: minstens 52, uit 10 en 42) en ASML 2019–2025, met grens en reden erbij. Open bedragen, zoals de vervangingsbehoefte van Nike, kregen geen aanduiding. Rechtstreeks gemelde bedragen, zoals 3.542 bij Ahold, ook niet. Verder verdween er bij de negen aandelen niets uit de tekst. |
| Geldt dat ook voor bedragen op Prijs? | Ja, nagebootst. Nike met 2.307 gewoon en 100 preferent dividend: afgeleid. Met een aftrek van 100: afgeleid. Eén rechtstreekse post met bevestigende en mogelijke posten ernaast: geen aanduiding. Bank of America: winst na aftrek afgeleid, de rechtstreekse winst niet. |
| Vervalt een ongeldige prijs? | Ja. Shell met een tweede leesverzoek zonder prijs: de koers verdwijnt, de jaarcijfers blijven. Tijdens het wachten valt er niets te kopiëren. |
| Blijven voorbehouden staan tijdens verversen? | Ja. Sligro: geen regel verdwijnt en alleen de melding van de verversing komt erbij. Na afloop is de tekst weer gelijk. |
| Ontbreekt er een getal? | Nee. Elk zichtbaar getal buiten de grafieken staat bij alle negen aandelen over tien jaar in de tekst. Alleen drie aslabels ontbreken. |
| Zijn de bestaande schermen gelijk gebleven? | Ja, buiten een verversing: 54 van 54 vergelijkingen met de versie vóór de laatste wijziging, die zelf 54 van 54 gelijk was aan `6ee97ee`. Het gaat om vijf jaar, tien jaar en Prijs, op 1280 en 390 pixels breed. Buiten beschouwing bleven stijlnamen, automatische nummers in grafieken en, tegenover `6ee97ee`, twee bewust aangepaste onzichtbare beschrijvingen. |
| Klopt het overige gedrag? | Ja: klembord gelijk aan de getoonde tekst, mislukt kopiëren, een laat antwoord van Shell bij Sligro, een oude prijs bij nieuwe jaarcijfers, een prijsfout, wegvallende verbinding en telefoonbreedte. |

De typecontrole en de productiebuild slagen. Er is geen automatische test toegevoegd, omdat de tekst uit dezelfde componenten komt als het scherm.

## Resterende risico's

- Een nieuwe grafiek komt alleen volledig mee als haar beschrijving (`aria-label`) alle waarden noemt.
- Staat Prijs al open terwijl een andere sessie ververst, dan tonen scherm en pakket de eerdere prijs tot Prijs of het pakket opnieuw leest.
- Verversen, ongeldige prijzen, late antwoorden en fouten zijn in de browser nagebootst, niet met een echte verversing bij de bron.
- Dividend en bankwinst uit meerdere posten komen bij de negen aandelen niet voor en zijn met nagebootste antwoorden beproefd. Voor een
  boekwaarde na aftrek is de aanduiding niet beproefd.
- Een notering in Britse pence is niet in het pakket beproefd.
- De periode kiest de belegger op Verdienkracht; het venster zelf heeft geen periodekeuze.

<!-- promptmanager-loop-run-trace run=736 -->
## Runspoor AIMM #141

Dit runspoor vat het opgeslagen bewijs van AIMM #141 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #141
- Keten: `Implementation`
- Branch: `delivery/run-736-d1-cijferpakket` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `560035ab6d08`, spec `991569f243a9`

### Release

- Releasecommit: `56856ef81888`
- Mergecommit: `1b7ceb55e8eb`
- Gedeployde commit: `1b7ceb55e8eb`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `560035ab6d08`, spec `991569f243a9`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `560035ab6d08`, spec `991569f243a9`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `560035ab6d08`, spec `991569f243a9`
- Eerdere controlerondes: 4

### Hoofdbranch

- Hoofdbranch `9f7574d5973a` samengevoegd vóór de review: merge `a655f92da5cb`
- Controles op het samengevoegde resultaat (item #12753): uitkomst green
- Hoofdbranch `009072ad1b1d` samengevoegd vóór de review: merge `c112b73e010f`
- Controles op het samengevoegde resultaat (item #12768): uitkomst green
- Hoofdbranch `f1ac985e2d7a` samengevoegd vóór de review: merge `878aa82645fd`
- Controles op het samengevoegde resultaat (item #12774): overgenomen van item #12768, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `b9c0e4005736`, spec `991569f243a9`, bevindingen: 3
  - hoog: Bij heropenen blijft een eerdere prijs kopieerbaar wanneer de server de opgeslagen prijs inmiddels ongeldig verklaart, zoals gereproduceerd met Shell en een tweede GET met analyse=null waarbij 45,73 EUR bleef staan, waardoor een verversing vanuit een andere sessie ongemerkt tot een waardering op ac…
  - middel: Tijdens een nagebootste verversing van Sligro verdwijnen de waarschuwingen dat 2025 ontbreekt en dat de winst ouder is dan in beide historische reeksen, terwijl de koers-winstverhouding van 17,4 op de winst van 2024 kopieerbaar blijft zonder melding dat de verversing loopt, wat de beoordeling van d…
  - middel: De tekst herkent een afleiding uitsluitend bij bedrijfsresultaat en verliest daardoor bij Bank of America de opgeslagen herkomst van de totale inkomsten van 113.097 miljoen USD in 2025, die AIMM volgens strategie rente\_plus\_overige\_baten afleidt uit 60.096 en 53.001 miljoen USD en die de specialist…
  - Tegelijk met de controles (item #12745): controles green in 69 s, review in 153 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `72654dc046ec`, spec `991569f243a9`, bevindingen: 1
  - hoog: Rapportage beslist in strijd met ‘Eén eigenaar per beslissing’ zelf dat een bedrag met een reden geen afleiding kan zijn, waardoor de tekst bij Sligro in 2024 de ondergrens van 52 miljoen EUR behoudt maar verzwijgt dat AIMM hiervoor 10 en 42 miljoen optelt, en bij ASML dezelfde afleiding voor 2019–…
  - Tegelijk met de controles (item #12753): controles green in 77 s, review in 66 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `64447d7a0ba4`, spec `991569f243a9`, bevindingen: 1
  - hoog: Rapportage beslist in strijd met ‘Eén eigenaar per beslissing’ dat alleen een aftrekking een afleiding is: bij een nagebootst Amerikaans verslag met 2.307 miljoen gewoon en 100 miljoen preferent dividend ontbreekt in het pakket de aanduiding dat 2.407 miljoen uit meerdere posten is berekend, terwij…
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `560035ab6d08`, spec `991569f243a9`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #12780): controles green in 66 s, review in 44 s

### Acceptatieproeven

- Versie `56856ef81888`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-23 21:52:23: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
