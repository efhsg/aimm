# Mijn aandelen toont seconden lang “Laden…”

## Symptoom en bronproef

Live app op 28 december 2026, rond 22:40, met twaalf aandelen. Bij elke opening van Mijn
aandelen staan de namen er meteen, maar rendement, koers / winst en beslissing verschijnen
pas na seconden. Tot dan lees ik in elk vlak “Laden…”.

**Gemeten in de browser**, tien keer na elkaar, zonder andere handeling:

- `GET /api/v1/aandelen` antwoordt in 0,15 tot 0,28 seconde.
- `GET /api/v1/aandelen/standen` antwoordt in 2,8 tot 8,0 seconde. De machine draaide intussen
  ook andere lussen; dat verklaart de uitschieters, niet de ondergrens.

**Gemeten in de API-container**, alleen lezend, met de functies van `backend/aimm/app.py` op
`main` (commit `1d00a47`). `_stand` voor alle twaalf aandelen kost 2,2 seconde, twee keer
achter elkaar gemeten: 2179 en 2238 ms. Per onderdeel, opgeteld over de twaalf:

| Onderdeel van `_stand` | Tijd | Wat het leest | Sinds |
|---|---|---|---|
| `_opgeslagen_verdienkracht` | 902 ms | de volledige uitkomst van Verdienkracht, samen 8,6 MB | eerder |
| `_aan_de_beurt` op alle prijsbestanden | 612 ms | ontleedt de hele koersreeks, samen 17,9 MB | AIMM #271 |
| `_opgeslagen_prijs` | 527 ms | de volledige uitkomst van Prijs, samen 4,4 MB | AIMM #273 |
| `Prijzen.bronnen` | 137 ms | haalt die 17,9 MB uit de database | AIMM #271 |
| `Prijzen.koers` | 22 ms | alleen de koers uit de uitkomst | eerder |
| `analyse.kwaliteit` en `analyse.prijsindicator` | 5 ms | rekenen op wat al gelezen is | |

De server leest dus megabytes per aandeel om er een handvol velden uit te halen: één
rendement met zijn boekjaren, één koers / winst, en het antwoord op de vraag of de koers aan
bijwerken toe is. `Prijzen.koers` laat zien dat een gericht veld in 2 ms per aandeel te lezen
is. De twee stappen van vandaag voegden samen 1,3 seconde toe aan een lezing die al 0,9
seconde kostte.

Het scherm leest de standen bij elke opening, en opnieuw nadat een uitkomst is aangevuld.

## Gewenst gedrag

Mijn aandelen toont rendement, koers / winst en beslissing vrijwel direct na de namen. Met
twaalf aandelen antwoordt `GET /api/v1/aandelen/standen` op een rustige machine binnen een
halve seconde, en de tijd groeit niet met de lengte van de koershistorie of het aantal
boekjaren van een aandeel.

Het antwoord zelf verandert niet: voor dezelfde opgeslagen gegevens geeft de server veld voor
veld dezelfde standen als nu, ook voor een aandeel zonder koers, zonder jaarcijfers, met een
leesfout, met een beslissing en met een uitkomst die nog wordt aangevuld. De ophaalregel van
Prijs blijft dezelfde regel op dezelfde plek; alleen wat de server ervoor leest, wordt minder.

De modulegrenzen blijven: alleen Opslag leest de tabellen, Analyse beslist wat de indicatoren
zijn, en het lezen van de standen haalt niets op en rekent niets opnieuw. De bouwer kiest hoe.

## Acceptatie

1. Meet in de eigen testomgeving, met dezelfde opgeslagen gegevens vóór en na het herstel, het
   antwoord van `GET /api/v1/aandelen/standen`. Het is veld voor veld gelijk. Doe dit met
   minstens: een aandeel met alle gegevens, een bank, een aandeel zonder opgeslagen koers, een
   aandeel zonder jaarcijfers en een aandeel met een actieve beslissing.
2. Meet op dezelfde gegevens de tijd van `_stand` voor alle aandelen, vóór en na. Na het herstel
   kost het per aandeel hoogstens een vijfde van vóór, en geen onderdeel leest nog een volledig
   prijsbestand of een volledige uitkomst om er één veld uit te halen.
3. Verdubbel in een proef de koershistorie van één aandeel: de tijd van zijn stand verandert
   niet merkbaar.
4. Open Mijn aandelen op 1280 × 800 en op 375 × 812. Rendement, koers / winst en beslissing
   staan er zonder dat ik seconden “Laden…” lees. Koersen bijwerken, sorteren, het venster
   achter ⋮ en Prijs werken als voorheen.
5. Live, na de oplevering, antwoordt `GET /api/v1/aandelen/standen` met twaalf aandelen op een
   rustige machine binnen een halve seconde.

## Reparatie

**Besluit.** Naast elke bewaarde reeks, uitkomst en elk koersbestand staat voortaan een korte `kern`. De lijst leest alleen
die. Een SQL-selectie van velden viel af: Opslag mag volgens A1 geen velden uit andermans uitkomst lezen, en PostgreSQL
pakt daarbij toch het hele document uit.

**Oorzaak.** `_stand` gebruikte de leesroutes van de volledige schermen. Per aandeel las de server alle jaarcijferreeksen
twee keer, plus de uitkomsten van Verdienkracht en Prijs, de prijsgegevens en alle prijsbestanden. Daarna berekende hij een
versiekenmerk en controleerde hij bronbestanden voor een opmerking. De lijst gebruikt geen van beide.

Dezelfde fout zat in `POST /koers`. Elke opening vraagt die voor elk aandeel. Ook zonder iets op te halen las de server dan
drie keer alles, samen 8,5 s rekentijd. Wie de lijst kort daarna opnieuw opende, wachtte daar 0,4 tot 0,9 s op. Dat bleek
pas in de browser, nadat `_stand` zelf al snel was.

**Herstel**

- De eigenaar bepaalt de kern: `normalisatie.kern` en `bronkern` (eerste en laatste koersdag), `analyse.kern`, `prijskern` en
  `gegevenskern`. Opslag bewaart haar als geheel, in dezelfde opdracht als het origineel. Ze kan dus niet achterlopen.
- `_stand` gebruikt dezelfde regels als voorheen op die kern: `melding`, `prijsreeks`, `prijs_verouderd`, `jaarverslag` en
  `_aan_de_beurt`. De ophaalregel van Prijs staat nog op dezelfde plek.
- Bij elke start maakt de server alle kernen opnieuw uit de originelen (`vul_kernen`). Dat dekt bestaande gegevens, een
  teruggezette back-up en een eerdere versie die intussen schreef. Ontbreekt een kern, dan meldt de lijst dat veld als
  niet te lezen.
- `POST /koers` en het aanvullen daarna stellen eerst op de kernen vast of er iets te doen is (`_bijgewerkte_prijskern`), met
  dezelfde regels. Zo niet, dan zijn ze klaar. Zo wel, dan volgt de bestaande route ongewijzigd. Vraagt de ophaalregel meer
  dan een kern bevat, zoals bij een wisselkoers van meer dan een uur oud, dan leest de server alleen dat bestand.
- `Prijzen.koers` is vervallen, en daarmee een van de bekende afwijkingen van A1 (`regels.toml`, roadmap).

**Routes die een kern schrijven.** `werk_bij` (openen, verversen, start, klaarzetten), `_bereken_prijs` (Prijs openen, koers
bijwerken, aanvullen, start), het bewaren van prijsbestanden door Prijs en door Verdienkracht, en `beperk_tot_bewijs` bij
opruimen, dat de kern wist.

**Bewijs**, in de eigen testomgeving met dertien aandelen: twaalf leveringen uit de broncache met koersen van EODHD, en
Sligro zonder jaarcijfers. BAC en NKE hebben een actieve beslissing, HEIA had geen koers.

| Proef | Uitkomst |
|---|---|
| `_stand` voor alle aandelen | 1927 ms vóór, 54 ms na (mediaan van vijf); elk aandeel hoogstens een vijfde |
| Antwoord vóór en na | veld voor veld gelijk |
| `GET /standen` bij acht keer direct heropenen in de browser | 124 tot 194 ms; uitkomsten binnen 0,25 s na de namen |
| Hetzelfde terwijl andere lussen de machine vol belastten (load 16 à 18) | 292 tot 476 ms |
| `POST /koers` met aanvullen, niets op te halen | 8,5 s rekentijd vóór, 0,7 s na voor alle aandelen |
| Koershistorie van GPC van 11.791 naar 23.582 dagen | drie metingen, van 7,8 naar 5,5, 10,0 naar 11,3 en 21,1 naar 17,5 ms: verschil binnen de ruis |
| Standen, oude en nieuwe code op 23 toestanden | alle gelijk |
| `POST /koers`, oud en nieuw op 7 toestanden, elk 39 stappen | zelfde antwoord, bronvragen en herberekening |
| Kern van alle 20 leveringen van `loop-65` | zelfde indicator, verwachting en laatste boekjaar als de hele uitkomst |
| 1280 × 800 en 375 × 812 | rendement, koers / winst en beslissing staan er; koersen bijwerken, sorteren, ⋮ en Prijs werken |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | groen: 485 tests, geen schendingen, 37 van 37 leveringen |

De toestanden: vier andere kloktijden, koers van gisteren, geen koersbestand, prijsgegevens of prijsuitkomst, opvraag bezig of
mislukt, ontbrekend bronbestand, verouderde reeks met en zonder leesbare bronnen, andere analyseversie, een nieuwere
levering (niet gekozen, onvolledig, gekozen, zonder jaren, zonder reeks), herberekening via de schrijfroutes en opruimen.

Eén regressiecontrole is toegevoegd aan een bestaande test: de kern geeft dezelfde herkomst van Prijs als de hele reeks.
Anders verdwijnt koers / winst ongemerkt of blijft een oude staan.

**Grenzen**

- De live meting uit punt 5 kan pas na de oplevering.
- Zijn er wel koersen op te halen, dan deelt de lijst de server met dat rekenwerk. Bij heropenen tijdens die ronde duurde de
  lezing op een drukke machine 0,3 tot 1,3 s. De eerste lezing gaat aan die ronde vooraf.
- De start duurt langer: het vullen kostte hier 2,4 seconde en groeit met het aantal leveringen.
- Is een reeks na een nieuwe versie nog niet bijgewerkt, dan leest de lijst net als voorheen de bronbestanden om te zien of
  dat kan. Dat duurt tot het bijwerken na de start klaar is, of zolang een bronbestand onleesbaar blijft.
- Wie een origineel rechtstreeks in de database wijzigt, ziet dat in de lijst pas na een herstart.

### Herstel van R1-F1: één gebrek verborg ook wat wel leesbaar was

**Wat er misging.** Miste de opgeslagen uitkomst van Prijs één veld, dan verdween naast koers / winst ook de leesbare koers uit
de lijst. De proef met één beschadigd veld per keer liet meer zien: een gebrek in de jaren van een reeks verborg rendement
én koers / winst, terwijl de startversie beide toonde. Ook had zo'n gebrek het bewaren van een nieuwe uitkomst tegengehouden.

**Oorzaak.** De kern was deels een berekening en veronderstelde gave gegevens. Mislukte één onderdeel, dan was er geen kern en
dus geen enkel veld. De startversie las elk veld apart.

**Herstel.** De kernen van reeks, prijsgegevens en Prijs zijn nu zuivere selecties (`brondata.kies`). Die rekenen en keuren niet: wat
ontbreekt of een andere vorm heeft, blijft zo. `prijsindicator` en de andere regels beslissen pas bij het lezen, zoals in de
startversie. Alleen de indicator voor kwaliteit blijft vooraf berekend. Lukt dat niet, dan ontbreekt hij in de kern: de uitkomst
wordt wel bewaard en de lijst meldt alleen dat veld. Dit vervangt wat hierboven staat over de indicator in `prijskern`.

**Bewijs**, startversie en deze versie in één proces op dezelfde testdatabase:

| Proef | Uitkomst |
|---|---|
| 42 velden in de vier opgeslagen documenten, elk weg, null of tekst, bij AD, BAC, NKE en TTE: 504 vergelijkingen | geen verschil; vóór dit herstel tientallen, waaronder het geval van AD.AS |
| Standen op 13 gave of gewone afwijkende toestanden, alle dertien aandelen | geen verschil |
| `POST /koers` en aanvullen, nu en een dag later | zelfde antwoord, bronvragen en herberekening |
| Kern van alle 20 leveringen van `loop-65` | zelfde antwoorden als het origineel |
| `_stand`, oud en nieuw om en om gemeten | 1203 en 50 ms; per aandeel hoogstens 0,13 van de oude tijd |
| `GET /standen` in de browser, zes openingen op beide formaten | vijf keer 86 tot 173 ms, één keer 2126 ms |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | groen: 486 tests, geen schendingen, 37 van 37 leveringen |

Nieuw is één kleine test: een gebrek in Prijs laat de koers in de kern staan en komt pas boven bij koers / winst.

**Grens.** De uitschieter van 2126 ms viel na middernacht, toen alle koersen aan de beurt waren. Heropenen tijdens die ronde kan
dus langer duren dan de eerder genoemde 1,3 s. De eerste lezing van de dag gaat aan die ronde vooraf.

<!-- promptmanager-loop-run-trace run=878 -->
### Runspoor AIMM #283

Dit runspoor vat het opgeslagen bewijs van AIMM #283 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #283
- Keten: `Bugfix`
- Branch: `delivery/run-878-standen-lezen-traag` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `faa9e2c7d966`, spec `d6330c91dc92`

#### Release

- Releasecommit: `3d73a37f0dae`
- Mergecommit: `f1783160c2ec`
- Gedeployde commit: `f1783160c2ec`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `faa9e2c7d966`, spec `d6330c91dc92`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `faa9e2c7d966`, spec `d6330c91dc92`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `faa9e2c7d966`, spec `d6330c91dc92`
- Eerdere controlerondes: 1

#### Hoofdbranch

- Hoofdbranch `bcaf25a0fe08` samengevoegd vóór de review: merge `afea54df69ea`
- Controles op het samengevoegde resultaat (item #15006): uitkomst green
- Hoofdbranch `763c9a8d71d3` samengevoegd vóór de review: merge `1f0507a9da8e`
- Controles op het samengevoegde resultaat (item #15014): uitkomst green
- Hoofdbranch `daee4d72972a` samengevoegd na de acceptatie: merge `3d73a37f0dae`
- Controles op het samengevoegde resultaat (item #15021): overgenomen van item #15014, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `40b9badbb5ec`, spec `d6330c91dc92`, bevindingen: 2
  - hoog: Bij een gesimuleerde ontbrekende koers\_winst in de opgeslagen uitkomst van AD.AS behield de startversie de leesbare koers van € 36,49 en meldde alleen prijs als fout, terwijl de gezamenlijke kern mislukt en de nieuwe lijst ook de koers verbergt, in strijd met de vereiste veldgelijkheid en het behou…
  - middel: Bij iedere opening leest de snelle route voor elk aandeel en elke aanvulstap alle rentebestanden volledig, ook wanneer uitsluitend de koers of FIRDS wordt gecontroleerd en de ophaalregel alleen het tijdstip nodig heeft, wat bij de dertien aanwezige aandelen ruim 1,3 MB overbodige overdracht per ron…
  - Tegelijk met de controles (item #15006): controles green in 206 s, review in 77 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `faa9e2c7d966`, spec `d6330c91dc92`, bevindingen: 1
  - middel: Bij dertien echte aandelen las '\_stand' de twaalf beschikbare verzamelingen van jaarcijferkernen elk tweemaal en de koerscontrole elk driemaal, samen circa 984 kB herhaalde JSON-verwerking die binnen dezelfde handeling vermijdbaar is met behoud van afzonderlijke foutafhandeling en zonder aantoonbaa…
  - Tegelijk met de controles (item #15014): controles green in 207 s, review in 106 s

#### Acceptatieproeven

- Versie `1f0507a9da8e`: AKKOORD

#### Eigenaarsbesluiten

- 2026-12-28 23:46:53: beschermde paden geaccepteerd: `scripts/architectuur/regels.toml`
- 2026-12-29 00:21:56: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
