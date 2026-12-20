# Bouwverslag 09f2 · Twee codeversies vergelijken op de gedeelde broncache

## Uitkomst in het kort

`sh scripts/vergelijk.sh 03304c1` vergelijkt de werkmap met de startcommit op selectie `loop-65`
uit de gedeelde broncache, zonder netwerk, database of web-API. Op commit `44d3dd5`:
20 ondernemingen, **140 van 140 onderdelen gelijk**, 20 van 20 leveringen per versie verwerkt,
0 bronverzoeken, exitstatus 0. Een beschadigd bestand geeft **ongeldig**, een ontbrekend bestand
**ontbreekt**, en een echt codeverschil (`9abeda2`) toont per levering, boekjaar en veld de oude en
nieuwe waarde. A1 meldt cachepaden en private opslagfuncties buiten Opslag.

## Wijziging

- **Opslag** (`backend/aimm/opslag.py`): nieuwe publieke `Broncache(map)` met
  `selectie(naam, sha256)` en `levering(item)`, zonder database. `selectie` controleert vóór het
  rekenen de SHA-256 van de lijst, de opbouw van elke levering en de aanwezigheid van alle bestanden
  (`Ontbreekt` of `ValueError`). `levering` bouwt een `Levering` met onderneming, ISIN, noteringscode,
  bronnamen, ophaaltijden en alle bijlagen. Elk bestand gaat door de bestaande `_lees`, die de
  SHA-256 bij het lezen controleert. `_pad` en `_lees` kregen alleen een optionele basismap.
- **Startscript** (`scripts/vergelijk.sh`): bepaalt als enige de locatie (`/opt/dev/aim/aimm-cache`
  of `/projects/aim/aimm-cache`, of `AIMM_CACHE` voor een tijdelijke kopie), de selectie `loop-65`
  en de afgesproken SHA-256. Het geeft beide versies en de bestanden uit `selecties/loop-65.sha256`
  via stdin aan het api-image met `--network none`; daar is de set alleen-lezen (`chmod -R a-w`)
  en verdwijnt met de container. Geen database, geen Compose-dienst, geen blijvende kopie.
- **Vergelijking** (`scripts/vergelijk.py`): de vaste proefset en de SQL-selectie zijn vervangen.
  Per versie levert een proces met de huidige Opslag de gecontroleerde leveringen als stroom; het
  rekenproces van die versie bouwt er zijn eigen `Levering` van. De startcommit heeft dus geen
  cache-API nodig. De bestaande vergelijking van identificatie, model, bronkeuze, bijlagen,
  jaarcijfers en analyse is ongewijzigd. Nieuw in de uitvoer: voortgang per onderneming, per
  levering het kenmerk `loop-65 #<id>`, beide volledige commits (met "met lokale wijzigingen" waar
  van toepassing), de SHA-256 van de lijst, verwerkte leveringen, bronverzoeken (elke
  netwerkverbinding wordt geweigerd en geteld), rekentijd en exitstatus. Met `AIMM_REKENUITVOER=1`
  volgen ook de velden van beide versies, voor een bronproef uit dezelfde run.
- **A1** (`scripts/architectuur.sh`, `regels.toml`, `controle.py`): het script geeft ook
  `scripts/*.py` van de gecontroleerde map mee. A1 meldt in `backend/aimm/` (buiten Opslag) en
  in die scripts tekstconstanten met `aimm-cache` of `selecties/` (docstrings en commentaar niet),
  `from aimm.opslag import _…` (ook relatief) en `<opslag>._…` op de module of een naam `opslag`.
  De bestaande importcontracten en de voorbeelden zijn ongewijzigd.
- **README**: sectie *Twee codeversies vergelijken* met locatie in beide omgevingen, uitkomsten,
  hergebruik van bewijs, de rol van de reviewer en de verwijzing naar het herstel.

## Bewijs

### Vergelijking op de set van #65 (acceptatie 1)

```
Referentie 03304c1c29c5751df1b8636941c6aaf4f7cf7dae, werkmap 44d3dd5f09f3a38c2aad470cf9ea22a991d78e39
Broncache /projects/aim/aimm-cache
Selectie loop-65, SHA-256 6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd
…  (per onderneming 7 × gelijk)
Resultaat: alles gelijk
Ondernemingen: 20, gelijke onderdelen: 140 van 140
Verwerkte leveringen: referentie 20 en huidig 20 van 20
Bronverzoeken: referentie 0, huidig 0
Overige verschillen na uitsluiting van publicatiekeuze en nieuwe herkomst: 0
Rekentijd: 57 s
Exitstatus 0
```

Uittreksel uit de rekenuitvoer van diezelfde run (`AIMM_REKENUITVOER=1`), boekjaar 2025, in
beide versies identiek:

- **Shell** (`loop-65 #1`, GB00BP6MXD84 SHEL.LSE): omzet 266.886.000.000 USD uit
  `ifrs-full:Revenue`, feit `f-1`, `21380068P1DRHMJ8KU70-2025-12-31-ESEF-GB-0`.
  Bedrijfsresultaat open: "De post shel:InterestAndOtherIncome omvat volgens de ESEF-verankering
  baten binnen én buiten de bedrijfsvoering. De operationele grens is daardoor onzeker."
- **Genuine Parts** (`loop-65 #20`, US3724601055 GPC.US): resultaat 960.651.000 USD met strategie
  `brutowinst_min_bedrijfslasten`: GrossProfit 8.940.698.000 (+) en OperatingExpenses
  7.980.047.000 (−). Tegenproef 960.651.000: 52.168.000 (+) voor belasting en
  NonoperatingIncomeExpense −908.483.000 (−).

`sh scripts/architectuur.sh` op de productiecode en op `voorbeelden/schoon`: A1–A5 elk 0,
"geen schendingen". `voorbeelden/schending` en `voorbeelden/onleesbaar` geven dezelfde tellingen
als met de controle van `03304c1` (A1 2, A2 3, A3 2, A4 5, A5 3, resp. A5 onvolledig).
`sh scripts/check.sh`: 53 tests geslaagd, typen in orde.

### Tegenproeven (acceptatie 2)

| Proef | Uitkomst | Exit |
|---|---|---:|
| Tijdelijke kopie (hardlinks), ESEF-register van Tryg met één omgezette bit | `verwerkingsfout … loop-65 #13 · referentie/huidig: ValueError('Beschadigd bronbestand. Levering 13 · ESEF-register')`; 19 van 20 verwerkt, 133 van 140 gelijk; "ongeldig door verwerkingsfouten"; 0 bronverzoeken | 1 |
| Tijdelijke kopie zonder het GLEIF-bestand van Tryg | "Resultaat: ontbreekt — 1 bestanden van selectie loop-65 ontbreken: levering 13 · GLEIF", vóór het rekenen | 1 |
| `AIMM_CACHE=/bestaat/niet` | "Ontbreekt: de gedeelde broncache is niet bereikbaar" | 1 |
| `sh scripts/vergelijk.sh 9abeda2` | Genuine Parts: jaarcijfers en analyse **verschil**, o.a. `boekjaar 2025 · kas · bronnen · investeringen · us-gaap:ProceedsFromDivestitureOfBusinesses: afwezig → 914000`, `analyseversie: 11 → 13`, en `toegevoegd · … · herkomst` (o.a. 3111 bladen in `jaarcijfers · jaren · begin · opgaven`); over alle 20: 100 van 140 gelijk, 892 overige verschillen | 1 |

Het origineel van het beschadigde bestand bleef intact (`dcd1fcef…` klopt nog in de cache).
De run tegen `9abeda2` draaide vóór twee kleine correcties (opmaak van een doorgegeven leesfout en
het laat gebonden `BRONNEN` in Opslag); die raken de verschilberekening niet.

### A1-proef op een tijdelijke kopie (acceptatie 3)

Toegevoegd: in `scripts/vergelijk.py` `open("/opt/dev/aim/aimm-cache/selecties/loop-65.json")`
plus dezelfde tekst in een docstring en een commentaar; in `app.py` `opslag._bewaar(b"x")` op een
`Jaarcijfers`-object; een extra script met `from aimm.opslag import _lees, Broncache`,
`import aimm.opslag as o`, `o._pad("x")` en `bronnen = "bronnen"`.

```
A1 backend/aimm/app.py:334  opslag._bewaar
A1 scripts/extra.py:1  from aimm.opslag import _lees, Broncache
A1 scripts/extra.py:4  o._pad
A1 scripts/vergelijk.py:333  "/opt/dev/aim/aimm-cache/selecties/loop-65.json"
  A1 Modulegrenzen             4
Resultaat: schendingen gevonden
exit 1
```

Docstring, commentaar en het losse woord `bronnen` gaven geen melding.

## Wat onzeker blijft

- De overdracht kopieert per run de 4,4 GB van de selectie via stdin in de container (circa
  20 s, tijdelijk ~4,4 GB schijf in de Docker-opslag). Op de runner was 12 GB vrij.
- Het startscript kiest de bestanden via `selecties/<naam>.sha256`. Ontbreekt daar een bestand,
  dan meldt Opslag **ontbreekt**; een te ruime lijst heeft geen gevolg.
- Grote leveringen (Santander 1,3 GB) gaan als bytes naar elk rekenproces; beide versies
  draaien tegelijk. Op deze host (31 GB) gaf dat geen probleem; op een kleinere host is dat niet getest.
- Op de ontwikkelhost (`/opt/dev/aim/aimm-cache`) is de vergelijking niet gedraaid; alleen in de
  runner via `/projects/aim/aimm-cache`.
