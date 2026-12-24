# Opnieuw ophalen mislukt bij een traag ESEF-register, terwijl de bron niets heeft gewijzigd

## Symptoom

Op 24 december 2026 kiest de belegger **Opnieuw ophalen** bij Ahold Delhaize (AD.AS) en bij
Shell (SHELL.AS). Na acht tot tien minuten meldt Verdienkracht bij Ahold Delhaize:

> Jaarcijfers vernieuwen mislukt. De nieuwste levering is niet gekozen. Wel gepubliceerd, maar
> niet op te halen bij het ESEF-register: jaarverslag 2025 (NL), jaarverslag 2024 (NL),
> rapportpakket 2023 (NL), jaarverslag 2022 (NL) en jaarverslag 2021 (NL). […] opgehaald op
> 19 december 2026 om 02:51. Nieuwe verslagen volgen na een geslaagde verversing.

De cijfers blijven die van de oudere levering. Dat is juist. Maar de belegger krijgt niets van
wat de verversing wel had kunnen brengen:

- **Nu: de namen in de kaart "Waardoor verschilt de kas van de winst?"** De labelbestanden van
  de IFRS-taxonomie kwamen binnen, maar horen bij de levering die niet is gekozen. Post 2 van
  Shell heet daardoor nog
  `AdjustmentsForDepreciationAndAmortisationExpenseAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss`.
- **In het voorjaar van 2027: het jaarverslag over 2026.** Hapert het register dan, dan komt
  ook het nieuwe verslag niet in de cijfers, want de levering mist dan oudere verslagen.

Kwaliteit en prijs rusten op het nieuwste jaarverslag. Het tweede punt weegt daarom het zwaarst.

## Oorzaak

Verversen haalt elk verslag opnieuw op, ook als de bron het ongewijzigd noemt.

- [`lever`](../../../../backend/aimm/bronlevering.py) vraagt bij verversen de volledige levering
  op. [`esef.levering`](../../../../backend/aimm/ophalen/esef.py) haalt per verslag het
  feitenbestand en het rapportpakket bij het register (filings.xbrl.org).
- [`haal`](../../../../backend/aimm/ophalen/web.py) wacht 60 seconden en probeert het één keer
  opnieuw. Komt een bestand dan niet, dan ontbreekt het in de levering. Dat is zo bedoeld:
  Normalisatie ziet aan het register wat ontbreekt.
- [`gegevensbasis`](../../../../backend/aimm/normalisatie/__init__.py) laat een levering met een
  onbereikbaar bestand geen vollediger levering verdringen. Die bescherming is goed en blijft.

Elk deel doet wat het moet. Samen maken zij de verversing zo zwak als de traagste download,
terwijl de bron zelf zegt dat er niets te halen valt: het register meldt per verslag de
SHA-256 van het rapportpakket, en de broncache bewaart elk bestand onder zijn SHA-256.

De SEC heeft dezelfde opbouw: [`Sec.bijlagen`](../../../../backend/aimm/ophalen/sec.py) haalt bij
elke verversing de bijlagen van elke indiening opnieuw, en wat niet te bereiken is, ontbreekt.
Vandaag leverde de SEC wel.

## Bronproef

Gelezen op 24 december 2026 in de gedeelde broncache: de leveringen van vandaag in het
register, de levering van Shell van 22 december en de vaste lijst `loop-65`.

| | Shell | Ahold Delhaize |
|---|---|---|
| Verslagen in het register van vandaag | 10 (GB en NL, 2021–2025) | 5 (NL, 2021–2025) |
| Bestanden die het register noemt | 20 | 10 |
| Daarvan al in de broncache | 20 (levering 22 december) | 10 (`loop-65`, 20 december) |
| Pakket-hash van het register gelijk aan het bewaarde pakket | 10 van 10 | 5 van 5 |
| Verslag vandaag exact zo beschreven als bij de eerdere levering | 10 van 10 | niet vergeleken |
| Vandaag binnengekomen | 6 van 20 | 5 van 10 (14:09) en 1 van 10 (14:20) |
| Vandaag opnieuw gehaald en byte-gelijk aan het bewaarde bestand | 6 van 6 | niet vergeleken |

"Exact zo beschreven" betekent: alle velden van het register gelijk, waaronder `sha256`,
`processed`, `json_url` en `package_url`.

De verversing van Shell liep van 14:10 tot 14:19. De levering legt per bestand vast wanneer
de opvraag begon. Tussen twee opvragen bij het register zat één tot tweeënhalve minuut. De
labelbestanden van de IFRS-taxonomie (2021-03-24, 2022-03-24 en 2024-03-27) kwamen alle drie
binnen. De verslagen over 2021 en 2023 kwamen niet, en van de Nederlandse pakketten alleen het
feitenbestand over 2022.

Had de verversing gebruikt wat de bron ongewijzigd noemt, dan had zij geen enkel verslag
hoeven halen. Zij was dan volledig geweest, mét de labels.

Niet nagelezen: of een indiening bij de SEC na publicatie nog kan wijzigen. De bestandsnaam
begint met het indieningsnummer (`0001065280-26-000034_cal.xml`).

## Gewenst gedrag

1. **Verversen raadpleegt de bron, zoals nu.** De lijsten en alles wat kan wijzigen worden
   opnieuw opgehaald: EODHD, GLEIF, het ESEF-register, en bij de SEC de cijfers, de namen en
   de lijst van indieningen.
2. **Een verslag dat de bron ongewijzigd noemt, komt uit de broncache.**
   - *ESEF.* Het rapportpakket geldt als ongewijzigd als de broncache een bestand heeft met de
     SHA-256 die het register nu voor dat verslag meldt. Het feitenbestand heeft geen eigen
     hash. Het geldt als ongewijzigd als het register het verslag exact zo beschrijft als bij
     de levering waarin het feitenbestand staat.
   - *SEC.* Dezelfde regel voor de bijlagen van een indiening, op het indieningsnummer. De
     bouwer onderbouwt eerst met de documentatie van de SEC dat een indiening niet wijzigt.
     Lukt dat niet, dan blijft de SEC zoals zij is en meldt het verslag dat.
3. **Wat ontbreekt of gewijzigd is, wordt opgehaald.** Dat geldt voor een nieuw verslag, een
   verslag met een andere hash of beschrijving, een bestand dat eerder onbereikbaar was, een
   bewaard bestand dat niet te lezen is, en de labelbestanden.
4. **De bescherming en de melding blijven.** Lukt het ophalen van wat nodig is niet, dan
   verdringt de levering geen vollediger levering en verschijnt de bestaande melding.
5. **De ophaaltijden blijven waar.** Een hergebruikt bestand houdt zijn eigen ophaaltijd. De
   levering telt als ververst op het moment van de verversing: zij moet de oudere kunnen
   verdringen en het scherm toont de nieuwe datum.
6. **Binnen de architectuur.** Alleen `lever` start het ophalen. Alleen Opslag leest de cache
   en controleert elk bestand bij het lezen. Ophalen leest geen cache; de applicatie geeft
   door wat Opslag heeft. Hergebruik berust alleen op een hash of een vaste aanduiding van de
   bron zelf, nooit op naam, datum of onderneming. Geen nieuwe bron, geen extra
   herhaalpogingen en geen samenvoegen van leveringen.

**Besluit van Erwin.** De [architectuur](../../../../CLAUDE.md#architectuur) zegt dat de
applicatie een levering hergebruikt "behalve bij uitdrukkelijk verversen". Dit rapport leest
dat als: bij verversen beslist de bron opnieuw wat geldt. Een bestand dat de bron zelf
ongewijzigd noemt, is dan geen oud gegeven. Erwin stond die lezing op 24 december 2026 toe.
De bouwer legt haar in één zin in de architectuur vast en wijzigt daar verder niets.

Wat de bouwer aantreft: `lever` kent bij verversen de bestaande levering al
(`opslag.beschikbaar`). `Broncache.heeft(digest)` zegt of een bestand met die hash er staat.
Het register van de eerdere levering staat als bestand `ESEF-register` in die levering.

## Acceptatie

1. **Zonder de verslagen van het register.** Neem de bewaarde leveringen van Shell en Ahold
   Delhaize en het register van vandaag uit de broncache. Laat de bron alleen de lijsten en de
   labelbestanden leveren en elk verslag weigeren. De verversing levert dan een volledige
   levering: 20 van 20 bestanden bij Shell en 10 van 10 bij Ahold Delhaize uit de broncache,
   geen enkel verzoek om een verslag. Normalisatie kiest haar als gegevensbasis.
2. **Op het scherm.** Kies bij Shell **Opnieuw ophalen**. Binnen drie minuten staat er
   "Opgehaald op" met de datum van vandaag, zonder de melding uit het symptoom. In de kaart
   "Waardoor verschilt de kas van de winst?" begint post 2 met "Adjustments for depreciation
   and amortisation expense and impairment loss". De bedragen zijn ongewijzigd: 117.780,
   265.259 en +147.479 miljoen USD. Bij Ahold Delhaize draagt post 1 dezelfde naam en blijven
   de bedragen 10.694, 31.257 en +20.563 miljoen EUR. Is het register zelf onbereikbaar, dan
   volstaat proef 1.
3. **Tegenproef, de kleinste essentiële test.** Meldt het register voor één verslag een andere
   SHA-256 of een andere beschrijving, dan haalt de verversing dat verslag op. Lukt dat niet,
   dan ontbreekt het en blijft de oudere levering gelden met de melding.
4. **Geen andere uitkomst.** `sh scripts/vergelijk.sh <startcommit>` toont op de vaste lijst
   en het register geen verschil in jaarcijfers of analyse.

## Buiten deze reparatie

- **Het register sneller of betrouwbaarder maken.** Geen langere wachttijd, geen extra
  pogingen, geen tweede bron.
- **De onvolledige leveringen van vandaag** in het register. De bestaande opruimregels gelden.
- **Verversen zonder klik**, bijvoorbeeld als alleen een labelbestand ontbreekt.
- **Nederlandse labels** van de IFRS-taxonomie.

## Reparatie

**Oorzaak.** Ophalen kende bij een verversing alleen de lijst van de bron en niet wat Opslag al had. Het kon
daardoor niet vaststellen dat een verslag ongewijzigd was.

**Herstel.** `lever` vraagt Opslag om de eerdere leveringen van de onderneming (`eerdere`) en geeft die door aan
Ophalen. Alle leveringen tellen: uit het register, de vaste lijsten en de database, ook als ze niet zijn gekozen. Een
verslag dat een onvolledige verversing wel binnenhaalde, hoeft dus niet opnieuw. Opslag leest en controleert elk bestand.

- *ESEF.* Het pakket komt uit de cache op de SHA-256 van het register. Het feitenbestand komt uit een levering waarvan
  het register alle velden van het verslag gelijk beschrijft. Is hetzelfde pakket in meer landen ingediend, dan volstaat
  één bewaard exemplaar en volgt pas daarna een opvraag.
- *SEC.* De bijlagen komen uit de cache op het indieningsnummer, ook die van tussentijdse berichten. De index wordt
  alleen gevraagd als een bijlage ontbreekt. Is de index onbereikbaar, dan blijven de bewaarde bijlagen in de levering.
- Een hergebruikt bestand houdt zijn ophaaltijd. De levering telt als ververst door de nieuwe lijsten.
- De lezing van Erwin staat in één zin in `CLAUDE.md`. Normalisatie en de keuze van de gegevensbasis zijn ongewijzigd.

**Onderbouwing SEC.** De [EDGAR PDS Technical Specification](https://www.sec.gov/files/edgar/pds_dissemination_spec.pdf)
zegt over correcties na acceptatie: "No document text is updated in a PAC". Ze raken alleen kopgegevens, het
formuliertype of een verwijdering. Een [tekstwijziging vraagt een nieuwe indiening](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/correct-or-delete-filing).
Die pagina noemt één uitzondering: in zeer zeldzame gevallen verwijdert of schrapt de SEC zelf (delen van) een indiening.
Sec.gov weigerde het rechtstreeks lezen (HTTP 403). De citaten komen uit zoekresultaten van sec.gov.

### Bewijs

| Proef | Uitkomst |
|---|---|
| Acceptatie 1, via `lever` op de broncache; de bron levert lijsten en labels en weigert elk verslag | Shell 20 van 20 en Ahold Delhaize 10 van 10 uit de cache, geen verzoek om een verslag, nieuwe levering gekozen |
| Dezelfde proef op alle 32 ondernemingen in register en `loop-65` (ook banken, verzekeraars en SEC) | Geen bestand minder dan de grootste eerdere levering, geen verslag of bijlage gevraagd, nieuwe levering steeds gekozen |
| Verschil in jaarcijfers met de eerdere volledige levering | Alleen bij Shell en Ahold Delhaize, en alleen namen van posten |
| Acceptatie 2, echte bronnen in de testomgeving | Beide klaar binnen 36 seconden, zonder melding. "Opgehaald op 24 december 2026". Post 2 van Shell en post 1 van Ahold Delhaize dragen de Engelse naam. Bedragen 117.780, 265.259, +147.479 en 10.694, 31.257, +20.563 |
| Acceptatie 3, andere SHA-256 of andere beschrijving voor 2025, bron weigert | Dat verslag is gevraagd en ontbreekt. De oudere levering blijft, met de melding "jaarverslag 2025" |
| Acceptatie 4, `vergelijk.sh c70415a` | `loop-65`: alles gelijk, 140 van 140 |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | 312 tests geslaagd, A1 zonder bevinding, 36 van 36 leveringen groen (20 lijst, 16 register) |

De blijvende test staat in `test_esef.py`: ongewijzigd, andere hash, andere beschrijving en een onleesbaar bestand.
Bij de proef op het scherm stond de Londense notering van Shell (SHEL.LSE) klaar; de levering is dezelfde als bij SHELL.AS.
`proef_overgang.sh` strandde op de labelopvraag, die haar nabootsing niet kende. Dat is met één regel hersteld.

**Routes.** **Opnieuw ophalen** (scherm en database) en `broncache.sh verversen` lopen beide via `lever`. De eerste is
met echte bronnen beproefd. Van de tweede is de opslagklasse `Gedeeld` beproefd, niet het script zelf.

### Wat open blijft

- **Een beschadigd bestand.** Hoort het bij de gekozen levering, dan stopt de verversing vóór elke opvraag, zoals de
  architectuur vraagt. Hoort het bij een andere levering, dan wordt het opgehaald. Levert de bron dezelfde inhoud, dan
  weigert Opslag die naast het beschadigde bestand te bewaren en mislukt de verversing met die reden. Die bescherming bleef.
- **Labelbestanden** worden bij elke verversing opgehaald, zoals gevraagd. Is de taxonomiesite dan onbereikbaar,
  dan toont de nieuwe levering weer de technische namen. De bedragen blijven gelijk.
- **Een nieuw verslag** moet nog steeds van het register komen. Lukt dat niet, dan blijft de oudere levering gelden.
- **`vergelijk.sh` op het register** is niet gedraaid: het script vergelijkt alleen lijsten. Normalisatie en Analyse
  zijn niet gewijzigd.

### Herstel van R1-F1 en R1-F2

**Gedeelde oorzaak.** `Bewaard` bond een bestand aan een leesfunctie op één vindplaats en ging zo naar Ophalen. Ophalen
startte daardoor leesopdrachten bij Opslag, en één beschadigde vindplaats telde als "niet te lezen", ook als een ander
exemplaar intact was. Voor de belegger betekende dat laatste een onnodige opvraag en mogelijk een onvolledige verversing.

**Herstel.** `Bewaard` is weg. Dit vervangt de werkwijze onder **Herstel** hierboven. De regels voor hergebruik zijn gelijk.

- *Ophalen wijst aan.* `ongewijzigd` krijgt alleen gegevens: de verwijzingen per eerdere levering en de inhoud van hun
  registers. Zij geeft per bestand de verwijzingen terug die volgens de bron nog gelden.
- *De applicatie coördineert.* `_bewaard` in `bronlevering.py` laat Opslag die bestanden lezen en geeft ze mee aan
  `haal_aanvulling`. Elk eerder register wordt eenmaal gelezen.
- *Opslag leest op SHA-256.* `Broncache.lees` zoekt eerst in de gedeelde cache en dan in de lokale. Welke levering of
  vindplaats het bestand noemt, telt niet meer mee.

| Proef | Uitkomst |
|---|---|
| R1-F1: leesopdrachten geteld bij alle 32 ondernemingen | Geen enkele vanuit Ophalen. Elke verwijzing hoogstens eenmaal; een tweede lezing van dezelfde inhoud komt alleen voor als zij onder twee namen staat (Shell, Santander, Nordea, Netflix) |
| R1-F2: `scripts/broncache.py verversen` met lokale cache, daarin Aholds pakket over 2025 beschadigd, bron weigert verslagen | 10 van 10 bestanden, geen verzoek om een verslag |
| Omgekeerd: gedeeld exemplaar beschadigd, lokaal intact (alleen `Broncache.lees`) | Het lokale exemplaar. Zonder lokale cache geen bestand |
| Acceptatie 1 en 3 opnieuw, alle 32 ondernemingen en de tegenproef | Zelfde uitkomst als hierboven |
| Echte bronnen via app en database | SHEL.LSE gereed in 89 seconden, zonder melding, 20 verslagen uit de cache en geen gehaald. Bij AD.AS was het ESEF-register zelf onbereikbaar: de oudere levering bleef, met die reden |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh`, `vergelijk.sh c70415a` | 312 tests geslaagd, geen schendingen, 36 van 36 groen, 140 van 140 gelijk |

De route `broncache.sh verversen` is hiermee ook via het Python-script zelf beproefd, met nagebootste bronnen.
In `test_bronlevering.py` noemt het nagebootste register nu een verslag; het was een losse tekst.

**Grens.** Is het gedeelde exemplaar beschadigd, dan weigert Opslag dezelfde inhoud ernaast te bewaren. De verversing
stopt dan met die reden, ook als het lokale exemplaar intact is. Zie de eerste regel onder "Wat open blijft".

<!-- promptmanager-loop-run-trace run=767 -->
### Runspoor AIMM #172

Dit runspoor vat het opgeslagen bewijs van AIMM #172 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #172
- Keten: `Bugfix`
- Branch: `delivery/run-767-verversen-haalt-ongewijzigde-verslagen` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `0345d0455cfa`, spec `dceb3c49baac`

#### Release

- Automatisch geaccepteerd op 2026-12-24 15:31:25 na een positieve acceptatieproef (item #13178).
- Releasecommit: `ee2e0bb66081`
- Mergecommit: `cefbd9e71e09`
- Gedeployde commit: `cefbd9e71e09`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0345d0455cfa`, spec `dceb3c49baac`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0345d0455cfa`, spec `dceb3c49baac`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `0345d0455cfa`, spec `dceb3c49baac`
- Eerdere controlerondes: 1

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e4f7b0704139`, spec `dceb3c49baac`, bevindingen: 2
  - hoog: Ophalen start via Bewaard.lees zelf synchrone leesopdrachten bij Opslag, in strijd met de onafhankelijke modules uit CLAUDE.md en eis 6, waarbij de proef met Shell bovendien tien keer het eerdere ESEF-register liet lezen en controleren en die met Ahold vijf keer.
  - hoog: De ontdubbeling van leveringen laat een lokale reservekopie de gedeelde cache overschrijven als vindplaats, waardoor bij een gesimuleerde beschadiging van alleen de lokale kopie van Aholds echte rapportpakket over 2025 de verversing het pakket opnieuw vroeg en bij bronweigering slechts 9 van 10 bes…
  - Tegelijk met de controles (item #13166): controles green in 55 s, review in 101 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 8, gecontroleerde versie inhoud `0345d0455cfa`, spec `dceb3c49baac`, bevindingen: 2
  - middel: De vergelijking beperkt zich tot attributes, waardoor een gesimuleerde wijziging van alleen het registerveld id bij een echt Shell-verslag het oude feitenbestand laat gelden ondanks de eis dat alle velden gelijk zijn, al vond ik zo'n wijziging niet in de bewaarde publicaties.
  - middel: Bij Shell leest en controleert de verversing twee identieke feitenbestanden van samen 22,6 MB dubbel onder hun Britse en Nederlandse namen en laat zij vervolgens alle 20 hergebruikte bestanden van samen 525 MB opnieuw door de bewaarroutine controleren, wat extra tijd en geheugen kost zonder het bel…
  - Tegelijk met de controles (item #13173): controles green in 70 s, review in 103 s

#### Acceptatieproeven

- Versie `ee2e0bb66081`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
