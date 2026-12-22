# Verslag stap 09j — Leasebetalingen uit de toelichting

## Resultaat

Verdienkracht toont bij Shell over 2021–2025 **105,0%** (123.617 tegenover 117.780 miljoen USD) en
**Meer kas dan winst**. Voor 2025 resteert 16.507 miljoen USD en blijft het oordeel open wegens 2.625 miljoen
aan niet in te delen ontvangsten. Verhouding, oordeel, bedrag, verandering, waterval en tabel tonen
**afgeleid uit toelichting** en **geschat**. In de tienjaarsweergave staat **vóór leasebetalingen (2019–2020)**.

## Hoe het werkt

- **Lezer** (`lezers/toelichting.py`). Leest alleen een zin die volledig verklaart dat de betaling aflossing en rente
  omvat en onder financiering staat, of in de regels voor aflossing en betaalde rente. De rentelast komt uit de
  bestaande tabellezer.
- **Beslissing** (`ondernemingen/leasebetalingen.py`). Werkt alleen als geen publicatie de aflossing rechtstreeks
  meldt. Betaling en rentelast komen uit hetzelfde verslag en dezelfde periode. De rekenrelaties van de
  kasstroomstaat moeten aflossing en betaalde rente beide binnen financiering aftrekken, en het verslag moet dezelfde
  operationele kasstroom en betaalde rente melden als de kasopgave.
- **Betaalde leaserente gemeld.** De rentelast mag de betaalde leaserente alleen benaderen als die ontbreekt.
  Meldt een verslag over dat boekjaar haar toch, in een tabelregel, in een zin met bedrag of als eigen XBRL-post die aan
  de betaalde rente of de leasebetaling is verankerd, dan blijft de aflossing open met die vindplaats als reden.
  Zo'n tekst is alleen een contra-indicatie; haar bedrag telt nergens mee. De herkenning staat daarom los van de
  bedraglezer en van de toewijzing aan een jaar. Een melding raakt altijd beide jaren van het verslag.
- **Meer verslagen.** De kasopgave over 2021, 2022 en 2023 komt uit de verslagen over 2023, 2024 en 2025. Die noemen de
  leasebetaling van dat jaar niet. Daarom telt elk verslag met dezelfde kasopgave. De kasopgave zelf wijzigt niet.
  Noemt een actueel verslag een ander bedrag, dan blijft de aflossing open.
- **Weergave.** Normalisatie legt de markering eenmaal vast; Analyse geeft haar door aan elke uitkomst die erop rust,
  ook aan een jaar dat in een andere valuta buiten de grafiekschaal staat.

## Bewijs

Leveringen uit `loop-65`, met de code van deze werkmap.

| Boekjaar | Betaald | Rentelast | Aflossing | Feiten |
|---|---:|---:|---:|---|
| 2021 | 6.777 | 1.987 | 4.790 | ESEF 2022, `…a707fdc6d95b` en `…aad0a50a2539` |
| 2022 | 6.280 | 1.724 | 4.556 | ESEF 2022, dezelfde feiten |
| 2023 | 7.512 | 1.772 | 5.740 | ESEF 2023, `f-558` en `f-549` |
| 2024 | 6.891 | 1.722 | 5.169 | ESEF 2024, `f-572` en `f-560` |
| 2025 | 7.127 | 1.866 | 5.261 | ESEF 2025, `f-570` en `f-558` |

- **Scherm.** De vier stappen van de acceptatietest zijn in de browser doorlopen na
  `sh scripts/klaarzetten.sh SHEL.LSE AD.AS ASML.AS`. Op 375 pixels is er geen horizontale overloop.
- **Andere ondernemingen.** `sh scripts/vergelijk.sh 8516f8a` over 20 leveringen: alleen Shell krijgt andere
  bedragen. Bij ASML verandert alleen de reden bij de open leasebetaling, met de 88,7 miljoen EUR als bekende post die
  niet meetelt. Ahold Delhaize houdt 1.944 miljoen EUR zonder markering.
- **Betaalde leaserente.** Geen van de Shell-verslagen meldt haar afzonderlijk; de vijf bedragen hierboven blijven gelijk.
  In de proef geeft het verslag over 2022 zonder zo'n vermelding 450 (2022) en 480 (2021). Met de rij "Interest paid on
  lease liabilities" van 140 en 150 of van $140 en $150, in de rentetabel of in een eigen tabel, en met de zin
  "… was $140 million (2021: $150 million)" blijven beide jaren open.
- **Regressietest.** `test_leasebetalingen.py` bewaakt het vergelijkende cijfer uit een ander verslag, zes gevallen die
  open moeten blijven en afzonderlijk gemelde leaserente in een tabelrij, een zin, een
  ander verslag en een eigen XBRL-post.

## Grenzen

- Alleen de Engelse formulering uit de publicaties van Shell is onderbouwd. Een andere taal of formulering laat de
  aflossing open.
- Een betaalde leaserente uit tekst levert geen bedrag op. Rekenen met zo'n bedrag, in de proef 670 − 150 = 520, kan pas
  als Erwin tekst ook voor die post toestaat; nu geldt dat alleen voor de leasebetaling en de rentelast.
- De herkenning van betaalde leaserente werkt op Engelse tekst: een gevulde tabelrij of een zin met een getal. Een
  onbekende formulering, een tabel met de rente als kolom of een bedrag in woorden kan worden gemist. Gaat een melding
  maar over één jaar, dan blijft ook het andere jaar van dat verslag open.
- De rentelast benadert de betaalde leaserente. Hoe groot de afwijking per jaar is, blijkt niet uit de bronnen.
- Shell diende hetzelfde verslag in Nederland en het Verenigd Koninkrijk in. De bronverwijzing opent de Britse
  indiening, zoals bij Shells andere bedragen. De feit-id's zijn gelijk aan die in de spec.

<!-- promptmanager-loop-run-trace run=692 -->
## Runspoor AIMM #97

Dit runspoor vat het opgeslagen bewijs van AIMM #97 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #97
- Keten: `Implementation`
- Branch: `delivery/run-692-09j-leasebetalingen-uit-toelichting` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `abd14bbbd135`, spec `07710f2cec7e`

### Release

- Releasecommit: `ea60a5efb740`
- Mergecommit: `ea19305b5f3a`
- Gedeployde commit: `ea19305b5f3a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abd14bbbd135`, spec `07710f2cec7e`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abd14bbbd135`, spec `07710f2cec7e`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `abd14bbbd135`, spec `07710f2cec7e`
- Eerdere controlerondes: 3

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `ced55b572039`, spec `07710f2cec7e`, bevindingen: 2
  - hoog: De normalisatie gebruikt de rentelast zonder te controleren of de betaalde leaserente afzonderlijk is vermeld of daadwerkelijk in de afgetrokken rente zit: met de bestaande proefgegevens en een aanvullende tabelrij ‘Interest paid on lease liabilities’ van 150 miljoen blijft de aflossing 480 in plaa…
  - middel: Bij een wijziging van verslagvaluta verliest een jaar buiten de grafiekschaal zijn kasmaat en toont de afzonderlijke tekst het geschatte kassaldo zonder ‘afgeleid uit toelichting’ en ‘geschat’, waardoor de belegger dat bedrag als rechtstreeks gerapporteerd kan interpreteren.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `a090c3c86d45`, spec `07710f2cec7e`, bevindingen: 1
  - hoog: De bestaande proefzin ‘Interest paid on lease liabilities was $140 million (2021: $150 million)’ blokkeert de schatting alleen voor het vergelijkende jaar, waardoor AIMM voor verslagjaar 2022 toch 450 miljoen aflossing berekent en bij uitgestelde rentebetaling 30 miljoen te veel beschikbare kas kan…
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 8, gecontroleerde versie inhoud `54ab310d1c9a`, spec `07710f2cec7e`, bevindingen: 1
  - hoog: De bestaande proef met de rij ‘Interest paid on lease liabilities’ geeft bij de gebruikelijke tabelopmaak met $140 en $150 in de bedragcellen toch 450 en 480 miljoen geschatte aflossing, omdat de lezer beide cellen overslaat en daardoor ook de aanwijzing voor afzonderlijk betaalde rente verliest, z…
  - Tegelijk met de controles (item #12015): controles green in 19 s, review in 75 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `abd14bbbd135`, spec `07710f2cec7e`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `ea60a5efb740`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-22 14:32:47: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
