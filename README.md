# AIMM

AIMM beantwoordt twee vragen van de belegger:

- Is het een goed aandeel?
- Hoe is het aandeel geprijsd?

Voor beide ligt het theoretisch kader vast. Daaruit volgt de analyse. Die heeft genormaliseerde data nodig, en die
heeft weer betrouwbare bronnen nodig. Niets meer, niets minder.

We bouwen in [kleine, controleerbare stappen](docs/roadmap.md). Elke stap is zichtbaar op het scherm en levert de belegger iets op.

## Starten

```bash
sh scripts/setup-env.sh
export DOCKER_HOST=unix:///run/pma-docker/docker.sock
mkdir -p /opt/dev/aim/aimm-cache && sh scripts/cacherechten.sh
sh scripts/compose.sh up -d --build --wait
```

Daarna staat AIMM op http://127.0.0.1:8504. De sleutels staan in `.env` (niet in Git).

## Wat er staat

- `frontend`: het scherm in de [huisstijl](frontend/app/globals.css).
- `backend/aimm/ophalen`: ophalen bij EODHD (koersen, Zoeken en ID Mapping), FinanceDatabase (sector en bedrijfsgroep), het AFM-register
  geplaatst kapitaal, ESEF en SEC, en de rente op staatsleningen bij Eurostat en US Treasury. FinanceDatabase en de AFM leveren alleen hun
  hele bestand; daarvan blijven de regels van de onderneming ongewijzigd bewaard.
  Laat EODHD bij het zoeken een ISIN leeg, dan leveren de SEC en ESMA FIRDS kandidaten en bevestigt EODHD de notering.
  Alleen ophalen; het antwoord blijft ongewijzigd.
- [Normalisatie](backend/aimm/normalisatie/__init__.py) normaliseert één levering tot jaarcijfers. [Jaarreeks](backend/aimm/normalisatie/jaarreeks.py)
  kiest de publicaties per post. De [ondernemingsregels](backend/aimm/normalisatie/ondernemingen/) toetsen onder meer
  de balans, bedrijfsresultaten, herzieningen en kasopgaven. De [kasbrug](backend/aimm/normalisatie/ondernemingen/kasbrug.py) splitst
  de operationele kasstroom met de rekenrelaties van het verslag uit vanaf de winst. De namen van de posten komen uit het labelbestand
  van de SEC-indiening, of uit het ESEF-pakket en anders het Engelse labelbestand van zijn IFRS-taxonomie.
  Zonder label staat het begrip er in woorden. [Weerbaarheid](backend/aimm/normalisatie/ondernemingen/weerbaarheid.py) geeft per boekjaar de
  rentelast, de kas en de financiële verplichtingen. Sluit de balans niet volledig uit wat een post bevat, dan staan er een onder- en bovengrens.
  [Kostprijs](backend/aimm/normalisatie/ondernemingen/kostprijs.py) neemt de gemelde kostprijs alleen over als het begrip de hele kostprijs omvat of een
  rekenrelatie van de groepsstaat dat aantoont; totale bedrijfskosten tellen nooit als kostprijs. [Verslagtekst](backend/aimm/normalisatie/verslagtekst.py) legt uit het
  nieuwste jaarverslag passages over klanten en concurrentie vast, met hun plaats, of de reden waarom ze ontbreken. Alleen het gesprek gebruikt die tekst.
  [Winstbelasting](backend/aimm/normalisatie/ondernemingen/winstbelasting.py) legt per boekjaar de belasting over de voortgezette activiteiten vast. De
  [winstbrug](backend/aimm/analyse/winstbrug.py) berekent daarmee per jaar de stroom van bedrijfsresultaat naar groepswinst, alleen als één publicatie de drie bedragen samen bevestigt.
  [Winstposten](backend/aimm/normalisatie/ondernemingen/winstposten.py) neemt uit die publicatie deelnemingen en rente over als haar rekenrelaties, of de tegenproef van het bedrijfsresultaat, plaats en teken bewijzen; de rest heet Overig.
  Mist een ESEF-levering een bestand dat het register noemt en dat voor de getoonde boekjaren nodig is, dan noemt
  `onbereikbaar` dat bestand. Een vollediger levering blijft dan de gegevensbasis.
- [Opslag](backend/aimm/opslag.py) bewaart de levering, de genormaliseerde reeks en elke analyse afzonderlijk.
  De bronbestanden en het register van leveringen staan in één [gedeelde broncache](docs/broncache.md), de aandelenlijst,
  de persoonlijke lijsten, de rekeningen en boekingen, de keuze, de jaarcijfers en de analyses in de database. [Opruimen](backend/aimm/opruimen.py) bepaalt welke leveringen blijven.
  [De applicatie](backend/aimm/app.py) coördineert het bijwerken via `werk_bij`. Na een start werkt ze
  op de achtergrond bij wat een nieuwe versie anders berekent. Mislukt een stap, dan legt Opslag dat bij de onderneming vast en blijft de
  laatste leesbare analyse staan met een waarschuwing, ook bij alleen lezen. Prijs rekent dan alleen met jaarcijfers van dezelfde verwerking
  als die analyse. Alleen opnieuw openen, ophalen of een herstart probeert het bijwerken nog eens.
- [Analyse](backend/aimm/analyse/__init__.py) berekent Verdienkracht uit de opgeslagen reeks. Per jaar bevat
  `perioden` de context per post, `batenbasis` zo nodig de afzonderlijke balans bij de baten,
  `balansconflicten` de reden per onbevestigde post en `zelfde_indeling` het bewijs voor een gedeelde
  herindeling met het voorgaande jaar. De analyse koppelt dit bewijs aan de maatstaven van het gekozen model.
- [Prijs](backend/aimm/analyse/prijs.py) berekent per notering koers / winst, ook aan het eind van
  de laatste vijf boekjaren, beurswaarde en kasrendement, en koers / winst op de gemiddelde winst over die boekjaren. Dat
  [gemiddelde](backend/aimm/analyse/gemiddeldewinst.py) deelt de winst voor gewone aandeelhouders van elk jaar door het aantal aandelen van het laatste boekjaar; dat aantal moet
  op de aandelenbasis van de koers staan. De winst en haar afronding komen uit het eigen verslag en anders uit het volgende. [Normalisatie](backend/aimm/normalisatie/ondernemingen/aandeelhouders.py) legt die apart vast (`aanvulling`) als de winst bij de gemelde winst per aandeel daarvan afwijkt.
  Kreeg het aandeel op zijn beurs een nieuwe ISIN, dan beslist [Normalisatie](backend/aimm/normalisatie/wissel.py) eenmaal of de koersreeks doorloopt. Dat vraagt gelijke winst
  per aandeel in de verslagen vóór en na de wissel en een uitdrukkelijke omruil van één op één. Voor een wissel rond het eerste ESEF-verslag bevat de levering ook het laatste
  XBRL-jaarverslag bij de SEC van daarvoor; dat levert geen jaarcijfers.
  Voor koers / winst per boekjaareinde brengt [Normalisatie](backend/aimm/normalisatie/historie.py) elke winst per aandeel op de aandelenbasis van de koers. Met een tussentijds XBRL-bericht bij de SEC rekent zij ook met de
  winst over de laatste twaalf maanden. Dat bericht hoort bij de levering van de jaarcijfers: de applicatie zoekt het na de jaarstukken,
  en een mislukte zoekopdracht houdt de jaarcijfers niet tegen. Bij een Europese onderneming telt een 6-K alleen als
  [Normalisatie](backend/aimm/normalisatie/ondernemingen/tussentijds.py) in het SEC-jaarverslag dezelfde winst vindt als in ESEF.
  Blijft na een verversing de oudere, vollediger levering gelden, dan beslist toch de nieuwste zoekopdracht. Wijken winstbegrip, perioden of bedragen van haar jaarverslag af, dan blijft de twaalfmaandswinst open. Koers, wisselkoers,
  splitsingen, dividend en CFI-code staan los van de jaarcijfers in de database. De applicatie haalt ze bij het openen van
  **Prijs** en van **Mijn aandelen** hoogstens eenmaal per dag op; ontbreekt de slotkoers of wisselkoers van de nieuwste dag nog, dan vraagt ze die na een uur opnieuw, een slotkoers samen met de splitsingen.
  Mijn aandelen vraagt per aandeel eerst de koers (`POST …/koers`); de andere bronnen vult de applicatie daarna aan.
  Opslag bewaart de bronbestanden, de genormaliseerde gegevens en de uitkomst apart. `GET` op dezelfde route leest alleen
  de bewaarde uitkomst.
  [Koers en winst](backend/aimm/analyse/koerswinst.py) zet per koersdag de winst uit het toen bekende jaarverslag tegenover de koers, op de aandelenbasis
  van de koerslijn en met de wisselkoers van die dag. Zo is te zien of een koersverandering uit winst of uit koers / winst kwam.
  [De koerskaart](backend/aimm/analyse/koerskaart.py) zet elk cijfer daarvan in [de vorm voor een getoond cijfer](backend/aimm/analyse/cijfer.py), met de bron die Normalisatie noemt.
  Het koersverloop noemt ook de verandering met het dividend per aandeel van de notering, uit de dividendreeks van EODHD. Die loopt mee in
  dezelfde dagelijkse opvraag. [Normalisatie](backend/aimm/normalisatie/ondernemingen/uitkering.py) bepaalt per boekjaar het betaalde dividend en de bruto inkoop
  uit het kasstroomoverzicht. Een ontbrekende post is alleen nul als de financieringskasstroom sluit en geen andere post de betaling kan bevatten,
  ook niet een post met saldo nul. Een totaal dividend is een bovengrens, tenzij het jaarverslag aanwijst dat het geheel van de eigen aandeelhouders is of
  de betaling exact aansluit op het toegekende en te betalen dividend; bij die aansluiting staat de aanname over de beginschuld erbij. De gecorrigeerde koers van EODHD toetst of de dividendreeks klopt en volledig is; een ingekorte levering vervangt de vorige niet.
  [Analyse](backend/aimm/analyse/uitkering.py) zet ze tegenover de beurswaarde en de kas na leases en rente.
  [Vereiste groei](backend/aimm/analyse/vereistegroei.py) rekent uit hoeveel de kas blijvend moet groeien om de koers te verklaren, met de rente op
  tienjaars staatsleningen in de valuta van de kas als grens. Opslag bewaart die rente per valuta in `rentebronnen`. De applicatie haalt haar hoogstens
  eenmaal per dag op, bij de Treasury zo nodig uit de vorige maand; bij een storing blijft de laatste rente met haar datum gelden.
  [Winst over voor de groei](backend/aimm/analyse/winstover.py) zet de moederwinst na dividend en inkoop tegenover het extra kapitaal dat die groei vraagt.
  Bij een bank of verzekeraar rekent [Prijs](backend/aimm/analyse/boekwaarde.py) met koers / boekwaarde en het rendement op boekwaarde.
  [Normalisatie](backend/aimm/normalisatie/boekwaarde/__init__.py) bepaalt daarvoor uit het laatste jaarverslag welk eigen vermogen en welke winst
  aantoonbaar aan gewone aandeelhouders toekomen; anders geldt het bedrag als `hoogstens`, met de reden. Bij SEC hoort daarom ook
  de XBRL-instantie met rekenrelaties van het laatste 10-K bij de levering.
  Bij een Europese bank mag de toelichting op de winst per aandeel de winst voor gewone aandeelhouders preciezer maken.
  De [lezer](backend/aimm/normalisatie/lezers/banktoelichting.py) neemt alleen wat de bank zelf aanwijst; het
  [bewijs](backend/aimm/normalisatie/toelichtingsbewijs.py) beslist of het aansluit op de XBRL-feiten. Tegenspraak of een onbegrepen eenheid laat de grens staan.
- [Waardering](backend/aimm/analyse/waardering.py) rekent uit eigen aannames de economische waarde per aandeel in vier paden en de operationele marge die
  de koers vraagt, volgens A.3–A.8 en A.11 van het [rekenkader](docs/theorie/ondernemingen/rekenkader.md). Ook of een vastgelegd oordeel nog geldt, staat daar.
  De [grondslag](backend/aimm/analyse/waarderingsbasis.py) is een momentopname van koers, aandelen en jaarcijfers. Zij gaat ondertekend naar het scherm en
  met elke berekening mee terug, zodat een nieuwe koers een oude berekening niet verandert. Opslag bewaart invoer, grondslag en uitkomst per
  notering in `waarderingen`; elke keer bewaren voegt een berekening toe. Alleen gewone ondernemingen hebben deze kaart.
- [Prijsgrenzen](backend/aimm/analyse/prijsgrenzen.py) rekent op die ongeronde paden uit welk jaarrendement de koers geeft en welke koop- en houdgrens bij de eigen
  normen passen, volgens A.6 en A.8–A.10. De keuzes staan onder `persoonlijk` in dezelfde invoer. Een berekening van vóór deze stap krijgt haar grenzen bij het
  heropenen, op de bewaarde paden.
- [Positie](backend/aimm/analyse/positie.py) rekent op diezelfde ontvangsten en verkoop uit hoeveel het gekozen stresspad verliest en welk belang dan
  binnen het eigen verliesbudget en de concentratiegrens past, volgens A.10. De keuze staat onder `persoonlijk.positie`; een oudere berekening heeft er geen.
- [Beslissing](backend/aimm/analyse/beslissing.py) vergelijkt een of twee jaarcijfers met de grens die de belegger bij een besluit vastlegde. Elk model kiest zijn
  cijfers met `toetscijfers`, met de waarden van Verdienkracht. Een besluit bevriest de cijfers van dat moment; `verloop` in de tabel `beslissingen` volgt
  daarna elk boekjaar en bewaart de eerdere waarde als een herziening de uitkomst omkeert. `werk_bij` werkt dat verloop bij, dus na elk ophalen
  en bij openen. Een nieuw besluit is een nieuwe rij en zet het vorige stil. Duiding leest geen besluiten.
- [Cijferpakket](frontend/app/cijferpakket.tsx) geeft Verdienkracht en Prijs van een aandeel als tekst om te kopiëren. Het rendert dezelfde componenten in hun
  [tekstvorm](frontend/app/tekstvorm.tsx): een nieuwe maatstaf op het scherm komt vanzelf mee, een grafiek via haar `aria-label`. Uitklapbaar bewijs valt weg. Het leest
  alleen opgeslagen uitkomsten en toont een prijs alleen bij de jaarcijfers waarop zij rust.
- [Duiding](duiding/) bevat de rollen, het sjabloon en de openingsvraag van de opdracht voor een specialist. Elk bestand in `duiding/rollen` is een rol
  en staat vanzelf in de keuzelijst: de kop is de naam, de vette punten onder **Jouw focus** zijn de uitleg. Het venster van het cijferpakket
  [stelt de opdracht samen](frontend/app/duiding.tsx). De build van het scherm [keurt de bestanden](frontend/app/duidingsbestanden.ts) en stopt met de reden
  als een rolonderdeel of een van de vier velden ontbreekt. `dialoog.md` voegt toe wat alleen in een gesprek binnen AIMM geldt.
  `kaartvraag.md` is de openingsvraag bij een gekozen kaart, voor elke rol en kaart dezelfde. [Kaartcijfers](frontend/app/dialoog/kaartcijfers.ts) kiest per kaart
  de cijfers met hun status; de rol brengt haar focus mee. Een nieuwe rol vraagt zo alleen een tekstbestand.
  `opdrachten.md` bevat de vragen achter `/`: elke kop is de naam, de tekst eronder de vraag die in de editor komt.
  `denktijd.md` is de denktijd zolang de belegger er geen koos; scherm en server lezen haar daar allebei.
  De module [duiding](backend/aimm/duiding/__init__.py) maakt daar per beurt de modelinvoer van en voert het gesprek met Codex of Claude. Zie [De dialoog](#de-dialoog).
- [Mijn aandelen](frontend/app/page.tsx) toont dezelfde selectie als lijst, per sector of per groep.
  [Het overzicht](frontend/app/overzicht.ts) combineert de zoekterm met persoonlijke lijst, positie of broker en sector of industrie.
  Een aandeel op meerdere lijsten telt één keer. De browser onthoudt de weergave en sortering, en per tabblad de zoekterm en filters.
  [Analyse](backend/aimm/analyse/bezit.py) bepaalt uit de boekingen, handmatig of [uit een CSV van DEGIRO of ING](backend/aimm/analyse/bronimport.py), de aantallen per rekening, per broker en samen,
  en de perioden van bezit. Bij een administratieve ISIN-wissel beslist [isinwissel.py](backend/aimm/analyse/isinwissel.py) of de overzichten van de belegger en een openbaar beursbericht van Eurex hetzelfde bewijzen.
  De applicatie vraagt die berichten per kalenderdag op, na een geslaagde opvraag hoogstens eenmaal per dag, en noemt daarbij niets over de belegger. Opslag bewaart ze in `beursberichten` en een bevestigde wissel per rekening in `isinwissels`. Opslag bewaart de uitkomst bij de registratie. Na verkoop blijft de historie via **Eerder in portefeuille** bereikbaar.
  **Portefeuille bijwerken** verwerkt de exports van beide brokers in één transactie. [bijwerken.py](backend/aimm/analyse/bijwerken.py) beslist of elke groep volledig is en welke periode geldt. De applicatie voert de voorstellen per rekening na elkaar uit,
  zodat een aandeel bij twee brokers klopt, en draait ze bij de controle terug.
  [Normalisatie](backend/aimm/normalisatie/bedrijfsindeling.py) leest sector, industrie en rekenmodel uit de regels van FinanceDatabase en valt
  terug op de laatst bevestigde indeling, ook die uit een eerder opgehaald Fundamentals-bestand van EODHD. `kies_indeling` neemt de nieuwste die de onderneming bevestigt.
  Opslag bewaart de indeling per levering. De applicatie legt de getoetste identificatie vast vóór de jaarstukken, zodat de sector ook zonder jaarstukken
  blijft staan. Zo'n identificatie wijzigt geen registratie, overgang of gekozen levering. Zij groeit na een geslaagde opvraag uit tot de volledige levering.
  Ook het bewijs van leveringen die alleen in het register staan, telt mee. Voor het aandeel zelf volstaat dat
  EODHD precies dit ISIN aan de notering koppelt, los van andere registers. Een indeling telt alleen zolang haar bestand in de broncache te lezen is.
  Koers, koers / winst, rendement en beslissing komen per notering uit `GET /api/v1/aandelen/standen`, dat alleen opgeslagen uitkomsten leest. Elk veld faalt op zichzelf.
  [Analyse](backend/aimm/analyse/__init__.py) kiest met `kwaliteit` het rendement van het laatste boekjaar en zijn voorbehouden, zonder terugval naar een eerder jaar, en met `prijsindicator` koers / winst uit de uitkomst van Prijs. Zolang de bronnen na de koers nog binnenkomen, staat een notering op `aanvullen` en leest het scherm de standen opnieuw.
- [Rapportage](frontend/app/verdienkracht/) toont de opgeslagen uitkomst. Zo geeft `kas.na_aankopen`
  de status, de bijbehorende posten en hun betekenis voor de grafiek.
- [Kwaliteitskader](docs/theorie/kwaliteitskader.md) met de rekenkaders en gegevens per financieel model.
- `.ai/loop.json` en `.promptmanager`: de aansluiting op PromptManager. `/start-loop` start een lus via MCP.
- `scripts/check.sh` controleert de backend en de frontend-types tegelijk en legt bij succes vast welke inhoud zij heeft gecontroleerd
  ([bewijs.sh](scripts/bewijs.sh): `backend`, `frontend`, `compose.yaml` en de controle zelf). `scripts/release.sh` voegt samen en
  controleert de samengevoegde versie alleen als dat bewijs voor precies die inhoud ontbreekt. Daarna pusht zij naar main en zet zij de branch live. De [back-up](#back-up-en-herstel) draait apart.

## Ontwikkelen

De eerste stap is [Mijn aandelen](.ai/features/.archive/01-mijn-aandelen/spec.md).
Daarna volgt [Verdienkracht](.ai/features/.archive/02-verdienkracht/spec.md).
Zie [CLAUDE.md](CLAUDE.md) voor de projectafspraken.

Zet lokaal `DB_WACHTWOORD` (hex) en `EODHD_API_KEY` in `.env`. Zet voor een nieuwe
installatie zonder bestaand Codex-volume ook `CODEX_EXTERN=false`.
De architectuurcontrole `sh scripts/architectuur.sh [map]` toetst de regels uit CLAUDE.md; de norm staat in
`scripts/architectuur/regels.toml` en voorbeelden staan in `scripts/architectuur/voorbeelden/`.
De controles draaien in de images van het project. De host heeft alleen Docker nodig.

## Werkmap en release

Ontbreekt bij een zelfstandige implementatie de toegewezen worktree, vraag dan
een werkmap aan bij PromptManager voor AIMM (project 36).

**Externe agents via MCP.** Gebruik voor werkmapbeheer rechtstreeks `promptmanager_execute`
met `project_id: 36` in `arguments`. Open hiervoor geen opdracht met `promptmanager_open`.
Zo ontstaat geen `ai_run`. Blijf in dezelfde clientsessie. Bij een al geopende opdracht
gelden de aangeboden acties van die opdracht.

1. Geef bij `worktree/create` ook `branch` en `purpose` mee (`feature`, `bugfix`, `refactor` of `spike`).
   Bewaar `worktree.id`.
   Werk op de host in `host_working_directory` of in de container in `required_working_directory`.
   Volg de inrichting via `worktree/list` tot `setup_status` op `complete` staat.
   Lees bij `failed` de `setup_message`. Gebruik voor een nieuwe poging `worktree/setup` met `worktree_id`.
2. Gebruik voor een gevraagde handmatige release de [testresultaten](#testen-in-de-worktree)
   van de vrij te geven versie. Ontbreken die, test dan eerst die versie in de worktree.
   Ga met `worktree/return` terug naar de hoofdmap.
   Voer daar `sh scripts/release.sh <branch>` uit. Voor `worktree/merge` vereist PM een open opdracht.
3. Ruim na de geslaagde release alleen de zelf aangemaakte worktree op met `worktree/remove`
   en het bewaarde ID als `worktree_id`. Bij `removal_queued` ruimt de PM-runner ook Docker op.
   Controleer met `worktree/list` tot het ID verdwijnt of `removal_status` op `failed` staat.
   Meld bij een fout de `removal_message` of bij weigering de reden. Forceer geen verwijdering.

## Testen in de worktree

Buiten een Loop controleer je code met `sh scripts/check.sh` (backend en TypeScript).
De backendtests vragen altijd PostgreSQL; zonder database is de controle rood.
In implementatie- en bugfixloops verzorgt PromptManager de standaardcontroles en de acceptatieproef.
Een specloop beoordeelt de tekst in een aparte kopie en voert geen builds of tests uit.
Verzamel alleen aanvullend bewijs voor wat nog onzeker is. Bij alleen Markdown
volstaan syntax- en linkcontroles.

Test geïsoleerd met echte gegevens. Gebruik ook voor de [browserproef](#browserproef-in-de-worktree)
de eigen worktree en ontgrendel uitsluitend met de sleutel van die omgeving.

De Loop-runner heeft de juiste Docker-engine al. Op de host kies je die zoals bij
[Starten](#starten). Gebruik vanaf de worktree-root `sh scripts/compose.sh` zodat de
projectnaam van de runner de eigen omgeving niet overschrijft. Docker ziet de paden
van de runner niet. Gebruik het Compose-netwerk en geef scripts via stdin door. Alleen de
[gedeelde broncache](#de-broncache-koppelen) koppelt een container rechtstreeks, alleen-lezen.

In een door PromptManager ingerichte worktree draait `sh scripts/check.sh` de backendtests
in de API-container met de eigen PostgreSQL-service `db`. Elders, ook in de release, start het
een lege wegwerpdatabase zonder netwerk en ruimt die daarna op. Voor een aanvullende SQL-proef
op de draaiende database volstaat bijvoorbeeld

```bash
sh scripts/compose.sh exec -T db psql -U aimm -d aimm -c 'SELECT current_database()'
```

### De broncache koppelen

Elke container koppelt de [gedeelde broncache](docs/broncache.md) op `/broncache`; niemand kopieert haar.

| Omgeving | Lezen | Bewaren |
|---|---|---|
| App op `main` | Gedeelde cache | Gedeelde cache |
| Beheeropdracht op de host | Gedeelde cache | Gedeelde cache |
| Worktree en Loop | Gedeelde cache, alleen-lezen | Eigen volume `eigen`, verdwijnt met de worktree |

Alleen `scripts/cachemap.sh` bepaalt het pad en alleen `scripts/cacherechten.sh` de toegangsrechten.
Dat pad geldt op de host van de testengine: `/opt/dev/aim/aimm-cache`. De Loop-runner ziet dezelfde map
als `/projects/aim/aimm-cache`, maar dat pad kent de engine niet; geef het dus nooit mee.
`AIMM_CACHE` kiest een andere map, als absoluut pad op de host van de engine. De rootless engine
(`pma-docker`) en de appgebruiker `aimm` in haar containers lezen alleen waar de ACL's dat toestaan,
nu alleen `/opt/dev/aim/aimm-cache`. Kan de engine de gekozen map niet koppelen, dan stopt de opdracht
met de reden van Docker, zonder terug te vallen op de standaardcache. `scripts/compose.sh` weigert elke map die niet de hoofdmap is
en geen eigen testomgeving heeft, want alleen de alleen-lezen koppeling houdt een worktree tegen. Ook de standaardlijst (`loop-65`
met haar oorspronkelijke SHA-256) staat in `scripts/cachemap.sh`.

- **Bouwcontrole.** De Loop draait `check.sh`, `architectuur.sh` en `sh scripts/opslagcontrole.sh --bij-wijziging`.
  De laatste slaat de jaarleveringen over als de wijzigingen sinds de inrichting van de werkmap
  hun verwerking niet raken, bijvoorbeeld bij uitsluitend dividendcorrecties in de prijsnormalisatie.
  Gedeelde code en latere merges tellen mee. Bij twijfel en zonder de optie draait de volledige controle.
  Ze normaliseert en analyseert elke levering van de standaardlijst, en daarnaast bij elk ISIN in het
  register de levering die Normalisatie kiest, met dezelfde koppeling als bij hergebruik en de code
  van de werkmap, zonder netwerk en zonder database, en zet jaarcijfers en analyse streng om naar JSON
  zoals Opslag ze bewaart. Rood noemt per levering de notering, de fout en het pad naar de waarde,
  en bij een tegenstrijdige koppeling het ISIN en de sleutels.
  Groen zegt niets over de juistheid van bedragen. Ze duurt enkele minuten en gebruikt hooguit 4 GB geheugen.
  Breekt de computer een proces af, dan volgt één nieuwe poging; daarna is die levering rood.
  Als informatie noemt ze per onderneming hoeveel omzet, bedrijfsresultaat, investeringen en leases over de laatste
  vijf boekjaren beschikbaar zijn, het nieuwste jaar waarin zo'n bedrag open is terwijl een post wel is gemeld, en
  wie geen jaarcijfers heeft. Dat maakt de controle niet rood. Ze ziet alleen posten die AIMM via de koppeltabellen herkent.
- **Testomgeving.** In de eigen testomgeving van een worktree voegt `sh scripts/compose.sh`
  `compose.broncache.yaml` toe: de API koppelt de cache. Een eigen projectnaam staat in `.env` op precies
  één regel `COMPOSE_PROJECT_NAME=<naam>`, letterlijk, zonder aanhalingstekens, commentaar of `export`, en is
  niet `aimm`. `compose.sh` geeft die naam met `-p` aan Compose. De hoofdmap koppelt de cache met schrijfrecht; elke
  andere map zonder zo'n eenduidige eigen naam wordt geweigerd (`scripts/testomgeving.sh`).
- **Vergelijking.** Zie hieronder.

### Ondernemingen klaarzetten

In de eigen testomgeving van een worktree, met een draaiende API:

```sh
sh scripts/klaarzetten.sh AD.AS SHEL.LSE NKE.US
```

Per noteringscode uit de standaardlijst zet de applicatie het aandeel van het oorspronkelijke
verzoek in de aandelenlijst, zonder **Zoeken**. ISIN en noteringscode komen uit het verzoek;
Normalisatie levert naam en noteringsvaluta uit de levering. Daarna volgen
dezelfde identificatie en koppelingscontrole als bij het ophalen. De database legt de levering vast met haar
oorspronkelijke verzoek en ophaaltijden; de bestanden blijven in de cache. `werk_bij` normaliseert, analyseert en kiest de actuele
levering, zoals na het ophalen. Daarna toont **Verdienkracht** de onderneming zonder bronvraag.

- Een fout bij het opslaan, zoals een waarde die geen JSON is, wordt hier zichtbaar.
- Bij een ontbrekend of beschadigd bestand, een onzekere koppeling of een aandeel dat al in de lijst
  staat, stopt het klaarzetten met de reden. Het haalt nooit iets op.
- In de hoofdmap of zonder eigen projectnaam stopt de opdracht zonder Compose aan te roepen. Een
  draaiende container houdt de koppeling van haar start. Koppelt de API niet alleen-lezen precies de
  gekozen cache (bijvoorbeeld na een andere `AIMM_CACHE`), dan stopt de opdracht met de koppeling die
  zij wel heeft. Start de API dan opnieuw met `sh scripts/compose.sh up -d --wait`. Zonder gekoppelde
  cache weigert de applicatie vóór de eerste schrijfactie.
- Klaarzetten toetst het bewaren van bronbestanden niet. Raakt een wijziging die stap, het ophalen of de
  identificatie, haal dan één onderneming live op via **Zoeken** en vermeld de duur in het verslag.
- Staat een aandeel al in het register of een lijst, dan toont ook **Zoeken** en **Toevoegen** het zonder jaarverslagen
  op te halen. Het log van de API noemt per opvraag wat is hergebruikt en welke bronnen zijn bevraagd.

### Een overgang naspelen

In de eigen testomgeving van een worktree, met een draaiende API, speelt deze opdracht een overgang van CIK
naar LEI na met de gewone route van **Verdienkracht**. Alleen de bronantwoorden zijn nagebootst, uit de broncache:

```sh
sh scripts/proef_overgang.sh begin
sh scripts/proef_overgang.sh ververs-b
```

| Stap | Verwacht |
|---|---|
| `begin` | Zet de proef terug: aandelen A en B tonen SEC, US GAAP, 2020–2024. C is Apple |
| `ververs-b` | B bevestigt CIK 40987 en een LEI: A en B tonen ESEF, IFRS, 2020–2025, dezelfde ophaaltijd |
| `ververs-a` | A levert alleen de CIK: beide tonen dezelfde ESEF-reeks met een nieuwe ophaaltijd |
| `strijdig` | B krijgt CIK 320193 en daarna 999: niets wijzigt bij A, B en C; de reden staat bij B |
| `onbruikbaar` | De ESEF-verslagen zijn onbereikbaar: A en B houden hun reeks; de reden staat bij beide |
| `toon` | De huidige stand |

`strijdig` en `onbruikbaar` werken zowel direct na `begin` als na `ververs-b`. Open de aandelen daarna in
**Verdienkracht**, zo nodig na `sh scripts/compose.sh restart api`. **Opnieuw ophalen** in het scherm bevraagt
de echte bronnen. Die kennen de fictieve aandelen A en B niet, dus gebruik daarvoor de opdracht.

### Twee codeversies vergelijken

`sh scripts/vergelijk.sh <startcommit> [<lijst> <sha256>]` vergelijkt de werkmap, inclusief
lokale wijzigingen, met de startcommit op een lijst uit de gedeelde broncache. Zonder lijstkeuze
gelden `loop-65` en haar oorspronkelijke SHA-256
`6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`. Een eerdere of nieuwe lijst
kies je met haar naam en de SHA-256 die [de beheeropdracht](#broncache-aanvullen-of-verversen)
meldde. Een verversing verandert de standaard nooit. Beide codeversies gaan via stdin naar een
container zonder netwerk en database, die [de broncache koppelt](#de-broncache-koppelen). Daar
controleert de huidige Opslag de lijst tegen de afgesproken SHA-256 en elk bestand bij het lezen.
Beide versies rekenen op dezelfde leveringen.

De uitvoer noemt beide versies, de SHA-256 van de lijst, per onderneming en onderdeel
gelijk of verschil, het aantal verwerkte leveringen, de bronverzoeken, de rekentijd en de
exitstatus. Alleen **alles gelijk** geeft 0. Ontbreekt de set of een bestand, wijkt de lijst
af of faalt een levering, dan stopt de vergelijking met een fout en haalt niets op.
Hergebruik de uitvoer binnen de Loop zolang invoer, rekenwerk en vergelijkingscode gelijk blijven.
Verlangt een opdracht de vergelijking, dan controleert de reviewer selectie en codeversies in
deze uitvoer. Zonder die uitvoer blijft de vergelijking onbewezen. Een gewone bouwstap
vergelijkt niet verplicht. Herstel van de cache staat in
[de herstelinstructies](/opt/dev/aim/aimm-cache/LEESMIJ.md#herstel-op-de-ontwikkelhost).

### Broncache aanvullen of verversen

Buiten de Loop, op de ontwikkelhost, voor één rapporterende onderneming per opdracht:

```sh
sh scripts/broncache.sh aanvullen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst> [<lokale cache>]
sh scripts/broncache.sh verversen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst>
```

De opdracht draait op de host met `python3` (3.13 of nieuwer) en alleen de standaardbibliotheek.
De levering komt in het register, waar de app haar vindt, en in een nieuwe vaste lijst. De centrale functie `lever` (`backend/aimm/bronlevering.py`)
beslist over hergebruik of ophalen, zoals voor **Verdienkracht**. Opslag leest, controleert en
schrijft de cache. De bronsleutels komen uit `.env`; een database is niet nodig en
**Verdienkracht** verandert niet.

- **Aanvullen** hergebruikt een levering van de onderneming uit de gekozen lijst, een andere lijst
  of de meegegeven lokale cache (zelfde opbouw, bijvoorbeeld een herstelde back-up) zonder
  bronverzoek. Alleen als Opslag bevestigt dat er geen levering is, haalt `lever` de onderneming op.
- **Verversen** raadpleegt eerst Opslag en vraagt daarna alleen voor deze onderneming de bronnen opnieuw. Een verslag
  dat de bron ongewijzigd noemt, komt uit de broncache met zijn eigen ophaaltijd: bij ESEF op de SHA-256 van het
  pakket en de beschrijving in het register, bij de SEC op het indieningsnummer. Levert de site van de IFRS-taxonomie een labelbestand niet, dan geldt dat
  uit een eerdere levering van de onderneming. Ontbreekt een bewaard verslag, dan levert de bron het opnieuw. Is het
  beschadigd of niet toegankelijk en is er geen intact exemplaar, dan stopt het verversen met bron, bestand en oorzaak.
  **Opnieuw ophalen** werkt net zo.
  Bestanden uit het ESEF-register komen met hoogstens drie tegelijk binnen, over alle ophaalprocessen samen: de app, de beheeropdracht
  op de host en de testomgevingen delen daarvoor drie sloten op de broncache.
- Is een lijst of een bestand van de gekozen levering onleesbaar of beschadigd, dan stopt de
  opdracht vóór elke opvraag. Dat geldt ook als de lijsten bij het ISIN verschillende bevestigde
  ondernemingen noemen; een `ISIN:`-sleutel wijkt wel voor een bevestigde onderneming. Een
  bevestigde overgang, zoals van CIK naar LEI, legt de nieuwe levering vast als `vervangt`; de
  oude sleutel telt daarna bij elke notering van die onderneming niet meer als tegenstrijdig.
  Bij publicatie bepaalt Opslag alle bevestigde vorige sleutels van de uiteindelijke onderneming,
  ook als die pas na identificatie bekend is, met dezelfde regel als bij het raadplegen. Daartoe
  hoort ook een geïsoleerde `ISIN:`-sleutel die bij hetzelfde ISIN voor de onderneming wijkt.
  Koppelingen die de opvraag zelf bevestigt (een geaccepteerde overgang van de registratie, of een
  CIK die EODHD naast de LEI uit GLEIF noemt) tellen daarbij mee, zodat de hele keten, zoals
  `ISIN:` → CIK → LEI, in de nieuwe lijst staat. Zonder bevestigde CIK ontstaat geen koppeling.
  Na de identificatie toetst de opdracht de sleutel ook aan wat de cache al over de onderneming
  weet. Wijst die op een andere of een tweede onderneming (bijvoorbeeld een CIK die al naar een
  LEI is overgegaan, of een andere LEI bij dezelfde CIK), dan stopt de opdracht vóór elke verdere
  opvraag. Elke volgende lijst van die onderneming, ook na
  overname uit een lokale cache, delen na identificatie of verversen, neemt de overgang over en
  blijft zo zonder de lijst of cache waar die eerst stond bruikbaar.
  Een nieuwe lijst bevat één levering per onderneming; leveringen onder de oude sleutel vervallen.
  Staat de levering al in de gekozen lijst maar de overgang alleen in de lokale cache, dan legt
  een nieuwe lijst de overgang vast. Elke levering behoudt haar eigen verzoek (ISIN en code).
- Bevestigt de identificatie de onderneming niet (bijvoorbeeld een ander ISIN bij EODHD), dan
  stopt de opdracht na de identificatie. Dat geldt ook als de identificatie geen jaarstukken kan
  opleveren (geen rekenmodel, of geen LEI of CIK). Er wordt dan niets bewaard of gepubliceerd.
- Bij een fout noemt de melding de bronnen die al waren opgevraagd.

De uitvoer noemt de gebruikte levering, haar ophaaltijden, de bronnen die zijn opgevraagd en de
nieuwe lijst met haar SHA-256 en het aantal ongewijzigde leveringen. Opslag publiceert de nieuwe
lijst pas na controle van de levering en nooit onder een bestaande naam; de gekozen en eerdere
lijsten blijven leesbaar. Een onderbroken opdracht laat hooguit verborgen tijdelijke bestanden of
ongebruikte bronbestanden achter. Controleer een lijst vóór gebruik vanuit de cache met
`sha256sum --check --quiet selecties/<lijst>.sha256` en vergelijk daarna met
`sh scripts/vergelijk.sh <startcommit> <lijst> <sha256>`.

## Toegang

Open de webpagina op het adres van deze installatie. Ontgrendel AIMM met
`AIMM_API_KEY` uit de lokale `.env`. Deel deze sleutel niet via chat of logs.
`sh scripts/setup-env.sh` maakt alleen een ontbrekende sleutel aan. Een eigen sleutel
bevat minimaal 64 tekens. De browser ontvangt na ontgrendeling een HttpOnly-cookie.
De sessie geldt standaard 30 dagen (`AIMM_SESSION_DAYS`). Vergrendelen wist de cookie.
De sleutel vervangen en de API opnieuw starten maakt bestaande sessies ongeldig.

- Op de eigen computer is het standaardadres `http://127.0.0.1:8504`.
  `AIMM_LOCAL_TRUST=1` geeft de browser rechtstreeks op die lokale origin toegang
  zonder sleutel. Laat deze instelling uit op gedeelde computers en in testomgevingen.
- Voor een ander apparaat in het eigen tailnet wijst Tailscale Serve naar de lokale webpoort.
  Vul de exacte HTTPS-origin uit `tailscale serve status` in bij `AIMM_PRIVATE_ORIGIN`,
  inclusief een afwijkende poort en zonder pad of afsluitende slash. Via deze ingang blijft
  de sleutel nodig. Gebruik geen publieke Funnel. Herstart na aanpassing met
  `sh scripts/compose.sh up -d --wait api` op dezelfde Docker-engine.
- Een API-client gebruikt de sleutel als bearer-token. De interne gezondheidscontrole loopt
  rechtstreeks naar de API. Alleen `/api/v1/` gaat via de webserver.

## Browserproef in de worktree

PromptManager geeft elke worktree een eigen adres, database en sleutel. Maak voor de proef alleen de
testgegevens aan die je nodig hebt, via AIMM zelf. Voeg bijvoorbeeld een aandeel toe via **Zoeken**.

Bij een draaiende acceptatieomgeving opent [metBrowser](frontend/browser.mjs) de eigen
webpagina via Playwright, ontgrendelt die en sluit de browser na de proef.

```bash
sh scripts/compose.sh run --build --rm --no-deps -T e2e <<'JS'
import { metBrowser } from "./browser.mjs";
await metBrowser(async page => {
  console.log(await page.getByRole("heading", { level: 1 }).innerText());
});
JS
```

Voor de bestaande [toegangsproef](scripts/toegang.mjs) met vergrendelen en herladen
gebruik je hetzelfde commando met `< scripts/toegang.mjs` in plaats van het JS-blok.

### Schermproef op klaargezette ondernemingen

Het ophalen van één onderneming kan in een verse worktree langer dan tien minuten duren of
mislukken. Gaat de proef over het scherm, [zet de ondernemingen dan klaar](#ondernemingen-klaarzetten)
en open ze vanuit de aandelenlijst. Zo loopt ook het opslaan mee in de proef.

## De dialoog

Een gesprek begint met de cijfers en waarschuwingen op het scherm; die liggen vanaf dan vast. Een verzonden vraag staat in de database. Het [werkproces](backend/aimm/werkproces.py), de dienst `duiding` in Compose, voert
de beurten één voor één uit met de dienst van het gesprek, Codex of Claude. Het draait op hetzelfde image als de API en kent alleen de database en de
aanmeldingen bij beide diensten. Wat voor elke dienst geldt, staat in [programma.py](backend/aimm/duiding/programma.py); [codex.py](backend/aimm/duiding/codex.py)
en [claude.py](backend/aimm/duiding/claude.py) vertalen alleen de berichten van hun eigen programma. Een dienst erbij vraagt zo'n bestand en een naam in `DIENSTEN`. Bekijk zijn log met `sh scripts/compose.sh logs duiding`.

Een bericht kan een eigen aanname, een citaat en een cijfer bevatten. [vraag.py](backend/aimm/duiding/vraag.py) maakt er de vraagtekst van, die
**Wat stuur ik mee?** letterlijk toont, en weigert een citaat dat niet woordelijk in de genoemde beurt van dit gesprek staat en een cijfer van een
andere gegevensversie of periode. Wat de specialist doorhaalde en wat AIMM toevoegt, zoals een webadres, telt in een citaat niet mee. Een | staat
alleen tussen gekozen cellen van dezelfde rij.
De keuzelijst voor cijfers komt uit de kaarten zelf: een kaart wijst een cijfer aan met `cijfer(…)` uit
[cijferkenmerk.ts](frontend/app/cijferkenmerk.ts) en [cijfers.tsx](frontend/app/dialoog/cijfers.tsx) leest er waarde, eenheid, status en herkomst uit.
Herinvestering, Koers en jaarwinst, Uitkering en kas, Vereiste groei, Winst over voor de groei en Prijs door de jaren leveren hun cijfers rechtstreeks uit de uitkomst, in de vorm
van [cijfer.py](backend/aimm/analyse/cijfer.py). Daar wijst `plaats(…)` alleen aan waar elk cijfer op de kaart staat.
Staat de uitleg bij een ander cijfer, dan noemt de kaart dat cijfer met `uit`; zijn uitleg en voorbehoud gaan dan mee.

De browser stuurt alleen verwijzingen. De API vraagt het gesprekspakket bij de vastgelegde cijfers op bij Rapportage
([gesprekspakket.ts](frontend/pages/api/gesprekspakket.ts)) en toetst elk cijfer daaraan. Rapportage geeft daarbij ook de
tekst van de geciteerde antwoorden zoals het scherm die toont; daaraan toetst de API een citaat. Is zo'n antwoord niet te lezen, dan weigert zij
alleen een vraag die het citeert. Voorvertoning en verzending hebben dus ook de webcontainer nodig.

Een getal in een antwoord is te controleren via een link die AIMM meegeeft. [verwijzing.py](backend/aimm/duiding/verwijzing.py) maakt per beurt de lijst met
links uit het gesprekspakket; Opslag bewaart haar bij de beurt. Een link wordt pas actief als zij in die lijst staat, de vastgelegde uitkomst haar bevestigt
en de tekst eromheen geen ander getal, ander jaar, andere eenheid of andere status noemt. Dat laatste beslist [uitspraak.ts](frontend/app/dialoog/uitspraak.ts).
Achter een bevestigd getal zet het scherm de naam en periode van het vastgelegde cijfer, ook in de kopie. Of de zin die post goed omschrijft, beoordeelt de belegger.
Een mislukte verwijzing, ook naar een kaart of passage, krijgt een teken; `duid` in [antwoord.tsx](frontend/app/dialoog/antwoord.tsx) bepaalt de reden voor scherm, lijst en kopie.
[onderbouwing.tsx](frontend/app/dialoog/onderbouwing.tsx) wijst het cijfer aan op de kaart of toont die reden. In een grafiek markeert `beeld(…)` uit `cijferkenmerk.ts` de tekst.

Klik ik op zo'n cijfer, dan toont [jaarreeks.tsx](frontend/app/dialoog/jaarreeks.tsx) ook de andere boekjaren met dezelfde naam op dezelfde vastgelegde kaart, zonder te rekenen. Een cijfer
over een periode of dag krijgt geen reeks. Analyse beslist in [jaargrenzen.py](backend/aimm/analyse/jaargrenzen.py) bij welke jaarbedragen de vergelijking begrensd is en waarom. Die grens hoort bij het bedrag en is op elke kaart en bij
5 en 10 jaar gelijk; alleen wat van het gekozen beginjaar afhangt, geldt per periode. Een kaart geeft haar mee met `jaargrens(…)` uit `cijferkenmerk.ts`, of leest haar uit `voorbehoud` als het cijfer dat zelf
draagt; zonder een van beide toont de reeks het niet. De kaart toont elke zin die zij zo meegeeft ook zelf als tekst bij de grafiek, met `Grenzen` uit `bronverantwoording.tsx`.

Wie aan zet is, staat bovenaan: de specialist met haar voortgang en daarna haar antwoord, of de editor zodra de belegger na dat antwoord schrijft. Daaronder staat per
beurt één rij, de nieuwste eerst. Het antwoord van de laatste beurt staat in het actieve vlak of, als haar rij openstaat, in die rij, nooit op beide plekken.
[index.tsx](frontend/app/dialoog/index.tsx) beslist de volgorde en toont een verzending meteen. Zij heet voorlopig tot haar kenmerk in het gesprek staat; valt de bevestiging weg,
dan leest het scherm eerst het gesprek en verstuurt het nooit zelf opnieuw. De klok telt vanaf de klik; in een ander venster vanaf `gemaakt_op`, omgerekend met `nu` van de server.
Van een onderbroken beurt is het einde niet bekend en blijft de duur weg.

Codex geeft mededelingen (`commentary`) herkenbaar apart van het antwoord. Opslag bewaart alleen de nieuwste, naast de beurt; zij komt niet in antwoord, citaat of kopie.
Claude geeft ze niet herkenbaar apart; dan toont het scherm alleen naam, stippen en klok.

Elke beurt heeft een rij met het begin van de vraag, de eerste zin van het antwoord en de aantallen gebruikte cijfers en vermeldingen met het teken. [zin.ts](frontend/app/dialoog/zin.ts) beslist
wat een zin is, ook bij citeren, en slaat koppen en vette labels vóór de eerste zin over. De rij toont bij twijfel meer, niet minder.

**Kopiëren** geeft de opgeslagen Markdown van het antwoord met de namen en vindplaatsen van het scherm en bij een mislukte verwijzing de reden als tekst; [antwoord.tsx](frontend/app/dialoog/antwoord.tsx) vervangt
alleen de links. [kopie.ts](frontend/app/dialoog/kopie.ts) zet daar de vraag, de gebruikte cijfers, de geopende webpagina's en de herkomst van die beurt omheen, nooit die van het scherm.

De specialist zoekt en leest zelf op het web, met het gereedschap van haar dienst. [raadpleging.py](backend/aimm/duiding/raadpleging.py) houdt bij waarop zij zocht en welke
pagina's zij opende; Opslag bewaart dat al tijdens de beurt. Geopend is alleen wat de specialist kon lezen: bij Codex een resultaat met
`view` in zijn kenmerk, bij Claude een pagina zonder foutcode. Van een webpagina krijgt Claude een uittreksel; dat staat erbij. Een pdf bewaart Claude eerst als kopie
in haar eigen sessie en telt pas mee als zij die las, met de bladzijden erbij, ook als dat pas bij een latere vraag gebeurt. Een pdf boven 10 MB haalt Claude niet op. Wat zij opvroeg en niet las, ook een deel van een pdf, staat apart. Codex noemt per stap hooguit één opgevraagd adres; mislukte maar een deel van zo'n stap, dan blijft dat onvermeld. Van wie een pagina is, noemt de specialist in een blok
`herkomst` onder haar bericht, dat [programma.py](backend/aimm/duiding/programma.py) uit de tekst haalt; `sec.gov` heet altijd toezicht. [raadpleging.tsx](frontend/app/dialoog/raadpleging.tsx)
toont dit onder het antwoord. Een weblink in een antwoord werkt alleen naar een pagina die in dit gesprek is geopend, en opent het adres waarop dat lukte.
Alleen een getal dat AIMM bevestigt is onderstreept; een webpagina heeft ↗, een passage of kaart ›.

Op dezelfde manier vraagt `dialoog.md` om hooguit drie vervolgvragen in een blok `vervolg`, elk met een reden en zo nodig een andere rol. [programma.py](backend/aimm/duiding/programma.py) haalt het blok uit de tekst,
ook terwijl die nog binnenkomt, en Opslag bewaart de vragen naast het antwoord. Een onleesbaar blok levert geen vragen op. De vraag die een rol beantwoordt, staat als **Jouw vraag** in haar rolbestand.

[verbruik.py](backend/aimm/duiding/verbruik.py) brengt limiet en context van beide diensten in één vorm. AIMM verstuurt er nooit een beurt voor: Codex meldt haar limieten ook bij de modellenlijst, Claude alleen
tijdens een beurt. Een limiet zonder bekende duur telt niet mee, en na haar herstartmoment heet zij onbekend. `geldend` levert vooraf wat vanaf welk moment geldt; het scherm vergelijkt alleen met de klok. Context is het geheugen na de laatste stap van de laatste beurt: bij Codex `last`, bij Claude
`get_context_usage`.

Hoort de kaart *Klant en concurrentie* bij de vraag, dan gaan ook de passages uit de vastgelegde cijfers mee, als citaat en met een eigen link per passage.
De belegger leest ze vooraf via **Bekijk** en na een antwoord via **Verslagtekst**. Het scherm zet de vastgelegde plaats bij de link als het antwoord haar weglaat.

**Kwaliteitsoordeel** begint een eigen gesprek met de kaarten die het oordeel dragen, waaronder *Klant en concurrentie*. De ingang gaat zelf als
kaart `kwaliteit` mee. Daaraan ziet de API dat Duiding een eindoordeel geeft, met de onderdelen *Kwaliteitsoordeel* en *Eerste kwaliteitsoordeel* uit
`dialoog.md`. Zonder die kaart geldt voor een gesprek over de klant *Klantvraag*, zonder eindoordeel. De vraag staat in `kaartvraag.md`.

De belegger kiest per gesprek de dienst en per vraag model en denktijd. Een andere dienst kent het lopende gesprek niet; daarmee begint een nieuw gesprek met dezelfde
vraag, rol, kaarten en cijfers. Het werkproces vraagt de lijst elk uur aan elke dienst, na een mislukte keer elke minuut, en bewaart haar via Opslag; de API leest haar daar.
[codex.py](backend/aimm/duiding/codex.py) laat denktijden weg die hulpagenten inzetten of na de beurt doorwerken, en voert ze ook niet uit. Codex bevestigt model en denktijd niet.
Bij een antwoord staan zij daarom als aangevraagd, tenzij de dienst een ander model meldt. Ook Claude mag van AIMM niet zelf op een ander model overstappen. [statusbalk.tsx](frontend/app/dialoog/statusbalk.tsx) toont de dienst, met daarachter de keuze en het verbruik en [modelkeuze.tsx](frontend/app/dialoog/modelkeuze.tsx)
de vermelding, ook in de kopie. De laatste keuze staat per dienst in de browser en geldt dus per apparaat.

### Aanmelden bij Codex

Meld AIMM eenmaal aan met het abonnement:

    sh scripts/compose.sh exec duiding codex login --device-auth

Opgeslagen API-sleutels tellen niet mee. Verwijder je het Codex-volume, dan blijven de gesprekken leesbaar, maar is
verdergaan alleen mogelijk in een nieuw gesprek.

### Aanmelden bij Claude

Claude werkt met een token van het abonnement, dat een jaar geldig is. Maak het aan:

    sh scripts/compose.sh exec duiding claude setup-token

Open het adres dat verschijnt, keur goed en plak de code terug. Zet het token daarna zelf in `.env` als `AIMM_CLAUDE_TOKEN=…` en start het werkproces opnieuw:

    sh scripts/compose.sh up -d --no-deps duiding

Deel het token niet en zet het niet in Git. Alleen het werkproces krijgt het, en dat geeft het alleen door aan Claude. Een API-sleutel krijgt Claude niet.
Meldt Claude toch een sleutel of gebruik buiten het abonnement, dan stopt AIMM de beurt. Zonder of met een verlopen token zegt AIMM dat bij de vraag; Codex werkt dan gewoon.
Een worktree krijgt dit token niet mee. De sessies en gelezen pdf's staan in het volume `claude`. Verwijder je dat, dan geldt hetzelfde als bij Codex.

### De dialoog naspelen

In een worktree speelt `sh scripts/proef_dialoog.sh` de dialoog na zonder abonnement: de echte software van Codex en Claude en de
klaargezette cijfers, met een nagebootste modeldienst.

    echo AIMM_CLAUDE_TOKEN=proef >> .env        # alleen in de worktree, zodat ook Claude antwoordt
    sh scripts/compose.sh up -d --no-deps duiding
    sh scripts/klaarzetten.sh AD.AS
    sh scripts/proef_dialoog.sh aan             # vanaf nu antwoordt de testdienst
    sh scripts/proef_dialoog.sh invoer          # de laatste modelinvoer met model, denktijd en gereedschap
    sh scripts/proef_dialoog.sh uitval          # laat het werkproces wegvallen; daarna weer: aan
    sh scripts/proef_dialoog.sh nieuwe-versie   # vervang de cijfers en verwijder de oude levering uit de proefdatabase
    sh scripts/proef_dialoog.sh uit

Een vraag met “ondanks” wacht na het eerste deel van het antwoord, een vraag met “tegenvraag” krijgt een tegenvraag terug en bij een vraag met “weiger” bestaat het gekozen model niet.
Elk ander antwoord verwijst naar drie cijfers, en met verslagtekst naar twee passages en een plaats die niet bestaat. Met “zonder links” staat er geen verwijzing in, met “foute links” twee goede naast vijf onjuiste. Met “tabel” staat de groepswinst per jaar in een tabel en met “koers” noemt het antwoord een koersverandering.
Onder elk antwoord staan drie vervolgvragen. “Onbekende rol”, “zonder reden”, “vijf vragen”, “onleesbaar”, “open blok” en “geen vragen” geven een afwijkend blok.
Codex meldt 6% van de week en 27% context, Claude 53% van de week naast 74% van een onbekende limiet. Met “verlopen” ligt het herstartmoment in het verleden (Claude Code geeft zo'n venster niet door, dan blijft de vorige meting staan) en met “zonder meting” meldt de dienst geen limiet.
Alleen bij Codex geeft “onderzoek” twee mededelingen en vijf zoekopdrachten zonder geopende pagina.
Alleen bij Claude opent “bronnen” echte webpagina's en pdf's, waaronder een die niet bestaat, mislukt bij “bladzijde 7” of “bladzijde 1-20” daarna in hetzelfde gesprek eerst 1-30 en lukt alleen dat deel, stopt “middenin” met een weigering na de eerste regels, is bij “limiet” de limiet bereikt en is bij “aanmelding” het token ongeldig.
De versies van Codex en Claude staan vast in `backend/Dockerfile`. Draai bij een nieuwe versie deze proef en controleer met `invoer`
dat het proefmodel bij Codex alleen `message_user` en `web_search` krijgt en bij Claude alleen `Read`, `WebFetch` en `WebSearch`. Het echte model van Codex zoekt vanuit een klein programma (`codex-code-mode-host`) en
krijgt meer namen te zien dan dat. Laat het in een echte beurt `ALL_TOOLS` opnoemen: naast `web__run` stonden daar bij 0.180.0 alleen `apply_patch`, de klok,
een vraag aan de gebruiker en de lege lijst met MCP-bronnen, en geen hulpagent.

## Back-up en herstel

De dagelijkse back-up bewaart de database en de gedeelde broncache. Opslag controleert de SHA-256 van elk
bestand dat in de cache staat of dat het register, een vaste lijst of de dump noemt, en overschrijft nooit een
goede kopie. Ontbreekt een bestand in de cache of is het beschadigd, dan blijft de goede kopie staan en eindigt
de opdracht met een fout. Ontbreekt een goede kopie, of is een map onleesbaar, dan verschijnt geen nieuwe dump. Opgeruimde leveringen blijven in de back-up herstelbaar.

Op de ontwikkelhost draait `aimm-backup.timer` dagelijks om 00.30 uur lokale tijd.
Installeer op main met `systemctl --user link "$PWD/scripts/aimm-backup.service"`
en `systemctl --user enable --now "$PWD/scripts/aimm-backup.timer"`.
Gebruik `systemctl --user start aimm-backup.service` voor de eerste of een extra kopie.
De bestaande synchronisatie neemt `/srv/aimm-backups` om 01.00 en 13.00 uur mee naar Google Drive.
De release vermeldt de laatste back-up in het log. Zij ruimt op wat ouder is dan een dag: deploy-logs,
mappen van een afgebroken release en bewijs van controles. In een worktree bewaart
`sh scripts/backup.sh` de eigen database, het volume `eigen` en de gedeelde bestanden die haar database noemt in
het volume `backups`.

Herstel met de API gestopt: eerst de cache volgens [de uitleg bij de cache](docs/broncache.md#herstel-op-de-ontwikkelhost),
daarna de gekozen dump met `pg_restore` in een lege database. Start dan de API. Een dump van
`aimm-20261217-daily` tot en met `aimm-20261222-daily` start eerst eenmaal met versie `a487d41`, die de tabellen
omzet, en daarna met de actuele versie. De dumps van 15 en 16 december 2026 zijn van de oude AIMM en leveren hier
geen gegevens op. `sh scripts/herstelproef.sh` beproeft de laatste back-up in een lege, tijdelijke omgeving: elk aandeel en
elke levering in het register en de vaste lijsten.

## Opruimen

De app op `main` ruimt na elke geslaagde verversing de oude leveringen van die onderneming op. Wat blijft en
waarom, staat op één plek: [`beoordeel`](backend/aimm/opruimen.py). De keuze van de database en die van het
register blijven allebei. Bewaart op dat moment een andere
omgeving, dan gaat dat voor en ruimt een volgende verversing op. Mist een gekozen levering een bestand, dan
verdwijnt er niets. Het log van de API noemt het aantal verwijderde leveringen en bestanden.
