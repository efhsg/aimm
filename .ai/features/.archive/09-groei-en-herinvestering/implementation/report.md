# Stap 09 — Verslag van de bouw

## Resultaat

Bij reguliere ondernemingen staat in **Verdienkracht** onder **Van winst naar kas** de tabel
**Groei en herinvestering**: bruto kasinvesteringen, geschatte vervangingsbehoefte en verschil,
per jaar en gemiddeld over de volledige jaren binnen vijf of tien boekjaren. Open jaren noemen
hun reden. **Bekijk bedragen** toont per bedrag de publicatie, tabelregel, kolom, schaal,
voetnoot en berekening. Een bedrag dat op tabeltekst rust, heet in de tabel en onder **Bekijk bedragen**
**afgeleid uit tabel**, ook in het verschil en het gemiddelde.

- **Normalisatie** neemt een passende directe XBRL-post, of een Engelse of Franse tabel uit een
  XBRL-tekstblok die zelf boekjaar, groepstotaal en betekenis bewijst en sluit. Zij bepaalt ook de status
  “afgeleid uit tabel”. Alleen `ondernemingen/afschrijvingen.py` gebruikt de tabellezer.
- **Analyse** bepaalt het verschil, de grenzen en de gemiddelden. Rapportage toont die uitkomst.
- `PUBLICATIEKEUZE` (79) en `ANALYSEVERSIE` (21) zijn verhoogd, zodat opgeslagen cijfers opnieuw
  worden berekend.

## Bewijs

Berekend met de opgeslagen leveringen, zonder bronvraag. Bedragen in miljoenen.

| Onderneming | Vergelijkbare afschrijvingen 2023 / 2024 / 2025 | Verschil 2023 / 2024 / 2025 | Gemiddeld verschil, vijf jaar |
|---|---:|---:|---:|
| Shell, USD | 18.367 / 17.702 / 16.918 | 4.626 / 1.899 / 2.029 | 3.252 (2022–2025) |
| Ahold Delhaize, EUR | 2.133 / 2.144 / 2.186 | 301 / 155 / 378 | 338 (2021–2025) |
| Apple, USD | hoogstens 8.500 / 8.200 / 8.000 | minstens 2.459 / 1.247 / 4.715 | — |

De jaarbedragen zijn gelijk aan die in de spec. Over alleen 2023–2025 is het gemiddelde verschil
2.851 bij Shell en 278 bij Ahold. Het scherm toont meer meetellende jaren en dus een ander gemiddelde.

- **Bestaande cijfers.** Bij alle 20 leveringen van `loop-65` veranderde geen bestaand bedrag, ook
  de vrije kasstroom niet. Er kwamen alleen velden bij.
- **Scherm (na het derde herstel; het vierde wijzigde scherm noch bedragen).** Shell, Ahold, Apple, Nike, TotalEnergies en Airbus zijn bekeken met vijf
  en tien jaar, Shell en Apple ook op 380 pixels breed. Shell 2022–2025 en Ahold 2021–2025 tonen “afgeleid uit
  tabel”, Apple en Nike niet. Er waren geen fouten in de browserconsole.
- **Controles.** De architectuurcontrole vond geen schendingen en `opslagcontrole.sh` verwerkte 20 van
  de 20 leveringen. `check.sh` is in deze stap niet gedraaid.
- **Test.** `test_afschrijvingen.py` bevat twee tests met de kleinste varianten uit de vier reviews. Beide slagen.

## Herstel na vier reviews

De gedeelde fout: herkenbare woorden en een sluitende som golden als bewijs voor de betekenis, en wat de lezer niet
herkende viel stil weg. Herkenning is vervangen door twee poorten. Wat een poort niet doorlaat, blijft zichtbaar
als bekend bedrag dat niet meetelt, met de kop, het merk of de tegenspraak als reden.

1. **Merken.** De lezer haalt elk voetnootmerk eerst uit alle cellen, ook achter een bedrag of in een eigen cel.
   Een merk telt alleen als het zeker bij één bedrag en één jaar hoort. Een onleesbare rij blijft een regel en
   verdwijnt nooit als tussenkop.
2. **Koppen.** Na jaar, datum, valuta en schaal blijft niets over of precies een volledige formulering. Die staan
   per taal op één plek in `TALEN`. De lijst met losse neutrale woorden is weg. Noemt een kop bijzondere
   verliezen, dan is een bewezen correctie nodig.

| Bevinding | Proef met 91 afschrijvingen en 30 leaselast |
|---|---|
| R1-F1, R2-F1, R3-F1 | Extra nettoregel van 9: 61. Nettoregel van 8, “Write-backs”, naamloze rij of los tweede verlies: open. Verlies als “10[A]”: 61 als de voetnoot het bedrag alleen verdeelt, anders open. |
| R1-F2, R2-F2, R3-F2 | Gebouwen 30, voertuigen 25, totaal 55: 36. “Buildings” of “Depreciation including impairment losses” boven, naast of tussen de regels: open. |
| R1-F3, R2-F3, R3-F3 | Merk bij 2025, ook als “2025 / [A] / 2024” in eigen cellen, met een verlies van 5: 66 in 2025, en 2024 blijft 79. Merk bij de eenheid, los in een rij of achter een regel met twee jaren: open. |
| R1-F4, R2-F4, R3-F4 | Een passende directe post gaat voor. Een mutatiestaat die haar tegenspreekt, laat het bedrag open. De subsidieafleiding is verwijderd. |

- **R4-F1, dezelfde voetnoot bij twee jaren.** Staat een merk op meer dan één plaats in de tabel, dan is niet
  bewezen bij welk bedrag of jaar de correctie hoort. “30 [A]” en “25 [A]”, of het merk bij beide jaarkoppen, met één
  verlies van 5 laat beide jaren open. Eén merk bij 2025 geeft nog steeds 66. Een voetnoot die het gedrukte bedrag
  alleen verdeelt en daarop sluit, verandert niets en blijft geldig.
- **R4-F3, afgewezen bedragen.** Een afgewezen uitsplitsing geeft het gelezen totaal en zijn onderdelen mee als
  bedragen die niet meetellen. Bij een onverklaard merk achter 10 blijven 100, 10, 1 en 30 zichtbaar, met de reden.
- **Shell.** Een eenjarige tabel met Shells bedragen voor 2025 en “3,175 [B]” geeft 16.918, ook met een nettoregel
  van 3.133. Zonder voetnoot [B], of als haar bedragen niet optellen, blijft het jaar open. De echte tabel van 2024
  geeft 22.703 vóór leaseaftrek, ook met “Reversals”.
- **Kaspost.** `AdjustmentsForDepreciationAndAmortisationExpense` telt alleen als de publicatie
  waardeverminderingen apart meldt. Shell (2021) en Airbus gebruiken haar voor bedragen met waardeverminderingen.
- **Behouden.** Bij alle 20 leveringen zijn alle bedragen gelijk gebleven. Alleen Shell 2021, dat al open was, toont
  weer de concrete reden met de bekende leaselast van 4.216.
- **Frans op echte tekst.** De Franse en Engelse tekstblokken van TotalEnergies (2023–2025) geven dezelfde
  bedragen. Voor deze proef is alleen de eenheid vervangen (“dollars” en “M$” door miljoenen
  euro), omdat die geen eenduidige valuta noemt.

## Wat open blijft

- **Niet beproefd:** Disney, Johnson & Johnson, Sanofi en Air Liquide. Hun leveringen ontbreken in de
  broncache.
- **Air Liquide.** Verwacht open: volgens het [onderzoek](../../../../../docs/onderzoek/groei-en-herinvestering.md)
  verrekent de directe post vrijgevallen subsidies en de mutatiestaat niet. AIMM kiest dan geen van beide. Het
  gemiddelde verschil van 1.143,5 is een controlewaarde uit het onderzoek en is niet bevestigd.
- **R4-F2, titel boven de afschrijvingstabel.** Bekende beperking. Een onverklaarde titel, zoals “Buildings”, sluit
  de leaselast uit maar niet de afschrijvingen. Daar moet het bedrag, bij “of which” het tabeltotaal zelf en anders de
  som met de onderdelen, aansluiten op het XBRL-totaal van de groep. In een nagebouwde tabel met die titel en exact het
  groepstotaal rekent AIMM dus door (61). In de 20 leveringen is zo'n tabel niet aangetroffen. Een algemene weigering
  sluit ook gewone koppen uit, zoals “Revenue:” bij Shell. Het bedrag heet zichtbaar “afgeleid uit tabel”.
- **Strenge koppen.** Een publicatie met een andere kop dan de vaste formuleringen blijft open, ook als het bedrag klopt.
- **Taal.** Alleen Engels en Frans. Tabellen in andere talen blijven open.
- **Shell 2019–2021.** Voor 2021 noemt geen publicatie een leaselast zonder mogelijke waardeverminderingen. Voor 2019 en 2020 ontbreekt een bruikbare tabel.
- **Ahold 2020.** Er is geen leesbare tabel over de afschrijvingen.
- **TotalEnergies.** Geen tabelregel sluit aan op het gerapporteerde totaal.
- **Nike 2023–2026.** Alleen een gecombineerd totaal is gemeld. 2017–2022 geven een grens.
- **Airbus, Heineken, ASML en Alphabet.** De bruto kasinvesteringen staan niet volledig vast.

<!-- promptmanager-loop-run-trace run=683 -->
## Runspoor AIMM #88

Dit runspoor vat het opgeslagen bewijs van AIMM #88 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #88
- Keten: `Implementation`
- Branch: `delivery/run-683-09-groei-en-herinvestering` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `c4ed1e2973a1`, spec `03641078e7cc`

### Release

- Releasecommit: `9efbc16a28a5`
- Mergecommit: `8c86226cd28b`
- Gedeployde commit: `8c86226cd28b`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c4ed1e2973a1`, spec `03641078e7cc`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c4ed1e2973a1`, spec `03641078e7cc`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `c4ed1e2973a1`, spec `03641078e7cc`
- Eerdere controlerondes: 4

### Hoofdbranch

- Hoofdbranch `0e047523c8e3` samengevoegd vóór de review: merge `769fcecc6384`
- Controles op het samengevoegde resultaat (item #11872): uitkomst green

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `79644fdd7ce4`, spec `03641078e7cc`, bevindingen: 4
  - hoog: De uitsplitsing na ‘of which’ stopt bij de eerste regel zonder het woord ‘impairment’, waardoor een gebruikelijke verkorting van ‘Impairment reversals’ tot ‘Reversals’ in Shells echte tabel f-546 voor 2024 de afschrijvingen ongemerkt verlaagt van 22.703 naar 22.370 miljoen USD en het meetellende ve…
  - hoog: Wanneer een jaar boven een reeks activakolommen alleen in de eerste kopcel staat zonder colspan, behandelt de lezer die eerste kolom als groepsbedrag en negeert hij de overige kolommen inclusief Total, waardoor in een nagebouwde leasetabel met gebouwen 30, voertuigen 25 en totaal 55 slechts 30 word…
  - hoog: Een voetnoot bij een rij met meerdere boekjaren wordt zonder bewijs voor het bijbehorende jaar op alle bedragen toegepast, waardoor de eigen testopzet met leaselasten van 30 en 25 en één voetnoot van 5 miljoen zowel 25 als 20 oplevert en een eenmalig bijzonder verlies ook het vergelijkende jaar en …
  - hoog: De IFRS-route vereist altijd een gecombineerd XBRL-totaal inclusief waardeverminderingen en Engelstalige tabelregels, waardoor passende rechtstreeks gerapporteerde afschrijvingen geen voorrang krijgen en de gedocumenteerde Franse uitsplitsing van Air Liquide met een gemiddeld verschil van 1.143,5 m…
  - Tegelijk met de controles (item #11872): controles green in 34 s, review in 108 s
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `dce2a2d7fd63`, spec `03641078e7cc`, bevindingen: 4
  - hoog: De uitsplitsing telt een nettosubtotaal opnieuw mee wanneer een onderneming na verliezen en terugnemingen ook ‘Net impairment losses’ vermeldt, waardoor toevoeging van die sluitende regel van 3.133 aan Shells cijfers voor 2025 de vervangingsbehoefte van 16.918 naar 13.785 miljoen verlaagt en het ve…
  - hoog: Bij een gebruikelijke meerlaagse kolomkop met Buildings boven de jaartallen verdwijnt de activasoort en geldt de gebouwlast als groepsbedrag, waardoor de nagebouwde tabel met 91 miljoen afschrijvingen en 30 miljoen gebouwlast een meetellende vervangingsbehoefte van 61 miljoen geeft terwijl de overi…
  - hoog: Een voetnootmerk bij de jaarkop verdwijnt voordat de voetnoten worden gekoppeld, waardoor een leasetabel met 30 miljoen jaarlast en een bij 2025 vermelde bijzondere waardevermindering van 5 miljoen bij 91 miljoen afschrijvingen een meetellende vervangingsbehoefte van 61 in plaats van 66 miljoen gee…
  - hoog: De mutatiestaat verdringt bij ieder afwijkend afschrijvingsbedrag ook de rechtstreeks gerapporteerde leaselast zonder bewijs voor een andere grondslag, zoals de eigen proef met 2.480 en 239 miljoen tegenover 2.514 en 239,7 miljoen bevestigt, waardoor een afwijkende consolidatiekring als subsidiever…
  - Tegelijk met de controles (item #11879): controles green in 31 s, review in 85 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `2cbcfd642ec9`, spec `03641078e7cc`, bevindingen: 4
  - hoog: Een onderdeelregel met voetnootmerken direct achter alle bedragen verdwijnt als tussenkop, waardoor in een nagebouwde eenjaarstabel met Shells cijfers voor 2025 een merk achter 3.175 miljoen de vervangingsbehoefte van 16.918 naar 20.093 miljoen verhoogt en het getoonde verschil omslaat van 2.029 na…
  - hoog: De woordenlijst verklaart ook de volledige kolomkop ‘Depreciation including impairment losses’ neutraal, waardoor een onderneming die de bijzondere verliezen in de kop vermeldt bij 91 miljoen afschrijvingen en 30 miljoen gecombineerde leaselast een meetellende vervangingsbehoefte van 61 miljoen kri…
  - hoog: Een voetnootmerk in een eigen opmaakcel direct rechts van de jaarkop verdwijnt doordat alleen bedragkolommen worden onderzocht, waardoor de nagebouwde leasetabel met kop ‘2025 | \[A\] | 2024’ en 5 miljoen bijzonder verlies voor 2025 opnieuw 61 in plaats van 66 miljoen of een open bedrag geeft en het …
  - hoog: De subsidiecontrole bewijst geen verrekening met afschrijvingen en schendt daarmee de XBRL-voorrangsregel uit CLAUDE.md, want vervanging van de subsidieregel in de Franse proef door ‘Subventions reçues pour les salaires’ van eveneens 34 miljoen laat de mutatiestaat nog steeds de directe post verdri…
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `1ec187027906`, spec `03641078e7cc`, bevindingen: 3
  - hoog: Hetzelfde voetnootmerk bij twee jaarbedragen of jaarkoppen wordt per kolom als afzonderlijk bewezen behandeld, waardoor de nagebouwde leasetabel met één vermelde bijzondere waardevermindering van 5 miljoen zowel 66 als 84 miljoen vervangingsbehoefte geeft en een eenmalig verlies bij herhaalde verwi…
  - hoog: De afschrijvingsroute negeert de door de lezer vastgestelde beperking in regel.deel, waardoor een tabel met de titel ‘Buildings’ en een numeriek aansluitend totaal in de nagebouwde proef toch 61 miljoen meetellende vervangingsbehoefte geeft terwijl een uitsplitsing voor alleen gebouwen onvoldoende …
  - middel: Bij een onverklaard voetnootmerk achter de verliesregel van 10 miljoen blijft de schatting terecht open, maar de opgeslagen herkomst bevat in de gereproduceerde proef alleen de leaselast van 30 miljoen en verliest het gelezen totaal van 100 miljoen en zijn onderdelen, waardoor de belegger onder Bek…
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `c4ed1e2973a1`, spec `03641078e7cc`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `9efbc16a28a5`: ONVOLLEDIG

### Eigenaarsbesluiten

- 2026-12-22 04:59:18: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
