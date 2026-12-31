# Een aandeel toevoegen als EODHD het ISIN leeg laat

## Symptoom

Op `b4186399` geeft **Aandeel toevoegen** bij ‘Microsoft’ en beurs ‘Verenigde Staten’ één
primaire treffer in USD. Naast MSFT staat ‘ISIN ontbreekt’. De belegger moet zelf het
nummer achterhalen voordat hij Microsoft kan toevoegen. Dit gebeurt ook met de ticker.

## Oorzaak

EODHD Search geeft voor MSFT.US letterlijk `ISIN: null`, ook bij zoeken op het juiste ISIN.
Fundamentals laat het veld eveneens leeg. De [eerdere reparatie](../zoeken-zonder-isin/report.md)
benut een koppeling die in de andere richting wel werkt. Bij de live proef gaf EODHD
ID Mapping voor US5949181045 precies de juiste Amerikaanse notering en hield
`noteringen.normaliseer` geen ontbrekende velden over. Maar `app.bewijs_isin` gebruikt
deze mogelijkheid alleen als de belegger het volledige nummer invoert. De zoekroute
geeft anders geen bewijs voor de keuze en Mijn aandelen laat de knop Toevoegen weg.

[Deutsche Börse](https://live.deutsche-boerse.com/equity/microsoft-corp) bevestigt het nummer.
[BlackRock](https://www.ishares.com/uk/individual/en/products/251882/ishares-msci-world-ucits-etf-acc-?siteEntryPassthrough=true&switchLocale=y)
toont MSFT en US5949181045 samen. Bij de bronproef gaf de Britse download van
`latest-holdings.csv` HTTP 400 en ontbrak in het Amerikaanse ITOT-bestand de ISIN-kolom.
De bouwer kiest een betrouwbaar bereikbare bron en vermeldt haar dekking en grenzen.

## Gewenst gedrag

Als EODHD bij zoeken op naam of ticker geen ISIN geeft, zoekt AIMM het zelf op bij een
andere betrouwbare bron. De belegger kan vanuit dezelfde zoekactie het aandeel toevoegen
zodra het geldige ISIN eenduidig bij de specifieke notering en aandelenklasse hoort.
De bestaande servercontrole blijft gelden. Alleen een gelijkende naam of ticker volstaat
niet. Geen uitzonderingen per bedrijf.

Bij ontbrekend bewijs, tegenspraak of uitval blijft de onzekere keuze dicht met bruikbare
uitleg. Bevestigde treffers en de bestaande zoekroute op volledig ISIN blijven werken.
Dit herstel betreft de keuze van een notering in Mijn aandelen.

## Acceptatie

Zoek in de testomgeving met echte bronnen op ‘Microsoft’ en beurs ‘Verenigde Staten’.
Kan ik zonder zelf het ISIN in te voeren MSFT.US in USD kiezen en toevoegen en zie ik
na herladen Microsoft met US5949181045?

Zoek ook op ‘GOOG’ in de VS. EODHD geeft zowel GOOG als GOOGL zonder ISIN.
Blijven klasse C (GOOG, US02079K1079) en klasse A (GOOGL, US02079K3059) gescheiden,
ook als voor een van de twee het bewijs wegvalt?

## Reparatie

### Oorzaak

`bewijs_isin` in `backend/aimm/app.py` vulde een leeg ISIN alleen aan als de zoekterm zelf een volledig ISIN was.
Het bewijs, EODHD ID Mapping gevraagd op ISIN, bestond al. Bij zoeken op naam of ticker ontbrak alleen een kandidaat.

### Herstel

`zoek_koppelingen` in `backend/aimm/app.py` zoekt kandidaten en laat elke kandidaat door ID Mapping bevestigen.
Een kandidaat is nooit zelf bewijs. Alleen de exacte noteringscode die EODHD aan het ISIN koppelt, krijgt het.

1. **SEC, voor Amerikaanse noteringen.** De halfmaandbestanden met [mislukte leveringen](https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data)
   noemen per aandelenklasse de ticker en de CUSIP. Het ISIN is `US`, de CUSIP en het controlecijfer. AIMM leest van nieuw
   naar oud, hooguit een half jaar, en stopt zodra elke ticker is gevonden.
2. **ESMA FIRDS, voor wat dan nog open is, op elke beurs van AIMM.** EODHD noemt bij de notering de LEI. FIRDS geeft alle
   ISIN's van aandelen en certificaten van die onderneming.

- Koppelt EODHD een notering aan twee ISIN's, of aan een andere CUSIP dan de SEC noemt, dan blijft zij dicht.
- Valt een bron uit, dan telt wat de andere bron bewijst. De uitleg onderscheidt uitval van ontbrekend bewijs.
- Het scherm vinkt een enige keuze niet meer vooraf aan als ernaast een treffer zonder bewijs staat. Anders stond bij
  zoeken op GOOG de klasse GOOGL klaar zodra het bewijs voor GOOG wegviel. Dit geldt ook bij zoeken op volledig ISIN en
  bij **Beursnotering wijzigen**; daar kost het dan één klik.
- Toevoegen, beurswijziging, ondertekening en de servercontrole zijn verder ongewijzigd.

### Bewijs op 31 december 2026, echte bronnen

| Zoeken | Uitkomst |
|---|---|
| Microsoft, Verenigde Staten, in de browser | `MSFT.US` in USD staat aangevinkt; na toevoegen en herladen staat Microsoft er met US5949181045 |
| GOOG, Verenigde Staten, in de browser | GOOG US02079K1079 en GOOGL US02079K3059 als aparte keuzes, niets vooraf aangevinkt |
| GOOG zonder bewijs, nagebootst in de browser | GOOG dicht met uitleg, GOOGL te kiezen maar niet aangevinkt, Toevoegen uit |
| Microsoft, Xetra en Frankfurt | `MSF.XETRA` en `MSF.F` met US5949181045; certificaat `MSF0.F` houdt CA59516M1041 |
| AYI en Arcutis, beide zonder LEI bij EODHD | Te kiezen; zij staan niet in de twee nieuwste SEC-bestanden, wel in oudere |
| Bank, Verenigde Staten | Van 8 naar 48 van de 50 noteringen te kiezen |
| Energy, Verenigde Staten | Van 6 naar 49 van de 50 noteringen te kiezen |

- Bij geen van de beproefde zoekopdrachten verviel een treffer die al te kiezen was, ook niet bij `AD.AS`, Shopify en Spotify.
- `test_isin_bij_zoeken_op_naam_houdt_klassen_gescheiden` bewaakt met nagebootste antwoorden wegvallend bewijs per klasse,
  tegenspraak, uitval van de SEC en de route via FIRDS.
- `check.sh` (518 tests en TypeScript) en `architectuur.sh` slagen op de eindversie van de code.

### Bronkeuze

Beide bronnen zijn nodig. Van 42 Amerikaanse treffers op Bank zonder ISIN vond FIRDS er 25 en de SEC 40. FIRDS dekt juist
Xetra, Frankfurt, `ASML.US` en `BRK-A.US`. Fondsposities en de SEC-lijst 13(f) noemen geen ticker, alleen een naam. Zij zijn
daarom niet gebruikt.

### Grenzen

- Twaalf SEC-bestanden noemen 92% van de 7.583 tickers op Nasdaq, NYSE en CBOE. De eerste ontbrekende tickers lijken vooral
  preferente aandelen, units en warrants; dat is niet per ticker nagegaan. Met een LEI kan FIRDS er nog een deel van vinden.
- Zonder bewijs blijven onder meer dicht: `NKE.MU`, `UNLYF.US`, `BAC-PL.US`, `ET.US` en certificaten buiten de beurzen van AIMM.
- De bevestiging komt van EODHD. Een fout daar valt alleen op als de SEC een andere CUSIP noemt of EODHD twee ISIN's koppelt.
- Zoeken met een leeg ISIN duurt langer: bij de laatste proef ongeveer 3 tot 4 seconden voor één onderneming en tot
  11 seconden voor een algemeen woord met 50 treffers. Bij een eerdere proef duurde Bank op Frankfurt 15 seconden.
  Bij een trage bron kan het langer duren.
- Uitval van een bron is nagebootst in de test, niet bij de echte bron.
- Een Europese notering van een Amerikaans aandeel is nu ook op naam te kiezen. De eerder vastgestelde grens bij het ophalen
  van haar jaarcijfers hoort bij Normalisatie en is hier niet gewijzigd
  ([zoeken-zonder-isin](../zoeken-zonder-isin/report.md)).

### Herstel van R1-F1: een fout halverwege de SEC-bestanden

**Oorzaak.** De hele reeks SEC-bestanden gold als één vraag. Een fout bij een later bestand wiste daardoor ook de kandidaten uit
de nieuwere bestanden. Beschadigde compressie gaf bovendien `zlib.error`. Die telde niet als uitval en brak de zoekactie af.

**Herstel.** `isins_uit_cusips` in `backend/aimm/noteringen.py` bewaart nu per bestand wat gelezen is. Bij een fout stopt het lezen,
blijven de gevonden kandidaten staan en meldt de functie dat de reeks niet volledig is. Wat nog open is, gaat naar FIRDS.
`_secregels` maakt van elke leesfout van het zipbestand dezelfde uitval. Een half gelezen bestand levert niets.
Dit geldt voor elke zoekactie op naam of ticker met een Amerikaanse notering zonder ISIN. ID Mapping vraagt AIMM al per
ISIN of notering apart op; daar raakt een fout alleen die ene vraag. Zoeken op volledig ISIN en beurswijziging lezen de SEC niet.

**Proef op 31 december 2026.** Bank, Verenigde Staten, met echte bronnen. Alleen de fout is nagebootst. Zonder opzoeken zijn 8
van de 50 treffers te kiezen.

| SEC-bestanden | Te kiezen | Uitleg bij de rest |
|---|---|---|
| Alle leesbaar | 48 | Geen eenduidig bevestigd ISIN |
| Tweede bestand onbereikbaar | 47 | Nu niet op te zoeken, later opnieuw |
| Tweede bestand met beschadigde compressie | 47 | Nu niet op te zoeken, later opnieuw |
| Geen enkel bestand | 33, via FIRDS | Nu niet op te zoeken, later opnieuw |

`test_isin_bij_zoeken_op_naam_houdt_klassen_gescheiden` bevat nu een onbereikbaar bestand, een bestand dat geen zip is en
beschadigde compressie, elk alleen en na een leesbaar bestand. `check.sh` (525 tests en TypeScript) en `architectuur.sh` slagen.

**Open: R1-F2.** Noemt EODHD bij de opvraag op noteringscode zelf een afwijkend ISIN, dan gebruikt AIMM dat niet als tegenspraak.
Die combinatie is bij de onderzochte echte publicaties niet vastgesteld. De opvraag gebeurt bovendien alleen voor noteringen die na de
SEC nog open zijn. Een sluitende toets vraagt dus een extra vraag voor elke treffer en is hier niet toegevoegd.

### Herstel van R2-F1: de lijst met leesfouten was niet volledig

**Oorzaak.** Bij R1-F1 somde AIMM op welke fouten een beschadigd zipbestand geeft. Die aanname klopt niet: een andere
compressiemethode gaf een `OSError`, die niet in de lijst stond. Ook het lezen van FIRDS gebruikte zo'n opsomming.

**Herstel.** `lees_bron` in `backend/aimm/noteringen.py` maakt van elke fout bij het uitlezen van één bronantwoord dezelfde
uitval. De opsommingen zijn weg. De grens ligt om dat ene antwoord: wat eerdere bestanden opleverden en de route via FIRDS blijven
beschikbaar. Zij geldt voor de SEC-bestanden, FIRDS en ID Mapping, ook bij zoeken op volledig ISIN en bij beurswijziging.
Het zoekantwoord van EODHD zelf valt erbuiten: zonder dat antwoord zijn er geen treffers en meldt het scherm dat zoeken is mislukt.

**R2-F2 meegenomen.** Noemt EODHD in het antwoord op noteringscode een afwijkend ISIN, dan blijft de notering nu dicht. Dit
vraagt geen extra opvraag. Het vervangt wat hierboven bij R1-F1 als open staat. De grens blijft dat AIMM deze vraag alleen stelt voor
noteringen die na de SEC nog open zijn; bij de andere vergelijkt het de CUSIP van de SEC met het ISIN van EODHD.

**Proef op 31 december 2026**, echte bronnen, alleen de fout nagebootst:

| Zoeken | Te kiezen zonder opzoeken | Te kiezen nu |
|---|---|---|
| Bank, Verenigde Staten | 8 | 48 van 50 |
| Dezelfde, tweede SEC-bestand met gewijzigde compressiemethode | 8 | 47 van 50 |
| Dezelfde, geen SEC-bestand | 8 | 33 van 50, via FIRDS |
| Bank, Frankfurt | 42 | 49 van 50 |
| Coca, alle beurzen | 16 | 29 van 44 |

- Geen treffer die al te kiezen was, verviel. `MSFT.US`, `MSF.XETRA`, GOOG en GOOGL houden hun eigen ISIN.
- `test_isin_bij_zoeken_op_naam_houdt_klassen_gescheiden` beschadigt nu elk bit van een klein SEC-bestand, één voor één. Het
  lezen breekt nooit af en de kandidaat uit het vorige bestand blijft staan. De test bevat ook het afwijkende ISIN van R2-F2.
- `check.sh` (525 tests en TypeScript) en `architectuur.sh` slagen.

<!-- promptmanager-loop-run-trace run=936 -->
### Runspoor AIMM #341

Dit runspoor vat het opgeslagen bewijs van AIMM #341 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #341
- Keten: `Bugfix`
- Branch: `delivery/run-936-automatisch-isin` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `7083deaee5a7`, spec `c0b0ca097943`

#### Release

- Automatisch geaccepteerd op 2026-12-31 02:19:34 na een positieve acceptatieproef (item #16288).
- Releasecommit: `6c764402a178`
- Mergecommit: `d241385a83a1`
- Gedeployde commit: `d241385a83a1`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `7083deaee5a7`, spec `c0b0ca097943`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `7083deaee5a7`, spec `c0b0ca097943`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `7083deaee5a7`, spec `c0b0ca097943`
- Eerdere controlerondes: 2

#### Hoofdbranch

- Hoofdbranch `e91209ee283c` samengevoegd vóór de review: merge `54df23c614b2`
- Controles op het samengevoegde resultaat (item #16253): uitkomst green
- Hoofdbranch `87195d791a5c` samengevoegd vóór de review: merge `714538aeed59`
- Controles op het samengevoegde resultaat (item #16270): uitkomst green
- Hoofdbranch `1b82c49dec22` samengevoegd vóór de review: merge `c8978be0c945`
- Controles op het samengevoegde resultaat (item #16283): uitkomst green
- Hoofdbranch `eb5eab76bf28` samengevoegd na de acceptatie: merge `6c764402a178`
- Controles op het samengevoegde resultaat (item #16290): overgenomen van item #16283, de hoofdbranch bracht alleen Markdown

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `098096e7b2c9`, spec `c0b0ca097943`, bevindingen: 2
  - hoog: Bij zoeken op Bank in de VS leverde het echte SEC-bestand cnsfails202611b alleen al 47 kiesbare treffers op, maar een nagebootste leesfout bij het volgende bestand liet er slechts 33 over doordat alle verzamelde kandidaten vervallen, terwijl beschadigde compressie zelfs de hele zoekactie met een on…
  - middel: De opvraag van ID Mapping op noteringscode bewaart uitsluitend de LEI en negeert een eventueel afwijkend ISIN in hetzelfde antwoord, waardoor AIMM bij een tegenstrijdige omgekeerde koppeling toch een keuze kan ondertekenen, al is deze combinatie bij de onderzochte echte publicaties niet vastgesteld.
  - Tegelijk met de controles (item #16253): controles green in 491 s, review in 243 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `40b1028d0c1e`, spec `c0b0ca097943`, bevindingen: 3
  - hoog: In de API-container met de beoordeelde code en Python 3.15.2 veroorzaakte één beschadigd bit in de compressiemethode van het tweede ZIP-bestand een ongehanteerde OSError (Invalid data stream), waardoor de hele zoekactie afbrak en zowel de eerder bevestigbare GOOGL als de al volledige MSFT en de ter…
  - middel: Bij de al uitgevoerde opvraag op noteringscode blijft een eventueel afwijkend ISIN buiten beschouwing, waardoor AIMM een tegenstrijdige keuze kan ondertekenen, hoewel deze combinatie bij de onderzochte echte publicaties niet is vastgesteld.
  - middel: De reparatie bewaart naast alle tekstregels ook alle gesplitste kolommen van het volledige SEC-bestand tegelijk in een lijst, terwijl verwerking per regel na de geslaagde ZIP-lezing dezelfde bescherming en kandidaten oplevert met minder geheugengebruik per zoekactie.
  - Tegelijk met de controles (item #16270): controles green in 420 s, review in 64 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `7083deaee5a7`, spec `c0b0ca097943`, bevindingen: 1
  - laag: De bitproef maakt het ongewijzigde GOOGL-archief 1.408 keer opnieuw aan, terwijl één vooraf gemaakt archief dezelfde bescherming biedt zonder gevolgen voor de belegger.
  - Tegelijk met de controles (item #16283): controles green in 233 s, review in 43 s

#### Acceptatieproeven

- Versie `c8978be0c945`: AKKOORD

#### Eigenaarsbesluiten

- Geen eigenaarsbesluiten.

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
