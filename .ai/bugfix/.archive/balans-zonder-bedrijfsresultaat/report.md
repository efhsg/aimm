# Verdienkracht verliest bruikbare balansen bij ontbrekend bedrijfsresultaat

## Symptoom

Open [Verdienkracht van Shell](http://aimm-dev.localhost:8504/?verdienkracht=16)
en kies vijf jaar. Bij **Netto-omzet per 100 aangewend kapitaal** verschijnt alleen
2025. In **Bekijk bedragen** mist 2024 de beginstand en missen 2021–2023 beide
standen. De omzet is ieder jaar beschikbaar.

Gecontroleerd op 18 december 2026 met de opgeslagen ESEF-levering van 17 december
2026, 22.35 UTC. De vijf Nederlandse groepsverslagen van Shell plc
(`21380068P1DRHMJ8KU70`, IFRS, USD) bevatten elk de omzet en beide balansen
voor hun eigen boekjaar. De overlappende bedragen komen overeen.

## Oorzaak

In [de publicatiekeuze](../../../../backend/aimm/jaarcijfers/xbrl.py#L242) stopt
`kies` zodra het resultaat ontbreekt. Ook de controle van de voorafgaande
slotstand vereist een gelijk, aanwezig resultaat. Zo wint voor 2024 het verslag
2025 met vergelijkende omzet en alleen de eindbalans van 2024. Het verslag
2024 zelf bevat ook de balans van 31 december 2023.

De [analyse](../../../../backend/aimm/verdienkracht/rendement.py#L45) gebruikt voor
de omloop uitsluitend de omzet en het gemiddelde kapitaal. Het verlies ontstaat
al bij normalisatie. Opnieuw rekenen met dezelfde onvolledige jaarreeks helpt niet.

De fictieve SEC-proef hieronder reproduceert dit op `f9d7be9`. Zonder de
latere opgave berekent AIMM 150. Na toevoeging van alleen dezelfde omzet
verdwijnen beide standen en daarmee de omloop.

## Gewenst gedrag

Beoordeel in de gedeelde publicatiekeuze voor ESEF en SEC of de jaaropgave
bruikbaar is voor de beschikbare bedragen. Pas de [regels voor herzieningen en
openingsstanden](../../../features/.archive/04-rendement-op-kapitaal/spec.md#van-balans-naar-rendement)
ook toe wanneer alleen de omzet de omloop kan dragen.

- Kies voor de omloop bij ongewijzigde, eenduidige omzet de nieuwste nog geldige volledige
  opgave met beide standen. Controleer dezelfde groep, grondslag, valuta en
  exacte periode en alle latere relevante opgaven. Een latere vergelijking
  zonder balans is op zichzelf geen herziening.
- Tel ook een correctie van een balanspost zonder jaarbedragen mee als de
  publicatie die post aan de begin- of eindstand van dat boekjaar toeschrijft.
  Alleen een aangepaste opening van het volgende jaar herziet het slot niet.
  Is bij een afwijkende stand onduidelijk of die het slot herziet, toon
  dan de omzet en laat de omloop open met die reden.
  Een strijdige of onvolledige herziening blokkeert terugval op de oude stand.
- Behoud de nieuwste bruikbare jaarbedragen en hun herkomst. Neem bij
  gewijzigde omzet de volledige opening uit de eerdere jaaropgave alleen
  over bij gelijk, aanwezig bedrijfsresultaat en bevestigde eindbalans.
  Zonder onderbouwde opening blijft de omloop open.
- Meldt een latere opgave bij dezelfde omzet voor het eerst een
  bedrijfsresultaat, bereken dan de marge. Voor ROCE gelden de standen
  uit de omloopberekening alleen als de publicaties volgens de bestaande
  regels beide standen voor dat resultaat onderbouwen. Gelijke omzet
  alleen volstaat daarvoor niet.
- Behandel twee ontbrekende resultaten nooit als bewijs van gelijkheid.
  Herstel via deze keuze geen ouder, onzeker of tegengesproken resultaat.
  Behoud de bestaande bescherming van marge, rendement en bankcijfers.

Werk bestaande analyses bij de eerste opening na de reparatie eenmaal bij
uit hun lokaal bewaarde bronbestanden. Na opnieuw normaliseren, opslaan en
analyseren toont de pagina de verbeterde uitkomst met de oorspronkelijke
ophaaltijd, zonder **Opnieuw ophalen**. Geen extra bron of wijziging
van de financiële definities. De afleiding van bedrijfsresultaat valt buiten
deze reparatie.

## Onafhankelijke modules

Pas de [AIMM-architectuur](../../../../CLAUDE.md#architectuur) toe. Alleen de
applicatie mag bij het openen de losse stappen achtereenvolgens aanroepen
via hun publieke interfaces. Geen stap start een andere, wacht erop of leest
andermans tabellen. Elke stap kan afzonderlijk met opgeslagen invoer werken.

- **Ophalen** levert bronbestanden zonder financiële selectie. Voor dit
  herstel volstaan de bestaande bestanden.
- **Normalisatie** bepaalt als enige welke publicaties en standen bij elkaar,
  bij de omzet en bij het resultaat passen. Leg de gerapporteerde bedragen en
  hun herkomst apart vast van deze keuze en de reden voor een beperking.
  Een gewijzigde selectieregel hoeft alleen hier te veranderen.
- **Opslag** bewaart één gedeelde jaarreeks per onderneming en de afzonderlijke
  analyse-uitkomsten. Ophalen, opslag en applicatie blijven modelonafhankelijk.
- **Analyse** berekent per maat met het opgeslagen model en de vergelijkbare
  bedragen uit die reeks. De rekenkern selecteert geen bronnen en kent geen
  database, netwerk of webframework.
- **Rapportage** toont de opgeslagen uitkomst, herkomst en beperkingen zonder
  zelf bedragen te combineren of financiële regels toe te passen.

Deze historische berekening gebruikt geen aannames over ontbrekende bedragen
en geen projecties. Een ontbrekend bedrag blijft onbekend.

## Acceptatie

Open de bestaande onvolledige Shell-analyse zonder te verversen en kies vijf
jaar. De vier ontbrekende waarden verschijnen. De ophaaltijd blijft
17 december 2026 om 22.35 UTC (23.35 in Amsterdam). Open de analyse opnieuw.
Dezelfde uitkomst blijft beschikbaar zonder nieuwe normalisatie of ophaalbeurt.

Controleer de volgende bedragen in **Bekijk bedragen**. Bedragen in miljoenen
USD, telkens per 31 december. Kapitaal is `Assets` min `CurrentLiabilities`.
De laatste kolom is 100 × `Revenue` gedeeld door het gemiddelde van beide standen.

| Jaar | Omzet | Begin | Eind | Gemiddeld | Omzet per 100 |
|---|---:|---:|---:|---:|---:|
| 2021 | 261.504 | 305.560 | 308.832 | 307.196 | 85,13 |
| 2022 | 381.314 | 308.832 | 321.713 | 315.272,5 | 120,95 |
| 2023 | 316.620 | 321.713 | 310.803 | 316.258 | 100,11 |
| 2024 | 284.312 | 310.803 | 292.575 | 301.689 | 94,24 |
| 2025 | 266.886 | 292.575 | 287.935 | 290.255 | 91,95 |

1. Controleer voor 2024 de opening
   van 406.270 − 95.467 en het slot van 387.609 − 95.034 in het
   [verslag 2024](https://filings.xbrl.org/21380068P1DRHMJ8KU70/2024-12-31/ESEF/NL/0/shel-2024-12-31-en.json).
   Marge en ROCE blijven met deze invoer open. Bij tien jaar blijven 2019 en
   2020 zonder omloop wegens ontbrekende beginstanden.
2. Gebruik als Amerikaanse tegenproef de [bestaande SEC-proef](../../../../backend/tests/test_verdienkracht.py#L97)
   zonder bedrijfsresultaat. Omzet 150 en kapitaal 90 en 110 geven 150 per 100,
   ook als een latere opgave alleen omzet 150 herhaalt. Corrigeert zij ook
   de eindactiva van 170 naar 171 zonder vergelijkbare opening, dan blijft
   de omloop open.

   Laat ook een tussenliggende 10-K/A alleen activa 171 per 31 december
   2025 melden. Geef voor dit kalenderboekjaar in het SEC-Companyfacts-feit
   het verslagjaar (`fy` 2025) en de jaarperiode (`fp` `FY`) mee. De stand
   valt daarmee op het einde van het herziene boekjaar. Ook als een latere
   opgave alleen omzet 150 herhaalt, blijft de omloop open. Ontbreekt de
   toeschrijving en kan 171 ook de opening van 2026 zijn, toon dan omzet
   150 en vermeld bij de ontbrekende omloop dat het slot van 2025 onzeker
   is. Betreft 171 aantoonbaar alleen de opening van 2026, dan blijft de
   omloop van 2025 gelijk aan 150 per 100.

   Herziet de latere opgave in plaats daarvan de omzet naar 160 zonder
   opening, dan blijft 160 zichtbaar en de omloop open, ook als zij de
   volledige eindbalans van 170 − 60 bevestigt. Meldt de latere opgave
   omzet 150 en resultaat 12 zonder balansen, dan blijft de omloop 150 per
   100, is de marge 8% en blijft ROCE open. Controleer dat de opgeslagen
   jaarreeks verklaart waarom de standen alleen bij de omzet passen.
   Met uitsluitend die reeks moet de analyse dezelfde uitkomsten en reden
   opleveren. De rapportage kan die daarna uit de opgeslagen analyse tonen.
3. Behoud bij aanwezig resultaat de [bestaande uitkomsten voor herziene en
   bevestigde opgaven](../publicatiekeuze-jaar/report.md#acceptatie).

## Reparatie

De publicatiekeuze stopte bij ontbrekend bedrijfsresultaat. Daardoor verdrong
een latere omzetvergelijking de volledige balans, ook als de omzet gelijk bleef.
De controle van een eerdere slotstand had dezelfde afhankelijkheid.

De normalisatie toetst omzet en resultaat nu afzonderlijk over de relevante
opgaven. Ze controleert ook losse balanscorrecties, met voor SEC de toeschrijving
aan het verslagjaar. De jaarreeks bewaart de herkomst van de jaarbedragen en
standen en geeft een beperking mee wanneer de standen onzeker zijn of alleen
de omzet onderbouwen. De analyse gebruikt die beperking per maat. De bestaande
openingsroute herkent oudere ondernemingsanalyses aan de ontbrekende versie
van de publicatiekeuze en werkt ze bij uit lokale bestanden.

### Proef

- Met de openbare Nederlandse Shell-feiten en een lokaal samengesteld register
  gaf de startversie alleen voor 2025 een omloop. Dezelfde invoer gaf na herstel
  voor 2021–2025 achtereenvolgens 85,13, 120,95, 100,11, 94,24 en 91,95.
  In het verslag 2024 vond ik 406.270 − 95.467 = 310.803 en
  387.609 − 95.034 = 292.575 miljoen USD. Marge en ROCE bleven open,
  evenals de omloop voor 2019 en 2020.
- Ik opende de uitkomst van de startversie tweemaal via de applicatiefunctie
  met gesimuleerde opslag en een JSON-tussenstap. Eén keer werden de bestanden
  gelezen, de reeks genormaliseerd en beide uitkomsten opgeslagen. Beide keren
  bleef de ingevoerde ophaaltijd 17 december 2026 om 22.35 UTC. De downloadlimiet
  van 1 MB kapte de verslagen 2022–2025 af na de benodigde feiten. De originele
  lokale levering, PostgreSQL en de browser waren geen onderdeel van deze proef.
- In de SEC-proef bleef de omloop 150 bij herhaalde omzet zonder resultaat.
  Een latere eindpost 171 of tussenliggende 10-K/A over 2025 blokkeerde de
  omloop. Zonder toeschrijving vermeldde de analyse het onzekere slot van
  2025. Bij uitsluitend een opening van 2026 bleef de omloop 150. Omzet 160
  zonder resultaat gaf ook met bevestigd slot geen omloop. Bij een nieuw
  resultaat 12 leverde de via JSON herlezen reeks omloop 150 en marge 8%.
  ROCE bleef open met de reden uit de reeks.
- De zeven tests in `test_verdienkracht.py` en `test_esef.py` slaagden.
  De bestaande SEC-proef controleert nu ook het nieuwe resultaat en de
  tussenliggende balanscorrectie.

### Toeschrijving aan de jaargrens en herkomst van de bevestiging

De controle van losse correcties keek alleen bij de eindstand naar het
verslagjaar. Ik heb die controle uitgebreid naar de beginstand. Een correctie
die alleen het aangrenzende jaar betreft, laat de eigen stand intact. Bij
onduidelijke toeschrijving vermeldt de reeks welke stand onzeker is.
Bij gelijke omzet en gelijk aanwezig resultaat nam de keuze ook de oudere
jaarbedragen over. Nu blijven de bevestigde jaarbedragen bij de nieuwste
publicatie en behouden beide balansstanden hun eigen bron.

De versiecontrole van de publicatiekeuze stond deels in de analyse. De
normalisatie schrijft en controleert nu zelf versie 3. De applicatie vraagt
via de publieke interface of de reeks opnieuw moet worden samengesteld.

- In de SEC-proef zonder resultaat verdween de omloop eerst bij een losse
  10-K/A met activa 141 per 31 december 2024 voor FY 2024. Na herstel bleef
  de omloop van 2025 gelijk aan 150. Met FY 2025 blokkeerde dezelfde post
  de opening. Voor activa 171 per 31 december 2025 blokkeerde FY 2025 het
  slot en bleef bij FY 2026 de omloop 150. Zonder verslagjaar bleef de
  omloop aan beide grenzen open met de betreffende onzekerheid.
- Bij bevestiging van omzet 150 en resultaat 12 verschoof de herkomst van
  de jaarbedragen van 1 naar 20 februari 2026. De standen bleven afkomstig
  uit de eerste opgave. De omloop bleef 150 en ROCE 12%.
- Ik opende via de applicatiefunctie met gesimuleerde opslag tweemaal een
  SEC-analyse zonder versie en herhaalde dat met versie 2. Per reeks werd
  alleen bij de eerste opening genormaliseerd en opgeslagen. Beide keren
  bleef de oorspronkelijke ophaaltijd behouden. De zeven gerichte tests
  voor Verdienkracht en ESEF slaagden.

### Strijdige ongedateerde ESEF-versies

De controle wees de balans af, maar de teruggegeven jaaropgave bevatte
dezelfde standen zonder de reden van afwijzing. Normalisatie bewaart nu
bij strijdige ongedateerde versies van dezelfde verslagperiode een
balansbeperking naast de gerapporteerde bedragen. De publicatiekeuze heeft
versie 4, zodat de bestaande openingsroute oudere reeksen bijwerkt.

Ik wisselde in een fictieve ESEF-levering alleen de importdatums van twee
versies met omzet 150 en eindactiva 170 en 171. Eerst gaf dat een omloop
van 149,25 of 150. Na de wijziging bleef de omzet 150 en gaf de analyse
van de via JSON herlezen reeks in beide volgordes dezelfde reden voor de
ontbrekende omloop. Dit gold ook bij strijdige beginstanden en bij een
gedeeltelijke correctie. Met resultaat 12 bleef de marge 8% en ROCE open.
Bij gelijke standen bleef de omloop 150. Met publicatiedatums gaf de
nieuwste versie met eindactiva 171 in beide volgordes 149,25.
De zeven gerichte tests voor ESEF en Verdienkracht slaagden.

### Jaarbedragen en standen bij onbekende publicatievolgorde

Een gedateerde ESEF-opgave verdrong alle ongedateerde versies van dezelfde
verslagperiode. Bij uitsluitend ongedateerde versies controleerde de
normalisatie de balans, maar nam ze de jaarbedragen uit de laatst
geïmporteerde versie over. Ik heb de publicatiekeuze voor ondernemingen
aangepast. De nieuwste gedateerde opgave en de ongedateerde versies van
dezelfde periode tellen samen mee. Bij onbekende volgorde toetst de
normalisatie omzet en bedrijfsresultaat afzonderlijk, ook zonder volledige
balans. Een onzeker jaarbedrag blijft open met een reden. De versie van de
publicatiekeuze is verhoogd naar 5.

Ik heb beide fouten gereproduceerd met fictieve ESEF-bestanden en de
uitkomsten na herstel gecontroleerd vanuit de via JSON herlezen jaarreeks.

- Met één gedateerde versie, één ongedateerde versie en eindactiva 170 en
  171 verschenen eerst omloop 150 en ROCE 12%. Beide blijven nu open met
  de opgeslagen balansbeperking. De marge blijft 8%.
- Bij twee ongedateerde versies met omzet 150 en resultaat 12 en 15 wisselde
  de marge bij omkeren van de importvolgorde tussen 8% en 10%. Nu blijven
  resultaat, marge en ROCE in beide volgordes open. De omloop blijft 150.
- De gerichte proef omvatte 56 combinaties, ook met ontbrekende bedragen,
  een derde versie, gelijke importtijdstippen en gedateerde herzieningen.
  De zeven bestaande tests voor ESEF en Verdienkracht slaagden.

### Bevestiging van het slot bij strijdige omzet

De jaarbedragen werden al over de versies heen getoetst. Voor het overnemen
van de opening telde alleen de eindbalans van de als laatste gekozen rij.
Bevatte die rij zelf beide standen, dan kon de analyse daarmee alsnog ROCE
berekenen. De normalisatie gebruikt nu voor de jaarbedragen en de bevestiging
van het slot dezelfde groep opgaven die de nieuwste kunnen zijn. Bij een
omzetwijziging moet elk daarvan het volledige slot bevestigen. Een gedeeltelijke
opening mag niet uit een andere opgave worden aangevuld. De publicatiekeuze
heeft nu versie 6.

Ik wisselde de importdatums van twee fictieve ongedateerde ESEF-versies met
resultaat 12 en omzet 150 en 160. Alleen de versie met omzet 150 bevatte
beide standen. Eerst wisselde ROCE tussen 12% en een ontbrekende waarde.
Na herstel bleef resultaat 12 in de via JSON herlezen reeks staan. ROCE bleef
in beide volgordes open met dezelfde reden over de onzekere balans. Ook
omzet, marge en omloop bleven open.

Met een bevestigd slot van 170 − 60 in de andere versie bleef ROCE in beide
volgordes 12%. Ik controleerde ook gedeeltelijke standen, een derde versie,
gelijke omzet en gedateerde herzieningen. De zeven gerichte tests voor ESEF
en Verdienkracht slaagden.

<!-- promptmanager-loop-run-trace run=627 -->
### Runspoor AIMM #32

Dit runspoor vat het opgeslagen bewijs van AIMM #32 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

#### Run

- Loop: AIMM #32
- Keten: `Bugfix`
- Branch: `delivery/run-627-balans-zonder-bedrijfsresultaat` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `8826eb867ba2`, spec `566a4488e1c1`

#### Release

- Releasecommit: `bd9242af5835`
- Mergecommit: `9d3473cc5a9a`
- Gedeployde commit: `9d3473cc5a9a`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

#### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `8826eb867ba2`, spec `566a4488e1c1`
- Eerdere controlerondes: 4

#### Reviews

- Reviewronde 1: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e00f13c3f36b`, spec `566a4488e1c1`, bevindingen: 3
  - hoog: De toeschrijving van losse correcties wordt alleen voor de eindstand getoetst, waardoor een SEC-10-K/A met uitsluitend herziene slotactiva 141 voor FY 2024 in mijn proef ten onrechte als bewezen herziening van de opening van 2025 werd gemeld en de omloop van 150 verdween.
  - hoog: De analyse bepaalt aan de hand van het ondernemingsmodel en de aanwezigheid van de normalisatieversie of opnieuw genormaliseerd moet worden, waardoor een volgende wijziging van de publicatiekeuze ook aanpassing buiten normalisatie vereist en de regel uit CLAUDE.md over één eigenaar per inhoudelijke…
  - middel: Bij gelijk aanwezig resultaat en gelijke omzet kiest de functie de volledige oudere rij inclusief de herkomst van de jaarbedragen, waardoor de SEC-proef met een bevestiging op 20 februari nog 1 februari als bron van omzet en resultaat toont en de belegger de nieuwste bevestiging niet kan herleiden.
  - Tegelijk met de controles (item #10531): controles green in 20 s, review in 61 s
- Reviewronde 2: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `c84ffe0dcc3e`, spec `566a4488e1c1`, bevindingen: 1
  - hoog: Bij twee ongedateerde ESEF-versies met gelijke omzet en strijdige eindactiva verwerpt onderbouwing de balans, maar geeft kies de volledige nieuwste rij alsnog vrij, waardoor in mijn proef uitsluitend de importvolgorde bepaalt of de belegger 150 of 149,25 omzet per 100 ziet terwijl de omloop wegens …
  - Tegelijk met de controles (item #10538): controles green in 20 s, review in 52 s
- Reviewronde 3: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `e537afce5058`, spec `566a4488e1c1`, bevindingen: 2
  - hoog: Bij één gedateerde en één ongedateerde ESEF-versie van hetzelfde boekjaar verdwijnt de ongedateerde versie uit de controles, waardoor mijn proef met strijdige eindactiva 170 en 171 toch een omloop van 150 en ROCE van 12% opleverde zonder bewijs welke balans geldig is.
  - hoog: Bij twee ongedateerde ESEF-versies met gelijke omzet 150 en strijdige bedrijfsresultaten 12 en 15 blokkeert de keuze terecht ROCE maar bepaalt uitsluitend de importvolgorde of de belegger een marge van 8% of 10% ziet, terwijl het resultaat onzeker is.
  - Tegelijk met de controles (item #10545): controles green in 20 s, review in 35 s
- Reviewronde 4: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `e155664e32d0`, spec `566a4488e1c1`, bevindingen: 1
  - hoog: Bij twee ongedateerde ESEF-versies met hetzelfde bedrijfsresultaat 12, strijdige omzet 150 en 160 en alleen bij omzet 150 een volledige balans bepaalt in mijn proef uitsluitend de importvolgorde of de belegger ROCE 12% ziet of een ontbrekend rendement, terwijl de publicatievolgorde en bevestiging v…
  - Tegelijk met de controles (item #10552): controles green in 21 s, review in 48 s
- Reviewronde 5: rol `Bugfix: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `8826eb867ba2`, spec `566a4488e1c1`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #10560): controles green in 20 s, review in 70 s

#### Acceptatieproeven

- Versie `bd9242af5835`: ONVOLLEDIG

#### Eigenaarsbesluiten

- 2026-12-18 00:57:32: release geaccepteerd

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
