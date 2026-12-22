# Bouwverslag 09l · Eén broncache voor heel AIMM

## Uitkomst

- De app leest en bewaart bronbestanden in de gedeelde broncache. Het volume `bronnen` en de symbolische links zijn weg.
- Een onderneming die al in de cache staat, verschijnt zonder jaarverslagen op te halen, met haar oorspronkelijke ophaaldatum.
- De bouwcontrole toetst naast de 20 vaste leveringen ook de gekozen leveringen uit het register en noemt ze met naam.
- De overgang op de host is nog niet uitgevoerd. De opdrachten staan in de [README](../../../../../README.md#overgang).

## Hoe het werkt

- **Register.** Eén onveranderlijk bestand per levering, `register/<SHA-256>.json`, met verzoek, ophaaltijden, bestanden,
  zo nodig de bevestigende levering en de vorige sleutels. Bewaarders schrijven nooit in hetzelfde bestand.
- **Ophalen.** `lever` blijft de enige ingang. De keuze in de database gaat voor. Zonder keuze neemt de
  app de leveringen uit de cache op in de database en kiest `gegevensbasis`. Bij verversen komt alleen de nieuwe levering erbij.
- **Keuze.** Opslag geeft de leveringen uit het register. Alleen als dat de onderneming niet kent, tellen de vaste lijsten.
  App, bouwcontrole en opruimen gebruiken zo dezelfde keuze. Opruimen beschermt daarnaast de keuze van de database.
- **Bewaren en opruimen.** Een gedeeld slot laat meerdere bewaarders tegelijk toe en opruimen alleen als niemand
  bewaart. De volgorde is bestanden, register, database. `backend/aimm/opruimen.py` bevat de bewaarregels.
- **Overgang.** `voorbereiden` legt per aandeel keuze, jaarcijfers en analyse vast in de database van de app. In de
  gedeelde cache staat zolang alleen een leeg bestand `overgang`. Een verschil na de release start de
  vorige versie met het oude volume. De nieuwe back-up en de herstelproef volgen pas op het goedgekeurde opruimen: tot dan
  noemt de database ook leveringen die bewust niet zijn overgenomen. Zolang de overgang niet is afgerond, ruimt de app niets op.
- **Back-up.** Elk bestand dat het register, een vaste lijst of de databasedump noemt, hoort goed in de cache te staan.
  Een goede kopie herstelt het, maar verzwijgt het gebrek niet.
- **Worktree.** De cache is alleen-lezen gekoppeld. Eigen leveringen staan in het volume `eigen`.
- **Rechten.** `scripts/cacherechten.sh` stelt standaardrechten in. Opslag wijzigt geen rechten van mappen meer.

## Bewijs

De app op `main`, haar database en haar volume zijn niet gelezen of gewijzigd. De gedeelde cache is alleen gelezen. De
proef gebruikte een kopie van die cache en een nagemaakte app: de code van startcommit `76155ca` met Shell, Ahold
Delhaize, Apple en Bank of America uit `loop-65`, en Disney (twee keer), Netflix en Sligro live opgehaald. Daarin zijn
de gevallen van `main` nagebootst: onbekend verzoek, een oude `ISIN:`-sleutel, oude leveringen en een verwijderd aandeel.

| Proef | Uitkomst |
|---|---|
| `overnemen`, twee keer | 103 bestanden (0,24 GB) nieuw, daarna 0. De oude app draaide door |
| Nieuwe app, één Disney-bestand ontbreekt | Melding bij de start en op het scherm, cijfers blijven staan, opruimen weigert |
| `registreren` | 5 geregistreerd; Ahold, de oude `ISIN:`-sleutel en Bank of America niet, met reden |
| `vergelijken`, vóór en na opruimen | Alle aandelen gelijk in jaarcijfers, analyse en keuze |
| `opruimen` | 5 van 11 leveringen weg, daarna 0. Vooraf dezelfde lijst |
| Nike toevoegen via **Zoeken** in de browser | 46.398 miljoen USD in 2026, opgehaald op 20 december 2026, opgevraagd: geen |
| Disney en Shell toevoegen in een lege database | Uit register en lijst, opgevraagd: geen. Disney 2026: 102.344 en marge 14,7% |
| Alphabet C (ander ISIN, zelfde CIK) | Alleen EODHD voor de identificatie, jaarverslagen gedeeld |
| Disney verversen | Nieuwe levering gekozen, de oude opgeruimd |
| Bouwcontrole op de kopie | Groen, 24 leveringen, waaronder Disney, Netflix, Sligro en Shell (SHELL.AS) uit het register |
| Vier bewaarders tegelijk; `kill -9` tijdens bewaren | 100 van 100 leveringen volledig; na de onderbreking alleen volledige leveringen |
| Lege of onbereikbare cache | Melding, geen bronvraag |
| Onleesbare map `register`, `selecties` of `bronnen` (Nike) | Stopt vóór ophalen, opruimen en back-up |
| Back-up met beschadigd bestand | Goede kopie blijft, foutstatus. Zonder goede kopie geen nieuwe dump |
| Herstel van database en cache in een lege omgeving | Alle aandelen gelijk |
| Toegang met echte ACL's, host en app onder eigen uid | Lezen en aanvullen in beide richtingen, ook in nieuwe mappen; back-up leest alleen |
| Overgang van CIK naar LEI (`proef_overgang.sh`) | Alle stappen zoals in de README |
| `vergelijk.sh 76155ca` | 140 van 140 gelijk, 0 bronverzoeken |
| `check.sh`, `architectuur.sh`, `opslagcontrole.sh` | 70 tests geslaagd, geen schendingen, groen |

Er is één test bij, `test_opruimen.py`: opruimen kan ongemerkt betrouwbare cijfers of bewijs wissen.
De aanwijzingen tijdens de bouw over `te_gaan.pop()` en over onderdrukte leesfouten zijn verwerkt en nagespeeld.

### Herstelronde R1

Proef met de echte hostscripts op een eigen kopie van de cache, via een echte map op de engine met echte ACL's. De
nagemaakte app draaide op `76155ca` met Shell, Apple, Nike, Bank of America, live Disney en een aandeel zonder cijfers.

| Geval | Uitkomst |
|---|---|
| R1-F1 · Nieuwere Disney alleen in een extra lijst | App en bouwcontrole kiezen de levering uit het register, opgevraagd: geen |
| R1-F1 · Host ververst Disney | De registerkeuze blijft naast de keuze van de database; bij een nog nieuwere levering verdwijnen beide oude |
| R1-F2 · SEC geeft 503 bij verversen, nieuwere levering in het register | Zelfde levering en cijfers, ook na heropenen |
| R1-F3 · Keuze verdwenen, analyse gewijzigd, aandeel weg, of Disney intussen ververst | Verschil, de vorige versie draait op `bronnen`, opruimen weigert |
| R1-F3 · Bestand ontbreekt in het oude volume | Bij terugkeer aangevuld; de oude versie leest de levering volledig |
| R1-F3 · Aandeel zonder cijfers | Gemeld als `zonder cijfers`, niet als gelijk |
| R1-F4 · Bestand weg vóór de eerste back-up | Genoemd, geen dump. Met goede kopie: genoemd, kopie blijft, foutstatus |
| R1-F4 · Lijst beschadigd, of lijst en controlebestand weg | Genoemd, goede kopie blijft, foutstatus |
| R1-F4 · Levering buiten de aandelenlijst onvolledig in de back-up | Herstelproef mislukt en noemt haar; volledig: 5 aandelen gelijk |
| R1-F5 · Publiceren na `cacherechten.sh` | De host ververst Disney en publiceert; ook de oude open-modus werkt |
| Behouden | Nike zonder opvraag 46.398 miljoen USD, `vergelijk.sh 76155ca` zonder verschil en zonder bronverzoeken, onleesbaar register stopt, overgang van CIK naar LEI |

De bestaande test van het opruimen bewaakt nu ook de onafhankelijke registerkeuze.

### Herstelronde R2

Privékopie met 19 leveringen uit `loop-65`. Alleen het oude volume en de database kenden Ahold Delhaize, zonder bekend
verzoek. De nagemaakte app op `76155ca` toonde daarnaast Shell, Apple, Bank of America en een aandeel zonder cijfers.

| Geval | Uitkomst |
|---|---|
| R2-F1 · `voorbereiden` | 5 aandelen vastgelegd in de database; in de cache alleen het lege bestand `overgang` |
| R2-F1 · Vergelijken vóór en na de release | 4 gelijk, 1 zonder cijfers. Ahold komt niet in het register |
| R2-F1 · Keuze verdwenen | Status 3, vorige versie op de oude opslag, blokkering blijft |
| R2-F1 · Afronden, ook na een onderbreking ertussen | Vergeleken, vastlegging en blokkering weg |
| R2-F2 · Ahold-bestand weg of beschadigd, goede kopie | Genoemd, status 1, kopie blijft. Herstel in een lege omgeving: 4 aandelen gelijk |
| R2-F2 · Ahold-bestand weg, kopie beschadigd | Genoemd, geen nieuwe dump, de eerdere dump blijft |
| Registerbestand weg en vaste lijst beschadigd | Beide genoemd, status 1, goede kopieën blijven |
| Nike | 46.398 miljoen USD in 2026, geen opvraag |

De herstelproef leest nu ook elke levering uit de database volledig, niet alleen de gekozen leveringen.

### Herstelronde R3

Privékopie met 17 leveringen uit `loop-65`. De nagemaakte app op `76155ca` toonde Shell, Apple en Ahold (verzoek onbekend).
Haar database noemde ook een oude levering van ABN Amro en een oud bestand in `bronbestanden`, samen 14 bestanden die
`overnemen` bewust oversloeg.

| Stap | Uitkomst |
|---|---|
| Back-up, overnemen, release, registreren, vergelijken | 3 gelijk; Ahold komt niet in het register |
| Herstelproef vóór het opruimen | Geweigerd met de reden |
| Dagelijkse back-up vóór het opruimen | Status 1, de 14 bestanden genoemd, goede kopieën blijven |
| Opruimen na akkoord | ABN Amro weg, 3 gelijk, overgang afgerond |
| Herstelproef daarna | Geslaagd, 3 van 3 leveringen gelezen, cijfers gelijk |
| Back-up van vóór de overgang hersteld | 4 van 4 leveringen gelezen, ook ABN Amro |
| Actueel Ahold-bestand weg, goede kopie | Genoemd, status 1 |
| Verschil vóór het opruimen | Terug naar de oude opslag; de cache krijgt de 14 bestanden, zodat een nieuwe `voorbereiden` en de hele volgorde slagen |
| Nike | 46.398 miljoen USD in 2026, geen opvraag |

Twee verwante oorzaken zijn meegenomen. Verwijzingen in `bronbestanden` van vóór de leveringen vervallen bij het opruimen
zodra het aandeel een registratie heeft; anders bleef elke back-up daarop falen. Een extra back-up op dezelfde dag
overschreef de dump van vóór de overgang; de naam bevat nu de tijd.

### Herstelronde R4

Hostscripts kenden de indeling van de cache. Opslag biedt daarvoor nu `overgang_loopt`, `richt_in` en `zet_terug`; de
herstelproef, het inrichten van de rechten en het herstel gebruiken die. Proef op een privékopie met Nike en Ahold:

| Geval | Uitkomst |
|---|---|
| Herstelproef terwijl de overgang loopt | Geweigerd met de reden, geen back-up gestart |
| Cache onleesbaar voor de app | Leesfout gemeld, geen back-up gestart |
| Herstelproef na het afronden | Geslaagd, beide aandelen gelijk, ook de leveringen in register en lijst gelezen |
| Beschadigde kopie in de back-up | Herstel stopt en noemt het bestand |
| `cacherechten.sh` op een lege en een gevulde map | Ingericht; het publicatieslot blijft te openen op de oude manier |
| Nike | 46.398 miljoen USD in 2026, geen opvraag |

## Wat nog open is

- **De telling op `main`.** De verwachting van 83 naar 8 leveringen en 111 bestanden is niet nageteld, omdat de bouwlus de
  app niet mag raken. `overnemen` en `opruimen` tonen de echte aantallen vóór er iets verdwijnt.
- **De hostopdrachten zelf.** De scripts zijn beproefd op een kopie van de cache, met een nagebootste `systemctl`.
  De echte cachemap en `aimm-backup.service` zijn niet geraakt. Na terugkeer blijft de database zoals zij is; de oude
  versie kiest daaruit. Een eerdere stand komt alleen uit de back-up.
  `cacherechten.sh` stopt als de toegang niet klopt.
- **ROCE van Disney (9,0%)** is niet apart afgelezen. De analyse is wel gelijk aan die van de oude code.
- **Oude back-upaanvulling.** Verwijder na de overgang `bronproeven.conf` op de host (README). Anders blijft de oude
  kopieerstap naast de nieuwe draaien.
- **Opruimen tijdens de back-up.** Ruimt de app op tussen de dump en de controle, dan meldt die back-up onnodig een
  ontbrekend bestand. De kopie en de dump zijn dan goed; de volgende back-up slaagt.
- **Volume `aimm_bronnen`.** Blijft staan tot de herstelproef is geslaagd en Erwin uitdrukkelijk akkoord geeft.
- **Worktrees** verwijzen naar gedeelde bestanden. Ruimt `main` zo'n levering op, dan meldt de worktree het ontbreken en
  houdt zij haar opgeslagen cijfers.

<!-- promptmanager-loop-run-trace run=688 -->
## Runspoor AIMM #93

Dit runspoor vat het opgeslagen bewijs van AIMM #93 in PromptManager samen. Het detailbewijs staat bij die Loop in PromptManager, voor zover bewaard en toegankelijk. Het spoor bevat geen controlelogs, prompts of streamuitvoer, bevat geen nieuw AI-oordeel en beoordeelt of wijzigt eerdere tekst in dit verslag niet.

### Run

- Loop: AIMM #93
- Keten: `Implementation`
- Branch: `delivery/run-688-09l-een-broncache` (bronbranch `main`)
- Gecontroleerde versie van de geaccepteerde release: inhoud `acd66d0269d1`, spec `8274a07d8ea2`

### Release

- Releasecommit: `9c354168223c`
- Mergecommit: `32e9be1fafa6`
- Gedeployde commit: `32e9be1fafa6`
- Back-upverwijzing: `[pad weggelaten]`
- Eerdere releases, afwijzingen en terugdraaiingen in deze run: geen

### Controles

- Opdracht `sh scripts/check.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `acd66d0269d1`, spec `8274a07d8ea2`
- Opdracht `sh scripts/architectuur.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `acd66d0269d1`, spec `8274a07d8ea2`
- Opdracht `sh scripts/opslagcontrole.sh`: uitkomst green, exitstatus 0, gecontroleerde versie inhoud `acd66d0269d1`, spec `8274a07d8ea2`
- Eerdere controlerondes: 4

### Reviews

- Reviewronde 1: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 5, gecontroleerde versie inhoud `0ac38d4459cf`, spec `8274a07d8ea2`, bevindingen: 5
  - hoog: De app kiest uit alle vaste lijsten en het register terwijl de bouwcontrole alleen uit het register kiest en opruimen uitsluitend de databasekeuze beschermt, waardoor bij een nieuwere levering in een aanvullende proeflijst mijn geheugenproef levering 2 voor de belegger koos, levering 1 voor de bouw…
  - hoog: Bij verversen legt beschikbaar de andere cacheleveringen al definitief in de database vast vóór de externe opvraag, zodat na bijvoorbeeld een mislukte SEC-opvraag de volgende opening via werk\_bij een nieuwere levering van de beheeropdracht kan kiezen en de belegger ondanks de foutmelding andere jaa…
  - hoog: De overgang vergelijkt na ingebruikname van de gedeelde cache uitsluitend met de dan actuele database, telt aandelen zonder actuele levering als gelijk en meldt bij verschil ten onrechte dat de oude opslag in gebruik blijft, waardoor een tussentijds gewijzigde of verdwenen keuze onopgemerkt kan bli…
  - hoog: De back-up inventariseert en controleert de cache buiten Opslag om en toetst alleen aangetroffen bestanden, waardoor een vóór de eerste back-up verdwenen bronbestand of een beschadigde vaste lijst met een bestaande goede kopie ongemeld een geslaagde dump kan opleveren die de herstelproef voor regis…
  - middel: De rechtenopdracht maakt ook het door de bestaande beheeropdracht achtergelaten bestand selecties/.publiceren alleen-lezen, waarna de hostgebruiker het bij de volgende publicatie niet meer in append-modus kan openen en geen nieuwe vaste lijst kan publiceren.
- Reviewronde 2: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `8f88b3e49cd0`, spec `8274a07d8ea2`, bevindingen: 2
  - hoog: Bij voorbereiden schrijft de overgang de volledige persoonlijke aandelenlijst met naam, ISIN, notering en actuele leveringskeuze naar het voor alle testomgevingen leesbare overgang.json in de gedeelde cache, in strijd met de expliciete scheiding van appgegevens en broncache in de spec.
  - middel: Een verdwenen bronbestand dat uitsluitend de database noemt, zoals bij de actuele Ahold-levering zonder bekend verzoek, levert met een goede bestaande back-up in mijn geheugenproef (0, \[\], \[\]) op doordat verwacht de dumpverwijzingen uitsluit, waardoor de dagelijkse back-up ongemeld slaagt terwijl d…
  - Tegelijk met de controles (item #11945): controles green in 24 s, review in 53 s
- Reviewronde 3: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 6, gecontroleerde versie inhoud `e718bd1640fa`, spec `8274a07d8ea2`, bevindingen: 1
  - hoog: De aangescherpte back-upcontrole blokkeert de herstelproef vóór het opruimen doordat de database dan nog alle 83 leveringen noemt terwijl alleen de te behouden leveringen zijn overgenomen: mijn geheugenproef met een uitsluitend door de database genoemd oud bestand en een goede back-upkopie geeft ee…
  - Tegelijk met de controles (item #11952): controles green in 26 s, review in 34 s
- Reviewronde 4: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel FAIL, score 7, gecontroleerde versie inhoud `609537ac4616`, spec `8274a07d8ea2`, bevindingen: 1
  - hoog: De nieuwe herstelproef controleert rechtstreeks het interne cachebestand 'overgang', terwijl CLAUDE.md uitsluitend Opslag de cache laat lezen en controleren en de spec alleen Opslag haar indeling laat kennen, zodat deze controle via de publieke API van Opslag moet verlopen.
  - Tegelijk met de controles (item #11959): controles green in 22 s, review in 39 s
- Reviewronde 5: rol `Loop: Review`, provider `codex`, model aangevraagd `gpt-6.3-astra`, uitgevoerd gpt-6.3-astra, oordeel PASS, score 9, gecontroleerde versie inhoud `acd66d0269d1`, spec `8274a07d8ea2`, bevindingen: geen bevindingen
  - Tegelijk met de controles (item #11968): controles green in 22 s, review in 40 s

### Acceptatieproeven

- Versie `9c354168223c`: AKKOORD

### Eigenaarsbesluiten

- 2026-12-22 10:14:02: release geaccepteerd, archiveren gekozen

Onveilig detail, zoals een geheime waarde of een absoluut lokaal pad, is weggelaten.
