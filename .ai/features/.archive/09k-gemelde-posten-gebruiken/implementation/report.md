# Bouwverslag 09k · Gemelde posten gebruiken en tonen

## Uitkomst

AIMM vult een open bedrag nu met een gemelde standaardpost als de groepsstaat haar bevestigt. Staat alleen een grens
vast, dan staat er **minstens** of **hoogstens** met de reden. Blijft een bedrag open, dan toont **Herkomst** onder
**Gemeld, niet gebruikt** de post, het bedrag, de publicatie en de reden.

| In miljoenen | Uitkomst |
|---|---|
| Walmart 2026, USD | Omzet 713.163, marge 4,2%, investeringen 26.642. **Herkomst** toont dat 6.750 al in de omzet zit |
| Alphabet 2025, USD | Investeringen minstens 91.447, vrije kasstroom hoogstens 73.266, kas na leases en rente hoogstens 71.278. Groei en verschil open; 1.592 staat apart met de reden |
| LVMH 2024, EUR | Bedrijfsresultaat open; **Gemeld, niet gebruikt** toont 18.907 en ook 19.571 (het terugkerende resultaat) |
| Disney 2026, USD | Ongewijzigd: omzet 102.344, marge 14,7%, rendement 9,0% |
| Air Liquide 2024, EUR | Omzet 27.058, marge 18,3%, met voorbehoud |
| ASML 2025, EUR | Omzet 32.667, marge 36,9%, investeringen 2.710 |
| Philip Morris 2021–2025, USD | Omzet 31.405, 31.762, 35.174, 37.878 en 40.648 |
| Iberdrola 2024 en 2025, EUR | Kas na leases en rente hoogstens 3.884 en 3.536, tegenover 5.948 en 6.790 groepswinst: minder kas dan winst |
| Ford 2025, USD | −9.169 op 187.267 is −4,9%; investeringen minstens 8.815 |

## Hoe het werkt

- **Omzet.** `omzetketen.py` volgt de rekenrelaties van omzet naar brutowinst of bedrijfsresultaat. De route werkt
  alleen als de bestaande keuze open blijft. Bestaande bedragen kunnen daardoor niet wijzigen. Een post die los
  meetelt en omzet kan zijn, houdt de omzet open tot en met het bedrijfsresultaat, ook na de brutowinst
  of een eigen tussentotaal dat aan het bedrijfsresultaat is verankerd, en ook als onderdeel van bekende overige
  baten. Alleen het gemelde standaardbegrip is het
  eindpunt. Posten daarna tellen niet mee. Een onverklaarde last telt alleen tot de brutowinst als tegenspraak.
- **Investeringen.** `kasposten.py` geeft een volledig bedrag, een ondergrens of open. Analyse rekent met de grens
  en bewaart die apart onder `grenzen`, nooit tussen de volledige bedragen. Of er nog extra rente of dividend mogelijk
  is, volgt pas nadat vaststaat wat al in de operationele kasstroom zit. Ook de percentages in de periodebalk en de
  schermlezertekst dragen de grens: bij Alphabet 2021–2025 minstens 40% investeringen en hoogstens 59% resterende kas.
- **Ford.** Het bedrijfsresultaat telt nu ook als de winststaat kolommen per onderdeel toont.
- **Koppeltabellen.** De SEC omschrijft `PaymentsToAcquireProductiveAssets` als aankopen van materiële activa, software
  en andere immateriële activa, en `RegulatedAndUnregulatedOperatingRevenue` als het totaal van de operationele omzet.
  Beide zijn opgenomen. Ook bekende aan- en verkopen van beleggingen zijn ingedeeld, zoals de 927 bij Walmart.
- **Bouwcontrole.** `opslagcontrole.sh` meldt beschikbaarheid, open maar gemelde posten en wie geen jaarcijfers heeft.

## Vergelijking vóór en na

De 28 leveringen uit de [bronproef](../bronproef.md), laatste vijf boekjaren: 18 ondernemingen, 90 bedragen per regel.
Volledig / grens / open:

| | Vóór | Na |
|---|---:|---:|
| Omzet | 74 / 0 / 16 | 85 / 0 / 5 |
| Bedrijfsresultaat | 75 / 0 / 15 | 80 / 0 / 10 |
| Investeringen | 29 / 0 / 61 | 42 / 34 / 14 |
| Leases | 43 / 0 / 47 | 43 / 0 / 47 |

Air Liquide staat hier los van: de omzet ging van vijf open jaren naar vijf bedragen. Over alle jaren verdween of
wijzigde geen jaarbedrag van omzet, resultaat, investeringen, leases of kas na leases en rente. De banken en
verzekeraars zijn gelijk. Tussenstanden na alleen materiële aankopen maakten plaats voor een volledig bedrag of een
grens. Bij Heineken staan ontvangsten van 31 tot 96 miljoen per jaar nu als niet in te delen in plaats van nul.

**TotalEnergies en Disney.** Het verschil met EODHD zit in de afbakening, niet in de bron.

| Marge | AIMM | Met het resultaat van EODHD | Oorzaak |
|---|---|---|---|
| TotalEnergies 2021 / 2022 / 2023 | 12,9% / 17,5% / 15,3% | 20,8% / 23,8% / 20,5% | EODHD trekt afschrijvingen en waardeverminderingen (13.556 in 2021 en 12.762 in 2023, miljoen USD) en overige posten niet af. Voor 2021 en 2023 sluit dit exact aan |
| Disney 2023 / 2024 | 5,7% / 9,1% | 10,1% / 13,0% | EODHD laat herstructurering en waardeverminderingen buiten het resultaat (3.892 in 2023, miljoen USD) |

De marge van AIMM is dus bij TotalEnergies de marge na afschrijvingen. Bij Disney drukken bijzondere lasten haar in
2023 en 2024; de stijging naar 13,8% in 2025 is daardoor deels herstel en niet alleen een betere bedrijfsvoering.

## Bewijs

- Herhaal de telling met `Broncache.selectie("proef-09k-28", …)` en de SHA-256 uit de bronproef, via `normaliseer`
  en `analyseer`, op de startversie en op deze versie.
- Schermproef in de testomgeving met negen ondernemingen, breed en op 390 pixels.
- Backendtests: 86 geslaagd, 4 databasetests overgeslagen in deze losse proef. TypeScript foutloos.
  Architectuurcontrole zonder schendingen. `opslagcontrole.sh`: 33 van 33 groen.
- Losse omzet, via `_jaar` op sluitende IFRS-staten met 100 contractomzet en 60 kostprijs. Beide laten omzet en marge
  open: 40 brutowinst, 25 verkoopomzet en 45 lasten; en 30 beheerskosten, 10 eigen kernresultaat en daarna 10
  huuromzet. Dat geldt ook voor 10 huuromzet binnen 12 overige baten, met en zonder gemelde brutowinst. Met alleen
  een boekwinst in de overige baten, zonder losse omzet, of met een losse bate ná het bedrijfsresultaat,
  is de omzet 100.
- `test_gemelde_posten.py` bewaakt twee risico's die in het scherm niet opvallen: een te hoge omzet en een grens die
  als volledig bedrag of overschot telt. Twee bestaande tests volgen nu de grens in plaats van de tussenstand.

## Grenzen

- **NextEra** blijft geheel open: de levering heeft geen groepsstaat. De gemelde omzet van 27.412 is wel te zien.
- **Air Liquide 2022–2024** krijgt een voorbehoud door twee eigen kostenposten die alleen aan "kosten naar aard" zijn
  verankerd. AIMM kan niet uitsluiten dat daar belasting in zit.
- **Investeringen blijven open** bij LVMH (geen afzonderlijke aankooppost), Disney 2022, Iberdrola 2023 en Philip
  Morris 2021–2022. De gemelde posten staan in beeld.
- **Kas na leases en rente blijft open** bij Sligro 2022–2024, omdat een niet ingedeelde post ook ontvangen rente kan
  bevatten.
- De controle op losse omzet geldt alleen voor de nieuwe route. De bestaande omzetkeuze bleef gelijk, zoals de spec
  vraagt. In de 29 leveringen wijst de controle daar geen losse omzetpost aan.
- De voorbeelden met losse omzet zijn geconstrueerd; in de echte leveringen komt het geval niet voor. AIMM ziet
  alleen onderdelen die de rekenrelaties van de groepsstaat zelf tonen, niet die in een aparte toelichting.
- Een eigen post zonder verankering en een begrip buiten de koppeltabellen meldt AIMM niet als gemeld bij omzet of
  resultaat.
- In de rendementsgrafiek kan het label van een negatief rendement het jaartal raken. Dat bestond al en is nu bij
  Ford 2025 zichtbaar.

<!-- promptmanager-loop-run-trace run=698 -->
## Runspoor AIMM #103

Dit runspoor vat het opgeslagen bewijs van AIMM #103 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #103
- Keten: `Implementation`
- Branch: `delivery/run-698-09k-gemelde-posten-gebruiken` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `a6e553765a1c`, spec `829c6cd1c625`

### Release

- Releasecommit: `779a9e3ced48`
- Mergecommit: `d27638b498ed`
- Gedeployde commit: `d27638b498ed`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a6e553765a1c`, spec `829c6cd1c625`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a6e553765a1c`, spec `829c6cd1c625`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `a6e553765a1c`, spec `829c6cd1c625`
- Eerdere controlerondes: 3

### Hoofdbranch

- Hoofdbranch `ca93adeb4833` samengevoegd vóór de review: merge `47eb5496c716`
- Controles op het samengevoegde resultaat (item #12092): uitkomst green
- Hoofdbranch `3d1e128a5f34` samengevoegd vóór de review: merge `505ce8700ff3`
- Controles op het samengevoegde resultaat (item #12108): uitkomst green
- Hoofdbranch `0af7285ddbdd` samengevoegd vóór de review: merge `dc7f2b687927`
- Controles op het samengevoegde resultaat (item #12116): uitkomst green
- Hoofdbranch `4b8e2605661f` samengevoegd na de acceptatie: merge `779a9e3ced48`
- Controles op het samengevoegde resultaat (item #12130): overgenomen van item #12116, de hoofdbranch bracht alleen Markdown

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `46ef4d43bdd4`, spec `829c6cd1c625`, bevindingen: 3
  - hoog: Bij een gemelde brutowinst stopt de nieuwe omzetcontrole daar en negeert zij afzonderlijke omzet verderop in het bedrijfsresultaat: een sluitende groepsstaat met 100 contractomzet, 60 kostprijs, 40 brutowinst, 25 afzonderlijke verkoopomzet en 45 bedrijfslasten geeft in '\_jaar' ten onrechte 100 omze…
  - hoog: De controle op extra ontvangsten loopt vóór de verwerking van IFRS-dividenden en houdt daardoor bij Iberdrola 2024 en 2025 de kasvergelijking ten onrechte open wegens mogelijk extra dividend, hoewel de groepsstaat 61 en 63 miljoen EUR dividend al operationeel verwerkt en de rente afzonderlijk meldt…
  - middel: De periodebalk presenteert de verdelingspercentages zonder grens in de legenda en de schermlezertekst, waardoor bij Alphabet 2021–2025 de aandelen van investeringen en resterende kas als 40% en 59% verschijnen terwijl de opgeslagen analyse voor deze bedragen respectievelijk minstens en hoogstens vo…
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `fc6768d9f1ca`, spec `829c6cd1c625`, bevindingen: 1
  - hoog: De controle stopt ook bij een eigen tussentotaal dat aan bedrijfsresultaat is verankerd, waardoor '\_jaar' bij een sluitende IFRS-groepsstaat met 100 contractomzet, 60 kostprijs, 30 beheerskosten, 10 kernbedrijfsresultaat en daarna 10 afzonderlijke huuromzet ten onrechte 100 omzet en 20% marge oplev…
  - Tegelijk met de controles (item #12100): controles green in 41 s, review in 101 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `fc74593a6f13`, spec `829c6cd1c625`, bevindingen: 1
  - hoog: De reparatie volgt het eigen kernresultaat nu correct, maar '\_positief' stopt bij een bekende overige batenpost zonder haar onderdelen te controleren: bij een sluitende IFRS-groepsstaat met 100 contractomzet, 60 kostprijs, 30 beheerskosten en daarnaast 12 overige baten bestaande uit 10 aan omzet ve…
  - Tegelijk met de controles (item #12108): controles green in 50 s, review in 77 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `a6e553765a1c`, spec `829c6cd1c625`, bevindingen: geen bevindingen

### Acceptatieproeven

- Versie `dc7f2b687927`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 16:50:44: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
