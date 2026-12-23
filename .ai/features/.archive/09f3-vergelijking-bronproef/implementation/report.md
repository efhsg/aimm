# Bouwverslag 09f3 · De gedeelde broncache per onderneming aanvullen en verversen

## Uitkomst in het kort

Met `sh scripts/broncache.sh aanvullen|verversen <ISIN> <code> <lijst> <sha256> <nieuwe lijst> [<lokale cache>]`
vul ik buiten de Loop één onderneming aan of ververs ik haar levering. Er is geen database nodig.
De uitvoer noemt de gebruikte levering met haar vindplaats, de ophaaltijden, de bronnen die zijn
opgevraagd (of "geen") en de nieuwe lijst met haar SHA-256 en het aantal ongewijzigde leveringen.
Verdienkracht en de beheeropdracht gebruiken dezelfde functie `lever`. Die raadpleegt altijd eerst
Opslag. `sh scripts/vergelijk.sh <commit> [<lijst> <sha256>]` kiest optioneel een lijst. Zonder
keuze gelden `loop-65` en `6ff48256…cbdcd`.

Bronproef met Genuine Parts (US3724601055 GPC.US):

- aanvullen uit de vaste set: 0 bronverzoeken;
- opnieuw aanvullen: 0 bronverzoeken;
- lokaal overnemen: 0 bronverzoeken, met ophaaltijden en SHA-256's gelijk aan het origineel;
- gericht verversen: alleen GPC opgevraagd, de andere 19 leveringen zijn identiek;
- onderbroken verversen: de vorige lijst blijft bruikbaar.

`vergelijk.sh` geeft tegen `a7072e3` op de nieuwe lijst en op `loop-65` telkens 20 leveringen,
140 van 140 gelijk, 0 bronverzoeken en exitstatus 0.

## Wijziging

- **Applicatie: `backend/aimm/bronlevering.py` (nieuw)** bevat `lever(opslag, isin, code, ververs=)`.
  Dat is de enige ingang voor `haal_jaarcijfers` en `haal_aanvulling`. `lever` werkt zo:
  1. Ze vraagt `opslag.beschikbaar(isin, code)`, ook bij verversen. Een fout van Opslag stopt hier.
  2. Bij aanvullen hergebruikt ze een bruikbare levering.
  3. Anders volgen identificatie (EODHD, GLEIF) en `controleer_koppeling`.
  4. Daarna `opslag.deel(...)`, alleen bij aanvullen: heeft de onderneming al een levering via een
     andere notering, dan stopt het hier.
  5. Pas dan volgen SEC/ESEF, `bewaar_bestand` per bijlage en `bewaar`.

  De module kent geen webframework en geen database. Zo draaien beide aanroepers dezelfde code.
- **`backend/aimm/app.py`**: `verzamel` roept `lever(Verdienkracht(id), …)` aan. De klasse
  `Verdienkracht` doet de bestaande databasestappen: controle van notering en koppeling onder
  vergrendeling, identificatielevering, opslag van de levering en koppeling. `werk_bij`, de
  verversingsmelding en `rond_af` zijn ongewijzigd.
- **Opslag (`backend/aimm/opslag.py`)**, publieke API van `Broncache`:
  - `beschikbaar(isin, code, lijst, sha256, lokaal=None)` zoekt achtereenvolgens in de gekozen
    lijst, de andere lijsten (elk gecontroleerd tegen het eigen `.sha256`) en een lokale cache.
    Noemen de lijsten bij één ISIN twee ondernemingen, dan is dat tegenstrijdig.
  - `van(onderneming, …)` zoekt een levering van dezelfde onderneming.
  - `beschikbaar` en `van` lezen elk bestand van de **gekozen** levering met de bestaande
    `_lees`-controle vóór het antwoord. De andere 450 bestanden worden alleen op aanwezigheid
    gecontroleerd.
  - `bewaar_bestand`, `neem_over` (oorspronkelijke ophaaltijden) en `publiceer(naam, lijst,
    sha256, levering, vervang)` vormen de schrijfkant.
  - `publiceer` controleert eerst volledigheid, ophaaltijden en de SHA-256 van elk bestand. Daarna
    schrijft ze eerst `<naam>.sha256` en als laatste `<naam>.json`, via `os.link`. Een bestaande
    lijst wordt dus nooit overschreven. Tijdelijke bestanden zijn verborgen. Bestanden zijn `0400`.
    Een map zonder schrijfrecht krijgt alleen tijdens Opslags eigen schrijfactie `u+w`.
  - psycopg is optioneel geladen. Broncache werkt zo met alleen de standaardbibliotheek.
- **`scripts/broncache.py` en `broncache.sh`**: de beheeropdracht op de host (`python3` ≥ 3.13). De
  adapter `Gedeeld` geeft `lever` de broncache. Bronsleutels komen uit `.env`.
  **`scripts/cachemap.sh`** is nu de enige plek die de cachelocatie bepaalt, voor beide scripts.
- **`scripts/vergelijk.sh`**: neemt optioneel `<lijst> <sha256>` en leest symbolische links
  (`tar --dereference`). Het script haalt nog steeds niets op en importeert `lever` niet.
- **A1 (`regels.toml`, `controle.py`)**:
  - `[ophalen]` noemt `functie = "aimm.bronlevering.lever"` en de twee ingangen. A1 meldt elke
    aanroep daarvan buiten die functie. Dat geldt in `backend/aimm/` en `scripts/*.py`, ook via
    een alias of het pakket. `zoek_noteringen` valt erbuiten.
  - `applicatie` is een lijst (`aimm.app`, `aimm.bronlevering`). Het contract "alleen het pakket
    zelf" geldt dus ook voor de nieuwe module. Een module die in een voorbeeld ontbreekt, levert
    niets op.
  - De gedeelde importbinding (`_bindingen`, `_doel`) is uit de opslagcontrole gehaald. De
    meldingen blijven gelijk.
- **README**: lijstkeuze bij de vergelijking en de nieuwe sectie *Broncache aanvullen of
  verversen*.
- **Test**: `backend/tests/test_bronlevering.py`, één geparametriseerde test, uitgewerkt onder
  acceptatie 3 en bijgewerkt in *Herstel R1*.

## Bewijs

Bronproef op de echte levering van Genuine Parts uit #65 (`loop-65 #20`, 57 bestanden). De
lijst `zonder-gpc` is `loop-65` zonder die onderneming. De scripts stonden in
`bronproef/` en draaiden `scripts/broncache.py` met tellende vervangers voor Ophalen.
Elke netwerkverbinding wordt geweigerd en geteld.

Bij het archiveren op 23 december 2026 zijn de acht proefscripts uit de map verwijderd. Ze staan
in de geaccepteerde versie: `git show e7f9522:.ai/features/09f3-vergelijking-bronproef/implementation/bronproef/<naam>`.
Ze zijn geschreven voor de code van vóór 09l; of ze op latere code draaien, is niet beproefd.

### Acceptatie 1

| Stap | Uitvoer (kern) | Opvragen | Netwerk | Status |
|---|---|---|---:|---:|
| Aanvullen op `zonder-gpc` | hergebruikt uit `loop-65 #20`; nieuwe lijst `aangevuld` `388c5e5c…20728`, 20 leveringen, 19 ongewijzigd | geen | 0 | 0 |
| Opnieuw aanvullen op `aangevuld` | hergebruikt uit `aangevuld #20`; "Geen nieuwe lijst" | geen | 0 | 0 |
| Lokaal: cache B met alleen `zonder-gpc`, lokale cache met alleen GPC | hergebruikt uit `export-gpc #20 (lokaal)`; `lokaal-aangevuld` `7fea60af…cd722` | geen | 0 | 0 |
| Verversen op `aangevuld` (nagespeeld antwoord, ophaaltijd 2026-12-21T12:00Z) | nieuw opgehaald, 57 bestanden; `ververst` `8c4aaaf8…1bca`, 19 ongewijzigd | EODHD GPC.US 1, SEC 40987 1, SEC-bijlagen 40987 1 | 0 | 0 |

Controle (`bronproef/controle.py`):

- **Lokaal overgenomen levering:** ophaaltijden en SHA-256's zijn gelijk aan `loop-65 #20`. De
  57 bestanden in B zijn eigen kopieën en bij het lezen gecontroleerd.
- **`ververst`:** de overige 19 leveringen zijn identiek aan `aangevuld`. GPC heeft overal
  ophaaltijd `2026-12-21T12:00:00+00:00`, dezelfde inhoud en id 21. Er kwamen 0 nieuwe
  bronbestanden bij, omdat de inhoud gelijk was.
- **Echte route:** `AIMM_CACHE=<proefcache-a> sh scripts/broncache.sh aanvullen … zonder-gpc …
  aangevuld-via-sh` draaide op host-`python3` zonder Docker. Uitkomst: "Opvragen bij bronnen:
  geen", 20 leveringen, 19 ongewijzigd, exit 0.

### Acceptatie 2

- **Onderbroken verversen.** De verbinding valt weg bij de SEC-bijlagen. Uitvoer: "Gestopt:
  Verbinding verbroken … De lijst aangevuld blijft ongewijzigd.", status 1. Er verscheen geen
  nieuwe lijst; alleen eerder gepubliceerde namen staan in `selecties/`, zonder verborgen restanten.
  `sha256sum --check --quiet` slaagt voor `loop-65`, `zonder-gpc`, `aangevuld`, `ververst` en
  `lokaal-aangevuld`. Opnieuw publiceren onder `aangevuld` wordt geweigerd: "Selectie aangevuld
  bestaat al; een lijst wordt nooit overschreven."
- **Na geslaagde verversing.** `aangevuld #20` en `loop-65 #20` zijn nog leesbaar: 57 bestanden,
  elk tegen de SHA-256 gecontroleerd, met de oorspronkelijke ophaaltijden.
- **Beschadigde gekozen levering.** Eén GPC-bestand in cache B is een eigen kopie. Ik verving het
  door een zelfstandig bestand met andere inhoud. Aanvullen en verversen stoppen beide vóór elke
  opvraag: "Gestopt: Beschadigd bronbestand. Levering 20 · SEC (lokaal-aangevuld #20).", status 1,
  opvragen geen, netwerk 0.
- **`vergelijk.sh` tegen `a7072e3`**, werkmap `0462bcf`, zonder lokale wijzigingen:

  | Aanroep | Lijst en SHA-256 | Leveringen | Gelijk | Bronverzoeken | Exit |
  |---|---|---:|---:|---:|---:|
  | `AIMM_CACHE=<proefcache-a> sh scripts/vergelijk.sh a7072e3 ververst 8c4aaaf8…` | `ververst`, `8c4aaaf860fefdb73eb07933e67e272949e06e438114b45d9b1a692b2c0e1bca`; GPC als `ververst #21` | 20 van 20 per versie | 140 van 140 | 0 en 0 | 0 |
  | `sh scripts/vergelijk.sh a7072e3` | `loop-65`, `6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd`; cache `/projects/aim/aimm-cache` | 20 van 20 per versie | 140 van 140 | 0 en 0 | 0 |

### Acceptatie 3

- **Gedragstest.** `test_opslag_gaat_voor_elke_opvraag_en_bepaalt_wat_er_wordt_opgehaald` heeft
  9 gevallen:
  - aanvullen, al aanwezig;
  - aanvullen, alleen lokaal beschikbaar;
  - aanvullen, bevestigd ontbrekend;
  - nieuw aandeel van een onderneming met levering;
  - verversen;
  - verversen met een `ISIN:`-sleutel;
  - verversen met een beschadigd bestand;
  - verversen met een tegenstrijdige registratie in Opslag;
  - verversen waarbij de identificatie de registratie niet bevestigt.

  De test gebruikt een echte `Broncache` in `tmp_path`, zonder netwerk en zonder database. Hij legt
  per geval de exacte reeks vragen aan Opslag en Ophalen vast. Een opvraag vóór
  `opslag.beschikbaar`, of in een geval zonder opvragen, faalt direct.
  - Mutatieproef: met verversen zonder eerst Opslag falen alle 5 verversgevallen.
  - `sh scripts/check.sh` op `0462bcf`: 62 geslaagd (was 53), typen in orde. Voor de stand na
    herstel R1: zie hieronder.
- **Architectuurcontrole** (`sh scripts/architectuur.sh`):
  - productiecode: A1–A5 elk 0, "geen schendingen";
  - `voorbeelden/schoon`: alle 0;
  - `schending`: A1 2, A2 3, A3 2, A4 5, A5 3, gelijk aan 09f2;
  - `onleesbaar`: A5 onvolledig, gelijk aan 09f2.
- **A1-proef op een tijdelijke kopie.** Toegevoegd: in `app.py` een import van `haal_jaarcijfers`
  en `def snel_ophalen(code): return haal_jaarcijfers(code)`, en in `bronlevering.py`
  `from .normalisatie.identificatie import Identificatie`.

  ```
  A1 backend/aimm/app.py:345  haal_jaarcijfers(code)
      Financiële bronleveringen worden alleen via aimm.bronlevering.lever opgehaald; die raadpleegt eerst Opslag.
  A1 backend/aimm/bronlevering.py:12  aimm.bronlevering -> aimm.normalisatie.identificatie
      De applicatie gebruikt alleen de publieke ingang van een module, het pakket zelf.
    A1 Modulegrenzen             2
  Resultaat: schendingen gevonden
  exitstatus 1
  ```

  Een eerdere variant met een script `scripts/omweg.py` gaf ook meldingen voor
  `o.haal_aanvulling(…)` na `import aimm.ophalen as o`, voor `ophalen.haal_jaarcijfers(…)` en voor
  `h(…)` na `from aimm.ophalen import haal_aanvulling as h`. `zoek_noteringen` gaf geen melding.

### Verdienkracht via dezelfde functie

Losse proef in de eigen Compose-omgeving op een tijdelijke database. De database werd na afloop
verwijderd. `verzamel` kreeg de opgeslagen GPC-bestanden als nagespeelde bron:

| Stap | Opvragen | Uitkomst |
|---|---|---|
| Nieuw aandeel | EODHD, SEC, SEC-bijlagen | registratie `CIK:40987`, levering 1 actueel, analyse aanwezig, geen fout |
| Verversen | EODHD, SEC, SEC-bijlagen | levering 2 actueel |
| Opnieuw zonder verversen | geen | levering 2 blijft actueel |

## Isolatie van de bronproef

- **Originelen alleen als leesbron.** De proefcaches staan in `/projects/aim/proef-09f3.yLFa/`,
  buiten Git en buiten de werkmap. Ze bevatten eigen mappen met per bestand een **symbolische
  link** naar het origineel. Er zijn geen harde links en geen `chmod` op gedeelde bestanden of
  mappen gebruikt. Lijsten en controlebestanden zijn eigen kleine kopieën (samen ±6 MB). Alleen
  de lokale overname maakte echte kopieën: 60 MB voor GPC in cache B. Er is geen volledige kopie
  van de cache gemaakt.
- **Waarom de originelen veilig bleven.** Opslag opent een bestaand pad nooit om te schrijven.
  `_bewaar` slaat een bestaand bestand over, ook als het een link is, en publiceert alleen via
  nieuwe namen. De mappen in de proefcache zijn eigen en schrijfbaar, dus `_schrijfbaar` deed
  daar niets. Beschadigd is alleen een eigen kopie in cache B; die kopie is vervangen, niet
  bewerkt. `vergelijk.sh` volgt links bij het inpakken. Alleen de kopie in de container wordt
  alleen-lezen gemaakt.
- **Controle achteraf.** `find /projects/aim/aimm-cache -newer marker -o -cnewer marker` gaf
  0 treffers, dus ook geen gewijzigde rechten. `sha256sum --check --quiet selecties/loop-65.sha256`
  slaagde. De cache heeft nog 453 bestanden.
- **Hergebruik door de acceptatietest.**
  - Het bewijs staat in `/projects/aim/proef-09f3.yLFa/`: `vergelijk-ververst.log`,
    `vergelijk-standaard.log` en `check.log`. De proefcaches zijn met `controle.py` opnieuw te
    controleren.
  - Een nieuwe proef: maak een lege map met `mktemp -d /projects/aim/proef-09f3.XXXX`. Daarin
    `python3 bronproef/opzet.py <map>`, daarna de stappen met `bronproef/proef.py` en
    `bronproef/controle.py <map>`.
  - Een volledige herhaling in een lege map gaf dezelfde uitkomsten. Een proefmap is daarna veilig
    te verwijderen met `rm -rf`: dat verwijdert alleen links, niet de doelen.
  - Pak een proefcache niet uit, kopieer hem niet met `cp -L` of `-a` naar de cache terug, en
    gebruik er geen `chmod -R` op.

## Architectuur

`lever` staat niet in `app.py` maar in `backend/aimm/bronlevering.py`. Dat is een
applicatiemodule zonder webserver, op voorstel van de monitor tijdens de bouw. `app.py` bouwt bij het
laden de webserver en de toegangsinstellingen op en heeft fastapi en psycopg nodig. De
beheeropdracht moet op de host draaien, want Docker kan de cache niet koppelen. Het eerdere
alternatief was een eigen protocol tussen twee processen; dat is vervallen.

- **Bewaking.** A1 geeft de nieuwe module dezelfde regels als `app.py`.
- **Strijdige bron.** De zin in CLAUDE.md "de applicatie `backend/aimm/app.py`" noemt dit
  bestand nog niet.
- **Eenvoudigste herstel.** Erwin vult die zin aan met "en `backend/aimm/bronlevering.py`". Ik
  heb CLAUDE.md niet gewijzigd.

## Herstel R1

**Oorzaak.** Drie beslissingen gingen uit van een aanname in plaats van een controle:

1. `lever` hield een identificatie met fout voor een geldige onderneming;
2. Opslag woog alle bewaarde lijsten als gelijkwaardige registratie;
3. Verdienkracht vatte het nummer van de actuele levering op als bewijs dat zij bruikbaar is.

Elk herstel staat bij de module die de beslissing neemt.

- **R1-F1, normalisatie (`controleer_koppeling`).** Een identificatie met fout bevestigt nooit een
  onderneming; `controleer_koppeling` stopt dan met die fout. `lever` stopt daardoor na de
  identificatie. Er wordt niets bewaard of gepubliceerd. Verdienkracht krijgt de oorzaak als
  melding van de opvraag; voorheen werd een levering met die reden bewaard.
- **R1-F2, Opslag (`Broncache.beschikbaar`).** Noemt de gekozen lijst het ISIN, dan geldt haar
  onderneming. Een verversing vervangt de sleutel in de nieuwe lijst, en oudere lijsten blijven
  als geschiedenis bestaan. Noemt de gekozen lijst het ISIN niet, dan gelden de andere lijsten;
  een `ISIN:`-sleutel wijkt daar voor een bevestigde onderneming. Twee bevestigde ondernemingen
  bij één ISIN blijven tegenstrijdig.
- **R1-F3, applicatie (`Verdienkracht` in `app.py`).** `beschikbaar` en `deel` lezen de
  actuele levering via `Jaarcijfers.levering` en controleren daarbij elk bestand. Een ontbrekend
  of beschadigd bestand stopt de opvraag met de oorzaak, vóór elke bronopvraag. Delen gebeurt
  alleen met een gecontroleerde levering.
- **R1-F4, Opslag (`publiceer`).** Een slot (`flock` op het verborgen `selecties/.publiceren`)
  houdt de naamcontrole en beide schrijfstappen samen.
- **R1-F5, `lever` en `scripts/broncache.py`.** Bij een fout krijgt de melding "Opgevraagd: …",
  en de beheeropdracht toont die.
- **Test.** Op verzoek is de test beperkt tot de stille risico's: Opslag vóór elke opvraag, geen
  opvraag bij hergebruik, beschadiging, onjuiste identiteit en tegenstrijdige registratie. De
  volgorde van de interne bewaarfuncties wordt niet meer vastgelegd. Er kwamen twee gevallen bij:
  - "nieuw aandeel, EODHD noemt een ander ISIN";
  - "aanvullen na verversen van een `ISIN:`-sleutel".

  Het geval met de tegenstrijdige registratie staat nu in twee niet-gekozen lijsten. Zonder het
  herstel van R1-F1 en R1-F2 falen precies de twee nieuwe gevallen. `sh scripts/check.sh`: 64
  geslaagd, typen in orde. `sh scripts/architectuur.sh`: geen schendingen.

### Praktijkproeven herstel

Isolatie zoals hierboven: een nieuwe proefcache met symbolische links, geen harde links en geen
`chmod`. Daarna gaf `find … -newer/-cnewer` 0 treffers in `/projects/aim/aimm-cache` en slaagde
`sha256sum --check` voor `loop-65`.

| Proef | Uitkomst |
|---|---|
| R1-F1: aanvullen US3724601055 GPC.US op `zonder-gpc`, EODHD geeft het opgeslagen antwoord van Apple (`loop-65 #14`) | "Gestopt: Het ISIN ontbreekt en EODHD bevestigt de notering niet. Opgevraagd: EODHD. De lijst zonder-gpc blijft ongewijzigd."; alleen EODHD opgevraagd; geen nieuwe lijst; status 1 |
| R1-F3: Verdienkracht op een tijdelijke database. Na levering 1 is één eigen kopie van het SEC-bestand in de bronmap van de container vervangen; daarna verversen en opnieuw openen | beide: 0 opvragen; fout "De bronbestanden van levering 1 zijn onleesbaar of beschadigd: Beschadigd bronbestand."; levering 1 blijft actueel en de analyse aanwezig. Database daarna verwijderd |
| R1-F4: vier processen publiceren tegelijk `gelijktijdig` | één gepubliceerd, drie "bestaat al"; `sha256sum --check` van `gelijktijdig.sha256` slaagt |
| R1-F5: onderbroken verversen | "Gestopt: Verbinding verbroken tijdens de SEC-bijlagen (nagespeeld). Opgevraagd: EODHD, SEC, SEC-bijlagen. De lijst aangevuld blijft ongewijzigd." |

R1-F2 is alleen in de gedragstest beproefd: de cache van #65 bevat geen `ISIN:`-sleutel.

## Herstel R2

**Oorzaak.** Twee beslissingen in herstel R1 waren te ruim:

1. Opslag liet de gekozen lijst voorgaan op alle andere lijsten. Daarmee verviel ook de controle
   op twee bevestigde ondernemingen bij één ISIN.
2. `lever` bewaarde elke identificatie zonder fout als volledige levering, ook als er geen
   jaarstukken konden volgen.

- **R2-F1, Opslag (`Broncache.beschikbaar`, `publiceer`).**
  - Alle lijsten tellen weer mee. Een `ISIN:`-sleutel wijkt voor een bevestigde onderneming.
    Twee bevestigde ondernemingen bij één ISIN zijn tegenstrijdig, ook als de gekozen lijst er één
    noemt. De opdracht stopt dan vóór elke opvraag.
  - `publiceer` laat ook een eerdere levering met hetzelfde ISIN vervallen. Een verversing van een
    `ISIN:`-sleutel naar een CIK of LEI laat dus geen twee leveringen voor één aandeel in de nieuwe
    lijst achter.
- **R2-F2, normalisatie (`zonder_jaarstukken`) en `lever`.**
  - Normalisatie meldt wanneer een identificatie geen jaarstukken kan opleveren: zonder
    rekenmodel, of zonder LEI en CIK. Die regels zijn dezelfde als die van `aanvullende_bronnen` en
    `bijlagen`. De tekst over het ontbrekende rekenmodel komt uit één functie, die
    `_normaliseer` ook gebruikt.
  - `lever` stopt met die reden direct na `controleer_koppeling`. Er volgt dan geen deling, geen
    bewaring en geen publicatie.
- **Test.**
  - Het geval met de tegenstrijdige registratie staat nu in de gekozen lijst plus een andere lijst.
  - Nieuw geval: "nieuw aandeel, leeg EODHD-antwoord".
  - Zonder dit herstel falen precies die twee gevallen (12 gevallen, 10 slagen).
  - `sh scripts/check.sh`: 65 geslaagd. `sh scripts/architectuur.sh`: geen schendingen.

### Praktijkproeven herstel R2

De proeven draaiden in dezelfde zelfstandige proefcache als bij R1: symbolische links, geen harde
links en geen `chmod`. Daarna gaf `find … -newer/-cnewer` 0 treffers in `/projects/aim/aimm-cache`
en slaagde `sha256sum --check` voor `loop-65`.

| Proef | Uitkomst |
|---|---|
| R2-F2: aanvullen US3724601055 GPC.US op `zonder-gpc`, EODHD antwoordt `{}` | "Gestopt: Geen passend rekenmodel voor deze bedrijfsgroep (onzeker). Opgevraagd: EODHD. De lijst zonder-gpc blijft ongewijzigd."; geen nieuwe lijst; status 1 |
| R2-F1: een eigen tijdelijke lijst `strijdig` noemt het GPC-ISIN onder CIK:320193; verversen op `aangevuld` (CIK:40987) | "Gestopt: De leveringen voor US3724601055 noemen verschillende ondernemingen: CIK:320193, CIK:40987."; opvragen geen; netwerk 0; status 1 |
| Daarna, zonder `strijdig`: verversen op `aangevuld` | EODHD, SEC en SEC-bijlagen opgevraagd; nieuwe lijst `ververst-r2`; status 0 |

`vergelijk.py` gebruikt `lever`, `controleer_koppeling` en `zonder_jaarstukken` niet. De tekst over
het ontbrekende rekenmodel is ongewijzigd. Het bewijs van `vergelijk.sh` blijft daarom geldig.

## Herstel R3

**Oorzaak.** Of een overgang van sleutel is toegestaan, beslist `controleer_koppeling` bij het
ophalen. Opslag zag later alleen de bewaarde sleutels en wist niets van die bevestiging. Een
toegestane overgang van CIK naar LEI leek daardoor tegenstrijdig met de eerdere lijst.

- **R3-F1, Opslag (`publiceer`, `beschikbaar`).**
  - Wijkt de registratie bij publicatie af van de nieuwe sleutel, dan legt de levering die vast
    als `vervangt`. Dat gebeurt alleen na een door `lever` geaccepteerde koppeling.
  - `beschikbaar` telt een sleutel die een levering bij hetzelfde ISIN als `vervangt` noemt niet
    meer mee.
  - Twee bevestigde ondernemingen zonder zo'n vastgelegde overgang blijven tegenstrijdig (R2-F1).
  - `ISIN:`-sleutels wijken zoals eerder.
- **R3-F2 (niet blokkerend), `lever`.** De controle op jaarstukken staat nu na `opslag.deel`. Een
  nieuwe notering van een bevestigde onderneming met een bruikbare levering deelt die levering,
  ook zonder bedrijfsgroep. Daarvoor is geen eigen test toegevoegd.
- **Test.** Nieuw geval "aanvullen na een bevestigde overgang van CIK naar LEI": de gekozen lijst
  heeft `LEI:A` met `vervangt` `CIK:1`, een andere lijst heeft `CIK:1`. Zonder herstel faalt
  precies dit geval (13 gevallen, 12 slagen). Het geval met de tegenstrijdige registratie blijft
  slagen.

### Praktijkproef herstel R3

De proef gebruikte echte GPC-bestanden in dezelfde zelfstandige proefcache: symbolische links,
geen harde links en geen `chmod`. Alleen de identificatie is vervangen, zodat die naast CIK 40987
ook een test-LEI noemt. Zo laat `controleer_koppeling` de overgang toe. Daarna gaf
`find … -newer/-cnewer` 0 treffers in `/projects/aim/aimm-cache` en slaagde `sha256sum --check`
voor `loop-65`.

| Stap | Uitkomst |
|---|---|
| Verversen op `aangevuld` (CIK:40987) | nieuw opgehaald onder `LEI:TESTLEI0000000000040`; opgevraagd EODHD en ESEF; lijst `naar-lei` met 19 ongewijzigde leveringen; GPC `vervangt` `["CIK:40987"]`; status 0 |
| Aanvullen op `naar-lei` | hergebruikt uit `naar-lei #21`; opvragen geen; "Geen nieuwe lijst"; status 0 (voorheen: tegenstrijdig) |
| Verversen op de oude lijst `aangevuld` | registratie LEI; opgevraagd EODHD en ESEF; lijst `lei-opnieuw`; status 0 |

## Herstel R4

**Oorzaak.** In R3 droeg alleen de levering die de overgang zelf ophaalde de vermelding
`vervangt`. Een latere levering van dezelfde onderneming, zoals een verversing onder de LEI,
had die niet. Werd zo'n latere levering uit een lokale cache overgenomen, dan kende de nieuwe
gedeelde lijst de overgang niet meer. Zonder die lokale cache stuitte de volgende opdracht op
"verschillende ondernemingen". `beschikbaar` kende de bevestiging wel, maar gaf haar niet door
aan `publiceer`.

- **R4-F1, Opslag (`beschikbaar`, `publiceer`).**
  - `beschikbaar` geeft naast registratie en levering ook de bevestigd vervangen sleutels bij
    het ISIN terug. Die komen uit alle lijsten, ook uit de lokale cache.
  - `publiceer` legt ze met een eventuele afwijkende registratie vast als `vervangt` in de
    nieuwe levering. Zo draagt elke nieuwe lijst de overgang zelf, na aanvullen, na overname en
    na verversen.
  - Een sleutel zonder vastgelegde overgang blijft tegenstrijdig.
- **Beheeropdracht (`scripts/broncache.py`).** Geeft de vervangen sleutels uit `beschikbaar` door
  aan `publiceer`. De adapter in de gedragstest volgt de nieuwe teruggave. Er is geen nieuw
  testgeval toegevoegd; de proef hieronder dekt de situatie.

### Praktijkproef herstel R4

De proef draaide zonder netwerk in een nieuwe zelfstandige proefcache
(`/projects/aim/proef-09f3-r4.4ntC`). Die bevat de echte GPC-bestanden en de lijst `aangevuld`
uit de proef van R3, als symbolische links naar de originelen, zonder harde links en zonder
`chmod`. Er waren twee gedeelde caches, voor de oude code (`b0e9fe1`) en de nieuwe code, plus een
lokale cache. Zoals in R3 is alleen de identificatie vervangen, zodat die naast CIK 40987 een
test-LEI noemt. EODHD en ESEF zijn nagespeeld met de opgeslagen bestanden.

Voorbereiding in de lokale cache:

- `naar-lei` is ververst vanuit `aangevuld` en heeft GPC onder de LEI met `vervangt`
  `["CIK:40987"]`.
- `lei-2` is daarna met de oude code ververst vanuit `naar-lei`. Daardoor heeft GPC daar geen
  `vervangt`.

| Stap | Uitkomst |
|---|---|
| Oude code: aanvullen op `aangevuld` met de lokale cache | overgenomen uit `lei-2 #22 (lokaal)`; opvragen geen; lijst `over` zonder `vervangt` |
| Oude code: aanvullen op `over` zonder lokale cache | gestopt: "noemen verschillende ondernemingen: CIK:40987, LEI:…"; status 1 (de bevinding) |
| Nieuwe code: aanvullen op `aangevuld` met de lokale cache | overgenomen uit `lei-2 #22 (lokaal)`; opvragen geen; lijst `over` met `vervangt` `["CIK:40987"]`; bron, ophaaltijd en SHA-256 gelijk aan `lei-2` |
| Herhaald: aanvullen op `over` zonder lokale cache | hergebruikt uit `over #21`; opvragen geen; "Geen nieuwe lijst"; status 0 |
| Aanvullen op de oude lijst `aangevuld` zonder lokale cache | hergebruikt uit `over #21`; opvragen geen; lijst `oud-2`; status 0 |
| Verversen op `over` zonder lokale cache | opgevraagd EODHD en ESEF; lijst `ververst` met `vervangt` `["CIK:40987"]`; status 0 |
| Lezen van oud en nieuw | `aangevuld` (GPC onder CIK, 57 bestanden), `over`, `oud-2` en `ververst`: elk 20 leveringen, elk bestand gelezen en gecontroleerd |
| Derde sleutel `CIK:99999` voor hetzelfde ISIN, zonder overgang: aanvullen en verversen op `over` | beide gestopt: "noemen verschillende ondernemingen: CIK:99999, LEI:…"; opvragen geen; status 1 |

Daarna gaf `find /projects/aim/aimm-cache -newer/-cnewer` 0 treffers en slaagde
`sha256sum --check` voor `loop-65`. `sh scripts/check.sh` gaf 66 geslaagd en
`sh scripts/architectuur.sh` "geen schendingen". De eerder bewezen uitkomsten blijven gelden:
`vergelijk.py` en de vergelijking van 140 van 140 gebruiken de gewijzigde functies niet, en de
overige gevallen van de gedragstest slagen ongewijzigd.

## Herstel R5

**Oorzaak.** R4 koppelde de vastgelegde overgang (`vervangt`) aan het ISIN van de levering die
haar droeg. Een overgang van sleutel geldt echter voor de onderneming, niet voor één notering.
Stond de LEI-levering met de overgang bij notering B en vroeg de belegger notering A, dan zag
`beschikbaar` bij A alleen de oude CIK. Daar werkt dezelfde keuze op drie plaatsen door:

- **Lokale overname van een levering bij een andere notering.** De nieuwe lijst kreeg de LEI bij
  B, maar hield ook de oude CIK bij A. Daardoor stonden er 21 leveringen in en koos een herhaalde
  aanvulling bij A weer de CIK.
- **Een lokale cache die de overgang alleen bij B noemt.** Hierbij gebruikte `beschikbaar`
  stilzwijgend de CIK.
- **Een treffer in de gekozen lijst terwijl de overgang alleen lokaal stond.** Hierbij meldde de
  beheeropdracht "Geen nieuwe lijst". Zonder lokale cache koos de volgende aanvraag weer de CIK.
  Deze variant is tijdens deze stap gemeld.

**Herstel.**

- **R5-F1, Opslag (`beschikbaar`).**
  - Elke `vervangt` in alle lijsten, ook die in de lokale cache, verwijst de oude sleutel naar
    de sleutel van die levering, voor elke notering.
  - De sleutels bij het ISIN worden zo naar hun huidige sleutel gevolgd. Daarna gelden de
    bestaande regels: een `ISIN:`-sleutel wijkt, en twee ondernemingen blijven tegenstrijdig.
  - De bevestigd vervangen sleutels gaan zoals in R4 mee naar `publiceer`.
- **R5-F1, Opslag (`_eerste`).** De gekozen lijst gaat voor. Daarbuiten heeft een levering voor
  hetzelfde verzoek (ISIN en code) voorrang op een andere notering. Elke levering behoudt haar
  eigen verzoek.
- **R5-F1, Opslag (`publiceer`).** Leveringen onder een vorige sleutel vervallen, ook bij een
  andere notering. Een nieuwe lijst bevat zo één levering per onderneming.
- **R5-F1, beheeropdracht (`scripts/broncache.py`).** "Geen nieuwe lijst" geldt met een lokale
  cache alleen als de gedeelde cache zonder die lokale cache dezelfde onderneming vindt. Anders
  publiceert de opdracht dezelfde levering opnieuw, nu met de overgang.
- **Test.**
  - Nieuw geval "aanvullen na een overgang die alleen bij een andere notering staat": de gekozen
    lijst heeft `CIK:1` bij A en een andere lijst `LEI:A` bij B met `vervangt` `CIK:1`.
  - De test controleert nu bij elk geslaagd geval de sleutel `LEI:A`, zodat een stille, onjuiste
    identiteit faalt.
  - Op de code van R4 faalt precies dit nieuwe geval; nu slagen alle 67 tests.

### Praktijkproef herstel R5

De proef draaide zonder netwerk in een nieuwe zelfstandige proefcache
(`/projects/aim/proef-09f3-r5.N4kA`). Die bevat de echte GPC-bestanden als symbolische links naar
de originelen, zonder harde links en zonder `chmod`, plus de lijsten `aangevuld` (GPC onder
CIK 40987) en `naar-lei` uit de proeven van R3 en R4. Notering B is een tweede notering van
dezelfde onderneming (`DE000GPC0001`, `GPC.DE`) met dezelfde bestanden. Identificatie,
EODHD en ESEF zijn nagespeeld zoals in R4. Voor elke variant is eerst de code van R4 (`83a270d`)
gedraaid en daarna de nieuwe code.

| Variant | Oude code | Nieuwe code |
|---|---|---|
| V1. Lokaal: `a-notering` (LEI bij B, zonder overgang, alfabetisch eerst) en `naar-lei` (LEI bij A, `vervangt` CIK). Aanvullen A op `aangevuld` | overgenomen uit `a-notering`; lijst `over` met 21 leveringen: CIK bij A én LEI bij B; zonder lokaal hergebruikt de herhaling **CIK:40987** | overgenomen uit `naar-lei` (zelfde verzoek); `over` met 20 leveringen, alleen LEI bij A met `vervangt` CIK; zonder lokaal hergebruikt, "Geen nieuwe lijst", 0 opvragen |
| V2. Lokaal alleen LEI bij B met `vervangt` CIK. Aanvullen A op `aangevuld` | hergebruikt **CIK:40987**, "Geen nieuwe lijst" | overgenomen; `over` met 20 leveringen, LEI bij B (eigen verzoek) met `vervangt` CIK; zonder lokaal hergebruikt op `over` en op `aangevuld` (lijst `oud-2`); verversen op `over` vraagt alleen EODHD en ESEF en `ververst` behoudt `vervangt` |
| V3. Gekozen lijst `kies` heeft LEI bij B, gedeelde lijst `aangevuld` de CIK bij A, alleen lokaal LEI bij A met `vervangt` CIK. Aanvullen A op `kies` | "Geen nieuwe lijst"; zonder lokaal hergebruikt **CIK:40987** en publiceert 21 leveringen | "de bevestigde overgang … staat alleen in de lokale cache"; `kies-2` met LEI bij B (eigen verzoek) en `vervangt` CIK; zonder lokaal op `kies-2` en op `aangevuld` LEI; daarna ook met lokaal "Geen nieuwe lijst" |
| V4. Omgekeerde volgorde: gekozen `aangevuld` (CIK bij A), gedeelde lijst `andere` (LEI bij B), lokaal LEI bij A. Aanvullen A op `aangevuld` | — | overgenomen uit de lokale levering bij A; `over` met LEI bij A en `vervangt` CIK; zonder lokaal LEI op `over`, `aangevuld` en `andere`; 0 opvragen |
| Derde sleutel `CIK:99999` bij A zonder overgang, aanvullen en verversen | — | beide gestopt: "noemen verschillende ondernemingen: CIK:99999, LEI:…"; 0 opvragen; status 1 |

**Uitkomst.**

- Alle gelezen lijsten (`aangevuld`, `over`, `oud-2`, `ververst`, `kies`, `kies-2`, `andere`)
  gaven 20 leveringen, met elk bestand gelezen en gecontroleerd.
- Een overgenomen levering hield de bron, de ophaaltijd en de SHA-256 van het origineel.
- Daarna gaf `find /projects/aim/aimm-cache -newer/-cnewer` 0 treffers en slaagde
  `sha256sum --check` voor `loop-65`.
- `sh scripts/check.sh` gaf 67 geslaagd en `sh scripts/architectuur.sh` "geen schendingen".
- De vergelijking (140 van 140) en de proeven van R1 tot en met R4 voor GPC onder één notering
  blijven gelden: `vergelijk.py` gebruikt de gewijzigde functies niet, en V1 en V2 herhalen de
  stappen van R4 met het nieuwe gedrag.

## Herstel R6

**Oorzaak.** R5 volgde de overgang al per onderneming, maar bepaalde de vervangen sleutels nog
op twee plaatsen te smal:

- **Alleen bij het aangevraagde ISIN.** Vroeg de opdracht notering B, terwijl de oude CIK bij A
  stond en de overgang alleen lokaal bij A, dan ging er geen vorige sleutel mee. De nieuwe lijst
  hield CIK bij A naast de LEI bij B. Zonder lokale cache koos A weer de CIK.
- **Vóór de identificatie.** Bij een nieuwe notering is de sleutel pas na de identificatie
  bekend. `beschikbaar` kende dan geen registratie en gaf geen voorgangers mee. Na delen of
  verversen miste de lijst de overgang. Zonder lokale cache stopte A op een conflict, of de lijst
  hield twee leveringen van dezelfde onderneming.

Beide gevallen zijn tijdens deze stap ook gemeld, met 8 van 24 eigen proeven fout.

**Herstel.**

- **R6-F1, Opslag (`voorgangers`, nieuw).** Geeft alle bevestigde vorige sleutels van een
  onderneming, bij welke notering ook, uit alle lijsten en de lokale cache. Het volgen van
  `vervangt` staat in `_huidig` en wordt door `beschikbaar` en `voorgangers` gedeeld.
  `beschikbaar` geeft weer alleen de registratie en de levering terug.
- **R6-F1, beheeropdracht (`scripts/broncache.py`).**
  - Bepaalt de voorgangers bij publicatie voor de uiteindelijke sleutel van de levering. Dat
    geldt bij hergebruik, bij lokale overname, bij delen na identificatie en bij verversen.
    `publiceer` legt ze vast als `vervangt` en laat leveringen onder die sleutels vervallen.
  - "Geen nieuwe lijst" geldt met een lokale cache alleen als de gedeelde cache zonder die cache
    dezelfde onderneming én dezelfde voorgangers kent.
- **Test.** Geen nieuwe test. De gedragstest uit R5 ("overgang die alleen bij een andere notering
  staat") blijft de minimale regressie voor `beschikbaar`. Alle 67 tests slagen.

### Praktijkproef herstel R6

`bronproef/matrix.py` draait zonder netwerk via `broncache.main`. Elke combinatie krijgt eigen
gedeelde en lokale proefcaches onder `/projects/aim/proef-09f3-r5.N4kA/r6`. Die bevatten de echte
GPC-bestanden via één symbolische link naar de bronnen van de R5-proefcache, die zelf naar de
originelen linkt. Er zijn geen harde links en geen `chmod` gebruikt.

- **Opvragen.** Ophalen is nagespeeld. Bij aanvullen is alleen de identificatie (EODHD, GLEIF)
  toegestaan, en alleen voor een notering die de gedeelde cache nog niet kent. Elke andere opvraag
  laat de proef falen.
- **Combinaties.** A is GPC (`US3724601055`). B (`DE000GPC0001`) en C (`DE000GPC0002`) zijn
  verzonnen tweede noteringen van dezelfde onderneming.

| Groep | Combinaties | Controles per combinatie |
|---|---|---|
| Registratie bekend | gekozen lijst `aangevuld` (CIK bij A) of `kies` (LEI bij B, `aangevuld` als andere lijst); overgang lokaal bij A of bij B; eerst A of eerst B met lokale cache; 8 combinaties | eerste aanvraag LEI zonder opvraag; nieuwe lijst met één GPC-levering; daarna A en B zonder lokale cache LEI; A op de oude lijst `aangevuld` LEI; strijdige `CIK:99999` bij A stopt zonder opvraag |
| LEI pas na identificatie | lokaal lijst `a` met LEI bij A of bij C zonder overgang, lijst `z` met LEI bij A en `vervangt` CIK; nieuwe notering B aanvullen of verversen; 4 combinaties | B met lokale cache: alleen EODHD en GLEIF (verversen ook ESEF); nieuwe lijst met één GPC-levering met `vervangt` `["CIK:40987"]`; daarna A en B zonder lokale cache LEI; A op `aangevuld` LEI; strijdige derde sleutel stopt |

**Uitkomst.**

- **Nieuwe code:** 72 van 72 controles goed.
- **Code van R5 (`0475f33`):** 19 controles fout, 12 daarvan in de groep "na identificatie". De
  fouten zijn twee leveringen van GPC in één lijst (CIK bij A en LEI bij B of C), een lijst zonder
  `vervangt`, A die zonder lokale cache weer `CIK:40987` kiest, of A die op een conflict stopt.
- **Eigen verzoek.** Elke gepubliceerde levering behield haar eigen verzoek: A, B of C, afhankelijk
  van waar zij vandaan kwam.
- **Originelen.** Daarna gaf `find /projects/aim/aimm-cache -newer/-cnewer` 0 treffers en slaagde
  `sha256sum --check` voor `loop-65`. `sh scripts/architectuur.sh` gaf "geen schendingen".
- **Hergebruikt bewijs.** De vergelijking (140 van 140) en de proeven van R1 tot en met R5 met één
  notering blijven gelden: `vergelijk.py` gebruikt de gewijzigde functies niet, en de matrix dekt
  de stappen van R4 en R5 met het nieuwe gedrag.

**Wat dit betekent.** Een notering die alleen jaarstukken deelt, staat niet zelf in de lijst; de
lijst houdt één levering per onderneming met haar oorspronkelijke verzoek. Een volgende aanvulling
van zo'n notering doet daarom opnieuw alleen de identificatie (EODHD, GLEIF) en deelt daarna de
levering. Zo werkt ook de bestaande regel voor een nieuw aandeel van een onderneming met levering.

## Herstel R7

**Oorzaak.** Dezelfde keuze als in R4 tot en met R6: alleen een uitdrukkelijke `vervangt` bleef
in een nieuwe lijst bewaard. `beschikbaar` liet een geïsoleerde `ISIN:`-sleutel wel wijken voor
een bevestigde onderneming bij hetzelfde ISIN; dat is een impliciete overgang. `voorgangers` kende
die regel niet. De nieuwe lijst verloor de koppeling. Zonder lokale cache koos A daarna weer de
voorlopige `ISIN:`-levering. In de code van R6 ging ook een echte botsing stil voorbij:
`CIK:99999` bij A won van de `ISIN:`-sleutel, omdat de koppeling met de onderneming ontbrak. De
variant met eerst een aanvraag voor B en een CIK als doel is tijdens deze stap ook gemeld.

**Herstel.**

- **R7-F1, Opslag (`_ondernemingen`, nieuw).** Eén regel voor `beschikbaar` en `voorgangers`.
  Per ISIN bepaalt die de bewaarde sleutels en de onderneming(en) waartoe ze nu behoren:
  uitdrukkelijke overgangen via `vervangt`, bij elke notering, en daarna de impliciete overgang
  van een geïsoleerde `ISIN:`-sleutel.
- **R7-F1, `beschikbaar`.** Gebruikt die regel voor het ISIN van het verzoek. Meer dan één
  onderneming blijft tegenstrijdig.
- **R7-F1, `voorgangers`.** Geeft alle sleutels van elk ISIN dat volgens dezelfde regel alleen
  bij de onderneming hoort, plus de uitdrukkelijke voorgangers. Een ISIN met tegenstrijdige
  ondernemingen draagt niets bij. De beheeropdracht gebruikt dit ongewijzigd bij publicatie en
  bij de vraag of een nieuwe lijst nodig is.
- **Test.** Geen nieuwe test. Alle 67 tests slagen; de gedragstest bevat al
  "aanvullen na verversen van een ISIN:-sleutel".

### Praktijkproef herstel R7

`bronproef/matrix7.py` draait zonder netwerk via `broncache.main`, op dezelfde manier geïsoleerd
als de matrix van R6. Uitvoer: `/projects/aim/proef-09f3-r5.N4kA/r7`. Alle lijsten zijn ruw
geschreven, zonder `vervangt`, zodat de gezochte koppeling niet al in de invoer staat:

- gedeeld: een voorlopige levering `ISIN:US3724601055` bij A;
- lokaal: het doel bij A en bij B, in twee lijsten.

Ophalen mag alleen identificeren (EODHD en GLEIF).

| Groep | Combinaties | Controles per combinatie |
|---|---|---|
| Impliciete overgang | doel LEI of CIK; gekozen lijst de ruwe `ISIN:`-lijst, een lijst zonder GPC, of een lijst met het doel bij B; eerst A of eerst B met lokale cache (12) | eerste aanvraag geeft het doel zonder opvraag; de gebruikte lijst heeft één GPC-levering en geen `ISIN:`-levering; A en B zonder lokale cache geven het doel; A op de ruwe lijst `voorlopig` geeft het doel; een echte botsing (`CIK:99999` of een andere LEI) bij A stopt zonder opvraag |
| Echte botsing vooraf | gedeeld een andere onderneming bij A, lokaal het doel bij A (2) | aanvullen van A stopt zonder opvraag en zonder nieuwe lijst |

**Uitkomst.**

- **Nieuwe code:** 74 van 74 controles goed. Een nieuwe lijst legt bijvoorbeeld vast:
  `LEI:… · DE000GPC0001` met `vervangt` `["ISIN:US3724601055"]`.
- **Code van R6 (`7fb66bd`):** 26 controles fout.
  - In 8 van de 12 combinaties koos A zonder lokale cache weer de `ISIN:`-levering.
  - Twee nieuwe lijsten hielden de `ISIN:`-levering naast het doel.
  - In alle 8 combinaties met een fout ging ook de latere echte botsing stil voorbij.
- **Regressie.** De matrix van R6 geeft op de nieuwe code opnieuw 72 van 72.
- **Originelen.** `find /projects/aim/aimm-cache -newer/-cnewer` gaf 0 treffers en `loop-65`
  slaagde voor `sha256sum --check`. `sh scripts/architectuur.sh` gaf "geen schendingen".
- **Hergebruikt bewijs.** De vergelijking (140 van 140) en de eerdere proeven blijven gelden;
  `vergelijk.py` gebruikt de gewijzigde functies niet.

## Herstel R8

**Oorzaak.** `voorgangers` beoordeelde alleen de koppelingen die al in lijsten stonden. Een
koppeling die de opvraag zelf bevestigt, komt pas bij deze publicatie in een lijst. De keten
daarvoor brak dus af:

- **Verversing (de bevinding).** Gedeeld `ISIN:A` bij A en CIK bij B, lokaal dezelfde CIK bij A.
  Bij het verversen van B bevestigt de bron de overgang CIK → LEI. De nieuwe lijst noemde alleen
  de CIK als voorganger. `ISIN:A` bleef daardoor staan en A koos zonder lokale cache weer de
  voorlopige levering.
- **Nieuwe notering (tijdens deze stap gemeld).** Gedeeld alleen CIK 40987 bij A; de nieuwe
  notering B identificeert CIK 40987 (EODHD) en een LEI (GLEIF). Zonder registratie gaf de
  beheeropdracht geen overgang mee. De nieuwe lijst hield twee leveringen en A koos de CIK.

**Herstel.** Wie welke koppeling bevestigt, ligt nu op één plaats per module:

- **Normalisatie (`voorgangers`, nieuw).** Bepaalt welke sleutels volgens de identificatie
  dezelfde onderneming aanduiden: de CIK uit EODHD naast de LEI uit GLEIF, zonder fout.
  `controleer_koppeling` gebruikt dezelfde regel voor de toegestane overgang CIK → LEI. Zonder die
  bevestiging ontstaat geen koppeling.
- **Applicatie (`lever`, `Bronlevering.vervangt`).** Geeft na een geslaagde
  `controleer_koppeling` de afwijkende registratie en de voorgangers uit Normalisatie mee. Bij
  hergebruik zonder identificatie is die verzameling leeg.
- **Opslag (`voorgangers`, `_ondernemingen`).** Beoordeelt die nieuw bevestigde koppelingen samen
  met de bestaande in dezelfde regel als `beschikbaar`. Daaruit volgt de volledige verzameling
  voorgangers, ook de keten `ISIN:` → CIK → LEI. Een ISIN met tegenstrijdige ondernemingen draagt
  niets bij.
- **Beheeropdracht.**
  - Geeft `Bronlevering.vervangt` door aan `voorgangers`.
  - "Geen nieuwe lijst" geldt nu ook zonder lokale cache alleen als de gedeelde cache, zonder de
    nieuwe koppelingen, dezelfde voorgangers kent. Bovendien moet ze het verzoek bij deze
    onderneming vinden of het verzoek nog niet kennen.
- **Test.** Geen nieuwe test; alle 67 tests slagen.

### Praktijkproef herstel R8

Beide proeven draaien zonder netwerk via `broncache.main`, op dezelfde manier geïsoleerd als
R6 en R7. Uitvoer: `/projects/aim/proef-09f3-r5.N4kA/r8` en `r8b`. Alle lijsten zijn ruw
geschreven.

| Proef | Combinaties | Controles per combinatie |
|---|---|---|
| `bronproef/matrix8.py`, keten `ISIN:P` → CIK bij Q → LEI | verversen of aanvullen; aanvraag Q of een nieuwe notering R die de sleutel pas na identificatie kent; P/Q = A/B of B/A; `ISIN:P` → CIK impliciet of uitdrukkelijk (16) | aanvraag met lokale cache geeft de LEI met alleen de toegestane opvragen; één GPC-levering met `ISIN:P` en CIK in `vervangt`; de overige 19 ondernemingen ongewijzigd; P en Q zonder lokale cache geven de LEI uit dezelfde levering, zonder opvraag; P op de ruwe lijsten `voorlopig` en `cik` geeft de LEI; een echte derde sleutel `CIK:99999` bij P stopt zonder opvraag |
| `bronproef/matrix8b.py`, nieuwe notering B met de echte `identiteit()` op nagespeelde EODHD- en GLEIF-antwoorden; gedeeld alleen CIK 40987 bij A | CIK en LEI bevestigd (verversen, aanvullen); geen LEI (aanvullen); EODHD zonder CIK (verversen, aanvullen) (5) | juiste sleutel en opvragen; overige 19 ongewijzigd; bij bevestiging één levering met `vervangt` `["CIK:40987"]`, zonder bevestigde CIK geen koppeling (CIK en LEI blijven gescheiden); A en B zonder lokale cache; A op de oude lijst; echte derde sleutel stopt |

**Uitkomst.**

- **Nieuwe code.** `matrix8.py` 144 van 144 en `matrix8b.py` 35 van 35 goed. De matrices van
  R6 (72 van 72) en R7 (74 van 74) blijven goed.
- **Code van R7 (`17dae30`).**
  - `matrix8.py`: 24 controles fout, in alle 4 combinaties met verversen van Q. De lijst hield
    `ISIN:P` naast de LEI en P koos weer `ISIN:P`. Ook ging de echte derde sleutel stil voorbij.
  - `matrix8b.py`: 6 controles fout, bij verversen en aanvullen met bevestigde CIK en LEI. Er
    stonden twee leveringen in de lijst en A koos `CIK:40987`.
- **Aanvullen van een nieuwe notering met een LEI.** Zonder LEI-levering in de cache haalt dit
  ook ESEF op ("bevestigd ontbrekend"). Een levering onder de CIK wordt niet als LEI-levering
  gedeeld; de bronnen verschillen (SEC tegenover ESEF).
- **Originelen.** `find /projects/aim/aimm-cache -newer/-cnewer` gaf 0 treffers en `loop-65`
  slaagde voor `sha256sum --check`. `sh scripts/architectuur.sh` gaf "geen schendingen".
- **Hergebruikt bewijs.** De vergelijking (140 van 140) en de eerdere proeven blijven gelden.

## Herstel R9

**Wat er misging.** Na een bevestigde overgang van CIK 40987 naar een LEI ging een nieuwe notering
met dezelfde CIK mis:

- **Zonder LEI.** Aanvullen hergebruikte de oude CIK-levering; verversen vroeg SEC op.
- **Met een andere LEI.** Er volgde een ESEF-opvraag en een nieuwe lijst.

De belegger kreeg zo stil een verouderde of verkeerde identiteit.

**Oorzaak.** Na de identificatie toetste `lever` de sleutel alleen aan de registratie van het
aangevraagde ISIN. Voor een nieuwe notering is die leeg. De vastgelegde koppelingen van Opslag
werden daar niet gebruikt.

**Beoordeling vooraf.** Volstaat de bestaande beslissing van Opslag na identificatie? Niet
zonder aanpassing:

- `deel`/`van` zoeken alleen op de letterlijke sleutel.
- Bij verversen wordt Opslag na de identificatie helemaal niet geraadpleegd.

Hergebruik is wel mogelijk zonder nieuwe regel. Dezelfde regel van `beschikbaar`
(`_ondernemingen`) beantwoordt bij welke onderneming de geïdentificeerde sleutel nu hoort. De
bestaande `controleer_koppeling` beslist daarna. Er komen geen eigen normalisatie, geen nieuwe
overgangen en geen uitzondering per geval bij.

**Herstel.**

- **R9-F1, Opslag (`onderneming`, nieuw).** Volgt de geïdentificeerde sleutel en de door de
  opvraag bevestigde sleutels via `_ondernemingen`. Geeft de huidige onderneming, of ValueError als
  ze bij verschillende ondernemingen horen.
- **R9-F1, applicatie (`lever`).** Roept direct na de bestaande controle
  `controleer_koppeling(opslag.onderneming(sleutel, vervangt), sleutel, kenmerken)` aan, bij
  aanvullen en verversen. Dat gebeurt vóór `deel` en vóór elke verdere opvraag.
- **Aanroepers.**
  - De beheeropdracht en de testadapter geven de vraag door aan `Broncache.onderneming`.
  - Verdienkracht geeft `None`: daar registreert de database per aandeel en toetsen `deel` en
    `bewaar` die registratie al.
- **Gevolg.** Een nieuwe notering die alleen de oude CIK noemt, stopt nu met "De bron bevestigt de
  eerder vastgestelde onderneming niet". Ze wordt niet aan de LEI-levering gekoppeld. Dat is de
  veilige keuze bij een onzekere koppeling.
- **Test.** Geen nieuwe test; alle 67 tests slagen.

### Praktijkproef herstel R9

`bronproef/matrix9.py` speelt de twee situaties uit de bevinding na. Daarnaast is er een controle
met dezelfde LEI. De proef gebruikt de echte `identiteit()` op nagespeelde EODHD- en
GLEIF-antwoorden, zonder netwerk en geïsoleerd zoals eerder. Uitvoer:
`/projects/aim/proef-09f3-r5.N4kA/r9`.

- **Gedeelde cache.** CIK 40987 bij A, en de gekozen lijst `lei` met de LEI bij A en `vervangt`
  CIK.
- **Nieuwe notering.** C (`DE000GPC0002`) noemt CIK 40987.

| GLEIF voor C | Aanvullen | Verversen | Code van R8 (`2d70814`) |
|---|---|---|---|
| geen LEI | stopt na EODHD en GLEIF, geen lijst | idem | aanvullen hergebruikt de oude CIK-levering; verversen vraagt SEC op |
| andere LEI | stopt na EODHD en GLEIF: "horen volgens de broncache bij verschillende ondernemingen" | idem | ESEF opgevraagd en nieuwe lijst gepubliceerd |
| zelfde LEI | deelt na EODHD en GLEIF de LEI-levering | EODHD, GLEIF, ESEF; nieuwe levering | gelijk |

**Uitkomst.**

- **Nieuwe code:** 12 van 12. Na elke variant geeft A zonder lokale cache de LEI, zonder opvraag.
- **Code van R8:** 8 van 12; de 4 fouten staan in de tabel.
- **Regressie.** De eerdere matrices blijven goed: R6 72/72, R7 74/74, R8 144/144 en R8b 35/35.
- **Originelen.** `find /projects/aim/aimm-cache -newer/-cnewer` gaf 0 treffers en `loop-65`
  slaagde voor `sha256sum --check`. `sh scripts/architectuur.sh` gaf "geen schendingen".

### Afweging na negen herstelrondes

**Winst voor de belegger.** De belegger kan nu voor elk aandeel één onderneming aanvullen of
verversen. Dat gebeurt zonder stille identiteitswissel, met één levering per onderneming in
elke nieuwe lijst. Een onzekere koppeling stopt vóór verdere opvragen.

**Kosten.** Sinds R4 ging elk herstel over dezelfde vraag: welke sleutels horen bij dezelfde
onderneming, over lijsten, noteringen en caches heen? Opslag draagt daarvoor nu:

- `vervangt` in elke levering;
- één koppelregel (`_ondernemingen`);
- `voorgangers` en `onderneming`;
- de controle op een zelfstandige lijst in de beheeropdracht.

Elk herstel vond een nieuwe ingang naar dezelfde vraag. Het herhalingsrisico blijft dus reëel.

**Wat het oorspronkelijke doel nodig heeft.** De vraag uit de spec gaat over één nieuwe
jaarrekening meenemen en de eerdere vergelijking kunnen herhalen. Daarvoor volstaan de
bewezen gevallen: aanvullen, overnemen, verversen en een veilig stoppen bij twijfel. De
overgangen tussen sleutels over noteringen en caches heen zijn randgevallen. In `loop-65` staat
elke onderneming onder één sleutel (13 LEI, 7 CIK), zonder `ISIN:`-sleutels, `vervangt` of
gedeelde noteringen. Een overgang ontstaat pas als een van de 7 CIK-ondernemingen later een LEI
krijgt.

**Advies aan de eigenaar.** Stop met verder uitbreiden van de koppelingslogica in 09f3. Als
volgende bevindingen opnieuw over sleutelovergangen gaan, kies dan de eenvoudigere grens:
stoppen met een melding zodra sleutels van een onderneming in de cache verschillen. Laat de
eigenaar de keuze vastleggen, in plaats van dat de cache die overgangen zelf afleidt. Dat zou
`vervangt`, `voorgangers` en de impliciete `ISIN:`-overgang overbodig maken en het onderhoud
verkleinen. Het kost alleen gemak bij een zeldzame overgang van CIK naar LEI. Die keuze over
scope ligt bij de eigenaar.

## Wat onzeker blijft

- **Ontwikkelhost niet getest.** De beheeropdracht draaide alleen in de runner (Python 3.13.5),
  niet op de ontwikkelhost. Daar is volgens de monitor Python 3.14 aanwezig.
- **Echte cache niet beschreven.** Het schrijven naar de echte cache, met mappen zonder
  schrijfrecht, is niet geprobeerd. `_schrijfbaar` geeft daar alleen tijdens het schrijven `u+w`
  en zet het daarna terug. Een eerste echte aanvulling laat zien of dat zo werkt.
- **Geen echte download.** De verversing is nagespeeld met het opgeslagen bronantwoord. De echte
  opvraag gebruikt de bestaande code van Ophalen, maar is in deze stap niet uitgevoerd.
- **Kleine verschuiving in `verzamel`.** Bij verversen controleert Verdienkracht de notering niet
  meer na de identificatie, alleen bij het bewaren. Een intussen verwijderd aandeel kost daardoor
  hooguit de SEC- of ESEF-opvraag en wordt daarna gemeld.
- **Gedrag van Verdienkracht bij een onjuiste identiteit of zonder jaarstukken.** De opvraag
  eindigt nu als mislukt met de oorzaak, in plaats van een bewaarde levering met die reden. Dat
  geldt ook voor een aandeel zonder rekenmodel, zoals vastgoed. Dat is niet in de browser bekeken.
- **Zoeken in alle lijsten.** `beschikbaar` leest elke lijst in de cache en controleert de
  aanwezigheid van haar bestanden. Eén beschadigde lijst blokkeert daardoor elke beheeropdracht
  tot herstel. Zo vraagt de tabel in de spec het. Bij veel lijsten kost het meer tijd.
